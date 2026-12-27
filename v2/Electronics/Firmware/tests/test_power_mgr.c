/*
 * SPDX-License-Identifier: MIT
 * Copyright (c) 2026 Rafli Alif Ihza Hartono (rhaffle87) and M4use-Project contributors.
 */
#include "power_mgr.h"

#include <stdio.h>
#include <stdlib.h>

static unsigned checks;

#define CHECK(condition) do { \
    ++checks; \
    if (!(condition)) { \
        fprintf(stderr, "%s:%d: %s\n", __FILE__, __LINE__, #condition); \
        exit(EXIT_FAILURE); \
    } \
} while (0)

static power_inputs_t nominal_usb500_inputs(void)
{
    power_inputs_t in;
    in.cell_qualified_protected = true;
    in.battery_present = true;
    in.battery_capacity_mah = 500u;
    in.vbat_mv = 3800u;
    in.ntc_present = true;
    in.ntc_open = false;
    in.ntc_short = false;
    in.pack_temp_dc = 250; /* 25.0 C */
    in.usb_present = true;
    in.usb_configured = true;
    in.usb_suspended = false;
    in.usb_negotiated_ma = 500u;
    in.charger_pgood_n = false; /* Active-low good */
    in.charger_chg_n = false;
    in.external_power_fault = false;
    in.sleep_requested = false;
    in.sys_current_ma = 60u;
    in.rgb_requested_ma = 90u;
    return in;
}

static void test_bq24074_truth_table_and_defaults(void)
{
    power_mgr_t mgr;
    bool en2 = true;
    bool en1 = true;

    power_mgr_init(&mgr);
    CHECK(mgr.last.charger_mode == BQ24074_MODE_USB100);
    CHECK(!mgr.last.en2 && !mgr.last.en1);
    CHECK(!mgr.last.charge_arm);
    CHECK(!mgr.last.sensor_rail_en);
    CHECK(mgr.last.rgb_budget_mode == LP5018_BUDGET_OFF);
    CHECK(mgr.last.rgb_max_budget_ua == 0u);

    for (unsigned mode = 0u; mode < 4u; ++mode) {
        bq24074_mode_to_pins((bq24074_mode_t)mode, &en2, &en1);
        CHECK(en2 == (((mode >> 1) & 1u) != 0u));
        CHECK(en1 == ((mode & 1u) != 0u));
        CHECK(bq24074_pins_to_mode(en2, en1) == (bq24074_mode_t)mode);
    }
    bq24074_mode_to_pins((bq24074_mode_t)99, &en2, &en1);
    CHECK(!en2 && !en1); /* Fail-safe USB100 */
}

