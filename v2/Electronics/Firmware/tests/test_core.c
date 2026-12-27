/*
 * SPDX-License-Identifier: MIT
 * Copyright (c) 2026 Rafli Alif Ihza Hartono (rhaffle87) and M4use-Project contributors.
 */
#include "mouse_v2_core.h"

#include <limits.h>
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

static void test_debouncer_eager_and_lockout(void)
{
    mouse_debouncer_t db;
    uint8_t pressed = 0u;
    uint8_t released = 0u;

    mouse_debounce_init(&db, 5u, 0u);
    CHECK(db.stable_mask == 0u);

    /* Eager press on channel 0 at t=100ms responds immediately. */
    CHECK(mouse_debounce_update_edges(&db, 0x01u, 100u, &pressed, &released) == 0x01u);
    CHECK(pressed == 0x01u && released == 0u && db.stable_mask == 0x01u);

    /* Bounce back to 0 during lockout window [100, 105) is ignored. */
    for (uint32_t t = 100u; t < 105u; ++t) {
        CHECK(mouse_debounce_update_edges(&db, 0x00u, t, &pressed, &released) == 0u);
        CHECK(db.stable_mask == 0x01u);
    }

    /* Channel 7 (DPI) is independent and responds eagerly while ch 0 is locked out. */
    CHECK(mouse_debounce_update_edges(&db, 0x81u, 102u, &pressed, &released) == 0x80u);
    CHECK(pressed == 0x80u && released == 0u && db.stable_mask == 0x81u);

    /* At t=105ms ch 0 lockout expires -> release accepted eagerly. */
    CHECK(mouse_debounce_update_edges(&db, 0x80u, 105u, &pressed, &released) == 0x01u);
    CHECK(pressed == 0u && released == 0x01u && db.stable_mask == 0x80u);

    /* Ch 7 is still locked until t=107ms. */
    CHECK(mouse_debounce_update(&db, 0x00u, 106u) == 0u);
    CHECK(db.stable_mask == 0x80u);
    CHECK(mouse_debounce_update(&db, 0x00u, 107u) == 0x80u);
    CHECK(db.stable_mask == 0x00u);

    /* uint32_t wrap-around safety across UINT32_MAX. */
    mouse_debounce_init(&db, 5u, 0u);
    CHECK(mouse_debounce_update(&db, 0x02u, UINT32_MAX - 2u) == 0x02u);
    CHECK(mouse_debounce_update(&db, 0x00u, UINT32_MAX) == 0u);
    CHECK(mouse_debounce_update(&db, 0x00u, 1u) == 0u);
    CHECK(mouse_debounce_update(&db, 0x00u, 2u) == 0x02u);
    CHECK(db.stable_mask == 0u);

    /* Exhaustive per-channel independent eager press/release check for all 8 channels. */
    for (unsigned ch = 0u; ch < MOUSE_CORE_DEBOUNCE_CHANNELS; ++ch) {
        const uint8_t mask = (uint8_t)(1u << ch);
        mouse_debounce_init(&db, 5u, 0u);
        CHECK(mouse_debounce_update_edges(&db, mask, 10u, &pressed, &released) == mask);
        CHECK(pressed == mask && released == 0u);
        CHECK(mouse_debounce_update_edges(&db, 0u, 14u, &pressed, &released) == 0u);
        CHECK(mouse_debounce_update_edges(&db, 0u, 15u, &pressed, &released) == mask);
        CHECK(pressed == 0u && released == mask);
    }

    /* Zero debounce window passes every transition immediately. */
    mouse_debounce_init(&db, 0u, 0u);
    CHECK(mouse_debounce_update(&db, 0x7fu, 1u) == 0x7fu);
    CHECK(mouse_debounce_update(&db, 0x00u, 1u) == 0x7fu);
}

