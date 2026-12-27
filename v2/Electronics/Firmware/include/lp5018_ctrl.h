/*
 * SPDX-License-Identifier: MIT
 * Copyright (c) 2026 Rafli Alif Ihza Hartono (rhaffle87) and M4use-Project contributors.
 *
 * Portable TI LP5018RSMR 18-channel I2C RGB LED driver register map and
 * current-limited 6-flank RGB state machine for OpenSource-Mouse V2.
 *
 * Hardware invariants (frozen Stage V2-1 specs):
 * - 7-bit I2C address: 0x28 (ADDR1 = GND, ADDR0 = GND); broadcast = 0x3C.
 * - RIREF = 14.7 kOhm -> ~5.0 mA max per channel (18 ch * 5 mA = 90.0 mA max).
 * - 6 flank RGB LEDs only (3 left + 3 right = LED0..LED5 = OUT0..OUT17).
 * - Rear U-halo is UNPOWERED / DISABLED in V2 hardware.
 * - Default state at reset and init is strictly OFF (Chip_EN = 0, RGB_EN = false).
 */
#ifndef V2_LP5018_CTRL_H
#define V2_LP5018_CTRL_H

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

/* 7-bit I2C addresses (ADDR1, ADDR0 strapped to GND on V2 PCB). */
#define LP5018_I2C_ADDR_GND_GND   0x28u
#define LP5018_I2C_ADDR_GND_VCC   0x29u
#define LP5018_I2C_ADDR_VCC_GND   0x2Au
#define LP5018_I2C_ADDR_VCC_VCC   0x2Bu
#define LP5018_I2C_ADDR_BROADCAST 0x3Cu
#define LP5018_V2_I2C_ADDR        LP5018_I2C_ADDR_GND_GND

/* Verified TI LP5018 register map (SLVSEB1 / SNVSB38 family). */
#define LP5018_REG_DEVICE_CONFIG0  0x00u
#define LP5018_REG_DEVICE_CONFIG1  0x01u
#define LP5018_REG_LED_CONFIG0     0x02u
#define LP5018_REG_BANK_BRIGHTNESS 0x03u
#define LP5018_REG_BANK_A_COLOR    0x04u
#define LP5018_REG_BANK_B_COLOR    0x05u
#define LP5018_REG_BANK_C_COLOR    0x06u
#define LP5018_REG_LED0_BRIGHTNESS 0x07u
#define LP5018_REG_LED1_BRIGHTNESS 0x08u
#define LP5018_REG_LED2_BRIGHTNESS 0x09u
#define LP5018_REG_LED3_BRIGHTNESS 0x0Au
#define LP5018_REG_LED4_BRIGHTNESS 0x0Bu
#define LP5018_REG_LED5_BRIGHTNESS 0x0Cu
#define LP5018_REG_OUT0_COLOR      0x0Fu
#define LP5018_REG_OUT17_COLOR     0x20u
#define LP5018_REG_RESET           0x27u
#define LP5018_RESET_VALUE         0xFFu

/* DEVICE_CONFIG0 bits */
#define LP5018_CFG0_CHIP_EN        (1u << 6) /* 0x40: 1 = normal, 0 = shutdown */

/* DEVICE_CONFIG1 bits (POR default = 0x3C) */
#define LP5018_CFG1_LOG_SCALE_EN   (1u << 5)
#define LP5018_CFG1_POWER_SAVE_EN  (1u << 4)
#define LP5018_CFG1_AUTO_INCR_EN   (1u << 3)
#define LP5018_CFG1_PWM_DITHER_EN  (1u << 2)
#define LP5018_CFG1_MAX_CURR_35MA  (1u << 1) /* Keep 0 for low-power 25.5 mA scale */
#define LP5018_CFG1_LED_GLOBAL_OFF (1u << 0)
#define LP5018_CFG1_V2_DEFAULT     (LP5018_CFG1_POWER_SAVE_EN | LP5018_CFG1_AUTO_INCR_EN | LP5018_CFG1_PWM_DITHER_EN)

/* V2 hardware topology & power budget limits (power_budget.md). */
#define LP5018_LED_MODULE_COUNT    6u
#define LP5018_CHANNELS_PER_LED    3u
#define LP5018_TOTAL_CHANNELS      (LP5018_LED_MODULE_COUNT * LP5018_CHANNELS_PER_LED) /* 18 */
#define LP5018_CH_MAX_UA           5000u   /* RIREF = 14.7 kOhm -> 5.0 mA/ch */
#define LP5018_HW_MAX_TOTAL_UA     90000u  /* 18 * 5000 uA = 90.0 mA max white */
#define LP5018_BAT_CAP_TOTAL_UA    12000u  /* Battery-mode active cap = 12.0 mA */
#define LP5018_USB_CAP_TOTAL_UA    90000u  /* USB500 cap (before charge budget trim) */

typedef enum {
    LP5018_ZONE_LEFT_1 = 0,
    LP5018_ZONE_LEFT_2 = 1,
    LP5018_ZONE_LEFT_3 = 2,
    LP5018_ZONE_RIGHT_1 = 3,
    LP5018_ZONE_RIGHT_2 = 4,
    LP5018_ZONE_RIGHT_3 = 5,
    LP5018_ZONE_REAR_HALO = 6 /* Unpowered/reserved in V2 hardware */
} lp5018_zone_t;

