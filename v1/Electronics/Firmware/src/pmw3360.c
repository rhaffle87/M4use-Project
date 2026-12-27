// SPDX-License-Identifier: MIT
#include "pmw3360.h"
#include "mouse_core.h"
#include <stddef.h>

void pmw_init(pmw_device *d, pmw_bus bus, bool circuit_reviewed) {
    bool valid = bus.cs != NULL && bus.reset != NULL && bus.delay_us != NULL &&
                 bus.now_us != NULL && bus.byte != NULL;
    *d = (pmw_device){
        .bus = bus,
        .enabled = valid && circuit_reviewed,
        .state = !circuit_reviewed ? PMW_DISABLED : (valid ? PMW_COLD : PMW_IO_ERROR)
    };
}

// Single-owner task API, not ISR-safe. busy rejects recursive callback access.
static bool begin(pmw_device *d) {
    if (!d->enabled || d->busy || d->state == PMW_IO_ERROR) return false;
    d->busy = true;
    d->bus.delay_us(d->bus.context, d->gap_us);
    d->bus.cs(d->bus.context, false);
    d->bus.delay_us(d->bus.context, 1);
    return true;
}

static bool finish(pmw_device *d, bool ok, bool write) {
    // PixArt PMW3360 v1.30 p16: tSCLK-NCS write hold minimum is 35 us.
    d->bus.delay_us(d->bus.context, write ? 35u : 1u);
    d->bus.cs(d->bus.context, true);
    // Full post-CS gaps deliberately exceed last-clock-referenced minima.
    d->gap_us = (uint16_t)((write || !ok) ? 180u : 20u);
    if (!ok) d->state = PMW_IO_ERROR;
    d->busy = false;
    return ok;
}

static bool raw_write(pmw_device *d, uint8_t address, uint8_t value) {
    if (address > 0x7F || !begin(d)) return false;
    uint8_t ignored = 0;
    bool ok = d->bus.byte(d->bus.context, (uint8_t)(address | 0x80u), &ignored);
    if (ok) ok = d->bus.byte(d->bus.context, value, &ignored);
    return finish(d, ok, true);
}

bool pmw_read(pmw_device *d, uint8_t address, uint8_t *value) {
    if (address > 0x7F || address == PMW_REG_MOTION_BURST ||
        address == PMW_REG_SROM_LOAD_BURST || value == NULL || !begin(d)) {
        return false;
    }
    uint8_t ignored = 0;
    uint8_t data = 0;
    bool ok = d->bus.byte(d->bus.context, address, &ignored);
    if (ok) {
        d->bus.delay_us(d->bus.context, 160);
        ok = d->bus.byte(d->bus.context, 0, &data);
    }
    ok = finish(d, ok, false);
    if (ok) *value = data;
    return ok;
}

bool pmw_write(pmw_device *d, uint8_t address, uint8_t value) {
    // Reject raw SROM or motion-burst arming via generic register writes.
    if (address == PMW_REG_SROM_ENABLE || address == PMW_REG_SROM_LOAD_BURST ||
        address == PMW_REG_MOTION_BURST) {
        return false;
    }
    return raw_write(d, address, value);
}

pmw_state pmw_probe_step(pmw_device *d) {
    switch (d->state) {
    case PMW_COLD:
        d->bus.cs(d->bus.context, true);
        d->bus.reset(d->bus.context, false);
        d->since_us = d->bus.now_us(d->bus.context);
        d->state = PMW_RESET_LOW;
        break;
    case PMW_RESET_LOW:
        if (d->bus.now_us(d->bus.context) - d->since_us >= 1000u) {
            d->bus.reset(d->bus.context, true);
            d->since_us = d->bus.now_us(d->bus.context);
            d->state = PMW_RESET_SETTLE;
        }
        break;
    case PMW_RESET_SETTLE:
        if (d->bus.now_us(d->bus.context) - d->since_us >= 50000u) {
            d->bus.cs(d->bus.context, false);
            d->bus.delay_us(d->bus.context, 40);
            d->bus.cs(d->bus.context, true);
            d->bus.delay_us(d->bus.context, 40);
            if (pmw_write(d, PMW_REG_POWER_UP_RESET, 0x5A)) {
                d->since_us = d->bus.now_us(d->bus.context);
                d->state = PMW_POWER_SETTLE;
            }
        }
        break;
    case PMW_POWER_SETTLE:
        if (d->bus.now_us(d->bus.context) - d->since_us >= 50000u) {
            uint8_t ignored = 0;
            for (uint8_t address = 2; address <= 6; ++address) {
                if (!pmw_read(d, address, &ignored)) return d->state;
            }
            if (!pmw_read(d, PMW_REG_PRODUCT_ID, &d->product_id) ||
                !pmw_read(d, PMW_REG_INVERSE_PRODUCT_ID, &d->inverse_id)) {
                return d->state;
            }
            d->state = (d->product_id == PMW_EXPECTED_PRODUCT_ID &&
                        d->inverse_id == PMW_EXPECTED_INVERSE_ID)
                           ? PMW_NEEDS_AUTHORIZED_SROM
                           : PMW_ID_MISMATCH;
        }
        break;
    default:
        break;
    }
    return d->state;
}

