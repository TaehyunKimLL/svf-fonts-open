**English** | [한국어](drawing-and-targets.ko.md)

# Choosing a face, drawing lines, targets and scaling

Up: [C renderer guide index](../c-renderer-guide.md) · Previous: [Getting started: build, first program, faces and embedding](getting-started.md) · Next: [Hangul composition, memory budget and compile-time switches](hangul-and-memory.md)

Numbered references (1–10) are in [References](../c-renderer-guide.md#참고-문헌--references).

## 6. Choosing a face for your target

A face is a file; its size, not its pixel size, decides where it fits. Measure the one you mean to use:

    python3 -I c/bench/mkface.py svf/dos/NEODG16A.SVF x.c --name x --profile mcu-strict && tail -2 x.c

The last line, `const uint32_t x_len = 15528u;`, is the number in the table below: the bytes you link. Measured on this
faces: array bytes use `mcu-strict` output; stream tables use the original file and default host build:

| Face | Cell, bits | Hangul | Array bytes | Cell bytes | Stream tables | Uno | CH582 | Pico | ESP32 |
|---|---|---|---:|---:|---:|---|---|---|---|
| `PAPLG16` | 18x18, 2 | none (ASCII, 149 glyphs) | 7,460 | 90 | 2,396 | yes | yes | yes | yes |
| `NEODG16G` | 16x16, 1 | jamo (composes all 11,172) | 10,124 | 32 | 5,129 | yes | yes | yes | yes |
| `NEODG16A` | 16x16, 1 | jamo | 15,528 | 32 | 8,153 | yes | yes | yes | yes |
| `NEODG16C` | 16x16, 1 | jamo | 19,088 | 32 | 9,721 | no | yes | yes | yes |
| `NDGPR16` (`svf/jamo-extra`) | 16x16, 1 | jamo | 25,532 | 32 | 15,519 | no | yes | yes | yes |
| `NEODG32` | 36x36, 1 | jamo | 30,616 | 180 | 8,153 | no | yes | yes | yes |
| `SGDAY16` (`svf/jamo-extra`) | 16x16, 1 | jamo | 38,204 | 32 | 23,117 | no | yes | yes | yes |
| `NSQRR16` (`svf/jamo-extra`) | 16x16, 1 | jamo | 53,204 | 32 | 30,365 | no | yes | yes | yes |
| `PAPLG18` | 18x18, 2 | jamo | 67,200 | 90 | 29,341 | no | yes | yes | yes |
| `NEODG16` | 16x16, 1 | precomposed (2,905 glyphs) | 127,908 | 32 | 46,492 | no | yes | yes | yes |
| `NGOTB15` | 16x16, 2 | precomposed (2,446 glyphs) | 178,352 | 64 | 39,148 | no | yes | yes | yes |
| `GBATB47` | 46x54, 2 | precomposed (2,446 glyphs) | 1,162,764 | 648 | 39,148 | no | no | yes | needs a bigger partition |

- **Hangul.** The jamo-set faces in the table compose pieces; coverage depends on the composition block ([section 10](hangul-and-memory.md#10-hangul-jamo-faces-and-syllable-composition)).
  A precomposed face stores a glyph per supported syllable. The arrays above make NEODG16 about 8.24 times the size
  of NEODG16A. For a small device, choose a jamo face that supports the required syllables.
- **Uno.** The ATmega328P provides 2 KiB SRAM.[3] The table assumes faces embedded in flash. Check final code,
  face, globals and stack together; use the AVR flash reads and build switches in [section 13.1](platforms-and-integration.md#131-arduino-uno-and-other-arduino-cores).
- **CH582.** The port's `link.ld` allocates 448 KiB flash and 32 KiB RAM. Include code and data copied from flash as well as the face.
- **Pico.** The Pico board has 2 MiB flash and Pico 2 has 4 MiB.[6] These face sizes fit that capacity, but check the entire image.
- **ESP32.** Embedded capacity depends on the partition table. The table assumes a 1 MiB app partition;
  GBATB47 alone exceeds it. Use a larger app partition or a separate data partition ([section 13.4](platforms-and-integration.md#134-esp32-esp-idf)).[5]
- **Streaming** (a file on SD, SPIFFS or disk) needs RAM for the tables (the column above, for the shipped file) plus
  an optional block cache; the Uno cannot (`NEODG16G` alone needs 5,129 bytes of tables, and the Uno build leaves the reader out).
- **RAM** for drawing is small: scratch is one cell for an unscaled mapped face (`Cell bytes`, [section 11](hangul-and-memory.md#11-memory-budget)) plus your frame buffer; scaling and streaming can need more scratch (sections 9 and 11).

## 7. Lines of text: chains, metrics, measuring

### 7.1 Fallback chains

```c
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "svf.h"

static uint8_t *slurp(const char *path, size_t *len)
{
    FILE *fp = fopen(path, "rb");
    long n;
    uint8_t *p;
    if (!fp) return NULL;
    if (fseek(fp, 0, SEEK_END) || (n = ftell(fp)) <= 0 ||
        (unsigned long)n > SIZE_MAX || fseek(fp, 0, SEEK_SET)) {
        fclose(fp); return NULL;
    }
    p = malloc((size_t)n);
    if (p && fread(p, 1, (size_t)n, fp) != (size_t)n) { free(p); p = NULL; }
    fclose(fp);
    *len = (size_t)n;
    return p;
}

int main(int argc, char **argv)
{
    if (argc < 2 || argc > 3) return 2;
    size_t len;
    uint8_t *bytes = slurp(argv[1], &len);
    svf_face face, latin_face, hangul_face;
    if (!bytes || svf_open_mapped(&face, bytes, len) != SVF_OK) return 1;
    hangul_face = face;
    size_t latin_len;
    uint8_t *latin_bytes = slurp(argc == 3 ? argv[2] : argv[1], &latin_len);
    if (!latin_bytes || svf_open_mapped(&latin_face, latin_bytes, latin_len) != SVF_OK) {
        free(latin_bytes); free(bytes); return 1;
    }
    (void)latin_face; (void)hangul_face;
    svf_face *base_faces[] = {&face};
    svf_chain base_chain = {0};
    base_chain.faces = base_faces; base_chain.count = 1;
    (void)base_chain;
    uint8_t scratch[4096], pix[64 * 24 * 4] = {0};
    uint8_t *surface_pixels = pix;
    int pitch = 64 * 4, width = 64, height = 24;
    size_t scratch_len = sizeof scratch;
    (void)surface_pixels; (void)pitch; (void)width; (void)height;
    (void)scratch; (void)scratch_len;

svf_face *faces[2] = { &latin_face, &hangul_face };
svf_chain chain = {0};
chain.faces = faces;
chain.count = 2;
chain.missing_advance = 8;      /* pixels to advance for a code point no face has (nothing is drawn) */
svf_target target;
svf_extent extent;
const char *text = "SVF 한글";
if (svf_target_init(&target, SVF_T_GRAY8, pix, sizeof pix, 64, 24, 64) != SVF_OK ||
    svf_measure_utf8(&chain, text, strlen(text), &extent) != SVF_OK ||
    svf_draw_utf8(&chain, text, strlen(text), 0, 20, &target, scratch, scratch_len) != SVF_OK)
    return 1;
printf("faces=%u width=%d scratch=%zu\n", (unsigned)chain.count, extent.width,
       svf_chain_scratch_bytes(&chain));
    free(latin_bytes); free(bytes);
    return 0;
}
```

Each code point is drawn by the first face for which `svf_has` is true. Order matters: put the face whose style you want
for shared characters (digits, punctuation) first. A `chain.faces` that is `NULL`, a `count` of 0, or a NULL entry makes
the chain "without faces": calls using it return `SVF_E_ARG` and draw nothing.

Run the complete chain example as `./chain svf/dos/NEODG16A.SVF svf/dos/PAPLG16.SVF`. Omitting the second argument opens the same file twice to demonstrate the call sequence.

### 7.2 Marks, advances, invalid UTF-8

- Advances come from the face's metrics table (variable width); a face without one advances by the cell width. A composed
  syllable advances by the jamo block's syllable advance (or the cell width).
- Supported combining marks do not advance. They start at the current pen, shifted left by `min(-bearing_x, cell_w)`
  only when face flag bit 2 is set and `bearing_x < 0`. The default predicate covers U+0300..U+036F;
  supply `chain.is_mark` for other ranges. A code point absent from every face advances `missing_advance`, even if it is a mark.
- Invalid UTF-8 never crashes and never reads past `len`: each bad subpart is drawn as U+FFFD if a face has it, else skipped
  without advancing. NUL is an ordinary code point (`len` bytes are drawn, not a C string).

### 7.3 Measuring before drawing

`svf_measure_utf8(&chain, s, len, &e)` gives `e.width`, `e.ascent`, `e.descent` using exactly the layout rules of the
draw, without reading any glyph (so it is cheap, and a streamed face does no I/O). Use it for centring, right-aligning,
word wrap and for sizing the buffer you draw into. `e.width` is the pen's **travel**, not the extent of the ink: the
last cell can reach past it (up to a cell width), so add `svf_cell_w(face)` when you size a buffer ([section 3](getting-started.md#3-a-complete-first-program)). Words and lines are yours: the library draws one line at a time and
knows nothing about wrapping.

## 8. Targets: where the pixels go

A target converts each drawn pixel's coverage to your format. You choose the kind with `svf_target_init`:

    svf_err svf_target_init(svf_target *t, svf_target_kind kind, uint8_t *buf, size_t buf_len,
                            int16_t w, int16_t h, uint16_t stride);

| You draw to | Use | Notes |
|---|---|---|
| A 32-bit framebuffer or SDL surface (B, G, R, X in memory: the dword `0x00RRGGBB` on a little-endian machine) | `SVF_T_XRGB8888` | set `t.fg888`, `t.bg888` as `0x00RRGGBB` |
| 24-bit | `SVF_T_RGB888` | same fields |
| 16-bit colour LCD | `SVF_T_RGB565` / `SVF_T_RGB555` | `t.fg565`, `t.bg565`; `SVF_TF_RGB16_BIGENDIAN` in `t.flags` for high byte first (its older name, `SVF_TF_565_BIGENDIAN`, is the same bit) |
| A palette mode (VGA mode 13h, VBE 8 bpp, SDL CLUT8) | `SVF_T_INDEXED8` | `t.index_base`, `t.index_levels` select a ramp of palette entries |
| SSD1306 pages | `SVF_T_MONO_PAGE` | bit `y & 7` of `buf[(y >> 3) * stride + x]` |
| 1 bpp bitmap rows | `SVF_T_MONO_ROW` | MSB first |
| 1/2/4/8-bit grey | `SVF_T_GRAY` | `t.gray_bits`; MSB first, or `SVF_TF_GRAY_LSB_FIRST` |
| One byte of coverage per pixel | `SVF_T_GRAY8` | a mask you composite yourself |
| **Anything else** | `SVF_T_COVERAGE_CB` | a callback receives `(x, y, coverage)` |

How the kinds treat existing pixels is exact and documented above `svf_target` in `svf.h`. The short version:

- Colour kinds (`RGB565`, `RGB555`, `XRGB8888`, `RGB888`) **do not read the existing pixel**. They write the blend of
  `bg` and `fg` by coverage, so `bg` must be the colour the background really is. Draw on a plain background, or use the
  callback kind to blend over arbitrary content.
- `GRAY8`, `INDEXED8`, `GRAY` keep the maximum of the existing value and the new one. For `INDEXED8` that means the text
  shows only where the existing index is lower than the ink's: put the background index below the ramp
  `index_base + 1 .. index_base + index_levels`.
- `MONO_*` set bits when coverage is at least `t.mono_threshold` (default 128) and never clear bits.
- Only pixels inside the clip rectangle (`t.clip_x0..clip_y1`, half-open, default the whole target) are written; no byte
  of a neighbouring pixel and no row padding is touched.

How a 2 bpp level becomes a colour on each kind (the exact blend and rounding, the mono threshold per level), with
figures, and which bpp suits which display: [Anti-aliasing](../anti-aliasing.md#23-from-level-to-colour).

### 8.1 Colour text on a 32-bit surface

```c
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "svf.h"

static uint8_t *slurp(const char *path, size_t *len)
{
    FILE *fp = fopen(path, "rb");
    long n;
    uint8_t *p;
    if (!fp) return NULL;
    if (fseek(fp, 0, SEEK_END) || (n = ftell(fp)) <= 0 ||
        (unsigned long)n > SIZE_MAX || fseek(fp, 0, SEEK_SET)) {
        fclose(fp); return NULL;
    }
    p = malloc((size_t)n);
    if (p && fread(p, 1, (size_t)n, fp) != (size_t)n) { free(p); p = NULL; }
    fclose(fp);
    *len = (size_t)n;
    return p;
}

int main(int argc, char **argv)
{
    if (argc != 2) return 2;
    size_t len;
    uint8_t *bytes = slurp(argv[1], &len);
    svf_face face, latin_face, hangul_face;
    if (!bytes || svf_open_mapped(&face, bytes, len) != SVF_OK) return 1;
    latin_face = face; hangul_face = face;
    (void)latin_face; (void)hangul_face;
    svf_face *base_faces[] = {&face};
    svf_chain base_chain = {0};
    base_chain.faces = base_faces; base_chain.count = 1;
    (void)base_chain;
    uint8_t scratch[4096], pix[64 * 24 * 4] = {0};
    uint8_t *surface_pixels = pix;
    int pitch = 64 * 4, width = 64, height = 24;
    size_t scratch_len = sizeof scratch;
    (void)surface_pixels; (void)pitch; (void)width; (void)height;
    (void)scratch; (void)scratch_len;
    svf_chain chain = base_chain;
    (void)chain;

svf_target t;
if (svf_target_init(&t, SVF_T_XRGB8888, surface_pixels, (size_t)pitch * height,
                    (int16_t)width, (int16_t)height, (uint16_t)pitch) != SVF_OK) return 1;
t.fg888 = 0x00FFC000;      /* amber text */
t.bg888 = 0x00000020;      /* the background colour the caller knows */
for (size_t i = 0; i < sizeof pix; i += 4) {
    pix[i] = 0x20; pix[i + 1] = 0; pix[i + 2] = 0; pix[i + 3] = 0;
}
if (svf_draw_utf8(&chain, "SVF 한글", strlen("SVF 한글"), 0, 20,
                  &t, scratch, scratch_len) != SVF_OK) return 1;
printf("status=%u scratch=%zu\n", (unsigned)svf_status(&face), svf_chain_scratch_bytes(&chain));
    free(bytes);
    return 0;
}
```

`stride` is a `uint16_t` number of bytes, so a 32-bit target is at most 16,383 pixels wide. The pixel's **memory order is
B, G, R, X on every host**; as one native 32-bit value that is `0x00RRGGBB` only on a little-endian host. The core writes the same four bytes on a big-endian host.

### 8.2 The callback target: the universal adapter

When your pixel format is not one of the above, or you want to blend over existing content, or the destination is another
library's surface, use the callback. The library calls `plot(ctx, x, y, coverage)` once per cell for each pixel with coverage above
0 inside the clip, row by row, with no buffer involved. This example blends white text with existing pixels in a 32-bit surface (it reads and writes memory bytes B, G, R, X directly):

```c
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "svf.h"

static uint8_t *slurp(const char *path, size_t *len)
{
    FILE *fp = fopen(path, "rb");
    long n;
    uint8_t *p;
    if (!fp) return NULL;
    if (fseek(fp, 0, SEEK_END) || (n = ftell(fp)) <= 0 ||
        (unsigned long)n > SIZE_MAX || fseek(fp, 0, SEEK_SET)) {
        fclose(fp); return NULL;
    }
    p = malloc((size_t)n);
    if (p && fread(p, 1, (size_t)n, fp) != (size_t)n) { free(p); p = NULL; }
    fclose(fp);
    *len = (size_t)n;
    return p;
}

typedef struct { uint8_t *pix; int pitch; uint32_t fg; } Surf;      /* your surface */

static void plot(void *ctx, int16_t x, int16_t y, uint8_t cov)
{
	Surf *s = ctx;
	uint8_t *px = s->pix + (size_t)y * s->pitch + 4 * (size_t)x;
	for (int c = 0; c < 3; ++c) {                              /* B, G, R */
		uint32_t b = px[c], f = (s->fg >> (8 * c)) & 255;
		px[c] = (uint8_t)((b * (255 - cov) + f * cov + 127) / 255);
	}
}

int main(int argc, char **argv)
{
    if (argc != 2) return 2;
    size_t len;
    uint8_t *bytes = slurp(argv[1], &len);
    svf_face face, latin_face, hangul_face;
    if (!bytes || svf_open_mapped(&face, bytes, len) != SVF_OK) return 1;
    latin_face = face; hangul_face = face;
    (void)latin_face; (void)hangul_face;
    svf_face *base_faces[] = {&face};
    svf_chain base_chain = {0};
    base_chain.faces = base_faces; base_chain.count = 1;
    (void)base_chain;
    uint8_t scratch[4096], pix[64 * 24 * 4] = {0};
    uint8_t *surface_pixels = pix;
    int pitch = 64 * 4, width = 64, height = 24;
    size_t scratch_len = sizeof scratch;
    (void)surface_pixels; (void)pitch; (void)width; (void)height;
    (void)scratch; (void)scratch_len;
    svf_chain chain = base_chain;
    (void)chain;

Surf s = { pix, 64 * 4, 0x00FFFFFF };
svf_target t;
if (svf_target_init(&t, SVF_T_COVERAGE_CB, NULL, 0, 64, 24, 0) != SVF_OK) return 1;
t.plot = plot;
t.ctx = &s;
if (svf_draw_utf8(&chain, "가A", strlen("가A"), 2, 16, &t, scratch, scratch_len) != SVF_OK) return 1;
printf("status=%u scratch=%zu\n", (unsigned)svf_status(&face), svf_chain_scratch_bytes(&chain));
    free(bytes);
    return 0;
}
```

`plot` must be set before drawing (else `SVF_E_ARG`). Where two cells overlap on one pixel (a mark over its base) the callback
is called once per cell, so a blending callback composes both, which is what you want.

## 9. Scaling

Set `chain.scale_num` and `chain.scale_den` (each 1 to 16; 0 and 0 mean 1/1). A whole multiple (`2/1`, `3/1`) draws every
source pixel as an N x N block, so bitmap edges stay hard. Any other ratio is area-averaged into 8-bit coverage, so
`3/2` of a 1 bpp face gets grey edge pixels (use a colour or grey target for it; on a mono target the threshold decides).
Lengths scale with rounding half up (symmetric), so the measured extent equals what is drawn. `x`, `y_baseline` and the clip
are always in output pixels.

Scratch grows with scaling. A scaled line needs, for the largest face of the chain, **twice the stored cell plus the
scaled cell**:

    scratch = 2 * svf_cell_bytes(face) + ceil(cell_w * num / den) * ceil(cell_h * num / den)

The scaled cell is 8-bit coverage, one byte a pixel; the formula is the same for a mapped and a streamed face, with or
without a block cache (at 1/1 the need is one cell, two for a streamed face without a cache). `svf_chain_scratch_bytes`
computes it: always recompute after changing the scale. Measured for the 16x16 1 bpp `NEODG16A` (a 32 byte cell): 3/2
needs 2 x 32 + 24 x 24 = 640 bytes, 2/1 needs 2 x 32 + 32 x 32 = 1,088, 1/2 needs 2 x 32 + 8 x 8 = 128.

For small MCU builds `-DSVF_NO_SCALE` removes scaling entirely (any ratio but n/n is then `SVF_E_ARG`), and the fast
scaler's stack frame is about 610 to 680 bytes; see `svf.h` "Scaling" before using it on a 2 KB RAM chip.

---

Up: [C renderer guide index](../c-renderer-guide.md) · Previous: [Getting started: build, first program, faces and embedding](getting-started.md) · Next: [Hangul composition, memory budget and compile-time switches](hangul-and-memory.md)
