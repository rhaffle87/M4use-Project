/*
 * SPDX-License-Identifier: MIT
 * Copyright (c) 2026 Rafli Alif Ihza Hartono (rhaffle87) and M4use-Project contributors.
 */
#include "lp5018_ctrl.h"

#include <string.h>

static uint32_t clamp_budget_ua(lp5018_budget_mode_t mode, uint32_t usb_trim_cap_ua)
{
    switch (mode) {
    case LP5018_BUDGET_BATTERY:
        return LP5018_BAT_CAP_TOTAL_UA;
    case LP5018_BUDGET_USB500:
        if (usb_trim_cap_ua > LP5018_USB_CAP_TOTAL_UA) {
            return LP5018_USB_CAP_TOTAL_UA;
        }
        return usb_trim_cap_ua;
    case LP5018_BUDGET_OFF:
    case LP5018_BUDGET_SUSPEND:
    case LP5018_BUDGET_LOW_BATTERY:
    case LP5018_BUDGET_THERMAL_OFF:
    default:
        return 0u;
    }
}

static void set_hw_en(lp5018_ctrl_t *ctrl, bool enable)
{
    if (ctrl->set_en_gpio != NULL) {
        ctrl->set_en_gpio(ctrl->io_ctx, enable);
    }
    ctrl->hw_en_asserted = enable;
}

static lp5018_status_t write_reg_u8(lp5018_ctrl_t *ctrl, uint8_t reg, uint8_t value)
{
    if (ctrl->i2c_write == NULL) {
        return LP5018_ERR_I2C_IO;
    }
    if (ctrl->i2c_write(ctrl->io_ctx, ctrl->i2c_addr, reg, &value, 1u) != 0) {
        return LP5018_ERR_I2C_IO;
    }
    return LP5018_OK;
}

static lp5018_status_t write_regs(lp5018_ctrl_t *ctrl, uint8_t start_reg,
                                  const uint8_t *data, size_t len)
{
    if (ctrl->i2c_write == NULL) {
        return LP5018_ERR_I2C_IO;
    }
    if (ctrl->i2c_write(ctrl->io_ctx, ctrl->i2c_addr, start_reg, data, len) != 0) {
        return LP5018_ERR_I2C_IO;
    }
    return LP5018_OK;
}

uint32_t lp5018_estimate_channel_ua(uint8_t brightness, uint8_t color_duty)
{
    if (brightness == 0u || color_duty == 0u) {
        return 0u;
    }
    const uint64_t denom = 255u * 255u;
    const uint64_t num = (uint64_t)brightness * (uint64_t)color_duty * (uint64_t)LP5018_CH_MAX_UA;
    /* Ceiling division guarantees conservative upper bound (never underestimates). */
    return (uint32_t)((num + denom - 1u) / denom);
}

uint32_t lp5018_estimate_frame_ua(const uint8_t brightness[LP5018_LED_MODULE_COUNT],
                                  const uint8_t out_color[LP5018_TOTAL_CHANNELS])
{
    if (brightness == NULL || out_color == NULL) {
        return 0u;
    }
    uint32_t total = 0u;
    for (unsigned led = 0u; led < LP5018_LED_MODULE_COUNT; ++led) {
        const unsigned base = led * LP5018_CHANNELS_PER_LED;
        for (unsigned ch = 0u; ch < LP5018_CHANNELS_PER_LED; ++ch) {
            total += lp5018_estimate_channel_ua(brightness[led], out_color[base + ch]);
        }
    }
    return total;
}

void lp5018_ctrl_init(lp5018_ctrl_t *ctrl, uint8_t i2c_addr,
                      lp5018_i2c_write_fn i2c_write,
                      lp5018_en_gpio_fn set_en_gpio,
                      void *io_ctx)
{
    if (ctrl == NULL) {
        return;
    }
    memset(ctrl, 0, sizeof(*ctrl));
    ctrl->i2c_addr = (i2c_addr == 0u) ? LP5018_V2_I2C_ADDR : i2c_addr;
    ctrl->i2c_write = i2c_write;
    ctrl->set_en_gpio = set_en_gpio;
    ctrl->io_ctx = io_ctx;
    ctrl->enabled = false;
    ctrl->hw_en_asserted = false;
    ctrl->rear_halo_powered = false; /* Hardware invariant: rear U-halo is unpowered */
    ctrl->budget_mode = LP5018_BUDGET_OFF;
    ctrl->max_budget_ua = 0u;
    ctrl->usb_trim_cap_ua = LP5018_USB_CAP_TOTAL_UA;
    set_hw_en(ctrl, false);
}

