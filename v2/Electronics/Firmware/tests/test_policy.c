/*
 * SPDX-License-Identifier: MIT
 * Copyright (c) 2026 Rafli Alif Ihza Hartono (rhaffle87) and M4use-Project contributors.
 */
#include "mouse_policy.h"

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

static void test_dpi(void)
{
    const uint16_t expected[] = {400u, 800u, 1600u, 3200u, 6400u};
    uint8_t index = MOUSE_DPI_DEFAULT_INDEX;

    CHECK(mouse_policy_dpi(index) == 800u);
    for (unsigned i = 0; i < 256u; ++i) {
        if (i < 5u) {
            CHECK(mouse_policy_dpi((uint8_t)i) == expected[i]);
            CHECK(mouse_policy_next_dpi_index((uint8_t)i) == (i + 1u) % 5u);
        } else {
            CHECK(mouse_policy_dpi((uint8_t)i) == 800u);
            CHECK(mouse_policy_next_dpi_index((uint8_t)i) == 1u);
        }
    }
    for (unsigned i = 0; i < 5u; ++i) {
        CHECK(mouse_policy_dpi(index) == expected[(i + 1u) % 5u]);
        index = mouse_policy_next_dpi_index(index);
    }
    CHECK(index == MOUSE_DPI_DEFAULT_INDEX);
}

static void test_hand_modes(void)
{
    const mouse_hand_mode_t modes[] = {
        MOUSE_HAND_AMBIDEXTROUS, MOUSE_HAND_RIGHT, MOUSE_HAND_LEFT
    };
    /* Rows map physical bit position to a HID button usage; 0 = suppressed. */
    const unsigned usage[3][7] = {
        {1u, 2u, 3u, 4u, 5u, 6u, 7u},
        {1u, 2u, 3u, 4u, 5u, 0u, 0u},
        {2u, 1u, 3u, 0u, 0u, 4u, 5u}
    };

    CHECK(MOUSE_HAND_DEFAULT == MOUSE_HAND_AMBIDEXTROUS);
    for (unsigned mode = 0; mode < 3u; ++mode) {
        for (unsigned mask = 0; mask < 256u; ++mask) {
            unsigned expected = 0u;
            for (unsigned bit = 0; bit < 7u; ++bit) {
                if ((mask & (1u << bit)) != 0u && usage[mode][bit] != 0u) {
                    expected |= 1u << (usage[mode][bit] - 1u);
                }
            }
            CHECK(mouse_policy_map_buttons(modes[mode], (uint8_t)mask) == expected);
        }
    }
    for (unsigned mask = 0; mask < 256u; ++mask) {
        CHECK(mouse_policy_map_buttons((mouse_hand_mode_t)99, (uint8_t)mask) == 0u);
    }
    CHECK(mouse_policy_map_buttons((mouse_hand_mode_t)-1, 0x7fu) == 0u);
}

static void test_transports(void)
{
    const mouse_wireless_preference_t preferences[] = {
        MOUSE_WIRELESS_AUTO, MOUSE_WIRELESS_RF, MOUSE_WIRELESS_BLE,
        (mouse_wireless_preference_t)99
    };

    CHECK(MOUSE_WIRELESS_DEFAULT == MOUSE_WIRELESS_AUTO);
    for (unsigned preference = 0; preference < 4u; ++preference) {
        for (unsigned state = 0; state < 32u; ++state) {
            const mouse_links_t links = {
                (state & 1u) != 0u,
                (state & 2u) != 0u,
                (state & 4u) != 0u,
                (state & 8u) != 0u,
                (state & 16u) != 0u
            };
            mouse_transport_t expected = MOUSE_TRANSPORT_NONE;

            /* Independent truth-table oracle, including inconsistent USB flags. */
            if ((state & 7u) == 3u) {
                expected = MOUSE_TRANSPORT_USB;
            } else if ((preference == 0u || preference == 1u) && (state & 8u) != 0u) {
                expected = MOUSE_TRANSPORT_RF;
            } else if ((preference == 0u || preference == 2u) && (state & 16u) != 0u) {
                expected = MOUSE_TRANSPORT_BLE;
            }
            CHECK(mouse_policy_select_transport(preferences[preference], links) == expected);
        }
    }
    const mouse_links_t radio_only = {false, false, false, true, true};
    CHECK(mouse_policy_select_transport((mouse_wireless_preference_t)-1, radio_only)
        == MOUSE_TRANSPORT_NONE);
}

int main(void)
{
    test_dpi();
    test_hand_modes();
    test_transports();
    printf("PASS: %u checks; DPI indices 0..255 and full cycle; "
        "3 hand modes x 256 masks; 3 preferences x 32 link states; invalid enums\n", checks);
    return EXIT_SUCCESS;
}
