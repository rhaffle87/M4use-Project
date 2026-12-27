/*
 * SPDX-License-Identifier: MIT
 * Copyright (c) 2026 Rafli Alif Ihza Hartono (rhaffle87) and M4use-Project contributors.
 */
#include "lp5018_ctrl.h"

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static unsigned checks;

#define CHECK(condition) do { \
    ++checks; \
    if (!(condition)) { \
        fprintf(stderr, "%s:%d: %s\n", __FILE__, __LINE__, #condition); \
        exit(EXIT_FAILURE); \
    } \
} while (0)

typedef struct {
    uint8_t regs[0x30];
    uint8_t last_addr;
    uint8_t last_reg;
    unsigned write_count;
    bool en_state;
    unsigned en_transitions;
    int fail_after_writes; /* -1 = never fail */
    uint8_t reg_history[32];
    unsigned history_len;
} mock_lp5018_t;

static int mock_i2c_write(void *ctx, uint8_t addr, uint8_t reg, const uint8_t *data, size_t len)
{
    mock_lp5018_t *m = (mock_lp5018_t *)ctx;
    if (m->fail_after_writes >= 0 && (int)m->write_count >= m->fail_after_writes) {
        return -1;
    }
    m->last_addr = addr;
    m->last_reg = reg;
    if (m->history_len < 32u) {
        m->reg_history[m->history_len++] = reg;
    }
    for (size_t i = 0u; i < len; ++i) {
        if ((size_t)reg + i < sizeof(m->regs)) {
            m->regs[(size_t)reg + i] = data[i];
        }
    }
    m->write_count++;
    return 0;
}

static void mock_en_gpio(void *ctx, bool enable)
{
    mock_lp5018_t *m = (mock_lp5018_t *)ctx;
    if (m->en_state != enable) {
        m->en_transitions++;
    }
    m->en_state = enable;
}

static void test_register_map_and_default_off(void)
{
    mock_lp5018_t mock;
    lp5018_ctrl_t ctrl;

    memset(&mock, 0, sizeof(mock));
    mock.fail_after_writes = -1;

    CHECK(LP5018_V2_I2C_ADDR == 0x28u);
    CHECK(LP5018_I2C_ADDR_BROADCAST == 0x3Cu);
    CHECK(LP5018_REG_DEVICE_CONFIG0 == 0x00u);
    CHECK(LP5018_REG_DEVICE_CONFIG1 == 0x01u);
    CHECK(LP5018_REG_LED_CONFIG0 == 0x02u);
    CHECK(LP5018_REG_LED0_BRIGHTNESS == 0x07u);
    CHECK(LP5018_REG_LED5_BRIGHTNESS == 0x0Cu);
    CHECK(LP5018_REG_OUT0_COLOR == 0x0Fu);
    CHECK(LP5018_REG_OUT17_COLOR == 0x20u);
    CHECK(LP5018_REG_RESET == 0x27u);
    CHECK(LP5018_CFG0_CHIP_EN == 0x40u);
    CHECK(LP5018_HW_MAX_TOTAL_UA == 90000u);
    CHECK(LP5018_BAT_CAP_TOTAL_UA == 12000u);

    lp5018_ctrl_init(&ctrl, 0u, mock_i2c_write, mock_en_gpio, &mock);
    CHECK(ctrl.i2c_addr == LP5018_V2_I2C_ADDR);
    CHECK(!ctrl.enabled);
    CHECK(!ctrl.hw_en_asserted);
    CHECK(!ctrl.rear_halo_powered);
    CHECK(ctrl.budget_mode == LP5018_BUDGET_OFF);
    CHECK(ctrl.max_budget_ua == 0u);
    CHECK(!mock.en_state);

    /* Hardware init leaves chip strictly OFF (Chip_EN = 0, RGB_EN = false). */
    CHECK(lp5018_ctrl_hw_init_off(&ctrl) == LP5018_OK);
    CHECK(ctrl.initialized);
    CHECK(mock.last_addr == 0x28u);
    CHECK(mock.regs[LP5018_REG_RESET] == LP5018_RESET_VALUE);
    CHECK(mock.regs[LP5018_REG_DEVICE_CONFIG0] == 0x00u);
    CHECK(mock.regs[LP5018_REG_DEVICE_CONFIG1] == LP5018_CFG1_V2_DEFAULT);
    CHECK(mock.regs[LP5018_REG_LED_CONFIG0] == 0x00u);
    CHECK(!mock.en_state);
    CHECK(ctrl.applied_current_ua == 0u);

    /* Rear U-halo MUST be rejected as unpowered/disabled. */
    const lp5018_rgb_t cyan = {0u, 255u, 255u, 255u};
    CHECK(lp5018_ctrl_set_zone(&ctrl, LP5018_ZONE_REAR_HALO, cyan) == LP5018_ERR_UNPOWERED_ZONE);
    CHECK(lp5018_ctrl_set_zone(&ctrl, (lp5018_zone_t)99, cyan) == LP5018_ERR_INVALID_ARG);
}