lp5018_status_t lp5018_ctrl_hw_init_off(lp5018_ctrl_t *ctrl)
{
    if (ctrl == NULL) {
        return LP5018_ERR_NULL_ARG;
    }
    if (ctrl->i2c_write == NULL) {
        return LP5018_ERR_INVALID_ARG;
    }

    const uint8_t zeros_b[LP5018_LED_MODULE_COUNT] = {0};
    const uint8_t zeros_o[LP5018_TOTAL_CHANNELS] = {0};

    set_hw_en(ctrl, true);

    lp5018_status_t st = write_reg_u8(ctrl, LP5018_REG_RESET, LP5018_RESET_VALUE);
    if (st == LP5018_OK) {
        st = write_reg_u8(ctrl, LP5018_REG_DEVICE_CONFIG0, 0x00u); /* Chip_EN = 0 */
    }
    if (st == LP5018_OK) {
        st = write_reg_u8(ctrl, LP5018_REG_DEVICE_CONFIG1, LP5018_CFG1_V2_DEFAULT);
    }
    if (st == LP5018_OK) {
        st = write_reg_u8(ctrl, LP5018_REG_LED_CONFIG0, 0x00u); /* Independent mode */
    }
    if (st == LP5018_OK) {
        st = write_regs(ctrl, LP5018_REG_LED0_BRIGHTNESS, zeros_b, sizeof(zeros_b));
    }
    if (st == LP5018_OK) {
        st = write_regs(ctrl, LP5018_REG_OUT0_COLOR, zeros_o, sizeof(zeros_o));
    }

    /* Leave hardware disabled (OFF by default). */
    set_hw_en(ctrl, false);

    memset(ctrl->applied_brightness, 0, sizeof(ctrl->applied_brightness));
    memset(ctrl->applied_out, 0, sizeof(ctrl->applied_out));
    ctrl->applied_current_ua = 0u;
    ctrl->applied_scale_q8 = 0u;
    ctrl->enabled = false;

    if (st != LP5018_OK) {
        ctrl->initialized = false;
        return st;
    }
    ctrl->initialized = true;
    return LP5018_OK;
}

lp5018_status_t lp5018_ctrl_set_budget(lp5018_ctrl_t *ctrl, lp5018_budget_mode_t mode,
                                       uint32_t usb_trim_cap_ua)
{
    if (ctrl == NULL) {
        return LP5018_ERR_NULL_ARG;
    }
    ctrl->budget_mode = mode;
    ctrl->usb_trim_cap_ua = (usb_trim_cap_ua > LP5018_HW_MAX_TOTAL_UA)
                                ? LP5018_HW_MAX_TOTAL_UA
                                : usb_trim_cap_ua;
    ctrl->max_budget_ua = clamp_budget_ua(mode, ctrl->usb_trim_cap_ua);

    if (ctrl->max_budget_ua == 0u && ctrl->hw_en_asserted) {
        return lp5018_ctrl_apply(ctrl);
    }
    return LP5018_OK;
}

lp5018_status_t lp5018_ctrl_set_enabled(lp5018_ctrl_t *ctrl, bool enable)
{
    if (ctrl == NULL) {
        return LP5018_ERR_NULL_ARG;
    }
    ctrl->enabled = enable;
    if (!enable) {
        return lp5018_ctrl_apply(ctrl);
    }
    return LP5018_OK;
}

lp5018_status_t lp5018_ctrl_set_zone(lp5018_ctrl_t *ctrl, lp5018_zone_t zone,
                                     lp5018_rgb_t color)
{
    if (ctrl == NULL) {
        return LP5018_ERR_NULL_ARG;
    }
    if (zone == LP5018_ZONE_REAR_HALO) {
        /* Rear U-halo is unpowered / reserved in V2 hardware. */
        return LP5018_ERR_UNPOWERED_ZONE;
    }
    if ((unsigned)zone >= LP5018_LED_MODULE_COUNT) {
        return LP5018_ERR_INVALID_ARG;
    }
    ctrl->requested[(unsigned)zone] = color;
    return LP5018_OK;
}

lp5018_status_t lp5018_ctrl_set_all_flanks(lp5018_ctrl_t *ctrl, lp5018_rgb_t color)
{
    if (ctrl == NULL) {
        return LP5018_ERR_NULL_ARG;
    }
    for (unsigned led = 0u; led < LP5018_LED_MODULE_COUNT; ++led) {
        ctrl->requested[led] = color;
    }
    return LP5018_OK;
}

