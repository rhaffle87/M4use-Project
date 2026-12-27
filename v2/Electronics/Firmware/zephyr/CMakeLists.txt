# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Rafli Alif Ihza Hartono (rhaffle87) and M4use-Project contributors.
#
# Zephyr / nRF Connect SDK integration stub referencing the portable C11 core.
# NOTE: NCS / `west` / `arm-none-eabi-gcc` are NOT installed locally.
#       Host verification uses ../CMakeLists.txt instead.

cmake_minimum_required(VERSION 3.20.0)

set(DTC_OVERLAY_FILE "${CMAKE_CURRENT_SOURCE_DIR}/boards/mouse_v2_nrf52840.overlay")
find_package(Zephyr REQUIRED HINTS $ENV{ZEPHYR_BASE})
project(mouse_v2_zephyr_app LANGUAGES C)

target_include_directories(app PRIVATE "${CMAKE_CURRENT_SOURCE_DIR}/../include")
target_sources(app PRIVATE
    "${CMAKE_CURRENT_SOURCE_DIR}/../src/mouse_policy.c"
    "${CMAKE_CURRENT_SOURCE_DIR}/../src/mouse_v2_core.c"
    "${CMAKE_CURRENT_SOURCE_DIR}/../src/lp5018_ctrl.c"
    "${CMAKE_CURRENT_SOURCE_DIR}/../src/power_mgr.c"
)
# Application entry point (main.c with USB HID / BLE HIDS / ESB PTX /
# hardware I2C, SPI, SAADC, and authorized optical sensor bring-up) is NOT
# yet implemented and awaits NCS v3.2.0 installation + physical PCB spin.
