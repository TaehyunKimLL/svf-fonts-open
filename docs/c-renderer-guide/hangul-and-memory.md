**English** | [한국어](hangul-and-memory.ko.md)

# Hangul composition, memory budget and compile-time switches

Up: [C renderer guide index](../c-renderer-guide.md) · Previous: [Choosing a face, drawing lines, targets and scaling](drawing-and-targets.md) · Next: [Platforms, existing text paths, testing and troubleshooting](platforms-and-integration.md)

Numbered references (1–10) are in [References](../c-renderer-guide.md#참고-문헌--references).

## 10. Hangul: jamo faces and syllable composition

A **precomposed** face stores one glyph per syllable it covers. A **jamo-set** face (header flag bit 1, `svf_is_jamo(f)`)
stores a few hundred small pieces and a table that says which pieces form each syllable. `svf_draw_utf8` composes
U+AC00..U+D7A3 from two or three pieces, taking the maximum coverage per pixel. Compatibility jamo U+3131..U+3163
use their single designated piece. You do nothing special; just draw Hangul text. One qualification: the syllable table can be partial. A version 3 JMAP block
that is SPARSE (a bitmap and its entries) or LIST (a sorted list of up to 255 exceptions) and has **no fallback** block
composes only the syllables it lists: `svf_has` is 0 for the others and they are drawn as missing glyphs
(`missing_advance`); with a fallback block, a syllable the table does not list goes to the fallback. Dense JMAP and
version 1 and 2 blocks cover all 11,172.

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

if (svf_is_jamo(&face)) {
	uint16_t pieces[3];
	int n = svf_jamo_pieces(&face, 0xD55C /* 한 */, pieces);   /* 3: initial, medial, final */
	for (int i = 0; i < n; i++)
		printf("piece %u\n", (unsigned)pieces[i]);               /* glyph U+F0000 + number in the face */
}
size_t cell_len = svf_chain_scratch_bytes(&chain);
uint8_t *cell = malloc(cell_len);
if (!cell || svf_glyph(&face, 0xD55C, cell, cell_len) != SVF_OK) {
    free(cell); free(bytes); return 1;
}
free(cell);
printf("status=%u scratch=%zu\n", (unsigned)svf_status(&face), svf_chain_scratch_bytes(&chain));
    free(bytes);
    return 0;
}
```

`svf_glyph` and `svf_compose` return the cell of one code point without a target: useful for caching glyphs in your own
atlas.

### 10.1 What your build reads

Jamo blocks come in versions 1, 2 and 3 (JMAP, with a LIST form). The default desktop/DOS/WASM/SDL build reads them
all (but not under `-DSVF_SMALL`, section 12). A small-MCU build reads fewer (see the table in [c/README.md](../../c/README.md), "Jamo sets: what each build reads").
An unread composition block sets a status bit. A supported JSET fallback still composes syllables; without one, the
face opens **plain**. Check `svf_status`, `svf_is_jamo` and `svf_has` for the required code points at load time.

### 10.2 The composed-syllable cache

Composing costs a few table lookups and a merge per syllable. For text that repeats (a UI, a dialogue box redrawn every
frame) give the chain a cache:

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

static uint8_t syl[4096];                       /* slots of (8 + the largest cell bytes of the chain's faces) */
svf_chain_cache(&chain, syl, sizeof syl);
chain.scale_num = 3; chain.scale_den = 2;
size_t need = svf_chain_scratch_bytes(&chain);
if (need > sizeof scratch) return 1;
const svf_target_kind kinds[] = {SVF_T_GRAY8, SVF_T_MONO_ROW, SVF_T_RGB565};
const uint16_t strides[] = {64, 8, 128};
for (unsigned k = 0; k < 3; ++k) {
    svf_target t;
    memset(pix, 0, sizeof pix);
    if (svf_target_init(&t, kinds[k], pix, sizeof pix, 64, 24, strides[k]) != SVF_OK) return 1;
    t.fg565 = 0xffff; t.bg565 = 0;
    t.clip_x0 = 2; t.clip_x1 = 62;
    if (svf_draw_utf8(&chain, "한글", strlen("한글"), 0, 20, &t, scratch, need) != SVF_OK) return 1;
    unsigned nonzero = 0;
    for (size_t j = 0; j < sizeof pix; ++j) nonzero += pix[j] != 0;
    printf("kind=%d scratch=%zu nonzero=%u\n", (int)kinds[k], need, nonzero);
}

    free(bytes);
    return 0;
}
```

Pixels are identical with or without it. It matters most for streamed faces: a cached syllable causes no reads at all.
Non-composed cells, such as Latin glyphs, do not use this cache and can still cause reads on a repeated line. The cache is round robin with a linear lookup: tens of slots suit small targets; thousands do not. Call
`svf_chain_cache` again after you change `chain.faces` or reopen a face.

## 11. Memory budget

All memory is yours. Add up:

