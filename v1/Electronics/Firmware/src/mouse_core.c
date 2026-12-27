// SPDX-License-Identifier: MIT
#include "mouse_core.h"
#include <limits.h>

const uint8_t mouse_hid_descriptor[MOUSE_DESCRIPTOR_SIZE] = {
    0x05,0x01, 0x09,0x02, 0xA1,0x01, 0x09,0x01, 0xA1,0x00,
    0x05,0x09, 0x19,0x01, 0x29,0x05, 0x15,0x00, 0x25,0x01,
    0x95,0x05, 0x75,0x01, 0x81,0x02, 0x95,0x01, 0x75,0x03, 0x81,0x03,
    0x05,0x01, 0x09,0x30, 0x09,0x31, 0x16,0x01,0x80, 0x26,0xFF,0x7F,
    0x75,0x10, 0x95,0x02, 0x81,0x06, 0x09,0x38, 0x15,0x81, 0x25,0x7F,
    0x75,0x08, 0x95,0x01, 0x81,0x06, 0xC0,0xC0
};
const uint16_t mouse_dpi_values[MOUSE_DPI_COUNT] = {800, 1600, 3200};

bool mouse_debounce_update(mouse_debounce *d, bool raw_pressed, uint32_t now_ms, uint32_t lock_ms) {
    if (d->locked && (uint32_t)(now_ms - d->edge_ms) < lock_ms) return false;
    d->locked = false;
    if (raw_pressed == d->pressed) return false;
    d->pressed = raw_pressed;
    d->edge_ms = now_ms;
    d->locked = true;
    return true;
}

bool mouse_encoder_init(mouse_encoder *e, uint8_t ab, uint8_t transitions, int8_t direction) {
    if (ab > 3 || (transitions != 2 && transitions != 4) || (direction != 1 && direction != -1)) return false;
    *e = (mouse_encoder){.previous = ab, .transitions = transitions, .direction = direction};
    return true;
}

int8_t mouse_encoder_update(mouse_encoder *e, uint8_t ab) {
    static const int8_t step[16] = {0,1,-1,0, -1,0,0,1, 1,0,0,-1, 0,-1,1,0};
    if (ab > 3) { e->partial = 0; return 0; }
    if ((uint8_t)(e->previous ^ ab) == 3) e->partial = 0;
    else e->partial = (int8_t)(e->partial + step[e->previous * 4u + ab]);
    e->previous = ab;
    int8_t result = 0;
    if (e->partial >= (int8_t)e->transitions) { result = e->direction; e->partial = 0; }
    if (e->partial <= -(int8_t)e->transitions) { result = (int8_t)-e->direction; e->partial = 0; }
    return result;
}

uint8_t mouse_dpi_next(uint8_t current) {
    return (uint8_t)((current + 1u) % MOUSE_DPI_COUNT);
}

bool mouse_cpi_register(uint16_t cpi, uint8_t *value) {
    if (value == NULL || cpi < 100 || cpi > 12000 || cpi % 100u != 0) return false;
    *value = (uint8_t)(cpi / 100u - 1u);
    return true;
}

void mouse_transform_axes(int16_t raw_dx, int16_t raw_dy, int8_t sign_x, int8_t sign_y,
                          bool swap_xy, int32_t *out_dx, int32_t *out_dy) {
    int32_t sx = swap_xy ? (int32_t)raw_dy : (int32_t)raw_dx;
    int32_t sy = swap_xy ? (int32_t)raw_dx : (int32_t)raw_dy;
    int32_t mx = sign_x < 0 ? -1 : 1;
    int32_t my = sign_y < 0 ? -1 : 1;
    if (out_dx != NULL) *out_dx = sx * mx;
    if (out_dy != NULL) *out_dy = sy * my;
}

static int32_t saturate(int64_t value, bool *clipped) {
    if (value > INT32_MAX) { *clipped = true; return INT32_MAX; }
    if (value < INT32_MIN) { *clipped = true; return INT32_MIN; }
    return (int32_t)value;
}

void mouse_accumulate(mouse_pending *p, int32_t x, int32_t y, int32_t wheel) {
    p->x = saturate((int64_t)p->x + x, &p->saturated);
    p->y = saturate((int64_t)p->y + y, &p->saturated);
    p->wheel = saturate((int64_t)p->wheel + wheel, &p->saturated);
}

bool mouse_report_pending(const mouse_pending *p) {
    return p->x != 0 || p->y != 0 || p->wheel != 0 || ((p->buttons ^ p->sent_buttons) & 31u) != 0;
}

