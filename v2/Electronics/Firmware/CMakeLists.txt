# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Rafli Alif Ihza Hartono (rhaffle87) and M4use-Project contributors.

cmake_minimum_required(VERSION 3.20)
project(mouse_v2_firmware_core LANGUAGES C)

add_library(mouse_v2_core STATIC
    src/mouse_policy.c
    src/mouse_v2_core.c
    src/lp5018_ctrl.c
    src/power_mgr.c
)
target_include_directories(mouse_v2_core PUBLIC include)
target_compile_features(mouse_v2_core PUBLIC c_std_11)

option(MOUSE_V2_ENABLE_ANALYZER "Enable GCC static analyzer (-fanalyzer)" OFF)

function(mouse_v2_apply_strict_flags target_name)
    set_target_properties(${target_name} PROPERTIES
        C_STANDARD 11
        C_STANDARD_REQUIRED YES
        C_EXTENSIONS OFF
    )
    if(MSVC)
        target_compile_options(${target_name} PRIVATE /W4 /WX)
    else()
        target_compile_options(${target_name} PRIVATE
            -Wall -Wextra -Wpedantic -Werror -Wconversion -Wshadow
        )
        if(MOUSE_V2_ENABLE_ANALYZER AND CMAKE_C_COMPILER_ID STREQUAL "GNU")
            target_compile_options(${target_name} PRIVATE -fanalyzer)
        endif()
    endif()
endfunction()

mouse_v2_apply_strict_flags(mouse_v2_core)

include(CTest)
if(BUILD_TESTING)
    foreach(test_name test_policy test_core test_lp5018 test_power_mgr)
        add_executable(${test_name} "tests/${test_name}.c")
        target_link_libraries(${test_name} PRIVATE mouse_v2_core)
        mouse_v2_apply_strict_flags(${test_name})
        add_test(NAME ${test_name} COMMAND ${test_name})
    endforeach()
endif()
