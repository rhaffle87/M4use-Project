// SPDX-License-Identifier: MIT
#include "mouse_core.h"
#include "pmw3360.h"
#include <limits.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static unsigned checks;
#define CHECK(condition) do { ++checks; if (!(condition)) { \
    fprintf(stderr, "FAIL %s:%d: %s\n", __FILE__, __LINE__, #condition); exit(1); } } while (0)

static void debounce(void) {
    mouse_debounce d = {0}, other = {0};
    CHECK(!mouse_debounce_update(&d, false, 0, 6));
    CHECK(mouse_debounce_update(&d, true, 0, 6));
    CHECK(d.pressed);
    for (uint32_t t = 1; t < 6; ++t) CHECK(!mouse_debounce_update(&d, false, t, 6));
    CHECK(mouse_debounce_update(&other, true, 2, 6));
    CHECK(mouse_debounce_update(&d, false, 6, 6));
    CHECK(!d.pressed);
    CHECK(!mouse_debounce_update(&d, true, 11, 6));
    CHECK(mouse_debounce_update(&d, true, 12, 6));
    CHECK(!mouse_debounce_update(&d, true, 100, 6));
    d = (mouse_debounce){0};
    CHECK(mouse_debounce_update(&d, true, UINT32_MAX - 2u, 6));
    CHECK(!mouse_debounce_update(&d, false, 2, 6));
    CHECK(mouse_debounce_update(&d, false, 3, 6));
    puts("PASS debounce: eager edges, independent channels, bounce, release, timer wrap");
}

static int run_sequence(mouse_encoder *e, const uint8_t *s, size_t n) {
    int total = 0;
    for (size_t i = 0; i < n; ++i) total += mouse_encoder_update(e, s[i]);
    return total;
}

static void quadrature(void) {
    const uint8_t positive[] = {1, 3, 2, 0}, negative[] = {2, 3, 1, 0};
    const uint8_t bounced[] = {1, 0, 1, 3, 1, 3, 2, 3, 2, 0};
    mouse_encoder e;
    CHECK(!mouse_encoder_init(&e, 4, 4, 1));
    CHECK(!mouse_encoder_init(&e, 0, 3, 1));
    CHECK(!mouse_encoder_init(&e, 0, 4, 0));
    for (uint8_t transitions = 2; transitions <= 4; transitions += 2) {
        for (int8_t sign = -1; sign <= 1; sign += 2) {
            CHECK(mouse_encoder_init(&e, 0, transitions, sign));
            CHECK(run_sequence(&e, positive, 4) == sign * (4 / transitions));
            CHECK(run_sequence(&e, negative, 4) == -sign * (4 / transitions));
        }
    }
    CHECK(mouse_encoder_init(&e, 0, 4, 1));
    CHECK(run_sequence(&e, bounced, sizeof(bounced)) == 1);
    CHECK(mouse_encoder_update(&e, 1) == 0);
    CHECK(mouse_encoder_update(&e, 2) == 0); // diagonal clears partial
    CHECK(e.partial == 0);
    CHECK(mouse_encoder_update(&e, 9) == 0);
    CHECK(e.partial == 0);
    for (uint8_t old = 0; old < 4; ++old) {
        for (uint8_t next = 0; next < 4; ++next) {
            CHECK(mouse_encoder_init(&e, old, 4, 1));
            CHECK(mouse_encoder_update(&e, next) == 0);
            if (old == next || (old ^ next) == 3) CHECK(e.partial == 0);
            else CHECK(e.partial == 1 || e.partial == -1);
        }
    }
    CHECK(mouse_encoder_init(&e, 3, 4, 1));
    CHECK(mouse_encoder_update(&e, 3) == 0);
    puts("PASS quadrature: all 16 transitions, both signs, 2/4 detents, bounce, invalid edges");
}

static void dpi(void) {
    uint8_t index = 0, reg = 0;
    const uint8_t expected_regs[3] = {7u, 15u, 31u};
    for (unsigned i = 0; i < 30; ++i) {
        CHECK(index == i % 3u);
        CHECK(mouse_cpi_register(mouse_dpi_values[index], &reg));
        CHECK(reg == expected_regs[index]);
        CHECK((unsigned)(reg + 1) * 100u == mouse_dpi_values[index]);
        index = mouse_dpi_next(index);
    }
    CHECK(mouse_cpi_register(100, &reg) && reg == 0);
    CHECK(mouse_cpi_register(12000, &reg) && reg == 119);
    CHECK(!mouse_cpi_register(0, &reg));
    CHECK(!mouse_cpi_register(99, &reg));
    CHECK(!mouse_cpi_register(12001, &reg));
    CHECK(!mouse_cpi_register(850, &reg));
    CHECK(!mouse_cpi_register(800, NULL));
    mouse_debounce d = {0};
    index = 0;
    for (uint32_t t = 0; t < 20; ++t) {
        bool edge = mouse_debounce_update(&d, true, t, 6);
        if (edge && d.pressed) index = mouse_dpi_next(index);
    }
    CHECK(index == 1); // held DPI input must not auto-repeat
    CHECK(mouse_debounce_update(&d, false, 20, 6));
    CHECK(mouse_debounce_update(&d, true, 26, 6));
    index = mouse_dpi_next(index);
    CHECK(index == 2);
    puts("PASS DPI: 800/1600/3200 cycle (Config1 7/15/31), no hold repeat, bounds");
}

static void reports_and_boot(void) {
    mouse_pending p = {0};
    uint8_t r[MOUSE_REPORT_SIZE], same[MOUSE_REPORT_SIZE];
    CHECK(!mouse_report_pending(&p));
    CHECK(!mouse_boot_report_pending(&p));
    p.buttons = 255;
    mouse_accumulate(&p, 100000, -100000, 300);
    mouse_report_prepare(&p, r);
    const uint8_t expected[] = {31, 255, 127, 1, 128, 127};
    CHECK(memcmp(r, expected, 6) == 0);
    mouse_report_prepare(&p, same);
    CHECK(memcmp(r, same, 6) == 0);
    CHECK(p.x == 100000 && p.y == -100000 && p.wheel == 300);
    mouse_accumulate(&p, 5, -7, 1);
    p.buttons = 0;
    mouse_report_commit(&p, r);
    CHECK(p.x == 67238 && p.y == -67240 && p.wheel == 174);
    CHECK(p.sent_buttons == 31 && p.buttons == 0);
    unsigned drain = 0;
    while (mouse_report_pending(&p) && drain++ < 10) {
        mouse_report_prepare(&p, r);
        mouse_report_commit(&p, r);
    }
    CHECK(!mouse_report_pending(&p));
    CHECK(drain == 3);
    mouse_accumulate(&p, -32768, 32768, -128);
    mouse_report_prepare(&p, r);
    mouse_report_commit(&p, r);
    CHECK(p.x == -1 && p.y == 1 && p.wheel == -1);
    mouse_report_prepare(&p, r);
    mouse_report_commit(&p, r);
    CHECK(!mouse_report_pending(&p));
    mouse_accumulate(&p, INT32_MAX, INT32_MIN, INT32_MAX);
    mouse_accumulate(&p, 1, -1, 1);
    CHECK(p.saturated && p.x == INT32_MAX && p.y == INT32_MIN && p.wheel == INT32_MAX);

    // Boot protocol: 3-byte report, buttons 0..2 only, int8 +/-127 clamp, wheel untouched.
    p = (mouse_pending){0};
    uint8_t br[MOUSE_BOOT_REPORT_SIZE];
    p.buttons = 0x18u; // Back+Forward only
    mouse_accumulate(&p, 0, 0, 5);
    CHECK(!mouse_report_pending_mode(&p, true));
    CHECK(mouse_report_pending_mode(&p, false));
    p.buttons = 0x1Fu; // All 5 buttons pressed
    mouse_accumulate(&p, 300, -260, 0);
    CHECK(mouse_report_pending_mode(&p, true));
    mouse_boot_report_prepare(&p, br);
    const uint8_t expected_boot[] = {0x07u, 127u, (uint8_t)(int8_t)-127};
    CHECK(memcmp(br, expected_boot, 3) == 0);
    mouse_boot_report_commit(&p, br);
    CHECK(p.x == 173 && p.y == -133 && p.wheel == 5);
    CHECK(p.sent_buttons == 0x07u);
    // Drain remaining Boot XY.
    mouse_boot_report_prepare(&p, br);
    mouse_boot_report_commit(&p, br);
    mouse_boot_report_prepare(&p, br);
    mouse_boot_report_commit(&p, br);
    CHECK(p.x == 0 && p.y == 0 && p.wheel == 5);
    CHECK(!mouse_report_pending_mode(&p, true));
    CHECK(mouse_report_pending_mode(&p, false)); // Back/Forward + wheel still pending for Report mode!
    mouse_report_prepare(&p, r);
    CHECK(r[0] == 0x1Fu && r[5] == 5u);
    mouse_report_commit(&p, r);
    CHECK(!mouse_report_pending(&p));

    // Conservation over a deterministic sequence of mixed Boot/Report slots.
    p = (mouse_pending){0};
    int64_t inx = 0, iny = 0, inw = 0, outx = 0, outy = 0, outw = 0;
    for (int32_t i = 0; i < 5000; ++i) {
        int32_t x = i % 131 - 65, y = i % 97 - 48, w = i % 3 - 1;
        mouse_accumulate(&p, x, y, w);
        inx += x;
        iny += y;
        inw += w;
        if (i % 17 == 0) {
            int32_t beforex = p.x, beforey = p.y, beforew = p.wheel;
            if ((i / 17) % 3 == 0) {
                mouse_boot_report_prepare(&p, br);
                mouse_boot_report_commit(&p, br);
            } else {
                mouse_report_prepare(&p, r);
                mouse_report_commit(&p, r);
            }
            outx += beforex - p.x;
            outy += beforey - p.y;
            outw += beforew - p.wheel;
        }
        CHECK(inx == outx + p.x && iny == outy + p.y && inw == outw + p.wheel);
    }
    CHECK(!p.saturated);
    puts("PASS reports & boot: 6B Report, 3B Boot, button mask, wheel preservation, 5000-step conservation");
}

static void descriptor(void) {
    unsigned size = 0, count = 0, bits = 0, depth = 0, inputs = 0;
    for (size_t i = 0; i < MOUSE_DESCRIPTOR_SIZE;) {
        uint8_t tag = mouse_hid_descriptor[i++];
        CHECK(tag != 0x85); // no Report ID
        unsigned n = tag & 3u;
        if (n == 3) n = 4;
        CHECK(i + n <= MOUSE_DESCRIPTOR_SIZE);
        unsigned value = 0;
        for (unsigned j = 0; j < n; ++j) value |= (unsigned)mouse_hid_descriptor[i + j] << (8u * j);
        if (tag == 0x75) size = value;
        if (tag == 0x95) count = value;
        if (tag == 0x81) { bits += size * count; ++inputs; }
        if (tag == 0xA1) ++depth;
        if (tag == 0xC0) { CHECK(depth > 0); --depth; }
        i += n;
    }
    CHECK(bits == 48 && inputs == 4 && depth == 0);
    puts("PASS HID descriptor: 64 bytes, 48 input bits, balanced collections, no report ID");
}

static void axis_transform(void) {
    int32_t ox = 0, oy = 0;
    // Default spec mapping: +X right, invert +Y forward -> HID +Y down.
    mouse_transform_axes(120, 340, 1, -1, false, &ox, &oy);
    CHECK(ox == 120 && oy == -340);
    mouse_transform_axes(-32768, -32768, -1, -1, false, &ox, &oy);
    CHECK(ox == 32768 && oy == 32768);
    mouse_transform_axes(12, -34, 1, -1, true, &ox, &oy);
    CHECK(ox == -34 && oy == -12);
    mouse_transform_axes(5, 6, 1, 1, true, NULL, &oy);
    CHECK(oy == 5);
    puts("PASS axis transform: sign flips, swap_xy, INT16_MIN safety, NULL outputs");
}

static void led_indicator(void) {
    mouse_led led = {0};
    CHECK(!mouse_led_update(&led, MOUSE_LED_IDLE, 0));
    CHECK(!mouse_led_update(&led, MOUSE_LED_READY, 100));
    // Wait-SROM blink: ON immediately, OFF at +100 ms, ON at +1000 ms.
    CHECK(mouse_led_update(&led, MOUSE_LED_WAIT_SROM, 200));
    CHECK(mouse_led_update(&led, MOUSE_LED_WAIT_SROM, 299));
    CHECK(!mouse_led_update(&led, MOUSE_LED_WAIT_SROM, 300));
    CHECK(!mouse_led_update(&led, MOUSE_LED_WAIT_SROM, 1199));
    CHECK(mouse_led_update(&led, MOUSE_LED_WAIT_SROM, 1200));
    // Fault blink: 100 ms ON / 100 ms OFF.
    CHECK(mouse_led_update(&led, MOUSE_LED_FAULT, 2000));
    CHECK(!mouse_led_update(&led, MOUSE_LED_FAULT, 2100));
    CHECK(mouse_led_update(&led, MOUSE_LED_FAULT, 2200));
    // DPI burst: index 2 => 3 pulses of 80 ms ON / 80 ms OFF, wrap-safe timestamp.
    uint32_t t = UINT32_MAX - 100u;
    mouse_led_trigger_dpi(&led, 2, t);
    CHECK(mouse_led_update(&led, MOUSE_LED_READY, t));
    CHECK(mouse_led_update(&led, MOUSE_LED_READY, t + 79u));
    CHECK(!mouse_led_update(&led, MOUSE_LED_READY, t + 80u));
    CHECK(mouse_led_update(&led, MOUSE_LED_READY, t + 160u));
    CHECK(!mouse_led_update(&led, MOUSE_LED_READY, t + 240u));
    CHECK(mouse_led_update(&led, MOUSE_LED_READY, t + 320u));
    CHECK(!mouse_led_update(&led, MOUSE_LED_READY, t + 400u));
    CHECK(led.burst_remaining == 0);
    puts("PASS LED indicator: idle, wait-SROM, fault blink, DPI 3-pulse burst, wrap-safe");
}

typedef struct {
    char kind;
    uint32_t value;
    uint64_t time;
} event;

typedef struct {
    uint64_t now;
    event log[16384];
    size_t used;
    uint8_t registers[128];
    uint8_t address;
    bool selected;
    bool data_phase;
    unsigned byte_count;
    unsigned fail_at;
    uint8_t srom_rx[PMW_SROM_MAX_BYTES];
    size_t srom_len;
    uint8_t srom_id_on_read;
    uint8_t burst_data[PMW_BURST_BYTES];
    size_t burst_idx;
    bool in_srom_burst;
    bool in_motion_burst;
    uint64_t last_srom_byte_end_us;
    uint64_t min_srom_gap_us;
    uint32_t srom_delay_seen;
    uint32_t motbr_delay_us;
    bool saw_motbr_cmd;
    pmw_device *reenter;
} fake_bus;

static void record(fake_bus *f, char kind, uint32_t value) {
    if (f->used < sizeof(f->log) / sizeof(f->log[0])) {
        f->log[f->used++] = (event){kind, value, f->now};
    }
}

static void fake_cs(void *context, bool high) {
    fake_bus *f = context;
    record(f, 'C', high);
    f->selected = !high;
    f->data_phase = false;
    f->in_srom_burst = false;
    f->in_motion_burst = false;
}

static void fake_reset(void *context, bool high) {
    record(context, 'R', high);
}

static void fake_delay(void *context, uint32_t us) {
    fake_bus *f = context;
    record(f, 'D', us);
    if (f->in_motion_burst && f->burst_idx == 0 && f->motbr_delay_us == 0) {
        f->motbr_delay_us = us;
    }
    f->now += us;
}

static uint64_t fake_time(void *context) {
    fake_bus *f = context;
    return f->now;
}

static bool fake_byte(void *context, uint8_t tx, uint8_t *rx) {
    fake_bus *f = context;
    CHECK(f->selected);
    record(f, 'B', tx);
    ++f->byte_count;
    f->now += 8; // exact 1 MHz byte duration
    if (f->reenter != NULL) {
        pmw_device *d = f->reenter;
        f->reenter = NULL;
        uint8_t ignored = 0;
        CHECK(!pmw_read(d, 0, &ignored));
    }
    if (f->fail_at == f->byte_count) return false;
    *rx = 0;
    if (f->in_srom_burst) {
        uint64_t gap = f->now - f->last_srom_byte_end_us;
        if (f->srom_delay_seen == 0 || gap < f->min_srom_gap_us) {
            f->min_srom_gap_us = gap;
        }
        ++f->srom_delay_seen;
        if (f->srom_len < PMW_SROM_MAX_BYTES) f->srom_rx[f->srom_len++] = tx;
        f->last_srom_byte_end_us = f->now;
        return true;
    }
    if (f->in_motion_burst) {
        if (f->burst_idx < PMW_BURST_BYTES) *rx = f->burst_data[f->burst_idx++];
        return true;
    }
    if (!f->data_phase) {
        f->address = tx;
        f->data_phase = true;
        if (tx == (uint8_t)(PMW_REG_SROM_LOAD_BURST | 0x80u)) {
            f->in_srom_burst = true;
            f->srom_len = 0;
            f->srom_delay_seen = 0;
            f->min_srom_gap_us = 0;
            f->last_srom_byte_end_us = f->now;
        } else if (tx == PMW_REG_MOTION_BURST) {
            f->in_motion_burst = true;
            f->burst_idx = 0;
            f->motbr_delay_us = 0;
            f->saw_motbr_cmd = true;
        }
    } else if ((f->address & 0x80u) != 0) {
        uint8_t reg = (uint8_t)(f->address & 0x7Fu);
        f->registers[reg] = tx;
        if (reg == PMW_REG_SROM_ENABLE && tx == 0x18u) {
            f->registers[PMW_REG_SROM_ID] = f->srom_id_on_read;
        }
    } else {
        *rx = f->registers[f->address];
    }
    return true;
}

static void setup(fake_bus *f, pmw_device *d, bool enabled) {
    memset(f, 0, sizeof(*f));
    f->registers[PMW_REG_PRODUCT_ID] = PMW_EXPECTED_PRODUCT_ID;
    f->registers[PMW_REG_INVERSE_PRODUCT_ID] = PMW_EXPECTED_INVERSE_ID;
    f->srom_id_on_read = 0x04u;
    pmw_init(d, (pmw_bus){f, fake_cs, fake_reset, fake_delay, fake_time, fake_byte}, enabled);
}

static void transactions(void) {
    fake_bus f;
    pmw_device d;
    uint8_t data = 0xAA;
    setup(&f, &d, false);
    CHECK(pmw_probe_step(&d) == PMW_DISABLED);
    CHECK(!pmw_read(&d, 0, &data));
    CHECK(f.used == 0);
    pmw_init(&d, (pmw_bus){0}, true);
    CHECK(d.state == PMW_IO_ERROR);
    setup(&f, &d, true);
    CHECK(!pmw_read(&d, 0x80, &data));
    CHECK(!pmw_read(&d, 0, NULL));
    CHECK(!pmw_write(&d, 0x13, 0x1D));
    CHECK(!pmw_write(&d, 0x62, 0));
    CHECK(!pmw_write(&d, 0x50, 0));
    CHECK(!pmw_read(&d, 0x50, &data));
    CHECK(!pmw_read(&d, 0x62, &data));
    CHECK(f.used == 0);
    CHECK(pmw_write(&d, 0x0F, 7));
    CHECK(f.registers[0x0F] == 7);
    CHECK(!f.selected && !d.busy);
    CHECK(f.log[2].kind == 'D' && f.log[2].value == 1);
    CHECK(f.log[3].kind == 'B' && f.log[3].value == 0x8F);
    CHECK(f.log[5].kind == 'D' && f.log[5].value == 35);
    uint64_t ended = f.now;
    size_t n = f.used;
    f.reenter = &d;
    CHECK(pmw_read(&d, 0x0F, &data));
    CHECK(data == 7);
    CHECK(f.log[n].kind == 'D' && f.log[n].value == 180);
    CHECK(f.log[n + 1].time - ended >= 180);
    CHECK(f.log[n + 4].kind == 'D' && f.log[n + 4].value == 160);
    n = f.used;
    CHECK(pmw_read(&d, 0, &data));
    CHECK(data == 0x42);
    CHECK(f.log[n].kind == 'D' && f.log[n].value == 20);
    for (unsigned failure = 1; failure <= 2; ++failure) {
        setup(&f, &d, true);
        f.fail_at = failure;
        data = 0xAA;
        CHECK(!pmw_read(&d, 0, &data));
        CHECK(data == 0xAA);
        CHECK(!f.selected && !d.busy && d.state == PMW_IO_ERROR);
        n = f.used;
        CHECK(!pmw_read(&d, 0, &data));
        CHECK(f.used == n);
        setup(&f, &d, true);
        f.fail_at = failure;
        CHECK(!pmw_write(&d, 0x3A, 0x5A));
        CHECK(!f.selected && !d.busy && d.state == PMW_IO_ERROR);
    }
    puts("PASS PMW transactions: permission gate, address framing, 1/160/35/180/20 us delays, reentry, CS cleanup");
}

static void advance_probe(fake_bus *f, pmw_device *d) {
    CHECK(pmw_probe_step(d) == PMW_RESET_LOW);
    f->now += 999;
    CHECK(pmw_probe_step(d) == PMW_RESET_LOW);
    f->now += 1;
    CHECK(pmw_probe_step(d) == PMW_RESET_SETTLE);
    f->now += 49999;
    CHECK(pmw_probe_step(d) == PMW_RESET_SETTLE);
    f->now += 1;
    CHECK(pmw_probe_step(d) == PMW_POWER_SETTLE);
    CHECK(f->registers[0x3A] == 0x5A);
    f->now += 49999;
    CHECK(pmw_probe_step(d) == PMW_POWER_SETTLE);
    f->now += 1;
}

static void probe(void) {
    fake_bus f;
    pmw_device d;
    setup(&f, &d, true);
    advance_probe(&f, &d);
    CHECK(pmw_probe_step(&d) == PMW_NEEDS_AUTHORIZED_SROM);
    CHECK(d.product_id == 0x42 && d.inverse_id == 0xBD);
    CHECK(f.byte_count == 16); // one write, five drain reads, two identity reads
    size_t n = f.used;
    for (unsigned i = 0; i < 10; ++i) CHECK(pmw_probe_step(&d) == PMW_NEEDS_AUTHORIZED_SROM);
    CHECK(f.used == n);
    setup(&f, &d, true);
    f.registers[0] = 0;
    advance_probe(&f, &d);
    CHECK(pmw_probe_step(&d) == PMW_ID_MISMATCH);
    setup(&f, &d, true);
    f.registers[0x3F] = 0;
    advance_probe(&f, &d);
    CHECK(pmw_probe_step(&d) == PMW_ID_MISMATCH);
    for (unsigned failure = 1; failure <= 16; ++failure) {
        setup(&f, &d, true);
        f.fail_at = failure;
        (void)pmw_probe_step(&d);
        f.now += 1000;
        (void)pmw_probe_step(&d);
        f.now += 50000;
        (void)pmw_probe_step(&d);
        f.now += 50000;
        (void)pmw_probe_step(&d);
        CHECK(d.state == PMW_IO_ERROR && !f.selected && !d.busy);
    }
    puts("PASS PMW probe: reset deadlines, reset/drain/identity order, wrong IDs, all 16 byte faults, SROM block");
}

static void srom_and_motion_burst(void) {
    static uint8_t mock_srom[PMW_SROM_MAX_BYTES];
    for (size_t i = 0; i < sizeof(mock_srom); ++i) {
        mock_srom[i] = (uint8_t)((i * 29u + 0xA5u) & 0xFFu);
    }
    uint16_t good_crc = pmw_srom_checksum(mock_srom, sizeof(mock_srom));
    CHECK(pmw_srom_checksum(NULL, 10) == 0xFFFFu);
    CHECK(pmw_srom_checksum(mock_srom, 0) == 0xFFFFu);

    fake_bus f;
    pmw_device d;
    setup(&f, &d, true);
    advance_probe(&f, &d);
    CHECK(pmw_probe_step(&d) == PMW_NEEDS_AUTHORIZED_SROM);

    // Reject invalid parameters without changing state.
    pmw_srom_image bad_len = {mock_srom, 0, 0x04, good_crc, true};
    CHECK(!pmw_upload_srom(&d, NULL));
    CHECK(!pmw_upload_srom(&d, &bad_len));
    bad_len.length = PMW_SROM_MAX_BYTES + 1u;
    CHECK(!pmw_upload_srom(&d, &bad_len));
    bad_len.data = NULL;
    bad_len.length = 16;
    CHECK(!pmw_upload_srom(&d, &bad_len));
    CHECK(d.state == PMW_NEEDS_AUTHORIZED_SROM);

    // Checksum mismatch fails cleanly without touching SPI.
    unsigned before_bytes = f.byte_count;
    pmw_srom_image bad_crc = {mock_srom, sizeof(mock_srom), 0x04, (uint16_t)(good_crc ^ 1u), true};
    CHECK(!pmw_upload_srom(&d, &bad_crc));
    CHECK(d.state == PMW_SROM_FAILED && f.byte_count == before_bytes);

    // Full 4094-byte synthetic mock SROM upload.
    setup(&f, &d, true);
    advance_probe(&f, &d);
    CHECK(pmw_probe_step(&d) == PMW_NEEDS_AUTHORIZED_SROM);
    pmw_srom_image valid = {mock_srom, sizeof(mock_srom), 0x04, good_crc, true};
    CHECK(pmw_upload_srom(&d, &valid));
    CHECK(d.state == PMW_READY && d.srom_id == 0x04u);
    CHECK(f.srom_len == PMW_SROM_MAX_BYTES);
    CHECK(memcmp(f.srom_rx, mock_srom, PMW_SROM_MAX_BYTES) == 0);
    CHECK(f.min_srom_gap_us >= 15u);
    CHECK(f.srom_delay_seen == PMW_SROM_MAX_BYTES);
    CHECK(f.registers[PMW_REG_CONFIG2] == 0x00u);

    // CPI and LOD configuration.
    CHECK(pmw_set_cpi(&d, 800) && f.registers[PMW_REG_CONFIG1] == 7u);
    CHECK(pmw_set_cpi(&d, 1600) && f.registers[PMW_REG_CONFIG1] == 15u);
    CHECK(pmw_set_cpi(&d, 3200) && f.registers[PMW_REG_CONFIG1] == 31u);
    CHECK(!pmw_set_cpi(&d, 850));
    CHECK(pmw_set_lod(&d, 0x02u) && f.registers[PMW_REG_LIFT_CONFIG] == 0x02u);
    CHECK(pmw_set_lod(&d, 0x03u) && f.registers[PMW_REG_LIFT_CONFIG] == 0x03u);
    CHECK(!pmw_set_lod(&d, 0x05u));

    // Zero SROM_ID and mismatched SROM_ID both fail into PMW_SROM_FAILED.
    uint8_t tiny[8] = {1, 2, 3, 4, 5, 6, 7, 8};
    pmw_srom_image tiny_img = {tiny, sizeof(tiny), 0x04, 0, false};
    setup(&f, &d, true);
    f.srom_id_on_read = 0x00u;
    advance_probe(&f, &d);
    (void)pmw_probe_step(&d);
    CHECK(!pmw_upload_srom(&d, &tiny_img) && d.state == PMW_SROM_FAILED);

    setup(&f, &d, true);
    f.srom_id_on_read = 0x09u;
    advance_probe(&f, &d);
    (void)pmw_probe_step(&d);
    CHECK(!pmw_upload_srom(&d, &tiny_img) && d.state == PMW_SROM_FAILED);

    // Motion_Burst 12-byte read + axis transform + residual conservation.
    setup(&f, &d, true);
    advance_probe(&f, &d);
    (void)pmw_probe_step(&d);
    CHECK(pmw_upload_srom(&d, &tiny_img));
    CHECK(d.state == PMW_READY);

    pmw_motion_sample sample = {0};
    mouse_pending p = {0};
    int64_t expected_dx = 0, expected_dy = 0, drained_dx = 0, drained_dy = 0;
    uint8_t rep[MOUSE_REPORT_SIZE];
    const int16_t raw_x[4] = {120, -32768, 32767, -45};
    const int16_t raw_y[4] = {340, -1, -200, 32767};
    for (int i = 0; i < 4; ++i) {
        uint16_t ux = (uint16_t)raw_x[i];
        uint16_t uy = (uint16_t)raw_y[i];
        uint8_t pkt[PMW_BURST_BYTES] = {
            0x80u, 0x20u,
            (uint8_t)(ux & 0xFFu), (uint8_t)(ux >> 8),
            (uint8_t)(uy & 0xFFu), (uint8_t)(uy >> 8),
            95u, 110u, 200u, 12u, 0x12u, 0x34u
        };
        memcpy(f.burst_data, pkt, sizeof(pkt));
        f.saw_motbr_cmd = false;
        CHECK(pmw_motion_burst(&d, &sample));
        CHECK(f.saw_motbr_cmd && f.motbr_delay_us >= 35u);
        CHECK(sample.motion == 0x80u && sample.observation == 0x20u);
        CHECK(sample.dx == raw_x[i] && sample.dy == raw_y[i]);
        CHECK(sample.squal == 95u && sample.raw_sum == 110u);
        CHECK(sample.raw_max == 200u && sample.raw_min == 12u && sample.shutter == 0x1234u);
        int32_t tdx = 0, tdy = 0;
        mouse_transform_axes(sample.dx, sample.dy, 1, -1, false, &tdx, &tdy);
        mouse_accumulate(&p, tdx, tdy, 0);
        expected_dx += tdx;
        expected_dy += tdy;
        mouse_report_prepare(&p, rep);
        int32_t bx = p.x, by = p.y;
        mouse_report_commit(&p, rep);
        drained_dx += bx - p.x;
        drained_dy += by - p.y;
        CHECK(expected_dx == drained_dx + p.x && expected_dy == drained_dy + p.y);
    }
    while (mouse_report_pending(&p)) {
        mouse_report_prepare(&p, rep);
        int32_t bx = p.x, by = p.y;
        mouse_report_commit(&p, rep);
        drained_dx += bx - p.x;
        drained_dy += by - p.y;
    }
    CHECK(expected_dx == drained_dx && expected_dy == drained_dy && !p.saturated);

    // Every byte fault during Motion_Burst (1 cmd + 12 data bytes) leaves CS high & IO_ERROR.
    for (unsigned offset = 1; offset <= 13; ++offset) {
        setup(&f, &d, true);
        advance_probe(&f, &d);
        (void)pmw_probe_step(&d);
        CHECK(pmw_upload_srom(&d, &tiny_img));
        f.fail_at = f.byte_count + offset;
        CHECK(!pmw_motion_burst(&d, &sample));
        CHECK(d.state == PMW_IO_ERROR && !f.selected && !d.busy);
    }
    // Fault during SROM_Load_Burst leaves CS high & IO_ERROR.
    setup(&f, &d, true);
    advance_probe(&f, &d);
    (void)pmw_probe_step(&d);
    f.fail_at = f.byte_count + 10u; // inside burst after Config2 + SROM_Enable x2 + burst cmd
    CHECK(!pmw_upload_srom(&d, &tiny_img));
    CHECK(d.state == PMW_IO_ERROR && !f.selected && !d.busy);

    // Motion_Burst rejected when not READY.
    setup(&f, &d, true);
    advance_probe(&f, &d);
    (void)pmw_probe_step(&d);
    CHECK(!pmw_motion_burst(&d, &sample));
    puts("PASS SROM & Motion_Burst: 4094B upload (>=15us gap), CRC, ID faults, CPI/LOD, 12B burst (>=35us), conservation, byte faults");
}

int main(void) {
    debounce();
    quadrature();
    dpi();
    reports_and_boot();
    descriptor();
    axis_transform();
    led_indicator();
    transactions();
    probe();
    srom_and_motion_burst();
    printf("PASS all %u checks; host mocks only, no USB or physical sensor test\n", checks);
    return 0;
}
