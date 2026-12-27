/*
 * SPDX-License-Identifier: MIT
 * Copyright (c) 2026 Rafli Alif Ihza Hartono (rhaffle87) and M4use-Project contributors.
 *
 * Portable V2 power manager & charging safety interlock state machine:
 * - TI BQ24074RGTR EN2/EN1 input limit truth table + fail-safe CHARGE_ARM (~CE gate)
 * - 103AT NTC thermal window interlock (0..50 C HW, 2..45 C FW hysteresis, open/short)
 * - USB-500mA budget interlock (sys + RGB + 167 mA charge corner <= 450 mA min limit)
 * - Protected 1S LiPo voltage threshold classifier & batteryless suspend guard
 * - Sensor 1.9V LDO rail enable policy (TLV75519PDBVR via SENSOR_RAIL_EN)
 */
#ifndef V2_POWER_MGR_H
#define V2_POWER_MGR_H

#include "lp5018_ctrl.h"

#include <stdbool.h>
#include <stdint.h>

/* Verified BQ24074 / USB500 / LiPo budgets (power_budget.md, component_specifications.md). */
#define PWR_USB100_LIMIT_MA             100u
#define PWR_USB500_MIN_LIMIT_MA         450u   /* Minimum hardware USB500 current limit */
#define PWR_USB500_NOM_LIMIT_MA         500u
#define PWR_CHG_ISET_TYP_MA             151u   /* RISET = 5.90 kOhm -> 150.85 mA typ */
#define PWR_CHG_ISET_MAX_CORNER_MA      167u   /* RISET = 5.90 kOhm 1% -> 166.92 mA max */
#define PWR_SYS_BASE_MAX_MA             56u    /* Active peak VDD3V3 (RGB off) = 55.5 mA */
#define PWR_RGB_USB_MAX_MA              90u    /* LP5018 18 ch * 5 mA = 90.0 mA */
#define PWR_DEFAULT_SYS_EST_MA          128u   /* Worst-case I_VSYS incl. 85% eff @ full white */

/* 103AT NTC thermal limits in deci-degrees Celsius (0.1 C). */
#define PWR_NTC_HW_MIN_DC               0      /* 0.0 C BQ24074 nominal cold trip */
#define PWR_NTC_HW_MAX_DC               500    /* 50.0 C BQ24074 nominal hot trip */
#define PWR_NTC_FW_COLD_TRIP_DC         20     /* 2.0 C firmware arm cold cutout */
#define PWR_NTC_FW_COLD_RESUME_DC       50     /* 5.0 C cold resume hysteresis */
#define PWR_NTC_FW_HOT_TRIP_DC          450    /* 45.0 C firmware arm hot cutout */
#define PWR_NTC_FW_HOT_RESUME_DC        420    /* 42.0 C hot resume hysteresis */

/* Protected 1S LiPo voltage thresholds (millivolts). */
#define PWR_VBAT_ABS_MIN_CHG_MV         2500u  /* Deep-discharge lockout below 2.50 V */
#define PWR_VBAT_CRITICAL_MV            3200u  /* Cut RGB, sensor rail, radio TX */
#define PWR_VBAT_CRITICAL_RESUME_MV     3350u  /* Hysteresis to exit critical */
#define PWR_VBAT_LOW_MV                 3450u  /* Disable RGB, flag low battery */
#define PWR_VBAT_LOW_RESUME_MV          3550u  /* Hysteresis to exit low battery */
#define PWR_VBAT_OVP_MV                 4250u  /* Overvoltage cutoff */
#define PWR_MIN_CELL_CAPACITY_MAH       340u   /* <= 0.5 C rule for 166.92 mA corner */

/* Fault bitmask flags reported by power_mgr_evaluate(). */
typedef enum {
    PWR_FAULT_NONE                 = 0u,
    PWR_FAULT_CELL_UNQUALIFIED     = 1u << 0,
    PWR_FAULT_NTC_MISSING_OR_OPEN  = 1u << 1,
    PWR_FAULT_NTC_SHORT            = 1u << 2,
    PWR_FAULT_TEMP_COLD            = 1u << 3,
    PWR_FAULT_TEMP_HOT             = 1u << 4,
    PWR_FAULT_USB_BUDGET_EXCEEDED  = 1u << 5,
    PWR_FAULT_BAT_OVP              = 1u << 6,
    PWR_FAULT_BAT_UNDERVOLT_LOCK   = 1u << 7,
    PWR_FAULT_BAT_CRITICAL         = 1u << 8,
    PWR_FAULT_PGOOD_BAD            = 1u << 9,
    PWR_FAULT_EXTERNAL             = 1u << 10,
    PWR_FAULT_BATTERYLESS_SUSPEND  = 1u << 11
} power_fault_flags_t;

