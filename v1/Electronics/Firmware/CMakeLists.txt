# SPDX-License-Identifier: MIT
cmake_minimum_required(VERSION 3.20)
option(MOUSE_HOST_TESTS "Build portable logic tests, not RP2040 firmware" OFF)
if(NOT MOUSE_HOST_TESTS)
    if(NOT PICO_SDK_PATH AND DEFINED ENV{PICO_SDK_PATH})
        set(PICO_SDK_PATH "$ENV{PICO_SDK_PATH}")
    endif()
    if(NOT EXISTS "${PICO_SDK_PATH}/pico_sdk_init.cmake")
        message(FATAL_ERROR "Set PICO_SDK_PATH to Pico SDK 2.1.1")
    endif()
    set(PICO_BOARD mouse_v1)
    set(PICO_BOARD_HEADER_DIRS "${CMAKE_CURRENT_LIST_DIR}/boards")
    include("${PICO_SDK_PATH}/external/pico_sdk_import.cmake")
endif()

project(mouse_v1_firmware C CXX ASM)
set(CMAKE_C_STANDARD 11)
set(CMAKE_C_STANDARD_REQUIRED ON)
set(CMAKE_C_EXTENSIONS OFF)
set(CMAKE_EXPORT_COMPILE_COMMANDS ON)

add_library(mouse_logic STATIC src/mouse_core.c src/pmw3360.c)
target_include_directories(mouse_logic PUBLIC include)
target_compile_options(mouse_logic PRIVATE -Wall -Wextra -Werror -Wpedantic -Wconversion -Wshadow)

if(MOUSE_HOST_TESTS)
    enable_testing()
    add_executable(mouse_tests tests/test_logic.c)
    target_link_libraries(mouse_tests PRIVATE mouse_logic)
    target_compile_options(mouse_tests PRIVATE -Wall -Wextra -Werror -Wpedantic -Wconversion -Wshadow)
    add_test(NAME portable_logic COMMAND mouse_tests)
