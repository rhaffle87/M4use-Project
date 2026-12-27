/*
 * SPDX-License-Identifier: MIT
 * Copyright (c) 2026 Rafli Alif Ihza Hartono (rhaffle87) and M4use-Project contributors.
 */
#include "mouse_v2_core.h"

#include <string.h>

static int32_t saturating_add_i32(int32_t a, int32_t b)
{
    const int64_t sum = (int64_t)a + (int64_t)b;
    if (sum > (int64_t)MOUSE_CORE_RESIDUAL_MAX) {
        return MOUSE_CORE_RESIDUAL_MAX;
    }
    if (sum < (int64_t)MOUSE_CORE_RESIDUAL_MIN) {
        return MOUSE_CORE_RESIDUAL_MIN;
    }
    return (int32_t)sum;
}

static int16_t extract_chunk_i16(int32_t *accum)
{
    int32_t val = *accum;
    if (val > MOUSE_CORE_XY_MAX) {
        val = MOUSE_CORE_XY_MAX;
    } else if (val < MOUSE_CORE_XY_MIN) {
        val = MOUSE_CORE_XY_MIN;
    }
    *accum -= val;
    return (int16_t)val;
}

static int8_t extract_chunk_i8(int32_t *accum)
{
    int32_t val = *accum;
    if (val > MOUSE_CORE_WHEEL_MAX) {
        val = MOUSE_CORE_WHEEL_MAX;
    } else if (val < MOUSE_CORE_WHEEL_MIN) {
        val = MOUSE_CORE_WHEEL_MIN;
    }
    *accum -= val;
    return (int8_t)val;
}

void mouse_debounce_init(mouse_debouncer_t *db, uint32_t debounce_ms, uint8_t initial_raw_mask)
{
    if (db == NULL) {
        return;
    }
    memset(db, 0, sizeof(*db));
    db->stable_mask = initial_raw_mask;
    db->last_raw_mask = initial_raw_mask;
    db->debounce_ms = debounce_ms;
}

uint8_t mouse_debounce_update_edges(mouse_debouncer_t *db, uint8_t raw_mask, uint32_t now_ms,
                                    uint8_t *pressed_edges, uint8_t *released_edges)
{
    uint8_t changed = 0u;
    uint8_t pressed = 0u;
    uint8_t released = 0u;

    if (db != NULL) {
        db->last_raw_mask = raw_mask;
        for (unsigned ch = 0u; ch < MOUSE_CORE_DEBOUNCE_CHANNELS; ++ch) {
            const uint8_t bit = (uint8_t)(1u << ch);
            const bool raw_on = (raw_mask & bit) != 0u;
            const bool stable_on = (db->stable_mask & bit) != 0u;

            if (db->lockout_active[ch]) {
                if ((int32_t)(now_ms - db->lockout_until_ms[ch]) < 0) {
                    continue;
                }
                db->lockout_active[ch] = false;
            }

            if (raw_on != stable_on) {
                if (raw_on) {
                    db->stable_mask = (uint8_t)(db->stable_mask | bit);
                    pressed = (uint8_t)(pressed | bit);
                } else {
                    db->stable_mask = (uint8_t)(db->stable_mask & (uint8_t)~bit);
                    released = (uint8_t)(released | bit);
                }
                changed = (uint8_t)(changed | bit);

                if (db->debounce_ms > 0u) {
                    db->lockout_active[ch] = true;
                    db->lockout_until_ms[ch] = now_ms + db->debounce_ms;
                }
            }
        }
    }

    if (pressed_edges != NULL) {
        *pressed_edges = pressed;
    }
    if (released_edges != NULL) {
        *released_edges = released;
    }
    return changed;
}

uint8_t mouse_debounce_update(mouse_debouncer_t *db, uint8_t raw_mask, uint32_t now_ms)
{
    return mouse_debounce_update_edges(db, raw_mask, now_ms, NULL, NULL);
}

void mouse_encoder_init(mouse_encoder_t *enc, uint8_t initial_a, uint8_t initial_b,
                        uint8_t counts_per_detent, bool invert_direction)
{
    if (enc == NULL) {
        return;
    }
    memset(enc, 0, sizeof(*enc));
    enc->prev_ab = (uint8_t)(((initial_a != 0u) ? 1u : 0u) | ((initial_b != 0u) ? 2u : 0u));
    if (counts_per_detent == 0u || counts_per_detent > 4u) {
        enc->counts_per_detent = 4u;
    } else {
        enc->counts_per_detent = counts_per_detent;
    }
    enc->invert_direction = invert_direction;
}