static void test_quadrature_encoder(void)
{
    static const uint8_t seq[4][2] = {{0u, 0u}, {1u, 0u}, {1u, 1u}, {0u, 1u}};
    mouse_encoder_t enc;

    /* Full 4-state CW cycle emits +1 detent per 4 transitions. */
    mouse_encoder_init(&enc, 0u, 0u, 4u, false);
    for (unsigned cycle = 0u; cycle < 10u; ++cycle) {
        CHECK(mouse_encoder_update(&enc, seq[1][0], seq[1][1]) == 0);
        CHECK(mouse_encoder_update(&enc, seq[2][0], seq[2][1]) == 0);
        CHECK(mouse_encoder_update(&enc, seq[3][0], seq[3][1]) == 0);
        CHECK(mouse_encoder_update(&enc, seq[0][0], seq[0][1]) == 1);
    }
    CHECK(enc.invalid_transitions == 0u);

    /* Full CCW cycle emits -1 detent. */
    for (unsigned cycle = 0u; cycle < 10u; ++cycle) {
        CHECK(mouse_encoder_update(&enc, seq[3][0], seq[3][1]) == 0);
        CHECK(mouse_encoder_update(&enc, seq[2][0], seq[2][1]) == 0);
        CHECK(mouse_encoder_update(&enc, seq[1][0], seq[1][1]) == 0);
        CHECK(mouse_encoder_update(&enc, seq[0][0], seq[0][1]) == -1);
    }

    /* Inverted direction flips sign. */
    mouse_encoder_init(&enc, 0u, 0u, 4u, true);
    CHECK(mouse_encoder_update(&enc, 1u, 0u) == 0);
    CHECK(mouse_encoder_update(&enc, 1u, 1u) == 0);
    CHECK(mouse_encoder_update(&enc, 0u, 1u) == 0);
    CHECK(mouse_encoder_update(&enc, 0u, 0u) == -1);

    /* Half-cycle (2 counts per detent). */
    mouse_encoder_init(&enc, 0u, 0u, 2u, false);
    CHECK(mouse_encoder_update(&enc, 1u, 0u) == 0);
    CHECK(mouse_encoder_update(&enc, 1u, 1u) == 1);
    CHECK(mouse_encoder_update(&enc, 0u, 1u) == 0);
    CHECK(mouse_encoder_update(&enc, 0u, 0u) == 1);

    /* Exhaustive diagonal jump / invalid transition check (all 4 invalid pairs). */
    mouse_encoder_init(&enc, 0u, 0u, 4u, false);
    CHECK(mouse_encoder_update(&enc, 1u, 1u) == 0); /* 00 -> 11 */
    CHECK(mouse_encoder_update(&enc, 0u, 0u) == 0); /* 11 -> 00 */
    (void)mouse_encoder_update(&enc, 1u, 0u);       /* valid 00 -> 10 */
    CHECK(mouse_encoder_update(&enc, 0u, 1u) == 0); /* 10 -> 01 */
    CHECK(mouse_encoder_update(&enc, 1u, 0u) == 0); /* 01 -> 10 */
    CHECK(enc.invalid_transitions == 4u);

    /* Bounce back and forth on one edge produces net zero detents. */
    mouse_encoder_init(&enc, 0u, 0u, 4u, false);
    for (unsigned i = 0u; i < 20u; ++i) {
        CHECK(mouse_encoder_update(&enc, 1u, 0u) == 0);
        CHECK(mouse_encoder_update(&enc, 0u, 0u) == 0);
    }
    CHECK(enc.quarter_accum == 0);

    /* Invalid counts_per_detent falls back to 4 safely. */
    mouse_encoder_init(&enc, 0u, 0u, 0u, false);
    CHECK(enc.counts_per_detent == 4u);
    mouse_encoder_init(&enc, 0u, 0u, 99u, false);
    CHECK(enc.counts_per_detent == 4u);
}

static void test_sw_mode_decoder(void)
{
    mouse_mode_switch_t m;

    m = mouse_decode_sw_mode(true, true);
    CHECK(m.preference == MOUSE_WIRELESS_AUTO && !m.fault_both_low);

    m = mouse_decode_sw_mode(false, true);
    CHECK(m.preference == MOUSE_WIRELESS_RF && !m.fault_both_low);

    m = mouse_decode_sw_mode(true, false);
    CHECK(m.preference == MOUSE_WIRELESS_BLE && !m.fault_both_low);

    m = mouse_decode_sw_mode(false, false);
    CHECK(m.preference == MOUSE_WIRELESS_AUTO && m.fault_both_low);
}

