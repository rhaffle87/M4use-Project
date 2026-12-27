// SPDX-License-Identifier: MIT
#include "pmw3360.h"
#include "board_pins.h"
#include "hardware/spi.h"
#include "pico/stdlib.h"

static void chip_select(void *context, bool high) {
    (void)context;
    gpio_put(PIN_PMW_NCS, high);
}

static void reset_pin(void *context, bool high) {
    (void)context;
    gpio_put(PIN_PMW_NRESET, high);
}

static void delay(void *context, uint32_t us) {
    (void)context;
    busy_wait_us_32(us);
}

static uint64_t clock_us(void *context) {
    (void)context;
    return time_us_64();
}

static bool transfer(void *context, uint8_t tx, uint8_t *rx) {
    (void)context;
    return spi_write_read_blocking(spi0, &tx, rx, 1) == 1;
}

bool pmw_pico_init(pmw_device *d) {
    gpio_init(PIN_PMW_NCS);
    gpio_put(PIN_PMW_NCS, true);
    gpio_set_dir(PIN_PMW_NCS, GPIO_OUT);
    gpio_init(PIN_PMW_NRESET);
    gpio_put(PIN_PMW_NRESET, true);
    gpio_set_dir(PIN_PMW_NRESET, GPIO_OUT);
    gpio_init(PIN_PMW_MOTION);
    gpio_set_dir(PIN_PMW_MOTION, GPIO_IN);
    gpio_pull_up(PIN_PMW_MOTION);

    // Strictly <= 2.0 MHz SPI Mode 3 (CPOL=1, CPHA=1), 8-bit, MSB-first.
    uint32_t actual_hz = spi_init(spi0, 1000000u);
    spi_set_format(spi0, 8, SPI_CPOL_1, SPI_CPHA_1, SPI_MSB_FIRST);
    gpio_set_function(PIN_PMW_MISO, GPIO_FUNC_SPI);
    gpio_set_function(PIN_PMW_SCLK, GPIO_FUNC_SPI);
    gpio_set_function(PIN_PMW_MOSI, GPIO_FUNC_SPI);

    pmw_init(d, (pmw_bus){
        .cs = chip_select,
        .reset = reset_pin,
        .delay_us = delay,
        .now_us = clock_us,
        .byte = transfer
    }, true);

    if (actual_hz == 0u || actual_hz > 2000000u) {
        d->state = PMW_IO_ERROR;
        d->enabled = false;
        return false;
    }
    return true;
}