static void test_charge_interlocks(void)
{
    power_mgr_t mgr;
    power_inputs_t in;
    power_outputs_t out;

    /* Nominal qualified USB500 state arms charging and fits budget. */
    power_mgr_init(&mgr);
    in = nominal_usb500_inputs();
    out = power_mgr_evaluate(&mgr, &in);
    CHECK(out.charger_mode == BQ24074_MODE_USB500);
    CHECK(!out.en2 && out.en1);
    CHECK(out.charge_arm);
    CHECK(out.sensor_rail_en);
    CHECK(out.allow_wireless_tx);
    CHECK(out.total_usb_est_ma <= PWR_USB500_MIN_LIMIT_MA);
    CHECK(out.faults == PWR_FAULT_NONE);

    /* Unqualified / unprotected cell disarms charge. */
    power_mgr_init(&mgr);
    in = nominal_usb500_inputs();
    in.cell_qualified_protected = false;
    out = power_mgr_evaluate(&mgr, &in);
    CHECK(!out.charge_arm && (out.faults & PWR_FAULT_CELL_UNQUALIFIED) != 0u);

    /* Undersized cell (<340 mAh -> violates 0.5C for 166.92 mA corner) disarms charge. */
    power_mgr_init(&mgr);
    in = nominal_usb500_inputs();
    in.battery_capacity_mah = 339u;
    out = power_mgr_evaluate(&mgr, &in);
    CHECK(!out.charge_arm && (out.faults & PWR_FAULT_CELL_UNQUALIFIED) != 0u);

    /* Missing / open / short 103AT NTC disarms charge. */
    power_mgr_init(&mgr);
    in = nominal_usb500_inputs();
    in.ntc_present = false;
    out = power_mgr_evaluate(&mgr, &in);
    CHECK(!out.charge_arm && (out.faults & PWR_FAULT_NTC_MISSING_OR_OPEN) != 0u);

    power_mgr_init(&mgr);
    in = nominal_usb500_inputs();
    in.ntc_open = true;
    out = power_mgr_evaluate(&mgr, &in);
    CHECK(!out.charge_arm && (out.faults & PWR_FAULT_NTC_MISSING_OR_OPEN) != 0u);

    power_mgr_init(&mgr);
    in = nominal_usb500_inputs();
    in.ntc_short = true;
    out = power_mgr_evaluate(&mgr, &in);
    CHECK(!out.charge_arm && (out.faults & PWR_FAULT_NTC_SHORT) != 0u);

    /* Unconfigured USB or USB100 NEVER arms charge and keeps RGB OFF. */
    power_mgr_init(&mgr);
    in = nominal_usb500_inputs();
    in.usb_configured = false;
    out = power_mgr_evaluate(&mgr, &in);
    CHECK(out.charger_mode == BQ24074_MODE_USB100 && !out.charge_arm && out.rgb_max_budget_ua == 0u);

    power_mgr_init(&mgr);
    in = nominal_usb500_inputs();
    in.usb_negotiated_ma = 100u;
    out = power_mgr_evaluate(&mgr, &in);
    CHECK(out.charger_mode == BQ24074_MODE_USB100 && !out.charge_arm && out.rgb_max_budget_ua == 0u);

    /* Bad PGOOD_N disarms charge and flags fault. */
    power_mgr_init(&mgr);
    in = nominal_usb500_inputs();
    in.charger_pgood_n = true;
    out = power_mgr_evaluate(&mgr, &in);
    CHECK(!out.charge_arm && (out.faults & PWR_FAULT_PGOOD_BAD) != 0u);

    /* External fault cuts charge, sensor rail, wireless TX, and RGB. */
    power_mgr_init(&mgr);
    in = nominal_usb500_inputs();
    in.external_power_fault = true;
    out = power_mgr_evaluate(&mgr, &in);
    CHECK(!out.charge_arm && !out.sensor_rail_en && !out.allow_wireless_tx);
    CHECK(out.rgb_max_budget_ua == 0u && (out.faults & PWR_FAULT_EXTERNAL) != 0u);

    /* Deep-discharge (<2.5 V) and OVP (>4.25 V) lockout charging. */
    power_mgr_init(&mgr);
    in = nominal_usb500_inputs();
    in.vbat_mv = 2400u;
    out = power_mgr_evaluate(&mgr, &in);
    CHECK(!out.charge_arm && (out.faults & PWR_FAULT_BAT_UNDERVOLT_LOCK) != 0u);

    power_mgr_init(&mgr);
    in = nominal_usb500_inputs();
    in.vbat_mv = 4300u;
    out = power_mgr_evaluate(&mgr, &in);
    CHECK(!out.charge_arm && out.bat_level == PWR_BAT_OVP);
    CHECK(!out.sensor_rail_en && !out.allow_wireless_tx && out.rgb_max_budget_ua == 0u);
    CHECK((out.faults & PWR_FAULT_BAT_OVP) != 0u);
}