static void test_flush_on_hand_mode_transport_and_link_loss(void)
{
    mouse_v2_core_t core;
    mouse_hid_report_t rep;
    const mouse_links_t usb_only = {true, true, false, false, false};
    const mouse_links_t ble_only = {false, false, false, false, true};
    const mouse_links_t no_links = {false, false, false, false, false};

    mouse_v2_core_init(&core, 5u, 4u, false);
    CHECK(mouse_v2_core_update_transport(&core, MOUSE_WIRELESS_AUTO, usb_only)
          == MOUSE_TRANSPORT_USB);

    /* Press left click + left rear + DPI button. */
    CHECK(mouse_v2_core_poll_inputs(&core, MOUSE_PHYS_LEFT | MOUSE_PHYS_LEFT_REAR | MOUSE_CORE_DPI_BIT,
                                    0u, 0u, 10u));
    CHECK(core.dpi_index == 2u); /* 800 -> 1600 CPI */
    CHECK(mouse_v2_core_build_report(&core, &rep));
    CHECK(rep.buttons == (MOUSE_PHYS_LEFT | MOUSE_PHYS_LEFT_REAR));

    /* Switch hand mode while buttons are held -> MUST emit all-buttons-up flush first! */
    CHECK(!mouse_v2_core_set_hand_mode(&core, (mouse_hand_mode_t)77));
    CHECK(core.hand_mode == MOUSE_HAND_AMBIDEXTROUS);
    CHECK(mouse_v2_core_set_hand_mode(&core, MOUSE_HAND_LEFT));
    CHECK(mouse_v2_core_has_pending_data(&core));
    CHECK(mouse_v2_core_build_report(&core, &rep));
    CHECK(rep.buttons == 0u && rep.dx == 0 && rep.dy == 0 && rep.wheel == 0);

    /* Next report applies LEFT hand mapping: phys left -> HID btn 2 (bit 1), left-rear suppressed. */
    CHECK(mouse_v2_core_build_report(&core, &rep));
    CHECK(rep.buttons == (1u << 1));

    /* Transport switch USB -> BLE while button held MUST flush all-buttons-up! */
    CHECK(mouse_v2_core_update_transport(&core, MOUSE_WIRELESS_AUTO, ble_only)
          == MOUSE_TRANSPORT_BLE);
    CHECK(mouse_v2_core_build_report(&core, &rep));
    CHECK(rep.buttons == 0u && rep.dx == 0 && rep.dy == 0 && rep.wheel == 0);
    CHECK(mouse_v2_core_build_report(&core, &rep));
    CHECK(rep.buttons == (1u << 1));

    /* Add motion then trigger link loss -> clears stale motion AND flushes buttons up! */
    mouse_v2_core_add_motion(&core, 500, -300, 4);
    CHECK(mouse_v2_core_update_transport(&core, MOUSE_WIRELESS_AUTO, no_links)
          == MOUSE_TRANSPORT_NONE);
    CHECK(core.accum_x == 0 && core.accum_y == 0 && core.accum_wheel == 0);
    CHECK(mouse_v2_core_build_report(&core, &rep));
    CHECK(rep.buttons == 0u && rep.dx == 0 && rep.dy == 0 && rep.wheel == 0);

    /* Reconnecting while button still physically held emits zero flush first. */
    CHECK(mouse_v2_core_update_transport(&core, MOUSE_WIRELESS_AUTO, ble_only)
          == MOUSE_TRANSPORT_BLE);
    CHECK(mouse_v2_core_build_report(&core, &rep));
    CHECK(rep.buttons == 0u && rep.dx == 0 && rep.dy == 0 && rep.wheel == 0);
    CHECK(mouse_v2_core_build_report(&core, &rep));
    CHECK(rep.buttons == (1u << 1));

    /* Release DPI and verify non-press edge doesn't advance DPI. */
    CHECK(!mouse_v2_core_poll_inputs(&core, MOUSE_PHYS_LEFT | MOUSE_PHYS_LEFT_REAR, 0u, 0u, 20u));
    CHECK(core.dpi_index == 2u);
}

