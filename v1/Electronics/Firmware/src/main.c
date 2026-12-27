// SPDX-License-Identifier: MIT
#include "board_pins.h"
#include "mouse_core.h"
#include "pmw3360.h"
#include "pico/stdlib.h"
#include "hardware/sync.h"
#include "hardware/clocks.h"
#include "tusb.h"
#include <string.h>

#if MOUSE_HAS_EXTERNAL_SROM
#include "mouse_srom_include.h"
#endif

_Static_assert(XOSC_HZ == 12000000 && SYS_CLK_HZ == 120000000 && USB_CLK_HZ == 48000000,
               "Custom board clocks must not fall back to Pico defaults");
_Static_assert(PLL_SYS_VCO_FREQ_HZ / PLL_SYS_POSTDIV1 / PLL_SYS_POSTDIV2 == SYS_CLK_HZ,
               "System PLL must produce 120 MHz");
_Static_assert(PICO_FLASH_SIZE_BYTES == 2097152 && PICO_FLASH_SPI_CLKDIV == 4 &&
               PICO_BOOT_STAGE2_CHOOSE_GENERIC_03H == 1, "Require 2 MiB single-lane flash setup");
_Static_assert(PIN_BTN_DPI == PIN_BTN_LEFT + 5 && PIN_ENC_B == PIN_ENC_A + 1,
               "Input sampling requires contiguous button/encoder GPIOs");
#if defined(PICO_DEFAULT_UART_TX_PIN) || defined(PICO_DEFAULT_LED_PIN) || defined(PICO_SMPS_MODE_PIN)
#error "Do not inherit Pico board-specific output pins"
#endif

static mouse_debounce buttons[6];
static mouse_encoder encoder;
static mouse_led status_led;
// Shared with the timer ISR; every task-side access is under an IRQ save/restore.
static mouse_pending pending;
static volatile uint8_t dpi_index;
static volatile uint8_t dpi_pulse_request;
static volatile uint8_t idle_units;
static volatile uint8_t active_protocol = HID_PROTOCOL_REPORT;

static uint8_t encoder_ab(uint32_t pins) {
    return (uint8_t)((((pins >> PIN_ENC_A) & 1u) << 1) | ((pins >> PIN_ENC_B) & 1u));
}

static bool sample_inputs(repeating_timer_t *timer) {
    (void)timer;
    uint32_t pins = gpio_get_all();
    uint32_t ms = to_ms_since_boot(get_absolute_time());
    uint8_t mask = 0;
    for (uint8_t i = 0; i < 6; ++i) {
        bool changed = mouse_debounce_update(&buttons[i], (pins & (1u << (PIN_BTN_LEFT + i))) == 0, ms, 6);
        if (i < 5 && buttons[i].pressed) mask |= (uint8_t)(1u << i);
        if (i == 5 && changed && buttons[i].pressed) {
            dpi_index = mouse_dpi_next(dpi_index);
            dpi_pulse_request = (uint8_t)(dpi_index + 1u);
        }
    }
    pending.buttons = mask;
    mouse_accumulate(&pending, 0, 0, mouse_encoder_update(&encoder, encoder_ab(pins)));
    return true;
}

uint16_t tud_hid_get_report_cb(uint8_t instance, uint8_t report_id, hid_report_type_t report_type,
                               uint8_t *buffer, uint16_t reqlen) {
    if (instance != 0 || report_id != 0 || report_type != HID_REPORT_TYPE_INPUT) return 0;
    bool boot = (active_protocol == HID_PROTOCOL_BOOT);
    uint16_t size = boot ? MOUSE_BOOT_REPORT_SIZE : MOUSE_REPORT_SIZE;
    uint8_t report[MOUSE_REPORT_SIZE] = {0};
    uint32_t irq = save_and_disable_interrupts();
    report[0] = (uint8_t)(pending.buttons & (boot ? 7u : 31u));
    restore_interrupts(irq);
    uint16_t n = reqlen < size ? reqlen : size;
    memcpy(buffer, report, n);
    return n;
}

void tud_hid_set_report_cb(uint8_t instance, uint8_t report_id, hid_report_type_t type,
                           const uint8_t *buffer, uint16_t size) {
    (void)instance; (void)report_id; (void)type; (void)buffer; (void)size;
}

void tud_hid_set_protocol_cb(uint8_t instance, uint8_t protocol) {
    if (instance != 0) return;
    if (protocol != HID_PROTOCOL_BOOT && protocol != HID_PROTOCOL_REPORT) return;
    uint32_t irq = save_and_disable_interrupts();
    active_protocol = protocol;
    // Force a fresh button snapshot after switching Boot <-> Report protocol.
    pending.sent_buttons = (uint8_t)(pending.buttons ^ 31u);
    restore_interrupts(irq);
}

bool tud_hid_set_idle_cb(uint8_t instance, uint8_t rate) {
    if (instance != 0) return false;
    idle_units = rate;
    return true;
}

void tud_mount_cb(void) {
    uint32_t irq = save_and_disable_interrupts();
    idle_units = 0; // Match the HID driver's default after reset/re-enumeration.
    active_protocol = HID_PROTOCOL_REPORT;
    // Force an initial buttons snapshot, including a held button on re-enumeration.
    pending.sent_buttons = (uint8_t)(pending.buttons ^ 31u);
    restore_interrupts(irq);
}

#if MOUSE_ENABLE_PMW_PROBE
static mouse_led_mode sensor_led_mode(pmw_state state) {
    switch (state) {
    case PMW_NEEDS_AUTHORIZED_SROM:
        return MOUSE_LED_WAIT_SROM;
    case PMW_ID_MISMATCH:
    case PMW_SROM_FAILED:
    case PMW_IO_ERROR:
        return MOUSE_LED_FAULT;
    case PMW_READY:
        return MOUSE_LED_READY;
    default:
        return MOUSE_LED_IDLE;
    }
}
#endif