static void test_ntc_thermal_hysteresis_and_sweep(void)
{
    power_mgr_t mgr;
    power_inputs_t in;
    power_outputs_t out;

    power_mgr_init(&mgr);
    in = nominal_usb500_inputs();

    /* Cold trip (<2.0 C) latches fault until >=5.0 C. */
    in.pack_temp_dc = 19;
    out = power_mgr_evaluate(&mgr, &in);
    CHECK(!out.charge_arm && (out.faults & PWR_FAULT_TEMP_COLD) != 0u);

    in.pack_temp_dc = 49; /* Inside hysteresis band -> stays latched */
    out = power_mgr_evaluate(&mgr, &in);
    CHECK(!out.charge_arm);

    in.pack_temp_dc = 50; /* Resumes at 5.0 C */
    out = power_mgr_evaluate(&mgr, &in);
    CHECK(out.charge_arm && out.faults == PWR_FAULT_NONE);

    /* Hot trip (>45.0 C) cuts charge AND RGB until <=42.0 C. */
    in.pack_temp_dc = 451;
    out = power_mgr_evaluate(&mgr, &in);
    CHECK(!out.charge_arm && out.rgb_max_budget_ua == 0u);
    CHECK(out.rgb_budget_mode == LP5018_BUDGET_THERMAL_OFF);
    CHECK((out.faults & PWR_FAULT_TEMP_HOT) != 0u);

    in.pack_temp_dc = 421; /* Still latched */
    out = power_mgr_evaluate(&mgr, &in);
    CHECK(!out.charge_arm);

    in.pack_temp_dc = 420; /* Resumes at 42.0 C */
    out = power_mgr_evaluate(&mgr, &in);
    CHECK(out.charge_arm && out.faults == PWR_FAULT_NONE);

    /* Full sweep -10.0 C .. +60.0 C verifying charge is never armed outside [2, 45] C. */
    for (int16_t t = -100; t <= 600; t = (int16_t)(t + 10)) {
        power_mgr_init(&mgr);
        in = nominal_usb500_inputs();
        in.pack_temp_dc = t;
        out = power_mgr_evaluate(&mgr, &in);
        if (t < PWR_NTC_FW_COLD_TRIP_DC || t > PWR_NTC_FW_HOT_TRIP_DC) {
            CHECK(!out.charge_arm);
        } else {
            CHECK(out.charge_arm);
        }
    }
}

static void test_usb500_budget_and_batteryless_suspend(void)
{
    power_mgr_t mgr;
    power_inputs_t in;
    power_outputs_t out;

    /* Sweep sys_current_ma across 0..500 mA: firmware MUST keep total <= 450 mA whenever
     * sys_ma itself fits, and disarm charge + zero RGB + flag fault whenever over budget. */
    for (uint16_t sys_ma = 0u; sys_ma <= 500u; sys_ma = (uint16_t)(sys_ma + 10u)) {
        power_mgr_init(&mgr);
        in = nominal_usb500_inputs();
        in.sys_current_ma = sys_ma;
        in.rgb_requested_ma = 90u;
        out = power_mgr_evaluate(&mgr, &in);
        if (sys_ma <= PWR_USB500_MIN_LIMIT_MA) {
            CHECK(out.total_usb_est_ma <= PWR_USB500_MIN_LIMIT_MA);
        } else {
            CHECK(!out.charge_arm && out.rgb_max_budget_ua == 0u);
            CHECK(out.total_usb_est_ma == sys_ma);
            CHECK((out.faults & PWR_FAULT_USB_BUDGET_EXCEEDED) != 0u);
        }
        if (sys_ma + PWR_CHG_ISET_MAX_CORNER_MA <= PWR_USB500_MIN_LIMIT_MA) {
            CHECK(out.charge_arm);
        } else {
            CHECK(!out.charge_arm);
            CHECK((out.faults & PWR_FAULT_USB_BUDGET_EXCEEDED) != 0u);
        }
    }

    /* Boundary check: sys = 250 mA + chg 167 mA = 417 mA -> RGB trimmed to 33 mA max. */
    power_mgr_init(&mgr);
    in = nominal_usb500_inputs();
    in.sys_current_ma = 250u;
    in.rgb_requested_ma = 90u;
    out = power_mgr_evaluate(&mgr, &in);
    CHECK(out.charge_arm);
    CHECK(out.rgb_max_budget_ua == 33000u);
    CHECK(out.total_usb_est_ma == 450u);
    CHECK((out.faults & PWR_FAULT_USB_BUDGET_EXCEEDED) != 0u);

    /* Suspend WITH battery -> BQ24074_MODE_SUSPEND permitted, RGB off, charge off. */
    power_mgr_init(&mgr);
    in = nominal_usb500_inputs();
    in.usb_suspended = true;
    out = power_mgr_evaluate(&mgr, &in);
    CHECK(out.charger_mode == BQ24074_MODE_SUSPEND);
    CHECK(out.en2 && out.en1 && out.allow_usb_suspend_fet_off);
    CHECK(!out.charge_arm && out.rgb_budget_mode == LP5018_BUDGET_SUSPEND);
    CHECK(out.rgb_max_budget_ua == 0u);

    /* Suspend WITHOUT battery -> unresolved corner guarded: hold USB100 & flag fault. */
    power_mgr_init(&mgr);
    in = nominal_usb500_inputs();
    in.usb_suspended = true;
    in.battery_present = false;
    out = power_mgr_evaluate(&mgr, &in);
    CHECK(out.charger_mode == BQ24074_MODE_USB100);
    CHECK(!out.en2 && !out.en1 && !out.allow_usb_suspend_fet_off);
    CHECK((out.faults & PWR_FAULT_BATTERYLESS_SUSPEND) != 0u);
}