static void test_residual_preserving_packer(void)
{
    mouse_v2_core_t core;
    mouse_hid_report_t rep;
    uint8_t wire[MOUSE_CORE_HID_REPORT_SIZE];

    mouse_v2_core_init(&core, 5u, 4u, false);

    /* Large positive & negative motion exceeding 16-bit XY and 8-bit wheel. */
    mouse_v2_core_add_motion(&core, 70000, -70000, 300);

    int32_t sum_x = 0;
    int32_t sum_y = 0;
    int32_t sum_w = 0;
    unsigned frames = 0u;
    while (mouse_v2_core_has_pending_data(&core)) {
        CHECK(mouse_v2_core_build_report(&core, &rep));
        CHECK(rep.dx >= MOUSE_CORE_XY_MIN && rep.dx <= MOUSE_CORE_XY_MAX);
        CHECK(rep.dy >= MOUSE_CORE_XY_MIN && rep.dy <= MOUSE_CORE_XY_MAX);
        CHECK(rep.wheel >= MOUSE_CORE_WHEEL_MIN && rep.wheel <= MOUSE_CORE_WHEEL_MAX);
        sum_x += rep.dx;
        sum_y += rep.dy;
        sum_w += rep.wheel;
        ++frames;
        CHECK(frames < 10u);
    }
    CHECK(sum_x == 70000);
    CHECK(sum_y == -70000);
    CHECK(sum_w == 300);
    CHECK(frames == 3u); /* 300 wheel -> 127 + 127 + 46; 70000 -> 32767 + 32767 + 4466 */

    /* Verify exact little-endian wire packing for signed min/max & buttons. */
    rep.buttons = 0x55u;
    rep.dx = -1000; /* 0xFC18 -> [0x18, 0xFC] */
    rep.dy = 12345; /* 0x3039 -> [0x39, 0x30] */
    rep.wheel = -1; /* 0xFF */
    CHECK(mouse_v2_core_pack_report(&rep, wire) == MOUSE_CORE_HID_REPORT_SIZE);
    CHECK(wire[0] == 0x55u);
    CHECK(wire[1] == 0x18u && wire[2] == 0xFCu);
    CHECK(wire[3] == 0x39u && wire[4] == 0x30u);
    CHECK(wire[5] == 0xFFu);

    /* Extreme INT32 saturation does not wrap signed overflow. */
    mouse_v2_core_add_motion(&core, INT32_MAX, INT32_MIN, INT32_MAX);
    mouse_v2_core_add_motion(&core, 1000, -1000, 1000);
    CHECK(core.accum_x == MOUSE_CORE_RESIDUAL_MAX);
    CHECK(core.accum_y == MOUSE_CORE_RESIDUAL_MIN);
    CHECK(core.accum_wheel == MOUSE_CORE_RESIDUAL_MAX);

    /* NULL argument guards. */
    mouse_debounce_init(NULL, 5u, 0u);
    CHECK(mouse_debounce_update(NULL, 0xffu, 0u) == 0u);
    mouse_encoder_init(NULL, 0u, 0u, 4u, false);
    CHECK(mouse_encoder_update(NULL, 1u, 0u) == 0);
    mouse_v2_core_init(NULL, 5u, 4u, false);
    mouse_v2_core_add_motion(NULL, 1, 1, 1);
    CHECK(!mouse_v2_core_set_hand_mode(NULL, MOUSE_HAND_LEFT));
    CHECK(mouse_v2_core_update_transport(NULL, MOUSE_WIRELESS_AUTO,
          (mouse_links_t){true, true, false, false, false}) == MOUSE_TRANSPORT_NONE);
    mouse_v2_core_on_link_loss(NULL);
    CHECK(!mouse_v2_core_poll_inputs(NULL, 0u, 0u, 0u, 0u));
    CHECK(!mouse_v2_core_build_report(NULL, &rep));
    CHECK(!mouse_v2_core_build_report(&core, NULL));
    CHECK(mouse_v2_core_pack_report(NULL, wire) == 0u);
    CHECK(mouse_v2_core_pack_report(&rep, NULL) == 0u);
    CHECK(!mouse_v2_core_has_pending_data(NULL));
}

int main(void)
{
    test_debouncer_eager_and_lockout();
    test_quadrature_encoder();
    test_sw_mode_decoder();
    test_flush_on_hand_mode_transport_and_link_loss();
    test_residual_preserving_packer();
    printf("PASS: %u checks; debounce eager/lockout/wrap; quadrature Gray-code/noise; "
           "SW_MODE; button flush on hand/transport/link-loss; residual XY+wheel packer\n",
           checks);
    return EXIT_SUCCESS;
}
