/*
 * SPDX-License-Identifier: MIT
 * Copyright (c) 2026 Rafli Alif Ihza Hartono (rhaffle87) and M4use-Project contributors.
 *
 * Portable V2 mouse input & HID report core:
 * - 7-button + DPI eager debouncer with lockout window
 * - Gray-code quadrature scroll decoder with noise rejection
 * - 3-position SP3T SW_MODE (active-low MODE_RF_N / MODE_BLE_N) decoder
 * - All-buttons-up flush on hand-mode change, transport switch, or link loss
 * - Residual-preserving 16-bit XY + 8-bit wheel HID report packer
 */
#ifndef V2_MOUSE_CORE_H
#define V2_MOUSE_CORE_H

#include "mouse_policy.h"

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

#define MOUSE_CORE_BUTTON_COUNT 7u
#define MOUSE_CORE_DPI_BIT (1u << 7)
#define MOUSE_CORE_DEBOUNCE_CHANNELS 8u /* Bits 0..6 = buttons, bit 7 = DPI */
#define MOUSE_CORE_DEFAULT_DEBOUNCE_MS 5u

#define MOUSE_CORE_HID_REPORT_SIZE 6u /* [buttons, dx_lo, dx_hi, dy_lo, dy_hi, wheel] */
#define MOUSE_CORE_XY_MAX 32767
#define MOUSE_CORE_XY_MIN (-32767)
#define MOUSE_CORE_WHEEL_MAX 127
#define MOUSE_CORE_WHEEL_MIN (-127)
#define MOUSE_CORE_RESIDUAL_MAX INT32_MAX
#define MOUSE_CORE_RESIDUAL_MIN (-INT32_MAX)

typedef struct {
    uint8_t stable_mask;          /* Debounced physical mask: bits 0..6 buttons, bit 7 DPI */
    uint8_t last_raw_mask;        /* Last observed raw mask (for diagnostics) */
    uint32_t lockout_until_ms[MOUSE_CORE_DEBOUNCE_CHANNELS];
    bool lockout_active[MOUSE_CORE_DEBOUNCE_CHANNELS];
    uint32_t debounce_ms;
} mouse_debouncer_t;

typedef struct {
    uint8_t prev_ab;              /* Bit 0 = ENC_A, Bit 1 = ENC_B (logical high = 1) */
    int8_t quarter_accum;         /* Accumulated quadrature transitions */
    uint8_t counts_per_detent;    /* Typically 4 (full cycle) or 2 (half cycle) */
    bool invert_direction;
    uint32_t invalid_transitions; /* Diagnostics counter for bounce/skipped edges */
} mouse_encoder_t;

typedef struct {
    mouse_wireless_preference_t preference;
    bool fault_both_low;          /* True if MODE_RF_N and MODE_BLE_N both asserted */
} mouse_mode_switch_t;

typedef struct {
    uint8_t buttons;              /* HID usages 1..7 in bits 0..6 */
    int16_t dx;                   /* Symmetric [-32767, +32767] */
    int16_t dy;                   /* Symmetric [-32767, +32767] */
    int8_t wheel;                 /* Symmetric [-127, +127] */
} mouse_hid_report_t;

typedef struct {
    mouse_debouncer_t debouncer;
    mouse_encoder_t encoder;
    mouse_hand_mode_t hand_mode;
    mouse_transport_t active_transport;
    uint8_t dpi_index;
    uint8_t last_mapped_buttons;
    int32_t accum_x;
    int32_t accum_y;
    int32_t accum_wheel;
    bool pending_flush_zero;      /* True when an all-buttons-up flush report is required */
    bool flush_needed_next_transport;
} mouse_v2_core_t;

/* Debouncer API (eager edge response + per-channel lockout). */
void mouse_debounce_init(mouse_debouncer_t *db, uint32_t debounce_ms, uint8_t initial_raw_mask);
/* Returns mask of channels that transitioned on this update (bit 7 = DPI edge). */
uint8_t mouse_debounce_update(mouse_debouncer_t *db, uint8_t raw_mask, uint32_t now_ms);
/* Returns rising-edge mask (0 -> 1) since last call, e.g. for DPI press events. */
uint8_t mouse_debounce_update_edges(mouse_debouncer_t *db, uint8_t raw_mask, uint32_t now_ms,
                                    uint8_t *pressed_edges, uint8_t *released_edges);

/* Quadrature scroll encoder API. */
void mouse_encoder_init(mouse_encoder_t *enc, uint8_t initial_a, uint8_t initial_b,
                        uint8_t counts_per_detent, bool invert_direction);
/* Processes one sample of ENC_A/ENC_B; returns signed detent steps emitted. */
int8_t mouse_encoder_update(mouse_encoder_t *enc, uint8_t enc_a, uint8_t enc_b);

/* SP3T SW_MODE active-low decoder (MODE_RF_N / MODE_BLE_N). */
mouse_mode_switch_t mouse_decode_sw_mode(bool mode_rf_n, bool mode_ble_n);

/* Core state machine lifecycle & input processing. */
void mouse_v2_core_init(mouse_v2_core_t *core, uint32_t debounce_ms,
                        uint8_t counts_per_detent, bool invert_wheel);

/* Accumulates signed optical deltas and wheel detents with symmetric saturation. */
void mouse_v2_core_add_motion(mouse_v2_core_t *core, int32_t dx, int32_t dy, int32_t wheel);

/* Changes hand mode; if active mode changed while any button is mapped/held,
 * schedules an all-buttons-up flush report. Invalid modes are rejected safely. */
bool mouse_v2_core_set_hand_mode(mouse_v2_core_t *core, mouse_hand_mode_t new_mode);

/* Evaluates transport selection from SW_MODE preference and link states.
 * Schedules an all-buttons-up flush on transport switch or link loss and clears
 * stale motion on link loss so no jump occurs on reconnect. */
mouse_transport_t mouse_v2_core_update_transport(
    mouse_v2_core_t *core, mouse_wireless_preference_t preference, mouse_links_t links);

/* Explicit link-loss notification: clears active transport, flushes buttons up,
 * and discards stale motion residuals. */
void mouse_v2_core_on_link_loss(mouse_v2_core_t *core);

/* Samples raw switches (bits 0..6 physical buttons, bit 7 DPI) and encoder pins.
 * Returns true if DPI index changed on a debounced press event. */
bool mouse_v2_core_poll_inputs(mouse_v2_core_t *core, uint8_t raw_buttons_and_dpi,
                               uint8_t enc_a, uint8_t enc_b, uint32_t now_ms);

/* Produces the next HID report.
 * If an all-buttons-up flush is pending, emits buttons=0, dx=0, dy=0, wheel=0
 * and consumes the flush flag (preserving motion residuals unless cleared by link loss).
 * Otherwise emits mapped buttons plus clamped XY/wheel chunks, leaving remainders
 * in core->accum_{x,y,wheel}. */
bool mouse_v2_core_build_report(mouse_v2_core_t *core, mouse_hid_report_t *out_report);

/* Packs a report into 6 little-endian bytes: [buttons, dx_lo, dx_hi, dy_lo, dy_hi, wheel]. */
size_t mouse_v2_core_pack_report(const mouse_hid_report_t *report,
                                 uint8_t out_buf[MOUSE_CORE_HID_REPORT_SIZE]);

/* True if there is a pending flush or non-zero motion/wheel residual. */
bool mouse_v2_core_has_pending_data(const mouse_v2_core_t *core);

#endif
