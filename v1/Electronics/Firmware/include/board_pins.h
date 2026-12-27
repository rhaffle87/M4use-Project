// SPDX-License-Identifier: MIT
#ifndef MOUSE_BOARD_PINS_H
#define MOUSE_BOARD_PINS_H
// U1 package pins and net endpoints cross-checked against pin_mapping.md and KiCad XML.
enum {
    PIN_PMW_MISO = 0,
    PIN_PMW_NCS = 1,
    PIN_PMW_SCLK = 2,
    PIN_PMW_MOSI = 3,
    PIN_PMW_MOTION = 4,
    PIN_PMW_NRESET = 5,
    PIN_BTN_LEFT = 6,
    PIN_BTN_RIGHT = 7,
    PIN_BTN_MIDDLE = 8,
    PIN_BTN_BACK = 9,
    PIN_BTN_FORWARD = 10,
    PIN_BTN_DPI = 11,
    PIN_ENC_A = 12,
    PIN_ENC_B = 13,
    PIN_LED_STATUS = 14
};
#endif
