// SPDX-License-Identifier: MIT
#ifndef MOUSE_PMW3360_H
#define MOUSE_PMW3360_H
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

enum {
    PMW_REG_PRODUCT_ID = 0x00,
    PMW_REG_MOTION = 0x02,
    PMW_REG_CONFIG1 = 0x0F,
    PMW_REG_CONFIG2 = 0x10,
    PMW_REG_SROM_ENABLE = 0x13,
    PMW_REG_OBSERVATION = 0x24,
    PMW_REG_SROM_ID = 0x2A,
    PMW_REG_POWER_UP_RESET = 0x3A,
    PMW_REG_INVERSE_PRODUCT_ID = 0x3F,
    PMW_REG_MOTION_BURST = 0x50,
    PMW_REG_SROM_LOAD_BURST = 0x62,
    PMW_REG_LIFT_CONFIG = 0x63,
    PMW_EXPECTED_PRODUCT_ID = 0x42,
    PMW_EXPECTED_INVERSE_ID = 0xBD,
    PMW_BURST_BYTES = 12,
    PMW_SROM_MAX_BYTES = 4094
};

typedef struct {
    void *context;
    void (*cs)(void *context, bool high);
    void (*reset)(void *context, bool high);
    void (*delay_us)(void *context, uint32_t us);
    uint64_t (*now_us)(void *context);
    bool (*byte)(void *context, uint8_t tx, uint8_t *rx);
} pmw_bus;

typedef enum {
    PMW_DISABLED,
    PMW_COLD,
    PMW_RESET_LOW,
    PMW_RESET_SETTLE,
    PMW_POWER_SETTLE,
    PMW_NEEDS_AUTHORIZED_SROM,
    PMW_READY,
    PMW_ID_MISMATCH,
    PMW_SROM_FAILED,
    PMW_IO_ERROR
} pmw_state;

typedef struct {
    const uint8_t *data;
    size_t length;
    uint8_t expected_id;       // 0 accepts any non-zero SROM_ID (0x2A)
    uint16_t expected_checksum;
    bool verify_checksum;
} pmw_srom_image;

typedef struct {
    uint8_t motion;
    uint8_t observation;
    int16_t dx;
    int16_t dy;
    uint8_t squal;
    uint8_t raw_sum;
    uint8_t raw_max;
    uint8_t raw_min;
    uint16_t shutter;
    uint8_t raw[PMW_BURST_BYTES];
} pmw_motion_sample;

typedef struct {
    pmw_bus bus;
    pmw_state state;
    uint64_t since_us;
    uint16_t gap_us;
    uint8_t product_id;
    uint8_t inverse_id;
    uint8_t srom_id;
    bool busy;
    bool enabled;
} pmw_device;

// Approval is a caller gate, not a device test. Without an external SROM image,
// pmw_probe_step() stops safely at PMW_NEEDS_AUTHORIZED_SROM.
void pmw_init(pmw_device *d, pmw_bus bus, bool circuit_reviewed);
bool pmw_read(pmw_device *d, uint8_t address, uint8_t *value);
bool pmw_write(pmw_device *d, uint8_t address, uint8_t value);
pmw_state pmw_probe_step(pmw_device *d);

// CRC-16-CCITT (poly 0x1021, init 0xFFFF) for optional SROM integrity verification.
uint16_t pmw_srom_checksum(const uint8_t *data, size_t length);
// External SROM hook: no proprietary PixArt binary is committed to this repository.
bool pmw_upload_srom(pmw_device *d, const pmw_srom_image *srom);
bool pmw_set_cpi(pmw_device *d, uint16_t cpi);
bool pmw_set_lod(pmw_device *d, uint8_t lift_config);
bool pmw_motion_burst(pmw_device *d, pmw_motion_sample *sample);

bool pmw_pico_init(pmw_device *d);
#endif