uint16_t pmw_srom_checksum(const uint8_t *data, size_t length) {
    uint16_t crc = 0xFFFFu;
    if (data == NULL) return crc;
    for (size_t i = 0; i < length; ++i) {
        crc = (uint16_t)(crc ^ (uint16_t)((uint16_t)data[i] << 8));
        for (unsigned bit = 0; bit < 8u; ++bit) {
            if ((crc & 0x8000u) != 0u) {
                crc = (uint16_t)((uint16_t)(crc << 1) ^ 0x1021u);
            } else {
                crc = (uint16_t)(crc << 1);
            }
        }
    }
    return crc;
}

bool pmw_upload_srom(pmw_device *d, const pmw_srom_image *srom) {
    if (d == NULL || srom == NULL || srom->data == NULL ||
        srom->length == 0u || srom->length > PMW_SROM_MAX_BYTES) {
        return false;
    }
    if (!d->enabled || d->busy || d->state != PMW_NEEDS_AUTHORIZED_SROM) {
        return false;
    }
    if (srom->verify_checksum &&
        pmw_srom_checksum(srom->data, srom->length) != srom->expected_checksum) {
        d->state = PMW_SROM_FAILED;
        return false;
    }

    // Disable rest mode before SROM download.
    if (!raw_write(d, PMW_REG_CONFIG2, 0x00u)) return false;
    if (!raw_write(d, PMW_REG_SROM_ENABLE, 0x1Du)) return false;
    d->bus.delay_us(d->bus.context, 10000u);
    if (!raw_write(d, PMW_REG_SROM_ENABLE, 0x18u)) return false;

    if (!begin(d)) return false;
    uint8_t ignored = 0;
    bool ok = d->bus.byte(d->bus.context, (uint8_t)(PMW_REG_SROM_LOAD_BURST | 0x80u), &ignored);
    if (ok) {
        d->bus.delay_us(d->bus.context, 15u);
        for (size_t i = 0; i < srom->length; ++i) {
            ok = d->bus.byte(d->bus.context, srom->data[i], &ignored);
            if (!ok) break;
            d->bus.delay_us(d->bus.context, 15u);
        }
    }
    d->bus.delay_us(d->bus.context, 1u);
    d->bus.cs(d->bus.context, true);
    d->gap_us = 180u;
    d->busy = false;
    if (!ok) {
        d->state = PMW_IO_ERROR;
        return false;
    }
    // Wait for SROM initialization before reading SROM_ID (0x2A).
    d->bus.delay_us(d->bus.context, 200u);

    uint8_t srom_id = 0;
    if (!pmw_read(d, PMW_REG_SROM_ID, &srom_id)) return false;
    d->srom_id = srom_id;
    if (srom_id == 0u || (srom->expected_id != 0u && srom_id != srom->expected_id)) {
        d->state = PMW_SROM_FAILED;
        return false;
    }

    // Clear rest-mode bits (wired mode) and arm Motion_Burst.
    if (!raw_write(d, PMW_REG_CONFIG2, 0x00u)) return false;
    if (!raw_write(d, PMW_REG_MOTION_BURST, 0x00u)) return false;
    d->state = PMW_READY;
    return true;
}

bool pmw_set_cpi(pmw_device *d, uint16_t cpi) {
    uint8_t reg = 0;
    if (d == NULL || d->state != PMW_READY || !mouse_cpi_register(cpi, &reg)) {
        return false;
    }
    return raw_write(d, PMW_REG_CONFIG1, reg);
}

bool pmw_set_lod(pmw_device *d, uint8_t lift_config) {
    if (d == NULL || d->state != PMW_READY || (lift_config != 0x02u && lift_config != 0x03u)) {
        return false;
    }
    return raw_write(d, PMW_REG_LIFT_CONFIG, lift_config);
}

static int16_t decode_le_i16(uint8_t lo, uint8_t hi) {
    uint32_t u = (uint32_t)lo | ((uint32_t)hi << 8);
    int32_t s = u >= 32768u ? (int32_t)u - 65536 : (int32_t)u;
    return (int16_t)s;
}

bool pmw_motion_burst(pmw_device *d, pmw_motion_sample *sample) {
    if (d == NULL || sample == NULL || d->state != PMW_READY || !begin(d)) {
        return false;
    }
    uint8_t ignored = 0;
    uint8_t raw[PMW_BURST_BYTES] = {0};
    bool ok = d->bus.byte(d->bus.context, PMW_REG_MOTION_BURST, &ignored);
    if (ok) {
        // PixArt PMW3360 t_SRAD_MOTBR minimum is 35 us.
        d->bus.delay_us(d->bus.context, 35u);
        for (size_t i = 0; i < PMW_BURST_BYTES; ++i) {
            ok = d->bus.byte(d->bus.context, 0u, &raw[i]);
            if (!ok) break;
        }
    }
    ok = finish(d, ok, false);
    if (!ok) return false;

    for (size_t i = 0; i < PMW_BURST_BYTES; ++i) sample->raw[i] = raw[i];
    sample->motion = raw[0];
    sample->observation = raw[1];
    sample->dx = decode_le_i16(raw[2], raw[3]);
    sample->dy = decode_le_i16(raw[4], raw[5]);
    sample->squal = raw[6];
    sample->raw_sum = raw[7];
    sample->raw_max = raw[8];
    sample->raw_min = raw[9];
    sample->shutter = (uint16_t)(((uint16_t)raw[10] << 8) | raw[11]);
    return true;
}
