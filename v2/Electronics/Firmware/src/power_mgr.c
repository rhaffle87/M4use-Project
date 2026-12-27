/*
 * SPDX-License-Identifier: MIT
 * Copyright (c) 2026 Rafli Alif Ihza Hartono (rhaffle87) and M4use-Project contributors.
 */
#include "power_mgr.h"

#include <string.h>

void bq24074_mode_to_pins(bq24074_mode_t mode, bool *out_en2, bool *out_en1)
{
    bool en2 = false;
    bool en1 = false;

    switch (mode) {
    case BQ24074_MODE_USB100:
        en2 = false;
        en1 = false;
        break;
    case BQ24074_MODE_USB500:
        en2 = false;
        en1 = true;
        break;
    case BQ24074_MODE_ILIM:
        en2 = true;
        en1 = false;
        break;
    case BQ24074_MODE_SUSPEND:
        en2 = true;
        en1 = true;
        break;
    default:
        /* Fail-safe default: USB100. */
        en2 = false;
        en1 = false;
        break;
    }

    if (out_en2 != NULL) {
        *out_en2 = en2;
    }
    if (out_en1 != NULL) {
        *out_en1 = en1;
    }
}

bq24074_mode_t bq24074_pins_to_mode(bool en2, bool en1)
{
    if (!en2 && !en1) {
        return BQ24074_MODE_USB100;
    }
    if (!en2 && en1) {
        return BQ24074_MODE_USB500;
    }
    if (en2 && !en1) {
        return BQ24074_MODE_ILIM;
    }
    return BQ24074_MODE_SUSPEND;
}

void power_mgr_init(power_mgr_t *mgr)
{
    if (mgr == NULL) {
        return;
    }
    memset(mgr, 0, sizeof(*mgr));
    mgr->last.charger_mode = BQ24074_MODE_USB100;
    bq24074_mode_to_pins(BQ24074_MODE_USB100, &mgr->last.en2, &mgr->last.en1);
    mgr->last.charge_arm = false;
    mgr->last.sensor_rail_en = false;
    mgr->last.battery_div_en = false;
    mgr->last.allow_wireless_tx = false;
    mgr->last.allow_usb_suspend_fet_off = false;
    mgr->last.rgb_budget_mode = LP5018_BUDGET_OFF;
    mgr->last.rgb_max_budget_ua = 0u;
    mgr->last.bat_level = PWR_BAT_ABSENT;
}

static power_battery_level_t classify_battery(power_mgr_t *mgr, const power_inputs_t *in,
                                              uint32_t *faults)
{
    if (!in->battery_present) {
        mgr->bat_critical_latched = false;
        mgr->bat_low_latched = false;
        return PWR_BAT_ABSENT;
    }

    if (in->vbat_mv > PWR_VBAT_OVP_MV) {
        *faults |= PWR_FAULT_BAT_OVP;
        return PWR_BAT_OVP;
    }

    if (in->vbat_mv < PWR_VBAT_ABS_MIN_CHG_MV) {
        *faults |= PWR_FAULT_BAT_UNDERVOLT_LOCK;
    }

    if (in->vbat_mv <= PWR_VBAT_CRITICAL_MV) {
        mgr->bat_critical_latched = true;
    } else if (mgr->bat_critical_latched && in->vbat_mv >= PWR_VBAT_CRITICAL_RESUME_MV) {
        mgr->bat_critical_latched = false;
    }

    if (mgr->bat_critical_latched) {
        *faults |= PWR_FAULT_BAT_CRITICAL;
        mgr->bat_low_latched = true;
        return PWR_BAT_CRITICAL;
    }

    if (in->vbat_mv <= PWR_VBAT_LOW_MV) {
        mgr->bat_low_latched = true;
    } else if (mgr->bat_low_latched && in->vbat_mv >= PWR_VBAT_LOW_RESUME_MV) {
        mgr->bat_low_latched = false;
    }

    if (mgr->bat_low_latched) {
        return PWR_BAT_LOW;
    }
    return PWR_BAT_NORMAL;
}

