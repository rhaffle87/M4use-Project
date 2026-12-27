// SPDX-License-Identifier: MIT
#include "tusb.h"
#include "mouse_core.h"
#include <string.h>

static const tusb_desc_device_t device = {
    .bLength = sizeof(tusb_desc_device_t),
    .bDescriptorType = TUSB_DESC_DEVICE,
    .bcdUSB = 0x0200,
    .bDeviceClass = 0,
    .bDeviceSubClass = 0,
    .bDeviceProtocol = 0,
    .bMaxPacketSize0 = 64,
    .idVendor = MOUSE_USB_VID,
    .idProduct = MOUSE_USB_PID,
    .bcdDevice = 0x0001,
    .iManufacturer = 1,
    .iProduct = 2,
    .iSerialNumber = 0,
    .bNumConfigurations = 1
};

// Boot Mouse interface (SubClass=0x01, Protocol=0x02) + 64-byte Report descriptor.
// EP1 IN = 0x81, Interrupt, wMaxPacketSize = 8, bInterval = 1 (1 ms polling request).
// No remote-wakeup advertisement until physical suspend/resume wakeup is implemented.
// bMaxPower = 100 (200 mA); actual board current remains unmeasured on bench.
static const uint8_t configuration[] = {
    TUD_CONFIG_DESCRIPTOR(1, 1, 0, TUD_CONFIG_DESC_LEN + TUD_HID_DESC_LEN, 0, 200),
    TUD_HID_DESCRIPTOR(0, 0, HID_ITF_PROTOCOL_MOUSE, MOUSE_DESCRIPTOR_SIZE, 0x81, 8, 1)
};

const uint8_t *tud_descriptor_device_cb(void) {
    return (const uint8_t *)&device;
}

const uint8_t *tud_descriptor_configuration_cb(uint8_t index) {
    return index == 0 ? configuration : NULL;
}

const uint8_t *tud_hid_descriptor_report_cb(uint8_t instance) {
    return instance == 0 ? mouse_hid_descriptor : NULL;
}

const uint16_t *tud_descriptor_string_cb(uint8_t index, uint16_t langid) {
    (void)langid;
    static uint16_t text[64];
    static const char *const strings[] = {
        "",
        "OpenSource-Mouse Contributors",
        "OpenSource-Mouse (RP2040)"
    };
    if (index == 0) {
        text[0] = (uint16_t)((TUSB_DESC_STRING << 8) | 4);
        text[1] = 0x0409;
        return text;
    }
    if (index >= sizeof(strings) / sizeof(strings[0])) return NULL;
    size_t n = strlen(strings[index]);
    if (n > 63) n = 63;
    for (size_t i = 0; i < n; ++i) text[i + 1] = (uint8_t)strings[index][i];
    text[0] = (uint16_t)((TUSB_DESC_STRING << 8) | (2u * n + 2u));
    return text;
}