int8_t mouse_encoder_update(mouse_encoder_t *enc, uint8_t enc_a, uint8_t enc_b)
{
    /* Gray-code transition LUT indexed by (prev_ab << 2) | cur_ab.
     * Diagonal jumps (both bits flipping) return 0 and count as invalid. */
    static const int8_t transition_lut[16] = {
         0, +1, -1,  0,
        -1,  0,  0, +1,
        +1,  0,  0, -1,
         0, -1, +1,  0
    };

    if (enc == NULL) {
        return 0;
    }

    const uint8_t cur_ab = (uint8_t)(((enc_a != 0u) ? 1u : 0u) | ((enc_b != 0u) ? 2u : 0u));
    const uint8_t idx = (uint8_t)((enc->prev_ab << 2) | cur_ab);
    const bool both_changed = ((enc->prev_ab ^ cur_ab) == 0x03u);

    enc->prev_ab = cur_ab;

    if (both_changed) {
        if (enc->invalid_transitions < UINT32_MAX) {
            enc->invalid_transitions++;
        }
        return 0;
    }

    int8_t step = transition_lut[idx];
    if (enc->invert_direction) {
        step = (int8_t)(-step);
    }

    enc->quarter_accum = (int8_t)(enc->quarter_accum + step);

    int8_t detents = 0;
    const int8_t threshold = (int8_t)enc->counts_per_detent;
    while (enc->quarter_accum >= threshold) {
        enc->quarter_accum = (int8_t)(enc->quarter_accum - threshold);
        detents = (int8_t)(detents + 1);
    }
    while (enc->quarter_accum <= (int8_t)(-threshold)) {
        enc->quarter_accum = (int8_t)(enc->quarter_accum + threshold);
        detents = (int8_t)(detents - 1);
    }
    return detents;
}

mouse_mode_switch_t mouse_decode_sw_mode(bool mode_rf_n, bool mode_ble_n)
{
    mouse_mode_switch_t out;
    out.fault_both_low = false;

    if (!mode_rf_n && !mode_ble_n) {
        /* Contradictory active-low inputs: safe fallback to AUTO + flag fault. */
        out.preference = MOUSE_WIRELESS_AUTO;
        out.fault_both_low = true;
    } else if (!mode_rf_n) {
        out.preference = MOUSE_WIRELESS_RF;
    } else if (!mode_ble_n) {
        out.preference = MOUSE_WIRELESS_BLE;
    } else {
        out.preference = MOUSE_WIRELESS_AUTO;
    }
    return out;
}

void mouse_v2_core_init(mouse_v2_core_t *core, uint32_t debounce_ms,
                        uint8_t counts_per_detent, bool invert_wheel)
{
    if (core == NULL) {
        return;
    }
    memset(core, 0, sizeof(*core));
    mouse_debounce_init(&core->debouncer, debounce_ms, 0u);
    mouse_encoder_init(&core->encoder, 0u, 0u, counts_per_detent, invert_wheel);
    core->hand_mode = MOUSE_HAND_DEFAULT;
    core->active_transport = MOUSE_TRANSPORT_NONE;
    core->dpi_index = MOUSE_DPI_DEFAULT_INDEX;
}

void mouse_v2_core_add_motion(mouse_v2_core_t *core, int32_t dx, int32_t dy, int32_t wheel)
{
    if (core == NULL) {
        return;
    }
    core->accum_x = saturating_add_i32(core->accum_x, dx);
    core->accum_y = saturating_add_i32(core->accum_y, dy);
    core->accum_wheel = saturating_add_i32(core->accum_wheel, wheel);
}

bool mouse_v2_core_set_hand_mode(mouse_v2_core_t *core, mouse_hand_mode_t new_mode)
{
    if (core == NULL) {
        return false;
    }
    if (new_mode != MOUSE_HAND_AMBIDEXTROUS &&
        new_mode != MOUSE_HAND_RIGHT &&
        new_mode != MOUSE_HAND_LEFT) {
        return false;
    }
    if (core->hand_mode != new_mode) {
        const bool any_held = (core->last_mapped_buttons != 0u) ||
                              ((core->debouncer.stable_mask & 0x7fu) != 0u);
        core->hand_mode = new_mode;
        if (any_held) {
            core->pending_flush_zero = true;
        }
    }
    return true;
}

void mouse_v2_core_on_link_loss(mouse_v2_core_t *core)
{
    if (core == NULL) {
        return;
    }
    core->active_transport = MOUSE_TRANSPORT_NONE;
    core->accum_x = 0;
    core->accum_y = 0;
    core->accum_wheel = 0;
    core->last_mapped_buttons = 0u;
    core->pending_flush_zero = true;
    core->flush_needed_next_transport = true;
}

