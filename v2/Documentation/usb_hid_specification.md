# USB 2.0 FS HID & Wireless Report Specification — OpenSource-Mouse V2

**Project:** OpenSource-Mouse V2 (**Split-Arc Nocturne** — Bilateral 7-Button Tri-Mode Mouse)  
**Author:** `@helium-research`  
**Date:** 2026-12-27  
**Status:** Specification Only — Not yet enumerated, wireless-bench-tested, or USB-IF / Bluetooth SIG compliance-tested

---

## 1. USB Device & Interface Descriptors (Wired Mouse & ESB Receiver)

| Field | Value | Notes |
|---|---|---|
| `bcdUSB` | `0x0200` | USB 2.0 Full Speed (`12 Mbps`) |
| `bDeviceClass / SubClass / Protocol` | `0x00 / 0x00 / 0x00` | Defined at Interface level (HID) |
| `bMaxPacketSize0` | `64` | Control endpoint EP0 |
| `idVendor` (`VID`) | **`0x1209`** (placeholder `pid.codes`) | Request unique open-source PID via https://pid.codes/ before release! |
| `idProduct` (`PID`) | *(TEMP DEV ONLY — distinct for Mouse vs ESB Receiver!)* | **Do not ship sample Nordic/PID values** |
| `iManufacturer` / `iProduct` | `"OpenSource-Mouse Contributors"` / `"OpenSource-Mouse V2 (nRF52840)"` | UTF-16 string descriptors |
| `bmAttributes` | `0xA0` | Bus-powered, Remote Wakeup enabled |
| `bMaxPower` | **`175` (`350 mA`)** *(or `200` = `400 mA`)* | Covers `~295 mA` combined peak (`145.5 mA` 3V3 load + `166.9 mA` max charge corner) with margin, strictly `< 500 mA` USB2 ceiling! |
| `bInterfaceClass / SubClass / Protocol` | `0x03` / `0x01` / `0x02` | HID Boot-compatible Mouse *(requires `SET_PROTOCOL` handler below!)* |
| Endpoint `EP1 IN` | `0x81`, Interrupt | `wMaxPacketSize = 8`, **`bInterval = 1` (`1 ms` = `1000 Hz` target)** |

> [!IMPORTANT]
> **Boot Protocol Handler Requirement:** Because `bInterfaceSubClass = 0x01` / `bInterfaceProtocol = 0x02` is declared while Report mode sends a 6-byte payload (`7 buttons + 1 pad bit, int16 dx, int16 dy, int8 wheel`), firmware **MUST** handle HID `SET_PROTOCOL(0 = Boot, 1 = Report)` and switch to the standard **3-byte Boot Mouse format** (`buttons [bits 0–2], int8 dx, int8 dy`) when a host (e.g., BIOS/UEFI) selects Boot mode.

---

## 2. Bilateral 7-Button HID Input Report Byte Layout (6 Bytes, Report-ID-Free)

| Byte Offset | Field | Type / Range | Bit Mapping (`AMBIDEXTROUS` Default) |
|---:|---|---|---|
| `0` | `buttons` | `uint8_t` bitfield | Bit 0: **Main Left** (Btn 1) · Bit 1: **Main Right** (Btn 2) · Bit 2: **Middle/Wheel** (Btn 3) · Bit 3: **Left Rear** (Btn 4) · Bit 4: **Left Front** (Btn 5) · Bit 5: **Right Rear** (Btn 6) · Bit 6: **Right Front** (Btn 7) · Bit 7: Pad (`0`) |
| `1..2` | `dx` | `int16_t` LE (`-32767..+32767`) | Positive = right (`+X`) |
| `3..4` | `dy` | `int16_t` LE (`-32767..+32767`) | Positive = down/backward on screen (invert sensor `+Y` forward) |
| `5` | `wheel` | `int8_t` (`-127..+127`) | Positive = scroll up (away from user) |

