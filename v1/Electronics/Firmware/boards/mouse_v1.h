// SPDX-License-Identifier: MIT
// Custom RP2040 board; no Pico UART, SMPS, VBUS, ADC or GPIO25 assumptions.
// pico_cmake_set PICO_PLATFORM=rp2040
#ifndef MOUSE_V1_BOARD_H
#define MOUSE_V1_BOARD_H
#define XOSC_HZ 12000000
#define SYS_CLK_HZ 120000000
#define PLL_SYS_VCO_FREQ_HZ 1200000000
#define PLL_SYS_POSTDIV1 5
#define PLL_SYS_POSTDIV2 2
#define PICO_FLASH_SIZE_BYTES (2 * 1024 * 1024)
// Conservative 03h single-lane reads; W25Q16JV supports this standard opcode.
#define PICO_BOOT_STAGE2_CHOOSE_GENERIC_03H 1
#define PICO_FLASH_SPI_CLKDIV 4
#define PICO_RP2040_B0_SUPPORTED 1
#endif