static bool evaluate_ntc_safe(power_mgr_t *mgr, const power_inputs_t *in, uint32_t *faults)
{
    bool hw_ok = true;

    if (!in->ntc_present || in->ntc_open) {
        *faults |= PWR_FAULT_NTC_MISSING_OR_OPEN;
        hw_ok = false;
    }
    if (in->ntc_short) {
        *faults |= PWR_FAULT_NTC_SHORT;
        hw_ok = false;
    }

    if (in->pack_temp_dc < PWR_NTC_FW_COLD_TRIP_DC) {
        *faults |= PWR_FAULT_TEMP_COLD;
        mgr->temp_fault_latched = true;
    } else if (in->pack_temp_dc > PWR_NTC_FW_HOT_TRIP_DC) {
        *faults |= PWR_FAULT_TEMP_HOT;
        mgr->temp_fault_latched = true;
    } else if (mgr->temp_fault_latched &&
               in->pack_temp_dc >= PWR_NTC_FW_COLD_RESUME_DC &&
               in->pack_temp_dc <= PWR_NTC_FW_HOT_RESUME_DC) {
        mgr->temp_fault_latched = false;
    }

    if (!hw_ok) {
        mgr->temp_fault_latched = true;
        return false;
    }
    return !mgr->temp_fault_latched;
}