/* BQ24074 EN2/EN1 truth table. */
typedef enum {
    BQ24074_MODE_USB100  = 0, /* EN2=0, EN1=0 -> 100 mA */
    BQ24074_MODE_USB500  = 1, /* EN2=0, EN1=1 -> 500 mA (450 mA min) */
    BQ24074_MODE_ILIM    = 2, /* EN2=1, EN1=0 -> RILIM programmed */
    BQ24074_MODE_SUSPEND = 3  /* EN2=1, EN1=1 -> Input FET off / suspend */
} bq24074_mode_t;

typedef enum {
    PWR_BAT_ABSENT = 0,
    PWR_BAT_CRITICAL,
    PWR_BAT_LOW,
    PWR_BAT_NORMAL,
    PWR_BAT_OVP
} power_battery_level_t;

typedef struct {
    bool cell_qualified_protected; /* True only for verified protected >=340 mAh 1S LiPo */
    bool battery_present;
    uint16_t battery_capacity_mah;
    uint16_t vbat_mv;

    bool ntc_present;              /* Real 103AT thermistor connected to J_NTC */
    bool ntc_open;
    bool ntc_short;
    int16_t pack_temp_dc;          /* Pack temperature in 0.1 C units */

    bool usb_present;
    bool usb_configured;
    bool usb_suspended;
    uint16_t usb_negotiated_ma;    /* 0, 100, or 500 */

    bool charger_pgood_n;          /* Active-low: false = input power good */
    bool charger_chg_n;            /* Active-low: false = IC actively charging */
    bool external_power_fault;     /* Any external latch / fault signal */
    bool sleep_requested;          /* Deep sleep request -> drop sensor rail & RGB */

    uint16_t sys_current_ma;       /* Current estimated VSYS load excluding RGB & charge */
    uint16_t rgb_requested_ma;     /* Current requested/active RGB draw at 5 V equivalent */
} power_inputs_t;

typedef struct {
    bq24074_mode_t charger_mode;
    bool en1;
    bool en2;
    bool charge_arm;               /* Drives fail-safe ~CE gate; false = charging DISABLED */
    bool sensor_rail_en;           /* Drives TLV75519PDBVR EN (P0.22) */
    bool battery_div_en;           /* Drives gated BATTERY_ADC divider (P0.23) */
    bool allow_wireless_tx;        /* False on critical battery or OVP fault */
    bool allow_usb_suspend_fet_off;/* False on batteryless suspend corner */
    lp5018_budget_mode_t rgb_budget_mode;
    uint32_t rgb_max_budget_ua;    /* Exact microamp cap passed to lp5018_ctrl */
    uint16_t total_usb_est_ma;     /* sys + rgb + (charge_arm ? 167 : 0) */
    power_battery_level_t bat_level;
    uint32_t faults;               /* Bitmask of power_fault_flags_t */
} power_outputs_t;

typedef struct {
    bool temp_fault_latched;
    bool bat_critical_latched;
    bool bat_low_latched;
    power_outputs_t last;
} power_mgr_t;

/* Initializes manager in fail-safe state: CHARGE_ARM=false, EN2=EN1=0 (USB100),
 * RGB OFF, sensor rail OFF. */
void power_mgr_init(power_mgr_t *mgr);

/* Evaluates one control step and returns updated hardware outputs & fault flags. */
power_outputs_t power_mgr_evaluate(power_mgr_t *mgr, const power_inputs_t *in);

/* Helper: maps bq24074_mode_t to exact EN2 / EN1 pin states per TI datasheet. */
void bq24074_mode_to_pins(bq24074_mode_t mode, bool *out_en2, bool *out_en1);

/* Helper: maps EN2 / EN1 pins back to bq24074_mode_t. */
bq24074_mode_t bq24074_pins_to_mode(bool en2, bool en1);

#endif