| Item | Size |
|---|---|
| `svf_face` | `sizeof(svf_face)`: 96 bytes on a 64-bit host with `SVF_JMAP` (80 without; smaller on MCUs; use `sizeof` for the actual ABI) |
| `svf_chain`, `svf_target` | a few tens of bytes each |
| Scratch | `svf_chain_scratch_bytes(&chain)`: one cell (`svf_cell_bytes`), twice that for a streamed face without a block cache; when scaling, **twice the cell plus the scaled cell** ([section 9](drawing-and-targets.md#9-scaling)) |
| Streamed face | `svf_stream_tables_size(...)` for the tables, plus `slots * (block_size + 8)` for the optional cache |
| Syllable cache | `slots * (8 + largest cell bytes)` |
| Target buffer | `rows * stride` (or none for the callback kind) |
| Mapped face | the file itself, in RAM or flash (a flash-resident `const` array or PROGMEM face needs no RAM copy, [section 5](getting-started.md#5-embedding-a-face)) |
| Stack | the scaler's own frame: about 610 bytes on AVR, 680 on Cortex-M0+ with the default fast scaler |

A 16x16 1 bpp cell is 32 bytes; a 24x24 2 bpp cell is 144 bytes.

## 12. Compile-time switches: three recipes

Switches are `-D` flags given to **every** source ([section 2](getting-started.md#2-getting-the-library-into-your-build)). You almost never need them on a desktop. The ones that
matter for choosing a recipe:

- **Desktop, DOS, WASM, SDL, ScummVM-class applications: no switches.** Everything is on.
- **A small MCU with one display:** `-DSVF_NO_SCALE -DSVF_NO_STREAM -DSVF_TARGETS=<one kind's bit> -DSVF_JSET_V2=0
  -DSVF_LAYOUTS=SVF_LAYOUT_MCU_STRICT`, and write faces with the matching profile (`tools/jamoset.py`
  `mcu-strict`; the shipped faces already have that layout, `c/bench/mkface.py --profile mcu-strict` shrinks their
  offsets, [section 5](getting-started.md#5-embedding-a-face)). The Arduino Uno build uses exactly this: see [c/ports/arduino/README.md](../../c/ports/arduino/README.md).
- **Smallest code on any CPU:** `-DSVF_SMALL` turns off the speed-oriented fast paths (word merge, the GRAY8 table, the
  fast scaler, the nibble popcount table); pixels are identical, only speed is lost. **It also changes what the build
  reads**: it flips the *defaults* of `SVF_JMAP`, `SVF_JMAP_LIST`, `SVF_JMAP_RECOG` and `SVF_JSET_BIG` to 0 (they are 1 in
  default desktop/DOS/WASM builds). A `SVF_SMALL` build on a desktop, DOS or WASM therefore
  no longer reads version 3 (JMAP, LIST) jamo blocks or the BIG limits: a face that needs them opens **plain**, with
  `SVF_FACE_JSET_BAD` set (`SVF_FACE_JMAP_UNREAD` only with `-DSVF_JMAP_RECOG=1`), and draws no Hangul. Add `-DSVF_JMAP=1 -DSVF_JSET_BIG=1`
  (`SVF_JMAP_LIST` follows `SVF_JMAP`) if you need them.

The complete switch table with defaults per toolchain is in [c/README.md](../../c/README.md), "Compile-time switches", and
the sizes each configuration produces are in `c/cross/SIZES.md`.

| Macro | Default and effect |
|---|---|
| `SVF_SMALL` | Undefined. Defining it reduces fast paths and disables JMAP/BIG defaults; `=0` still counts as defined. |
| `SVF_JMAP` | 1 on desktop/DOS/WASM, 0 on AVR/MCU/SMALL. Version 3 mapping reader; affects `svf_face` size. |
| `SVF_JMAP_LIST` | Follows `SVF_JMAP`. LIST reader; 1 without JMAP is a compile error. |
| `SVF_JMAP_RECOG` | 1 on desktop/DOS/WASM, 0 on MCU/SMALL. Recognizes JMAP and uses its fallback even without the JMAP reader. |
| `SVF_JSET_BIG` | 1 on desktop/DOS/WASM, 0 on MCU/SMALL. Widens class and set limits. |
| `SVF_JSET_V1`, `SVF_JSET_V2` | V1 is 1; V2 is 0 on AVR and 1 elsewhere. At least one of V1, V2 or JMAP must be enabled. The CH582 port explicitly disables V2. |
| `SVF_JSET_TRUSTED` | 0. Use 1 only for validated embedded faces; skips table-content validation. |
| `SVF_JSET_POP4` | Normally 1, 0 on AVR/SMALL. Selects the V2 popcount implementation. |
| `SVF_NO_STREAM`, `SVF_NO_SCALE` | Undefined; defining either removes that feature. |
| `SVF_LAYOUTS` | All valid layouts by default; for example restrict to `SVF_LAYOUT_MCU_STRICT`. |
| `SVF_TARGETS` | `0x3ff`. OR target bits: GRAY8 `0x001`, MONO_PAGE `0x002`, MONO_ROW `0x004`, RGB565 `0x008`, CB `0x010`, INDEXED8 `0x020`, RGB555 `0x040`, XRGB8888 `0x080`, RGB888 `0x100`, GRAY `0x200`. |
| `SVF_RD8(p)` | Ordinary memory read; override with `pgm_read_byte(p)` for AVR PROGMEM. |
| `SVF_MERGE_WORDS`, `SVF_GRAY8_LUT1`, `SVF_SCALE_FAST`, `SVF_WORD_STORE` | CPU/SMALL-dependent optimizations; see [svf.h](../../c/include/svf.h) for exact defaults. Pixel semantics stay the same. |

---

Up: [C renderer guide index](../c-renderer-guide.md) · Previous: [Choosing a face, drawing lines, targets and scaling](drawing-and-targets.md) · Next: [Platforms, existing text paths, testing and troubleshooting](platforms-and-integration.md)