power_outputs_t power_mgr_evaluate(power_mgr_t *mgr, const power_inputs_t *in)
{
    power_outputs_t out;
    memset(&out, 0, sizeof(out));
    out.charger_mode = BQ24074_MODE_USB100;
    out.rgb_budget_mode = LP5018_BUDGET_OFF;

    if (mgr == NULL || in == NULL) {
        out.faults = PWR_FAULT_EXTERNAL;
        bq24074_mode_to_pins(out.charger_mode, &out.en2, &out.en1);
        return out;
    }

    uint32_t faults = 0u;
    if (in->external_power_fault) {
        faults |= PWR_FAULT_EXTERNAL;
    }

    const bool usb_active = in->usb_present && in->usb_configured && !in->usb_suspended;
    const bool pgood_ok = in->usb_present && !in->charger_pgood_n;
    if (in->usb_present && in->charger_pgood_n) {
        faults |= PWR_FAULT_PGOOD_BAD;
    }

    const power_battery_level_t bat_level = classify_battery(mgr, in, &faults);
    out.bat_level = bat_level;

    bool cell_ok = false;
    bool ntc_safe = false;
    if (in->battery_present) {
        cell_ok = in->cell_qualified_protected &&
                  (in->battery_capacity_mah >= PWR_MIN_CELL_CAPACITY_MAH);
        if (!cell_ok) {
            faults |= PWR_FAULT_CELL_UNQUALIFIED;
        }
        ntc_safe = evaluate_ntc_safe(mgr, in, &faults);
    }

    const bool battery_safe_to_charge =
        in->battery_present &&
        cell_ok &&
        ntc_safe &&
        (in->vbat_mv >= PWR_VBAT_ABS_MIN_CHG_MV) &&
        (in->vbat_mv <= PWR_VBAT_OVP_MV);

    /* USB input current limit & suspend handling */
    if (in->usb_present && in->usb_suspended) {
        out.charge_arm = false;
        out.rgb_budget_mode = LP5018_BUDGET_SUSPEND;
        out.rgb_max_budget_ua = 0u;
        if (in->battery_present) {
            out.charger_mode = BQ24074_MODE_SUSPEND;
            out.allow_usb_suspend_fet_off = true;
        } else {
            /* Unresolved batteryless suspend corner: hold USB100 safely & flag fault. */
            out.charger_mode = BQ24074_MODE_USB100;
            out.allow_usb_suspend_fet_off = false;
            faults |= PWR_FAULT_BATTERYLESS_SUSPEND;
        }
    } else if (usb_active && pgood_ok && !in->external_power_fault &&
               in->usb_negotiated_ma >= PWR_USB500_MIN_LIMIT_MA) {
        out.charger_mode = BQ24074_MODE_USB500;

        const uint32_t sys_ma = (uint32_t)in->sys_current_ma;
        const uint32_t chg_corner_ma = PWR_CHG_ISET_MAX_CORNER_MA;
        const bool can_fit_charge = (sys_ma + chg_corner_ma) <= PWR_USB500_MIN_LIMIT_MA;

        if (battery_safe_to_charge && can_fit_charge) {
            out.charge_arm = true;
        } else {
            out.charge_arm = false;
            if (battery_safe_to_charge && !can_fit_charge) {
                faults |= PWR_FAULT_USB_BUDGET_EXCEEDED;
            }
        }

        const uint32_t used_ma = sys_ma + (out.charge_arm ? chg_corner_ma : 0u);
        uint32_t avail_rgb_ma = 0u;
        if (used_ma < PWR_USB500_MIN_LIMIT_MA) {
            avail_rgb_ma = PWR_USB500_MIN_LIMIT_MA - used_ma;
        }
        if ((uint32_t)in->rgb_requested_ma > avail_rgb_ma) {
            faults |= PWR_FAULT_USB_BUDGET_EXCEEDED;
        }
        if (avail_rgb_ma > PWR_RGB_USB_MAX_MA) {
            avail_rgb_ma = PWR_RGB_USB_MAX_MA;
        }

        if (in->sleep_requested) {
            out.rgb_budget_mode = LP5018_BUDGET_OFF;
            out.rgb_max_budget_ua = 0u;
        } else if (bat_level == PWR_BAT_OVP || bat_level == PWR_BAT_CRITICAL) {
            out.rgb_budget_mode = LP5018_BUDGET_LOW_BATTERY;
            out.rgb_max_budget_ua = 0u;
        } else if ((faults & (PWR_FAULT_TEMP_HOT | PWR_FAULT_EXTERNAL)) != 0u) {
            out.rgb_budget_mode = LP5018_BUDGET_THERMAL_OFF;
            out.rgb_max_budget_ua = 0u;
        } else {
            out.rgb_budget_mode = LP5018_BUDGET_USB500;
            out.rgb_max_budget_ua = avail_rgb_ma * 1000u;
        }

        const uint32_t total_est = used_ma + (out.rgb_max_budget_ua / 1000u);
        out.total_usb_est_ma = (total_est > UINT16_MAX) ? UINT16_MAX : (uint16_t)total_est;
    } else {
        /* USB absent, unconfigured, USB100, PGOOD fault, or external fault. */
        out.charger_mode = BQ24074_MODE_USB100;
        out.charge_arm = false;

        if (usb_active) {
            out.total_usb_est_ma = in->sys_current_ma;
        }

        if (in->sleep_requested || in->external_power_fault) {
            out.rgb_budget_mode = in->external_power_fault
                                      ? LP5018_BUDGET_THERMAL_OFF
                                      : LP5018_BUDGET_OFF;
            out.rgb_max_budget_ua = 0u;
        } else if (!usb_active &&
                   (bat_level == PWR_BAT_LOW || bat_level == PWR_BAT_CRITICAL ||
                    bat_level == PWR_BAT_OVP)) {
            out.rgb_budget_mode = LP5018_BUDGET_LOW_BATTERY;
            out.rgb_max_budget_ua = 0u;
        } else if ((faults & PWR_FAULT_TEMP_HOT) != 0u) {
            out.rgb_budget_mode = LP5018_BUDGET_THERMAL_OFF;
            out.rgb_max_budget_ua = 0u;
        } else if (!in->usb_present && bat_level == PWR_BAT_NORMAL) {
            out.rgb_budget_mode = LP5018_BUDGET_BATTERY;
            out.rgb_max_budget_ua = LP5018_BAT_CAP_TOTAL_UA;
        } else {
            /* USB100 / unconfigured USB / PGOOD fault: keep RGB off to protect 100 mA budget. */
            out.rgb_budget_mode = LP5018_BUDGET_OFF;
            out.rgb_max_budget_ua = 0u;
        }
    }

    bq24074_mode_to_pins(out.charger_mode, &out.en2, &out.en1);

    /* Sensor 1.9 V rail (U4 TLV75519PDBVR EN = P0.22) */
    const bool has_usable_supply = in->battery_present || usb_active;
    out.sensor_rail_en = has_usable_supply &&
                         !in->sleep_requested &&
                         !in->external_power_fault &&
                         (bat_level != PWR_BAT_CRITICAL) &&
                         (bat_level != PWR_BAT_OVP);

    /* Wireless radio TX gate */
    out.allow_wireless_tx = !in->external_power_fault &&
                            (bat_level != PWR_BAT_CRITICAL) &&
                            (bat_level != PWR_BAT_OVP);

    /* Gated battery ADC divider (P0.23) */
    out.battery_div_en = in->battery_present && !in->sleep_requested;

    out.faults = faults;
    mgr->last = out;
    return out;
}