static void test_battery_thresholds_and_sleep(void)
{
    power_mgr_t mgr;
    power_inputs_t in = nominal_usb500_inputs();
    power_outputs_t out;

    /* On battery only */
    in.usb_present = false;
    in.usb_configured = false;
    in.usb_negotiated_ma = 0u;
    in.charger_pgood_n = true;

    power_mgr_init(&mgr);
    in.vbat_mv = 3900u;
    out = power_mgr_evaluate(&mgr, &in);
    CHECK(out.bat_level == PWR_BAT_NORMAL);
    CHECK(out.rgb_budget_mode == LP5018_BUDGET_BATTERY);
    CHECK(out.rgb_max_budget_ua == LP5018_BAT_CAP_TOTAL_UA);
    CHECK(out.sensor_rail_en && out.allow_wireless_tx && out.battery_div_en);

    /* Low battery drops RGB off but keeps mouse tracking alive. */
    in.vbat_mv = 3450u;
    out = power_mgr_evaluate(&mgr, &in);
    CHECK(out.bat_level == PWR_BAT_LOW);
    CHECK(out.rgb_budget_mode == LP5018_BUDGET_LOW_BATTERY && out.rgb_max_budget_ua == 0u);
    CHECK(out.sensor_rail_en && out.allow_wireless_tx);

    /* Low hysteresis holds until 3550 mV. */
    in.vbat_mv = 3549u;
    out = power_mgr_evaluate(&mgr, &in);
    CHECK(out.bat_level == PWR_BAT_LOW);
    in.vbat_mv = 3550u;
    out = power_mgr_evaluate(&mgr, &in);
    CHECK(out.bat_level == PWR_BAT_NORMAL);

    /* Critical battery cuts RGB, sensor rail, AND wireless TX. */
    in.vbat_mv = 3200u;
    out = power_mgr_evaluate(&mgr, &in);
    CHECK(out.bat_level == PWR_BAT_CRITICAL);
    CHECK(!out.sensor_rail_en && !out.allow_wireless_tx && out.rgb_max_budget_ua == 0u);
    CHECK((out.faults & PWR_FAULT_BAT_CRITICAL) != 0u);

    in.vbat_mv = 3349u;
    out = power_mgr_evaluate(&mgr, &in);
    CHECK(out.bat_level == PWR_BAT_CRITICAL);
    in.vbat_mv = 3350u;
    out = power_mgr_evaluate(&mgr, &in);
    CHECK(out.bat_level == PWR_BAT_LOW);
    in.vbat_mv = 3550u;
    out = power_mgr_evaluate(&mgr, &in);
    CHECK(out.bat_level == PWR_BAT_NORMAL);

    /* Deep sleep drops sensor rail, RGB, and battery divider. */
    in.sleep_requested = true;
    out = power_mgr_evaluate(&mgr, &in);
    CHECK(!out.sensor_rail_en && !out.battery_div_en && out.rgb_max_budget_ua == 0u);

    /* NULL argument guards. */
    power_mgr_init(NULL);
    out = power_mgr_evaluate(NULL, &in);
    CHECK(!out.charge_arm && (out.faults & PWR_FAULT_EXTERNAL) != 0u);
    out = power_mgr_evaluate(&mgr, NULL);
    CHECK(!out.charge_arm && (out.faults & PWR_FAULT_EXTERNAL) != 0u);
}

int main(void)
{
    test_bq24074_truth_table_and_defaults();
    test_charge_interlocks();
    test_ntc_thermal_hysteresis_and_sweep();
    test_usb500_budget_and_batteryless_suspend();
    test_battery_thresholds_and_sleep();
    printf("PASS: %u checks; BQ24074 truth table; charge interlocks; 103AT NTC hysteresis; "
           "USB500 450mA cap; batteryless suspend guard; LiPo thresholds & sleep\n",
           checks);
    return EXIT_SUCCESS;
}
