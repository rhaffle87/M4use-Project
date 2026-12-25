# USB 2.0 FS HID Mouse Specification — OpenSource-Mouse

**Project:** OpenSource-Mouse (Wired USB-C Baseline)  
**Author:** `@helium-research`  
**Date:** 2026-12-20  
**Status:** Specification Only — Not yet enumerated or USB-IF compliance-tested

---

## 1. USB Device Descriptor Parameters

| Field | Value | Notes |
|---|---|---|
| `bcdUSB` | `0x0200` | USB 2.0 Full Speed (`12 Mbps`) |
| `bDeviceClass` / `SubClass` / `Protocol` | `0x00` / `0x00` / `0x00` | Defined at Interface level (HID) |
| `bMaxPacketSize0` | `64` | Control endpoint EP0 |
| `idVendor` (`VID`) | **`0x1209`** (placeholder `pid.codes`) | **Request unique PID** via https://pid.codes/ before public release! |
| `idProduct` (`PID`) | `0x0001` *(TEMP DEV ONLY)* | Placeholder for prototype bring-up only — **do not ship** |
| `iManufacturer` | `"OpenSource-Mouse Contributors"` | UTF-16 string descriptor |
| `iProduct` | `"OpenSource-Mouse (RP2040)"` | UTF-16 string descriptor |
| `bmAttributes` | `0xA0` | Bus-powered, **Remote Wakeup enabled** |
| `bMaxPower` | **`100` (`200 mA`)** | >2× margin above `98.0 mA` peak draw; `< 500 mA` USB ceiling |

### HID Interface & Endpoint Descriptor
| Field | Value | Notes |
|---|---|---|
| `bInterfaceClass` | `0x03` (HID) | Standard OS-in-box mouse driver (Windows/macOS/Linux) |
| `bInterfaceSubClass` | `0x01` (Boot Interface) | Enables BIOS/UEFI fallback *(requires `SET_PROTOCOL` handler below!)* |
| `bInterfaceProtocol` | `0x02` (Mouse) | Boot mouse protocol |
| Endpoint `EP1 IN` | `0x81`, Interrupt | `wMaxPacketSize = 8`, **`bInterval = 1` (`1 ms` = `1000 Hz` polling!)** |

> [!IMPORTANT]
> **Boot Protocol Compatibility Note:** Because `bInterfaceSubClass = 0x01` / `bInterfaceProtocol = 0x02` is declared while the Report-mode payload is 6 bytes (`buttons, int16 dx, int16 dy, int8 wheel`), firmware **MUST** handle USB HID `SET_PROTOCOL(0 = Boot, 1 = Report)` and switch to the standard **3-byte Boot Mouse format** (`buttons [bits 0–2], int8 dx, int8 dy`) whenever the host (e.g., BIOS/UEFI) selects Boot Protocol — otherwise set `bInterfaceSubClass = 0x00, bInterfaceProtocol = 0x00` if Boot support is omitted.

---

## 2. HID Input Report Byte Layout (Report ID-Free, 6 Bytes)

16-bit signed X/Y deltas prevent count clipping during fast competitive flicks at high CPI (unlike legacy 8-bit `-127..+127` reports!).

| Byte Offset | Field | Type / Range | Bit Mapping / Notes |
|---:|---|---|---|
| `0` | `buttons` | `uint8_t` bitfield | Bit 0: **Left**, Bit 1: **Right**, Bit 2: **Middle**, Bit 3: **Back**, Bit 4: **Forward**, Bits 5–7: Padding (`0`) |
| `1..2` | `dx` | `int16_t` LE (`-32767..+32767`) | Positive = right (`+X`) |
| `3..4` | `dy` | `int16_t` LE (`-32767..+32767`) | Positive = down/backward on screen (invert sensor `+Y` forward!) |
| `5` | `wheel` | `int8_t` (`-127..+127`) | Positive = scroll up (away from user) |

*(Optional future enhancement: add 1-byte horizontal `AC Pan` consumer wheel or Report ID `2` vendor-defined feature report for live CPI/LOD configuration via WebHID.)*

---

## 3. Recommended HID Report Descriptor (5-Button, 16-bit XY, 8-bit Wheel)

```c
// Total length: 64 bytes — verified programmatically; check with HID Descriptor Tool / Wireshark before release
0x05, 0x01,        // Usage Page (Generic Desktop)
0x09, 0x02,        // Usage (Mouse)
0xA1, 0x01,        // Collection (Application)
0x09, 0x01,        //   Usage (Pointer)
0xA1, 0x00,        //   Collection (Physical)
// 5 Buttons
0x05, 0x09,        //     Usage Page (Button)
0x19, 0x01,        //     Usage Minimum (Button 1)
0x29, 0x05,        //     Usage Maximum (Button 5)
0x15, 0x00,        //     Logical Minimum (0)
0x25, 0x01,        //     Logical Maximum (1)
0x95, 0x05,        //     Report Count (5)
0x75, 0x01,        //     Report Size (1)
0x81, 0x02,        //     Input (Data, Variable, Absolute)
// 3-bit padding
0x95, 0x01,        //     Report Count (1)
0x75, 0x03,        //     Report Size (3)
0x81, 0x03,        //     Input (Constant)
// 16-bit X, Y
0x05, 0x01,        //     Usage Page (Generic Desktop)
0x09, 0x30,        //     Usage (X)
0x09, 0x31,        //     Usage (Y)
0x16, 0x01, 0x80,  //     Logical Minimum (-32767)
0x26, 0xFF, 0x7F,  //     Logical Maximum (32767)
0x75, 0x10,        //     Report Size (16)
0x95, 0x02,        //     Report Count (2)
0x81, 0x06,        //     Input (Data, Variable, Relative)
// 8-bit Vertical Wheel
0x09, 0x38,        //     Usage (Wheel)
0x15, 0x81,        //     Logical Minimum (-127)
0x25, 0x7F,        //     Logical Maximum (127)
0x75, 0x08,        //     Report Size (8)
0x95, 0x01,        //     Report Count (1)
0x81, 0x06,        //     Input (Data, Variable, Relative)
0xC0,              //   End Collection
0xC0               // End Collection
```

> [!NOTE]
> Exact descriptor length is **64 bytes** (verified programmatically). Ensure the final compiled TinyUSB/QMK descriptor passes `usbhid-dump` and Windows `USBView` / Linux `lsusb -v` during bench bring-up.
