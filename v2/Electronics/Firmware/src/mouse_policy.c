/*
 * SPDX-License-Identifier: MIT
 * Copyright (c) 2026 Rafli Alif Ihza Hartono (rhaffle87) and M4use-Project contributors.
 */
#include "mouse_policy.h"

static const uint16_t dpi_steps[MOUSE_DPI_STEP_COUNT] = {
    400u, 800u, 1600u, 3200u, 6400u
};

uint16_t mouse_policy_dpi(uint8_t index)
{
    if (index >= MOUSE_DPI_STEP_COUNT) {
        index = MOUSE_DPI_DEFAULT_INDEX;
    }
    return dpi_steps[index];
}

uint8_t mouse_policy_next_dpi_index(uint8_t index)
{
    if (index >= MOUSE_DPI_STEP_COUNT) {
        return MOUSE_DPI_DEFAULT_INDEX;
    }
    return (uint8_t)((index + 1u) % MOUSE_DPI_STEP_COUNT);
}

uint8_t mouse_policy_map_buttons(mouse_hand_mode_t mode, uint8_t pressed)
{
    switch (mode) {
    case MOUSE_HAND_AMBIDEXTROUS:
        return (uint8_t)(pressed & 0x7fu);
    case MOUSE_HAND_RIGHT:
        return (uint8_t)(pressed & 0x1fu);
    case MOUSE_HAND_LEFT:
        return (uint8_t)((pressed & MOUSE_PHYS_MIDDLE)
            | ((pressed & MOUSE_PHYS_LEFT) << 1)
            | ((pressed & MOUSE_PHYS_RIGHT) >> 1)
            | ((pressed & (MOUSE_PHYS_RIGHT_REAR | MOUSE_PHYS_RIGHT_FRONT)) >> 2));
    default:
        return 0u;
    }
}

mouse_transport_t mouse_policy_select_transport(
    mouse_wireless_preference_t preference, mouse_links_t links)
{
    if (links.usb_present && links.usb_configured && !links.usb_suspended) {
        return MOUSE_TRANSPORT_USB;
    }
    switch (preference) {
    case MOUSE_WIRELESS_AUTO:
        if (links.rf_ready) {
            return MOUSE_TRANSPORT_RF;
        }
        return links.ble_ready ? MOUSE_TRANSPORT_BLE : MOUSE_TRANSPORT_NONE;
    case MOUSE_WIRELESS_RF:
        return links.rf_ready ? MOUSE_TRANSPORT_RF : MOUSE_TRANSPORT_NONE;
    case MOUSE_WIRELESS_BLE:
        return links.ble_ready ? MOUSE_TRANSPORT_BLE : MOUSE_TRANSPORT_NONE;
    default:
        return MOUSE_TRANSPORT_NONE;
    }
}