typedef enum {
    LP5018_BUDGET_OFF = 0,
    LP5018_BUDGET_BATTERY,       /* Capped at 12.0 mA total */
    LP5018_BUDGET_USB500,        /* Capped at up to 90.0 mA (and caller trim) */
    LP5018_BUDGET_SUSPEND,       /* Forced 0 mA */
    LP5018_BUDGET_LOW_BATTERY,   /* Forced 0 mA */
    LP5018_BUDGET_THERMAL_OFF    /* Forced 0 mA */
} lp5018_budget_mode_t;

typedef enum {
    LP5018_OK = 0,
    LP5018_ERR_NULL_ARG,
    LP5018_ERR_INVALID_ARG,
    LP5018_ERR_UNPOWERED_ZONE,
    LP5018_ERR_I2C_IO
} lp5018_status_t;

typedef struct {
    uint8_t r;
    uint8_t g;
    uint8_t b;
    uint8_t brightness;          /* 0..255 per-LED module multiplier */
} lp5018_rgb_t;

/* Return 0 on I2C ACK success, non-zero on error. */
typedef int (*lp5018_i2c_write_fn)(void *ctx, uint8_t i2c_addr_7bit, uint8_t reg_addr,
                                   const uint8_t *data, size_t len);

/* Optional callback driving the hardware RGB_EN GPIO (P0.21). */
typedef void (*lp5018_en_gpio_fn)(void *ctx, bool enable);

typedef struct {
    lp5018_i2c_write_fn i2c_write;
    lp5018_en_gpio_fn set_en_gpio;
    void *io_ctx;
    uint8_t i2c_addr;
    bool initialized;
    bool enabled;                /* Policy master enable; defaults false (OFF) */
    bool hw_en_asserted;         /* Last value written to RGB_EN */
    bool rear_halo_powered;      /* Always false on V2 hardware */
    lp5018_budget_mode_t budget_mode;
    uint32_t max_budget_ua;      /* Active ceiling derived from mode & optional trim */
    uint32_t usb_trim_cap_ua;    /* External USB budget cap (e.g. while charging) */
    uint32_t applied_current_ua; /* Conservative upper-bound sink current of last applied frame */
    uint8_t applied_scale_q8;    /* 0..255 global scaling factor applied to meet cap */
    lp5018_rgb_t requested[LP5018_LED_MODULE_COUNT];
    uint8_t applied_brightness[LP5018_LED_MODULE_COUNT];
    uint8_t applied_out[LP5018_TOTAL_CHANNELS];
} lp5018_ctrl_t;

/* Initializes controller state strictly OFF (RGB_EN=false, all LEDs 0). */
void lp5018_ctrl_init(lp5018_ctrl_t *ctrl, uint8_t i2c_addr,
                      lp5018_i2c_write_fn i2c_write,
                      lp5018_en_gpio_fn set_en_gpio,
                      void *io_ctx);

/* Issues SW reset + safe linear/power-save defaults while keeping outputs OFF. */
lp5018_status_t lp5018_ctrl_hw_init_off(lp5018_ctrl_t *ctrl);

/* Updates power budget mode and optional external USB trim cap (in uA).
 * Re-computes max_budget_ua and shuts outputs off immediately if budget becomes 0. */
lp5018_status_t lp5018_ctrl_set_budget(lp5018_ctrl_t *ctrl, lp5018_budget_mode_t mode,
                                       uint32_t usb_trim_cap_ua);

/* Master policy enable/disable. Defaults to false. Disabling zeroes outputs & RGB_EN. */
lp5018_status_t lp5018_ctrl_set_enabled(lp5018_ctrl_t *ctrl, bool enable);

/* Sets requested RGB + brightness for one flank LED zone.
 * Passing LP5018_ZONE_REAR_HALO returns LP5018_ERR_UNPOWERED_ZONE (no-op). */
lp5018_status_t lp5018_ctrl_set_zone(lp5018_ctrl_t *ctrl, lp5018_zone_t zone,
                                     lp5018_rgb_t color);

/* Sets all 6 flank LEDs to the same color/brightness. */
lp5018_status_t lp5018_ctrl_set_all_flanks(lp5018_ctrl_t *ctrl, lp5018_rgb_t color);

/* Computes scaled register values respecting max_budget_ua (color-preserving)
 * and writes them over I2C. Guarantees applied_current_ua <= max_budget_ua. */
lp5018_status_t lp5018_ctrl_apply(lp5018_ctrl_t *ctrl);

/* Emergency/sleep shutoff: clears requested/applied state, disables Chip_EN & RGB_EN. */
lp5018_status_t lp5018_ctrl_force_off(lp5018_ctrl_t *ctrl);

/* Helper: upper-bound channel sink current in microamps for brightness (0..255) & duty (0..255). */
uint32_t lp5018_estimate_channel_ua(uint8_t brightness, uint8_t color_duty);

/* Helper: total upper-bound sink current across all 18 channels. */
uint32_t lp5018_estimate_frame_ua(const uint8_t brightness[LP5018_LED_MODULE_COUNT],
                                  const uint8_t out_color[LP5018_TOTAL_CHANNELS]);

#endif