static void test_power_budget_caps_and_scaling(void)
{
    mock_lp5018_t mock;
    lp5018_ctrl_t ctrl;
    const lp5018_rgb_t full_white = {255u, 255u, 255u, 255u};

    memset(&mock, 0, sizeof(mock));
    mock.fail_after_writes = -1;
    lp5018_ctrl_init(&ctrl, LP5018_V2_I2C_ADDR, mock_i2c_write, mock_en_gpio, &mock);
    CHECK(lp5018_ctrl_hw_init_off(&ctrl) == LP5018_OK);

    /* Verify exact upper-bound current math. */
    CHECK(lp5018_estimate_channel_ua(0u, 255u) == 0u);
    CHECK(lp5018_estimate_channel_ua(255u, 0u) == 0u);
    CHECK(lp5018_estimate_channel_ua(255u, 255u) == 5000u);
    CHECK(lp5018_estimate_channel_ua(1u, 1u) == 1u); /* Ceiling prevents underestimate */

    /* Applying full white while disabled/OFF produces 0 uA and stays OFF. */
    CHECK(lp5018_ctrl_set_all_flanks(&ctrl, full_white) == LP5018_OK);
    CHECK(lp5018_ctrl_apply(&ctrl) == LP5018_OK);
    CHECK(ctrl.applied_current_ua == 0u && !mock.en_state);

    /* Battery mode caps full white strictly at <= 12.0 mA (12000 uA). */
    CHECK(lp5018_ctrl_set_budget(&ctrl, LP5018_BUDGET_BATTERY, 90000u) == LP5018_OK);
    CHECK(lp5018_ctrl_set_enabled(&ctrl, true) == LP5018_OK);
    mock.history_len = 0u;
    CHECK(lp5018_ctrl_apply(&ctrl) == LP5018_OK);
    CHECK(mock.en_state);
    CHECK(ctrl.applied_current_ua > 0u);
    CHECK(ctrl.applied_current_ua <= LP5018_BAT_CAP_TOTAL_UA);
    CHECK(mock.regs[LP5018_REG_DEVICE_CONFIG0] == LP5018_CFG0_CHIP_EN);
    /* Verify glitch-free write order: CFG1 -> LED0_BRIGHTNESS -> OUT0_COLOR -> CFG0(Chip_EN). */
    CHECK(mock.history_len >= 4u);
    CHECK(mock.reg_history[0] == LP5018_REG_DEVICE_CONFIG1);
    CHECK(mock.reg_history[1] == LP5018_REG_LED0_BRIGHTNESS);
    CHECK(mock.reg_history[2] == LP5018_REG_OUT0_COLOR);
    CHECK(mock.reg_history[3] == LP5018_REG_DEVICE_CONFIG0);

    /* USB500 mode allows full 90.0 mA white when untrimmed. */
    CHECK(lp5018_ctrl_set_budget(&ctrl, LP5018_BUDGET_USB500, 120000u) == LP5018_OK);
    CHECK(ctrl.max_budget_ua == LP5018_HW_MAX_TOTAL_UA);
    CHECK(lp5018_ctrl_apply(&ctrl) == LP5018_OK);
    CHECK(ctrl.applied_current_ua == LP5018_HW_MAX_TOTAL_UA);

    /* Exhaustive sweep of USB trim caps (0..90 mA in 3 mA steps) & asymmetric colors. */
    const lp5018_rgb_t warm = {255u, 128u, 32u, 255u};
    CHECK(lp5018_ctrl_set_zone(&ctrl, LP5018_ZONE_LEFT_1, warm) == LP5018_OK);
    CHECK(lp5018_ctrl_set_zone(&ctrl, LP5018_ZONE_RIGHT_3, warm) == LP5018_OK);
    for (uint32_t cap = 0u; cap <= 90000u; cap += 3000u) {
        CHECK(lp5018_ctrl_set_budget(&ctrl, LP5018_BUDGET_USB500, cap) == LP5018_OK);
        CHECK(lp5018_ctrl_apply(&ctrl) == LP5018_OK);
        CHECK(ctrl.applied_current_ua <= cap);
        /* Verify color ratios preserved when LED is lit. */
        if (ctrl.applied_current_ua > 0u) {
            CHECK(ctrl.applied_out[0] == 255u);
            CHECK(ctrl.applied_out[1] == 128u);
            CHECK(ctrl.applied_out[2] == 32u);
        }
    }

    /* Suspend / Low-battery / Thermal-off modes MUST immediately drop outputs to 0. */
    const lp5018_budget_mode_t zero_modes[] = {
        LP5018_BUDGET_OFF, LP5018_BUDGET_SUSPEND,
        LP5018_BUDGET_LOW_BATTERY, LP5018_BUDGET_THERMAL_OFF
    };
    for (unsigned i = 0u; i < 4u; ++i) {
        CHECK(lp5018_ctrl_set_budget(&ctrl, LP5018_BUDGET_BATTERY, 90000u) == LP5018_OK);
        CHECK(lp5018_ctrl_apply(&ctrl) == LP5018_OK);
        CHECK(mock.en_state && ctrl.applied_current_ua > 0u);
        CHECK(lp5018_ctrl_set_budget(&ctrl, zero_modes[i], 90000u) == LP5018_OK);
        CHECK(!mock.en_state && ctrl.applied_current_ua == 0u);
        CHECK(mock.regs[LP5018_REG_DEVICE_CONFIG0] == 0x00u);
    }

    /* Force off clears requested colors and disables enable. */
    CHECK(lp5018_ctrl_set_budget(&ctrl, LP5018_BUDGET_USB500, 90000u) == LP5018_OK);
    CHECK(lp5018_ctrl_apply(&ctrl) == LP5018_OK);
    CHECK(lp5018_ctrl_force_off(&ctrl) == LP5018_OK);
    CHECK(!ctrl.enabled && !mock.en_state && ctrl.applied_current_ua == 0u);
}