else()
    option(MOUSE_DEVELOPMENT_USB_IDS "Acknowledge unassigned TinyUSB example IDs; NEVER distribute" OFF)
    set(MOUSE_USB_VID "" CACHE STRING "Authorized VID, e.g. 0x1234")
    set(MOUSE_USB_PID "" CACHE STRING "Authorized PID")
    if(MOUSE_DEVELOPMENT_USB_IDS AND MOUSE_USB_VID STREQUAL "" AND MOUSE_USB_PID STREQUAL "")
        set(MOUSE_USB_VID 0xCAFE)
        set(MOUSE_USB_PID 0x4000)
        message(WARNING "Using unassigned TinyUSB example IDs 0xCAFE:0x4000. Not production identities.")
    endif()
    foreach(id MOUSE_USB_VID MOUSE_USB_PID)
        if(NOT "${${id}}" MATCHES "^0x[0-9A-Fa-f][0-9A-Fa-f][0-9A-Fa-f][0-9A-Fa-f]$")
            message(FATAL_ERROR "Supply ${id} as four hex digits or acknowledge MOUSE_DEVELOPMENT_USB_IDS")
        endif()
        if(${${id}} EQUAL 0 OR ${${id}} EQUAL 65535)
            message(FATAL_ERROR "${id} is reserved/invalid")
        endif()
    endforeach()

    option(MOUSE_ENABLE_PMW_PROBE "Enable PMW3360 SPI initialization/probe on GPIO0..5" OFF)
    option(MOUSE_SENSOR_CIRCUIT_REVIEWED "User attests sensor circuit has been reviewed before probe" OFF)
    if(MOUSE_ENABLE_PMW_PROBE AND NOT MOUSE_SENSOR_CIRCUIT_REVIEWED)
        message(FATAL_ERROR "Sensor probe requires MOUSE_SENSOR_CIRCUIT_REVIEWED; this is not an approval")
    endif()

    set(MOUSE_EXTERNAL_SROM_HEADER "" CACHE FILEPATH
        "Optional path to user-supplied authorized PMW3360 SROM header (NOT committed to repo)")
    set(MOUSE_HAS_EXTERNAL_SROM 0)
    set(MOUSE_SROM_DIR "")
    set(MOUSE_SROM_FILENAME "")
    if(NOT MOUSE_EXTERNAL_SROM_HEADER STREQUAL "")
        if(NOT MOUSE_ENABLE_PMW_PROBE)
            message(FATAL_ERROR "MOUSE_EXTERNAL_SROM_HEADER requires MOUSE_ENABLE_PMW_PROBE=ON")
        endif()
        if(NOT EXISTS "${MOUSE_EXTERNAL_SROM_HEADER}")
            message(FATAL_ERROR "MOUSE_EXTERNAL_SROM_HEADER not found: ${MOUSE_EXTERNAL_SROM_HEADER}")
        endif()
        get_filename_component(MOUSE_SROM_DIR "${MOUSE_EXTERNAL_SROM_HEADER}" DIRECTORY)
        get_filename_component(MOUSE_SROM_FILENAME "${MOUSE_EXTERNAL_SROM_HEADER}" NAME)
        set(MOUSE_HAS_EXTERNAL_SROM 1)
    endif()

    set(MOUSE_WHEEL_TRANSITIONS 4 CACHE STRING "Uncalibrated encoder transitions per detent: 2 or 4")
    set(MOUSE_WHEEL_DIRECTION 1 CACHE STRING "Uncalibrated wheel sign: 1 or -1")
    if(NOT MOUSE_WHEEL_TRANSITIONS MATCHES "^(2|4)$" OR NOT MOUSE_WHEEL_DIRECTION MATCHES "^(-1|1)$")
        message(FATAL_ERROR "Invalid wheel calibration")
    endif()

    set(MOUSE_AXIS_SIGN_X 1 CACHE STRING "Sensor-to-HID X axis sign: 1 or -1")
    set(MOUSE_AXIS_SIGN_Y -1 CACHE STRING "Sensor-to-HID Y axis sign: 1 or -1 (HID +Y is down)")
    option(MOUSE_AXIS_SWAP_XY "Swap sensor X and Y axes before sign application" OFF)
    if(NOT MOUSE_AXIS_SIGN_X MATCHES "^(-1|1)$" OR NOT MOUSE_AXIS_SIGN_Y MATCHES "^(-1|1)$")
        message(FATAL_ERROR "Invalid axis sign")
    endif()

    set(MOUSE_PMW_LOD_CONFIG 0x02 CACHE STRING "PMW3360 Lift_Config (0x63): 0x02 (2 mm) or 0x03 (3 mm)")
    if(NOT MOUSE_PMW_LOD_CONFIG MATCHES "^0x0[23]$")
        message(FATAL_ERROR "Invalid MOUSE_PMW_LOD_CONFIG (expected 0x02 or 0x03)")
    endif()

    find_package(Python3 REQUIRED COMPONENTS Interpreter)
    pico_sdk_init()
    if(NOT TARGET tinyusb_device)
        message(FATAL_ERROR "Initialize SDK lib/tinyusb submodule")
    endif()

    add_executable(mouse_v1 src/main.c src/usb_descriptors.c src/pmw_pico.c)
    target_include_directories(mouse_v1 PRIVATE include)
    if(MOUSE_HAS_EXTERNAL_SROM)
        file(TO_CMAKE_PATH "${MOUSE_EXTERNAL_SROM_HEADER}" MOUSE_SROM_HEADER_POSIX)
        file(WRITE "${CMAKE_CURRENT_BINARY_DIR}/generated/mouse_srom_include.h"
            "/* Auto-generated wrapper for external MOUSE_EXTERNAL_SROM_HEADER. */\n"
            "#include \"${MOUSE_SROM_HEADER_POSIX}\"\n")
        target_include_directories(mouse_v1 PRIVATE "${CMAKE_CURRENT_BINARY_DIR}/generated" "${MOUSE_SROM_DIR}")
        target_compile_definitions(mouse_v1 PRIVATE MOUSE_HAS_EXTERNAL_SROM=1)
    else()
        target_compile_definitions(mouse_v1 PRIVATE MOUSE_HAS_EXTERNAL_SROM=0)
    endif()
    target_link_libraries(mouse_v1 PRIVATE mouse_logic pico_stdlib hardware_spi hardware_sync tinyusb_device)
    target_compile_definitions(mouse_v1 PRIVATE
        MOUSE_USB_VID=${MOUSE_USB_VID}
        MOUSE_USB_PID=${MOUSE_USB_PID}
        MOUSE_ENABLE_PMW_PROBE=$<BOOL:${MOUSE_ENABLE_PMW_PROBE}>
        MOUSE_WHEEL_TRANSITIONS=${MOUSE_WHEEL_TRANSITIONS}
        MOUSE_WHEEL_DIRECTION=${MOUSE_WHEEL_DIRECTION}
        MOUSE_AXIS_SIGN_X=${MOUSE_AXIS_SIGN_X}
        MOUSE_AXIS_SIGN_Y=${MOUSE_AXIS_SIGN_Y}
        MOUSE_AXIS_SWAP_XY=$<BOOL:${MOUSE_AXIS_SWAP_XY}>
        MOUSE_PMW_LOD_CONFIG=${MOUSE_PMW_LOD_CONFIG})

    # SDK 2.1.1 injects sources using GNU typeof; keep portable logic strict C11.
    set_target_properties(mouse_v1 PROPERTIES C_EXTENSIONS ON)
    target_compile_options(mouse_logic PRIVATE -ffunction-sections -fdata-sections)
    set_source_files_properties(src/main.c src/usb_descriptors.c src/pmw_pico.c PROPERTIES
        COMPILE_OPTIONS "-Wall;-Wextra;-Werror;-Wconversion;-Wshadow")
    pico_enable_stdio_usb(mouse_v1 0)
    pico_enable_stdio_uart(mouse_v1 0)
    pico_add_extra_outputs(mouse_v1)

    add_custom_command(TARGET mouse_v1 POST_BUILD
        COMMAND "${Python3_EXECUTABLE}" "${CMAKE_CURRENT_LIST_DIR}/scripts/bin2uf2.py"
            "$<TARGET_FILE_DIR:mouse_v1>/mouse_v1.bin"
            "$<TARGET_FILE_DIR:mouse_v1>/mouse_v1.uf2"
        COMMENT "Generating RP2040 UF2 (family 0xe48bff56) via scripts/bin2uf2.py"
        VERBATIM)
endif()