static void compute_scaled_frame(const lp5018_ctrl_t *ctrl,
                                 uint8_t out_brightness[LP5018_LED_MODULE_COUNT],
                                 uint8_t out_color[LP5018_TOTAL_CHANNELS],
                                 uint8_t *out_scale_q8,
                                 uint32_t *out_current_ua)
{
    uint8_t raw_b[LP5018_LED_MODULE_COUNT];

    if (!ctrl->enabled || ctrl->max_budget_ua == 0u) {
        memset(out_brightness, 0, LP5018_LED_MODULE_COUNT);
        memset(out_color, 0, LP5018_TOTAL_CHANNELS);
        *out_scale_q8 = 0u;
        *out_current_ua = 0u;
        return;
    }

    for (unsigned led = 0u; led < LP5018_LED_MODULE_COUNT; ++led) {
        const unsigned base = led * LP5018_CHANNELS_PER_LED;
        raw_b[led] = ctrl->requested[led].brightness;
        out_color[base + 0u] = ctrl->requested[led].r;
        out_color[base + 1u] = ctrl->requested[led].g;
        out_color[base + 2u] = ctrl->requested[led].b;
    }

    const uint32_t raw_ua = lp5018_estimate_frame_ua(raw_b, out_color);
    if (raw_ua == 0u) {
        memset(out_brightness, 0, LP5018_LED_MODULE_COUNT);
        *out_scale_q8 = 255u;
        *out_current_ua = 0u;
        return;
    }

    uint32_t scale_q8 = 255u;
    if (raw_ua > ctrl->max_budget_ua) {
        scale_q8 = (uint32_t)(((uint64_t)ctrl->max_budget_ua * 255u) / raw_ua);
        if (scale_q8 > 255u) {
            scale_q8 = 255u;
        }
    }

    for (;;) {
        for (unsigned led = 0u; led < LP5018_LED_MODULE_COUNT; ++led) {
            out_brightness[led] = (uint8_t)(((uint32_t)raw_b[led] * scale_q8) / 255u);
        }
        const uint32_t est_ua = lp5018_estimate_frame_ua(out_brightness, out_color);
        if (est_ua <= ctrl->max_budget_ua || scale_q8 == 0u) {
            if (est_ua == 0u) {
                memset(out_color, 0, LP5018_TOTAL_CHANNELS);
            }
            *out_scale_q8 = (uint8_t)scale_q8;
            *out_current_ua = est_ua;
            return;
        }
        --scale_q8;
    }
}

lp5018_status_t lp5018_ctrl_apply(lp5018_ctrl_t *ctrl)
{
    if (ctrl == NULL) {
        return LP5018_ERR_NULL_ARG;
    }

    uint8_t next_b[LP5018_LED_MODULE_COUNT];
    uint8_t next_out[LP5018_TOTAL_CHANNELS];
    uint8_t scale_q8 = 0u;
    uint32_t est_ua = 0u;

    compute_scaled_frame(ctrl, next_b, next_out, &scale_q8, &est_ua);

    if (est_ua == 0u) {
        lp5018_status_t st = LP5018_OK;
        if (ctrl->i2c_write != NULL && ctrl->hw_en_asserted) {
            st = write_reg_u8(ctrl, LP5018_REG_DEVICE_CONFIG0, 0x00u);
        }
        set_hw_en(ctrl, false);
        memset(ctrl->applied_brightness, 0, sizeof(ctrl->applied_brightness));
        memset(ctrl->applied_out, 0, sizeof(ctrl->applied_out));
        ctrl->applied_scale_q8 = scale_q8;
        ctrl->applied_current_ua = 0u;
        return st;
    }

    if (ctrl->i2c_write == NULL) {
        set_hw_en(ctrl, false);
        ctrl->applied_current_ua = 0u;
        return LP5018_ERR_I2C_IO;
    }

    const bool was_off = !ctrl->hw_en_asserted;
    if (was_off) {
        set_hw_en(ctrl, true);
    }

    lp5018_status_t st = LP5018_OK;
    if (was_off) {
        st = write_reg_u8(ctrl, LP5018_REG_DEVICE_CONFIG1, LP5018_CFG1_V2_DEFAULT);
    }
    if (st == LP5018_OK) {
        st = write_regs(ctrl, LP5018_REG_LED0_BRIGHTNESS, next_b, sizeof(next_b));
    }
    if (st == LP5018_OK) {
        st = write_regs(ctrl, LP5018_REG_OUT0_COLOR, next_out, sizeof(next_out));
    }
    if (st == LP5018_OK && was_off) {
        st = write_reg_u8(ctrl, LP5018_REG_DEVICE_CONFIG0, LP5018_CFG0_CHIP_EN);
    }

    if (st != LP5018_OK) {
        set_hw_en(ctrl, false);
        memset(ctrl->applied_brightness, 0, sizeof(ctrl->applied_brightness));
        memset(ctrl->applied_out, 0, sizeof(ctrl->applied_out));
        ctrl->applied_current_ua = 0u;
        ctrl->applied_scale_q8 = 0u;
        return st;
    }

    memcpy(ctrl->applied_brightness, next_b, sizeof(ctrl->applied_brightness));
    memcpy(ctrl->applied_out, next_out, sizeof(ctrl->applied_out));
    ctrl->applied_scale_q8 = scale_q8;
    ctrl->applied_current_ua = est_ua;
    return LP5018_OK;
}

lp5018_status_t lp5018_ctrl_force_off(lp5018_ctrl_t *ctrl)
{
    if (ctrl == NULL) {
        return LP5018_ERR_NULL_ARG;
    }
    memset(ctrl->requested, 0, sizeof(ctrl->requested));
    ctrl->enabled = false;
    return lp5018_ctrl_apply(ctrl);
}