int main(void) {
    // GPIO0..5 are untouched unless the explicit PMW probe gate was enabled.
    for (uint8_t pin = PIN_BTN_LEFT; pin <= PIN_ENC_B; ++pin) {
        gpio_init(pin);
        gpio_set_dir(pin, GPIO_IN);
        gpio_pull_up(pin);
    }
    gpio_init(PIN_LED_STATUS);
    gpio_put(PIN_LED_STATUS, false);
    gpio_set_dir(PIN_LED_STATUS, GPIO_OUT);

    if (!mouse_encoder_init(&encoder, encoder_ab(gpio_get_all()),
                            MOUSE_WHEEL_TRANSITIONS, MOUSE_WHEEL_DIRECTION)) {
        panic("Invalid wheel calibration");
    }
    repeating_timer_t timer;
    if (!add_repeating_timer_us(-250, sample_inputs, NULL, &timer)) {
        panic("Input timer allocation failed");
    }
    tusb_init();

#if MOUSE_ENABLE_PMW_PROBE
    pmw_device sensor;
    (void)pmw_pico_init(&sensor);
    uint8_t applied_dpi_index = dpi_index;
#if MOUSE_HAS_EXTERNAL_SROM
    bool srom_attempted = false;
#endif
#endif

    uint32_t last_send = to_ms_since_boot(get_absolute_time());
    uint32_t last_motion = last_send;
    while (true) {
        tud_task();
        uint32_t now = to_ms_since_boot(get_absolute_time());

        uint32_t irq = save_and_disable_interrupts();
        uint8_t pulse_req = dpi_pulse_request;
        dpi_pulse_request = 0;
        uint8_t current_dpi = dpi_index;
        restore_interrupts(irq);
        if (pulse_req > 0u) {
            mouse_led_trigger_dpi(&status_led, (uint8_t)(pulse_req - 1u), now);
        }

        mouse_led_mode led_mode = MOUSE_LED_IDLE;
#if MOUSE_ENABLE_PMW_PROBE
        pmw_state state = pmw_probe_step(&sensor);
#if MOUSE_HAS_EXTERNAL_SROM
        if (!srom_attempted && state == PMW_NEEDS_AUTHORIZED_SROM) {
            srom_attempted = true;
            pmw_srom_image srom = {
                .data = PMW_SROM_DATA,
                .length = PMW_SROM_LENGTH,
#ifdef PMW_SROM_EXPECTED_ID
                .expected_id = PMW_SROM_EXPECTED_ID,
#else
                .expected_id = 0,
#endif
#ifdef PMW_SROM_EXPECTED_CRC16
                .expected_checksum = PMW_SROM_EXPECTED_CRC16,
                .verify_checksum = true,
#else
                .expected_checksum = 0,
                .verify_checksum = false,
#endif
            };
            if (pmw_upload_srom(&sensor, &srom)) {
                (void)pmw_set_cpi(&sensor, mouse_dpi_values[current_dpi]);
                (void)pmw_set_lod(&sensor, MOUSE_PMW_LOD_CONFIG);
                applied_dpi_index = current_dpi;
            }
            state = sensor.state;
        }
        if (state == PMW_READY && current_dpi != applied_dpi_index) {
            if (pmw_set_cpi(&sensor, mouse_dpi_values[current_dpi])) {
                applied_dpi_index = current_dpi;
            }
            state = sensor.state;
        }
        if (state == PMW_READY && (uint32_t)(now - last_motion) >= 1u) {
            last_motion = now;
            pmw_motion_sample burst;
            if (pmw_motion_burst(&sensor, &burst) && (burst.motion & 0x80u) != 0u) {
                int32_t dx = 0;
                int32_t dy = 0;
                mouse_transform_axes(burst.dx, burst.dy,
                                     MOUSE_AXIS_SIGN_X, MOUSE_AXIS_SIGN_Y,
                                     MOUSE_AXIS_SWAP_XY != 0, &dx, &dy);
                irq = save_and_disable_interrupts();
                mouse_accumulate(&pending, dx, dy, 0);
                restore_interrupts(irq);
            }
            state = sensor.state;
        }
#else
        (void)applied_dpi_index;
        (void)current_dpi;
        (void)last_motion;
#endif
        led_mode = sensor_led_mode(state);
#else
        (void)current_dpi;
        (void)last_motion;
#endif
        gpio_put(PIN_LED_STATUS, mouse_led_update(&status_led, led_mode, now));

        // Poll every 1 ms; actual host poll interval and ISR jitter require a bench.
        if ((uint32_t)(now - last_send) >= 1u && tud_hid_ready()) {
            bool boot = (active_protocol == HID_PROTOCOL_BOOT);
            uint8_t report[MOUSE_REPORT_SIZE] = {0};
            uint16_t report_len = boot ? MOUSE_BOOT_REPORT_SIZE : MOUSE_REPORT_SIZE;
            irq = save_and_disable_interrupts();
            bool changed = mouse_report_pending_mode(&pending, boot);
            if (boot) mouse_boot_report_prepare(&pending, report);
            else mouse_report_prepare(&pending, report);
            restore_interrupts(irq);
            bool idle_due = idle_units != 0u &&
                            (uint32_t)(now - last_send) >= (uint32_t)idle_units * 4u;
            if ((changed || idle_due) && tud_hid_report(0, report, report_len)) {
                irq = save_and_disable_interrupts();
                if (boot) mouse_boot_report_commit(&pending, report);
                else mouse_report_commit(&pending, report);
                restore_interrupts(irq);
                last_send = now;
            }
        }
        tight_loop_contents();
    }
}