bool mouse_boot_report_pending(const mouse_pending *p) {
    return p->x != 0 || p->y != 0 || ((p->buttons ^ p->sent_buttons) & 7u) != 0;
}

bool mouse_report_pending_mode(const mouse_pending *p, bool boot_protocol) {
    return boot_protocol ? mouse_boot_report_pending(p) : mouse_report_pending(p);
}

static int32_t clamp(int32_t n, int32_t limit) {
    return n > limit ? limit : (n < -limit ? -limit : n);
}

void mouse_report_prepare(const mouse_pending *p, uint8_t out[MOUSE_REPORT_SIZE]) {
    uint16_t x = (uint16_t)clamp(p->x, 32767);
    uint16_t y = (uint16_t)clamp(p->y, 32767);
    out[0] = p->buttons & 31u;
    out[1] = (uint8_t)x;
    out[2] = (uint8_t)(x >> 8);
    out[3] = (uint8_t)y;
    out[4] = (uint8_t)(y >> 8);
    out[5] = (uint8_t)clamp(p->wheel, 127);
}

void mouse_boot_report_prepare(const mouse_pending *p, uint8_t out[MOUSE_BOOT_REPORT_SIZE]) {
    out[0] = p->buttons & 7u;
    out[1] = (uint8_t)(int8_t)clamp(p->x, 127);
    out[2] = (uint8_t)(int8_t)clamp(p->y, 127);
}

static int32_t signed16(const uint8_t *b) {
    uint32_t value = (uint32_t)b[0] | ((uint32_t)b[1] << 8);
    return value >= 32768u ? (int32_t)value - 65536 : (int32_t)value;
}

static int32_t signed8(uint8_t b) {
    return b >= 128u ? (int32_t)b - 256 : (int32_t)b;
}

void mouse_report_commit(mouse_pending *p, const uint8_t sent[MOUSE_REPORT_SIZE]) {
    p->x = saturate((int64_t)p->x - signed16(&sent[1]), &p->saturated);
    p->y = saturate((int64_t)p->y - signed16(&sent[3]), &p->saturated);
    p->wheel = saturate((int64_t)p->wheel - signed8(sent[5]), &p->saturated);
    p->sent_buttons = sent[0] & 31u;
}

void mouse_boot_report_commit(mouse_pending *p, const uint8_t sent[MOUSE_BOOT_REPORT_SIZE]) {
    p->x = saturate((int64_t)p->x - signed8(sent[1]), &p->saturated);
    p->y = saturate((int64_t)p->y - signed8(sent[2]), &p->saturated);
    // Preserve wheel residuals and buttons 3..4 tracked state for Report protocol return.
    p->sent_buttons = (uint8_t)((p->sent_buttons & (uint8_t)~7u) | (sent[0] & 7u));
}

void mouse_led_trigger_dpi(mouse_led *led, uint8_t dpi_index, uint32_t now_ms) {
    uint8_t pulses = (uint8_t)((dpi_index % MOUSE_DPI_COUNT) + 1u);
    led->on = true;
    led->phase_ms = now_ms;
    // Total remaining half-phases after the initial ON phase: (pulses * 2 - 1).
    led->burst_remaining = (uint8_t)(pulses * 2u - 1u);
}

bool mouse_led_update(mouse_led *led, mouse_led_mode mode, uint32_t now_ms) {
    if (led->burst_remaining > 0) {
        if ((uint32_t)(now_ms - led->phase_ms) >= 80u) {
            led->phase_ms = now_ms;
            led->burst_remaining = (uint8_t)(led->burst_remaining - 1u);
            led->on = (led->burst_remaining > 0) ? !led->on : false;
        }
        return led->on;
    }
    if (led->last_mode != (uint8_t)mode) {
        led->last_mode = (uint8_t)mode;
        led->phase_ms = now_ms;
        led->on = (mode == MOUSE_LED_WAIT_SROM || mode == MOUSE_LED_FAULT);
        return led->on;
    }
    switch (mode) {
    case MOUSE_LED_WAIT_SROM: {
        uint32_t period = led->on ? 100u : 900u;
        if ((uint32_t)(now_ms - led->phase_ms) >= period) {
            led->phase_ms = now_ms;
            led->on = !led->on;
        }
        return led->on;
    }
    case MOUSE_LED_FAULT:
        if ((uint32_t)(now_ms - led->phase_ms) >= 100u) {
            led->phase_ms = now_ms;
            led->on = !led->on;
        }
        return led->on;
    case MOUSE_LED_IDLE:
    case MOUSE_LED_READY:
    default:
        led->on = false;
        return false;
    }
}
