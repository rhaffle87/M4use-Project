// SPDX-License-Identifier: MIT
#ifndef MOUSE_CORE_H
#define MOUSE_CORE_H
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

enum {
    MOUSE_REPORT_SIZE = 6,
    MOUSE_BOOT_REPORT_SIZE = 3,
    MOUSE_DESCRIPTOR_SIZE = 64,
    MOUSE_DPI_COUNT = 3
};

extern const uint8_t mouse_hid_descriptor[MOUSE_DESCRIPTOR_SIZE];
extern const uint16_t mouse_dpi_values[MOUSE_DPI_COUNT];

typedef struct {
    bool pressed;
    bool locked;
    uint32_t edge_ms;
} mouse_debounce;
// Caller supplies monotonic modulo-2^32 milliseconds; lock_ms must be <2^31.
bool mouse_debounce_update(mouse_debounce *d, bool raw_pressed, uint32_t now_ms, uint32_t lock_ms);

typedef struct {
    uint8_t previous;
    uint8_t transitions;
    int8_t partial;
    int8_t direction;
} mouse_encoder;
bool mouse_encoder_init(mouse_encoder *e, uint8_t ab, uint8_t transitions, int8_t direction);
int8_t mouse_encoder_update(mouse_encoder *e, uint8_t ab);

uint8_t mouse_dpi_next(uint8_t current);
bool mouse_cpi_register(uint16_t cpi, uint8_t *value);

void mouse_transform_axes(int16_t raw_dx, int16_t raw_dy, int8_t sign_x, int8_t sign_y,
                          bool swap_xy, int32_t *out_dx, int32_t *out_dy);

typedef struct {
    int32_t x;
    int32_t y;
    int32_t wheel;
    uint8_t buttons;
    uint8_t sent_buttons;
    bool saturated;
} mouse_pending;

void mouse_accumulate(mouse_pending *p, int32_t x, int32_t y, int32_t wheel);
bool mouse_report_pending(const mouse_pending *p);
bool mouse_boot_report_pending(const mouse_pending *p);
bool mouse_report_pending_mode(const mouse_pending *p, bool boot_protocol);
void mouse_report_prepare(const mouse_pending *p, uint8_t out[MOUSE_REPORT_SIZE]);
void mouse_boot_report_prepare(const mouse_pending *p, uint8_t out[MOUSE_BOOT_REPORT_SIZE]);
// Commit only after USB accepted a COPY of this report. New input may arrive in between.
void mouse_report_commit(mouse_pending *p, const uint8_t sent[MOUSE_REPORT_SIZE]);
void mouse_boot_report_commit(mouse_pending *p, const uint8_t sent[MOUSE_BOOT_REPORT_SIZE]);

typedef enum {
    MOUSE_LED_IDLE = 0,
    MOUSE_LED_WAIT_SROM = 1,
    MOUSE_LED_FAULT = 2,
    MOUSE_LED_READY = 3
} mouse_led_mode;

typedef struct {
    uint32_t phase_ms;
    uint8_t burst_remaining;
    uint8_t last_mode;
    bool on;
} mouse_led;

void mouse_led_trigger_dpi(mouse_led *led, uint8_t dpi_index, uint32_t now_ms);
bool mouse_led_update(mouse_led *led, mouse_led_mode mode, uint32_t now_ms);
#endif