mouse_transport_t mouse_v2_core_update_transport(
    mouse_v2_core_t *core, mouse_wireless_preference_t preference, mouse_links_t links)
{
    if (core == NULL) {
        return MOUSE_TRANSPORT_NONE;
    }

    const mouse_transport_t next = mouse_policy_select_transport(preference, links);
    const mouse_transport_t prev = core->active_transport;

    if (next != prev) {
        if (next == MOUSE_TRANSPORT_NONE) {
            /* Link lost: discard stale motion and schedule all-buttons-up flush. */
            mouse_v2_core_on_link_loss(core);
        } else {
            /* Switched transport (or reconnected): force clean zero-button report first. */
            if (prev != MOUSE_TRANSPORT_NONE || core->flush_needed_next_transport ||
                core->last_mapped_buttons != 0u ||
                (core->debouncer.stable_mask & 0x7fu) != 0u) {
                core->pending_flush_zero = true;
                core->last_mapped_buttons = 0u;
            }
            core->flush_needed_next_transport = false;
            core->active_transport = next;
        }
    }
    return core->active_transport;
}

bool mouse_v2_core_poll_inputs(mouse_v2_core_t *core, uint8_t raw_buttons_and_dpi,
                               uint8_t enc_a, uint8_t enc_b, uint32_t now_ms)
{
    uint8_t pressed_edges = 0u;
    bool dpi_changed = false;

    if (core == NULL) {
        return false;
    }

    (void)mouse_debounce_update_edges(&core->debouncer, raw_buttons_and_dpi,
                                      now_ms, &pressed_edges, NULL);

    if ((pressed_edges & MOUSE_CORE_DPI_BIT) != 0u) {
        core->dpi_index = mouse_policy_next_dpi_index(core->dpi_index);
        dpi_changed = true;
    }

    const int8_t wheel_step = mouse_encoder_update(&core->encoder, enc_a, enc_b);
    if (wheel_step != 0) {
        core->accum_wheel = saturating_add_i32(core->accum_wheel, (int32_t)wheel_step);
    }

    return dpi_changed;
}

bool mouse_v2_core_build_report(mouse_v2_core_t *core, mouse_hid_report_t *out_report)
{
    if (core == NULL || out_report == NULL) {
        return false;
    }

    if (core->pending_flush_zero) {
        out_report->buttons = 0u;
        out_report->dx = 0;
        out_report->dy = 0;
        out_report->wheel = 0;
        core->pending_flush_zero = false;
        core->last_mapped_buttons = 0u;
        return true;
    }

    const uint8_t physical_buttons = (uint8_t)(core->debouncer.stable_mask & 0x7fu);
    const uint8_t mapped_buttons = mouse_policy_map_buttons(core->hand_mode, physical_buttons);
    const int16_t dx = extract_chunk_i16(&core->accum_x);
    const int16_t dy = extract_chunk_i16(&core->accum_y);
    const int8_t wheel = extract_chunk_i8(&core->accum_wheel);
    const bool changed = (mapped_buttons != core->last_mapped_buttons) ||
                         (dx != 0) || (dy != 0) || (wheel != 0);

    out_report->buttons = mapped_buttons;
    out_report->dx = dx;
    out_report->dy = dy;
    out_report->wheel = wheel;
    core->last_mapped_buttons = mapped_buttons;
    return changed;
}

size_t mouse_v2_core_pack_report(const mouse_hid_report_t *report,
                                 uint8_t out_buf[MOUSE_CORE_HID_REPORT_SIZE])
{
    if (report == NULL || out_buf == NULL) {
        return 0u;
    }
    const uint16_t ux = (uint16_t)(int32_t)report->dx;
    const uint16_t uy = (uint16_t)(int32_t)report->dy;

    out_buf[0] = (uint8_t)(report->buttons & 0x7fu);
    out_buf[1] = (uint8_t)(ux & 0xFFu);
    out_buf[2] = (uint8_t)((ux >> 8) & 0xFFu);
    out_buf[3] = (uint8_t)(uy & 0xFFu);
    out_buf[4] = (uint8_t)((uy >> 8) & 0xFFu);
    out_buf[5] = (uint8_t)(int32_t)report->wheel;
    return MOUSE_CORE_HID_REPORT_SIZE;
}

bool mouse_v2_core_has_pending_data(const mouse_v2_core_t *core)
{
    if (core == NULL) {
        return false;
    }
    return core->pending_flush_zero ||
           (core->accum_x != 0) ||
           (core->accum_y != 0) ||
           (core->accum_wheel != 0);
}
