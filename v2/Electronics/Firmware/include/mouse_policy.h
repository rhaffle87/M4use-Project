/*
 * SPDX-License-Identifier: MIT
 * Copyright (c) 2026 Rafli Alif Ihza Hartono (rhaffle87) and M4use-Project contributors.
 *
 * Portable V2 mouse policy library: DPI steps, bilateral 7-button mapping,
 * and tri-mode transport selection (USB > RF/BLE per preference).
 */
#ifndef V2_MOUSE_POLICY_H
#define V2_MOUSE_POLICY_H

#include <stdbool.h>
#include <stdint.h>

#define MOUSE_DPI_STEP_COUNT 5u
#define MOUSE_DPI_DEFAULT_INDEX 1u

typedef enum {
    MOUSE_HAND_AMBIDEXTROUS,
    MOUSE_HAND_RIGHT,
    MOUSE_HAND_LEFT
} mouse_hand_mode_t;

typedef enum {
    MOUSE_WIRELESS_AUTO,
    MOUSE_WIRELESS_RF,
    MOUSE_WIRELESS_BLE
} mouse_wireless_preference_t;

#define MOUSE_HAND_DEFAULT MOUSE_HAND_AMBIDEXTROUS
#define MOUSE_WIRELESS_DEFAULT MOUSE_WIRELESS_AUTO

typedef enum {
    MOUSE_PHYS_LEFT = 1u << 0,
    MOUSE_PHYS_RIGHT = 1u << 1,
    MOUSE_PHYS_MIDDLE = 1u << 2,
    MOUSE_PHYS_LEFT_REAR = 1u << 3,
    MOUSE_PHYS_LEFT_FRONT = 1u << 4,
    MOUSE_PHYS_RIGHT_REAR = 1u << 5,
    MOUSE_PHYS_RIGHT_FRONT = 1u << 6
} mouse_physical_button_t;

typedef enum {
    MOUSE_TRANSPORT_NONE,
    MOUSE_TRANSPORT_USB,
    MOUSE_TRANSPORT_RF,
    MOUSE_TRANSPORT_BLE
} mouse_transport_t;

typedef struct {
    bool usb_present;
    bool usb_configured;
    bool usb_suspended;
    bool rf_ready;
    bool ble_ready;
} mouse_links_t;

/* Invalid indices return the 800 CPI default, never a sensor register value. */
uint16_t mouse_policy_dpi(uint8_t index);
uint8_t mouse_policy_next_dpi_index(uint8_t index);

/* Returns HID usages 1..7 in bits 0..6; unknown bits ignored, bad mode -> 0. */
uint8_t mouse_policy_map_buttons(mouse_hand_mode_t mode, uint8_t pressed);

/* Pure routing decision, NOT USB current permission or a radio stack switch.
 * Ready USB always wins. Unknown preference disables wireless fallback. */
mouse_transport_t mouse_policy_select_transport(
    mouse_wireless_preference_t preference, mouse_links_t links);

#endif