*(In `RIGHT` mode, Bits 5–6 stay `0`; in `LEFT` mode, Main L/R swap and Right Rear/Front map to Bits 3–4 while Bits 5–6 stay `0`. `DPI` stays strictly local and is not exposed as a host mouse button.)*

---

## 3. Verified 7-Button HID Report Descriptor (`64 Bytes` Exact)

```c
// Total length: 64 bytes — verified programmatically via Python count
0x05, 0x01,        // Usage Page (Generic Desktop)
0x09, 0x02,        // Usage (Mouse)
0xA1, 0x01,        // Collection (Application)
0x09, 0x01,        //   Usage (Pointer)
0xA1, 0x00,        //   Collection (Physical)
// 7 Independent Bilateral Buttons (Buttons 1..7)
0x05, 0x09,        //     Usage Page (Button)
0x19, 0x01,        //     Usage Minimum (Button 1)
0x29, 0x07,        //     Usage Maximum (Button 7)
0x15, 0x00,        //     Logical Minimum (0)
0x25, 0x01,        //     Logical Maximum (1)
0x95, 0x07,        //     Report Count (7)
0x75, 0x01,        //     Report Size (1)
0x81, 0x02,        //     Input (Data, Variable, Absolute)
// 1-bit padding (aligns buttons byte to 8 bits)
0x95, 0x01,        //     Report Count (1)
0x75, 0x01,        //     Report Size (1)
0x81, 0x03,        //     Input (Constant)
// 16-bit Signed X, Y Relative Deltas
0x05, 0x01,        //     Usage Page (Generic Desktop)
0x09, 0x30,        //     Usage (X)
0x09, 0x31,        //     Usage (Y)
0x16, 0x01, 0x80,  //     Logical Minimum (-32767)
0x26, 0xFF, 0x7F,  //     Logical Maximum (32767)
0x75, 0x10,        //     Report Size (16)
0x95, 0x02,        //     Report Count (2)
0x81, 0x06,        //     Input (Data, Variable, Relative)
// 8-bit Signed Vertical Wheel
0x09, 0x38,        //     Usage (Wheel)
0x15, 0x81,        //     Logical Minimum (-127)
0x25, 0x7F,        //     Logical Maximum (127)
0x75, 0x08,        //     Report Size (8)
0x95, 0x01,        //     Report Count (1)
0x81, 0x06,        //     Input (Data, Variable, Relative)
0xC0,              //   End Collection
0xC0               // End Collection
```

> **Verification Note:** Exact length = **64 bytes**. Re-verify against `usbhid-dump`, Linux `lsusb -v`, and Windows `USBView` during hardware bring-up; Buttons 6–7 host mapping varies by OS/app (Buttons 4–5 typically map to Back/Forward).

---

## 4. Planned Transport Profiles (Targets — Not Bench-Measured)

| Transport | Polling Target | Payload Notes | Security / Safety |
|---|---|---|---|
| **USB 2.0 FS Wired** | `1000 Hz` (`bInterval = 1`) | 6-byte HID Report (+ 3-byte Boot fallback) | Priority override when enumerated & awake |
| **2.4 GHz Project ESB** | Bring-up `125 Hz` → test `500 / 1000 Hz` | Explicitly serialized `[ver, seq, session, buttons, dx, dy, wheel, status]` (NOT raw C struct!) | Receiver must deduplicate retries, reject bad lengths, clamp deltas, and **release all buttons on link-loss timeout**; add SDK crypto before deployment |
| **Bluetooth LE HOGP** | Negotiated connection interval (typically `7.5–15 ms`; do NOT promise `1 ms`!) | Standard HIDS Input Report matching 6-byte layout + Battery Service (`BAS`) | Standard BLE pairing/bonding; suspend-safe low power |

> [!WARNING]
> **Status Disclaimer:** Only host-compiled portable C11 policy/report-packing code is validated under `v2/Electronics/Firmware/`. No USB enumeration, BLE HOGP pairing, ESB 2.4 GHz link, or receiver-dongle hardware test has been executed.