static void test_i2c_failures_and_null_guards(void)
{
    mock_lp5018_t mock;
    lp5018_ctrl_t ctrl;
    const lp5018_rgb_t white = {255u, 255u, 255u, 200u};

    memset(&mock, 0, sizeof(mock));
    mock.fail_after_writes = 0; /* Fail immediately */
    lp5018_ctrl_init(&ctrl, 0x28u, mock_i2c_write, mock_en_gpio, &mock);
    CHECK(lp5018_ctrl_hw_init_off(&ctrl) == LP5018_ERR_I2C_IO);
    CHECK(!ctrl.initialized && !mock.en_state);

    /* Mid-frame I2C failure shuts RGB_EN off and reports 0 applied current. */
    mock.fail_after_writes = 2;
    mock.write_count = 0u;
    CHECK(lp5018_ctrl_set_budget(&ctrl, LP5018_BUDGET_USB500, 50000u) == LP5018_OK);
    CHECK(lp5018_ctrl_set_all_flanks(&ctrl, white) == LP5018_OK);
    CHECK(lp5018_ctrl_set_enabled(&ctrl, true) == LP5018_OK);
    CHECK(lp5018_ctrl_apply(&ctrl) == LP5018_ERR_I2C_IO);
    CHECK(!mock.en_state && ctrl.applied_current_ua == 0u);

    /* NULL argument guards. */
    lp5018_ctrl_init(NULL, 0x28u, NULL, NULL, NULL);
    CHECK(lp5018_ctrl_hw_init_off(NULL) == LP5018_ERR_NULL_ARG);
    CHECK(lp5018_ctrl_set_budget(NULL, LP5018_BUDGET_OFF, 0u) == LP5018_ERR_NULL_ARG);
    CHECK(lp5018_ctrl_set_enabled(NULL, false) == LP5018_ERR_NULL_ARG);
    CHECK(lp5018_ctrl_set_zone(NULL, LP5018_ZONE_LEFT_1, white) == LP5018_ERR_NULL_ARG);
    CHECK(lp5018_ctrl_set_all_flanks(NULL, white) == LP5018_ERR_NULL_ARG);
    CHECK(lp5018_ctrl_apply(NULL) == LP5018_ERR_NULL_ARG);
    CHECK(lp5018_ctrl_force_off(NULL) == LP5018_ERR_NULL_ARG);
    CHECK(lp5018_estimate_frame_ua(NULL, NULL) == 0u);
}

int main(void)
{
    test_register_map_and_default_off();
    test_power_budget_caps_and_scaling();
    test_i2c_failures_and_null_guards();
    printf("PASS: %u checks; LP5018 register map/addr; default-OFF; rear U-halo reject; "
           "battery 12mA & USB500 90mA caps; glitch-free write order; I2C fault shutoff\n",
           checks);
    return EXIT_SUCCESS;
}
