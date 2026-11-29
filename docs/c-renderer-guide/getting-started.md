**English** | [한국어](getting-started.ko.md)

# Getting started: build, first program, faces and embedding

Up: [C renderer guide index](../c-renderer-guide.md) · Next: [Choosing a face, drawing lines, targets and scaling](drawing-and-targets.md)

Numbered references (1–10) are in [References](../c-renderer-guide.md#참고-문헌--references).

## 2. Getting the library into your build

The library is five source files, one private header and one public header. It has no dependency.

    c/include/svf.h
    c/src/svf_face.c  svf_jamo.c  svf_stream.c  svf_draw.c  svf_scale.c   (+ svf_internal.h)

Three ways to use it:

1. **Compile the sources into your program.** Add `c/src/*.c` to your build and `-I c/include`. This is what the
   examples here do:

       gcc -std=c99 -I c/include my_app.c c/src/*.c -o my_app

2. **Build the static library** with the supplied Makefile: `make -C c` writes `libsvf.a` (and the `svfdump` tool) to `c/build`; `O=DIR` moves them.
3. **Vendor or submodule it.** The code is MIT-licensed (the faces under `svf/` are OFL; see
   [NOTICE.md](../../NOTICE.md)). A project such as ScummVM can add the repository as a git submodule and compile the
   sources with its own build system.

**One rule matters above all: every source file that includes `svf.h`, and every library source, must be compiled with
the same `-D` switches.** `SVF_JMAP` changes the size of `svf_face`; mixing builds corrupts memory. Put the switches in
one place (a project-wide flags variable, or a small header you force-include).

On a desktop (any compiler that defines `__unix__`, `_WIN32` or `__APPLE__`), a DOS build (`__DJGPP__`) and a WASM
build (`__EMSCRIPTEN__`) you need no switches: the defaults are the full feature set (every target kind, streaming,
scaling, every jamo block version). You set switches there only to *remove* things. **Any other target gets the
small-device defaults**: an MCU, bare metal, or a compiler that defines none of those macros reads no version 3 (JMAP,
LIST) jamo block and no BIG limits, so a face that needs them opens plain; set what you need explicitly (`-DSVF_JMAP=1`
and the others of [section 12](hangul-and-memory.md#12-compile-time-switches-three-recipes)). `-DSVF_SMALL` has the same effect on a desktop ([section 12](hangul-and-memory.md#12-compile-time-switches-three-recipes)).

### 2.1 Setting options in CMake and Makefiles

Propagate definitions from a CMake library target with `PUBLIC` so the application and library agree on header struct sizes.
Set `SVF_ROOT` to the absolute path of the SVF sources. This target builds the library alone.

```cmake
cmake_minimum_required(VERSION 3.16)
project(svf_embed C)
set(SVF_ROOT "" CACHE PATH "SVF source directory")
file(GLOB SVF_SOURCES CONFIGURE_DEPENDS "${SVF_ROOT}/c/src/*.c")
add_library(svf STATIC ${SVF_SOURCES})
target_include_directories(svf PUBLIC "${SVF_ROOT}/c/include")
target_compile_features(svf PUBLIC c_std_99)
target_compile_definitions(svf PUBLIC SVF_JMAP=1 SVF_JMAP_LIST=1)
```

```sh
cmake -S /path/to/project -B /tmp/svf-cmake -DSVF_ROOT="$PWD"
cmake --build /tmp/svf-cmake
make -C c O=/tmp/svf-make lib CFLAGS='-O2 -DSVF_JMAP=1 -DSVF_JMAP_LIST=1'
```

In a custom Makefile, apply the same `CPPFLAGS` to the application and all five C sources. The supplied `c/Makefile` accepts definitions through `CFLAGS`. For Arduino use the port build script or global extra flags; for ESP-IDF set definitions on `${COMPONENT_LIB}`. With the Pico SDK, use `target_compile_definitions` on the application target separately from SDK initialization; do not overwrite `CMAKE_C_FLAGS`. [Section 13](platforms-and-integration.md#13-platforms) gives each port’s commands.

## 3. A complete first program

This program opens a face file, draws a mixed Hangul/Latin line into an 8-bit buffer, and prints it as text. Save it as
`ex1.c`:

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
	if (argc < 2) { fprintf(stderr, "usage: ex1 FACE [TEXT]\n"); return 2; }
	size_t len;
	uint8_t *bytes = slurp(argv[1], &len);
	svf_face face;
	svf_err err = bytes ? svf_open_mapped(&face, bytes, len) : SVF_E_IO;
	if (err != SVF_OK) { fprintf(stderr, "open failed: %d\n", (int)err); return 1; }

	svf_face *faces[1] = { &face };
	svf_chain chain = {0};            /* zeroed: scale 1/1, default marks, no cache */
	chain.faces = faces;
	chain.count = 1;

	const char *text = argc > 2 ? argv[2] : "SVF 안녕";
	svf_extent e;
	if (svf_measure_utf8(&chain, text, strlen(text), &e) != SVF_OK) return 1;
	/* e.width is the pen's travel, not the ink: the last cell can reach past it, so leave a cell's width of room */
	int w = e.width + svf_cell_w(&face) + 2, h = e.ascent + e.descent + 2;
	if (w <= 0 || w > 32767 || h <= 0 || h > 32767) return 1;
	uint8_t *pix = calloc((size_t)w * h, 1);
	size_t need = svf_chain_scratch_bytes(&chain);
	uint8_t *scratch = malloc(need);

	if (!pix || !scratch) { free(scratch); free(pix); free(bytes); return 1; }
	svf_target t;
	if (svf_target_init(&t, SVF_T_GRAY8, pix, (size_t)w * h, (int16_t)w, (int16_t)h, (uint16_t)w) != SVF_OK) return 1;
	err = svf_draw_utf8(&chain, text, strlen(text), 1, (int16_t)(1 + e.ascent), &t, scratch, need);
	/* Check every error; streamed glyphs can also fail record validation. */

	for (int y = 0; y < h; y++) {
		for (int x = 0; x < w; x++) putchar(pix[y * w + x] > 127 ? '#' : pix[y * w + x] ? '+' : '.');
		putchar('\n');
	}
	free(scratch); free(pix); free(bytes);
	return err == SVF_OK ? 0 : 1;
}
```

Build and run it on a shipped face:

    gcc -std=c99 -Wall -Wextra -I c/include ex1.c c/src/*.c -o ex1
    ./ex1 svf/dos/NEODG16A.SVF

Output (a 16x16 jamo-set face; its Hangul is composed from pieces at draw time):

    ..................................................................................
    ..................................................................................
    ....................................####....##....##.........##...................
    ..#####..##...##..######...........##..##...##....##.........##...................
    .##...##.##...##.##...............##....##..##....##......#####...................
    .##......##...##.##...............##....##..#####.##.........##...................
    .##......##...##.##...............##....##..##....##......#####...................
    ..#####..##...##.######............##..##...##....##.........##...................
    ......##.##...##.##.................####....##.....#######...##...................
    ......##.##...##.##...............................................................
    ......##.##...##.##................##................########.....................
    .##...##..##.##..##................##..............###......###...................
    ..#####....###...##................##..............##........##...................
    ...................................##..............###......###...................
    ....................................##########.......########.....................
    ..................................................................................
    ..................................................................................
    ..................................................................................

What it shows, step by step:

- `svf_open_mapped` validates the whole file; a face that opens with the default validation settings is safe to draw. The return value says why a file was
  refused (`SVF_E_MAGIC`, `SVF_E_VERSION`, ...).
- `svf_measure_utf8` gives the line's extent without reading a glyph: `e.width` is the **pen's travel** (the sum of the
  advances), not the width of the ink; `e.ascent` and `e.descent` are the rows the cells reach above and below the
  baseline (whole cells, not only the rows that have ink). Here 64 x (12 + 4); glyph `dy` also affects the vertical extent. `e.width` saturates at 32,767, so split long lines.
- That is why the buffer is `e.width + svf_cell_w(&face) + 2` wide, not `e.width + 2`: a glyph can have ink beyond its
  advance (PAPLG16's `f` reaches 3 pixels past it, measured), so the last cell can need up to a cell width more, and a
  combining mark first in a line can start left of `x`. The library clips to the target, so nothing outside is
  written; too small a buffer cuts ink off instead of corrupting memory.
- The baseline row passed to `svf_draw_utf8` is `1 + e.ascent`: the extent's ascent, plus the 1-pixel margin we left.
- The target needs `buf_len` of at least `rows * stride`; `svf_target_init` checks it and refuses (`SVF_E_ARG`) if it is
  short, if the kind is not compiled into this build, or if the stride is too small.

## 4. Faces: mapped and streamed

There are two ways to open a face. After that every call is the same.

### 4.1 Mapped: the whole file is addressable

    svf_err svf_open_mapped(svf_face *f, const uint8_t *data, size_t len);

Use it when the face is in RAM, in flash (`const` array), or in PROGMEM. The library reads `data` **in place**: the bytes
must stay valid and unchanged for as long as the face is used (a glyph's record is drawn without being re-checked). On
AVR, build the library with `-include avr/pgmspace.h '-DSVF_RD8(p)=pgm_read_byte(p)'` so every face read goes through
`pgm_read_byte`.

On a desktop you can `fread` the file into a heap buffer (section 3), or `mmap` it. Keep the buffer alive.

### 4.2 Streamed: the file stays on disk, an SD card or the network

    size_t svf_stream_tables_size(svf_read_fn rd, void *ctx, uint32_t file_len, svf_err *err);
    svf_err svf_open_stream(svf_face *f, svf_read_fn rd, void *ctx, uint32_t file_len,
                            uint8_t *tables, size_t tables_len,
                            uint8_t *cache, size_t cache_len, uint16_t block_size);

You supply a read callback, a buffer for the file's tables (the header, the code point table, metrics, the jamo block, the
glyph offset table) and optionally a block cache. Glyph rows are read when drawn. This is what the DOS programs do, so a
1 MiB face does not need 1 MiB of RAM.

```c
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <limits.h>
#include "svf.h"

static long rd(void *ctx, uint32_t off, uint8_t *dst, uint32_t len)
{
#if LONG_MAX < UINT32_MAX
    if (off > (uint32_t)LONG_MAX) return -1;
#endif
    return fseek((FILE *)ctx, (long)off, SEEK_SET) == 0
        ? (long)fread(dst, 1, len, (FILE *)ctx) : -1;
}

int main(int argc, char **argv)
{
    FILE *fp;
    long length;
    svf_face face;
    svf_err err;
    uint8_t *tables = NULL, *scratch = NULL;
    uint8_t cache[2 * (1024 + 8)], pixels[128 * 32] = {0};
    svf_face *faces[] = {&face};
    svf_chain chain = {0};
    svf_target target;
    int rc = 1;
    if (argc != 2) { fprintf(stderr, "usage: stream FACE\n"); return 2; }
    fp = fopen(argv[1], "rb");
    if (!fp) return 1;
    if (fseek(fp, 0, SEEK_END) || (length = ftell(fp)) <= 0 ||
        (uint64_t)length > UINT32_MAX) goto done;
    size_t need = svf_stream_tables_size(rd, fp, (uint32_t)length, &err);
    if (err != SVF_OK || !need || !(tables = malloc(need))) goto done;
    err = svf_open_stream(&face, rd, fp, (uint32_t)length, tables, need,
                          cache, sizeof cache, 1024);
    if (err != SVF_OK) goto done;
    chain.faces = faces; chain.count = 1;
    size_t scratch_len = svf_chain_scratch_bytes(&chain);
    scratch = malloc(scratch_len);
    if (!scratch) goto done;
    err = svf_target_init(&target, SVF_T_GRAY8, pixels, sizeof pixels, 128, 32, 128);
    if (err != SVF_OK) goto done;
    err = svf_draw_utf8(&chain, "SVF 한글", strlen("SVF 한글"), 0, 20,
                        &target, scratch, scratch_len);
    size_t ink = 0;
    for (size_t i = 0; i < sizeof pixels; ++i) ink += pixels[i] != 0;
    printf("status=%u tables=%zu scratch=%zu reads=%lu ink=%zu draw=%d\n",
           (unsigned)svf_status(&face), need, scratch_len,
           (unsigned long)svf_stream_reads(&face), ink, (int)err);
    rc = err != SVF_OK;
done:
    free(scratch); free(tables); fclose(fp);
    return rc;
}
```

Rules worth knowing:

- `svf_stream_tables_size` tells you how big `tables` must be. It depends on the face and on which readers the build
  compiles. For `NEODG16A.SVF` (a jamo face) it is 8,153 bytes; for the precomposed `NEODG16.SVF` it is 46,492 bytes
  (measured).
- The block cache is optional (`cache_len` 0 means none). With one, the library reads whole `block_size`-byte blocks
  (a power of two from 64 to 4096) and keeps the most recently used ones. A slot is `block_size + 8` bytes and the cache
  must hold at least two slots. Pass `sizeof cache` as `cache_len`.
- The face keeps pointers to your `tables`, `cache`, `rd` and `ctx`: keep them alive. One streamed face must not
  be drawn from two threads at once.
- A failed or short read returns `SVF_E_IO` for the glyph being drawn only; the line continues and the error is returned at
  the end. Invalid streamed records can also return `SVF_E_RANGE`. `svf_stream_reads(&face)` counts callback calls (handy for tuning cache size).
- Composing a syllable of a streamed face **without** a cache needs `2 * svf_cell_bytes` of scratch (the second half holds
  the piece being read). `svf_chain_scratch_bytes` already accounts for it.
- `-DSVF_NO_STREAM` omits the streaming declarations and definitions: calls fail compilation with strict warnings or fail at link time.

External SPI flash uses the same streaming interface: keep device state in `ctx` and make `rd` read `len` bytes at `off` relative to the start of the face. Return exactly `len` on success, or a negative/short result on failure. Memory-mapped flash is simpler to use with `svf_open_mapped`, like the `const` array in section 5.

### 4.3 What the face tells you

After a successful open the accessors report the header: `svf_bpp`, `svf_cell_w`, `svf_cell_h`, `svf_ascent`,
`svf_glyph_count`, `svf_flags`. `svf_has(f, cp)` says whether the face can draw a code point (a stored glyph, or a
syllable or compatibility jamo it composes). `svf_metrics_of(f, cp, &m)` returns the advance, bearing, ink width and
vertical offset of a glyph.

`svf_status(f)` is easy to miss and important: a face can open successfully and still carry **status bits** saying what
was dropped, for example `SVF_FACE_JSET_BAD` (the jamo block failed validation: the face is plain and will not compose
Hangul) or `SVF_FACE_JSET_UNREAD` (a version 1 or 2 header is valid but its reader is absent). A Hangul face whose
status is non-zero is the first thing to check when syllables do not appear ([section 16](platforms-and-integration.md#16-troubleshooting)).

An open can return `SVF_OK` with these status bits. Stored glyphs can still be drawn, so check `svf_has` for
characters the application needs and log both the error code and status for diagnostics.

| Status | Meaning |
|---|---|
| `SVF_FACE_CMAP_LINEAR` | Unsorted or duplicate code points; linear lookup, last duplicate wins. |
| `SVF_FACE_DY_IGNORED` | Invalid dy range ignored. |
| `SVF_FACE_METRICS_DROPPED` | Metrics region dropped; cell-width advances used. |
| `SVF_FACE_JSET_BAD`, `SVF_FACE_JMAP_BAD` | Malformed composition block; see the [specification](../../spec/SVF.md#validation) for fallback details. |
| `SVF_FACE_JSET_UNREAD`, `SVF_FACE_JMAP_UNREAD` | This reader is disabled in the build; a supported fallback is used when available. |

## 5. Embedding a face

A microcontroller has no file system (or none you want to depend on), and a program that ships one face is simpler with
the face inside it. `c/bench/mkface.py` writes a face as a C array:

    python3 -I c/bench/mkface.py svf/dos/NEODG16G.SVF face.c --name neodg16g --profile mcu-strict

It needs Python 3 and `tools/jamoset.py`. The import path is relative to the script, so it can run from other working
directories; the paths below assume the project root. `--name` must be a C identifier. The output exposes these symbols:

`face.c` defines `const uint8_t neodg16g[]` and `const uint32_t neodg16g_len`.
On AVR the array has `PROGMEM`; its alignment follows the selected layout.

- With a linker configuration that places the array in flash, it needs no RAM copy; on AVR it is `PROGMEM`, which puts it in
  flash's own address space (the library then reads it through `SVF_RD8`, section 4.1). `NAME_len` is the face's size
  in bytes: pass both to `svf_open_mapped`.
- `aligned(A)` is `A = 2^max(REC, TAB)` bytes of the written layout (4 for `mcu-strict`; left out when it is 1), so a
  record's offset in the file is its address alignment. Alignment is **only speed**. `svf_open_mapped` checks the
  alignment of the offsets *inside the file* against the layout, never the address of the array: a face opens and
  draws the same from an odd address.
- `--profile mcu-strict` rewrites the face in the layout of `SVF_LAYOUT_MCU_STRICT` (record and table units 4 bytes, row
  unit 1 byte, 16-bit offsets where they fit); the pixels are the same. The 117 shipped faces all use
  4/1/4-byte layout units, so a build with
  `-DSVF_LAYOUTS=SVF_LAYOUT_MCU_STRICT` opens the shipped files as they are, and the profile only shrinks the
  offsets: NEODG16G goes from 10,684 to 10,124 bytes. Without `--profile` the bytes are the file's own. A face in the
  `dos` or `wasm` profile (1/1/1-byte layout units) is refused by such a build with `SVF_E_LAYOUT`.
- **Use `mkface.py` for embedded faces.** Default `xxd -i` output defines `unsigned char name[]` without `const`;
  linking it unchanged can create a RAM copy. AVR `PROGMEM` and layout alignment also need separate declarations.

### 5.1 Where the array goes, per platform

| Target | Where the face lives | Notes |
|---|---|---|
| AVR (Arduino Uno) | `PROGMEM` flash | build the library with `-include avr/pgmspace.h '-DSVF_RD8(p)=pgm_read_byte(p)'`. Without `SVF_RD8` the library reads flash addresses as RAM and `svf_open_mapped` returns `SVF_E_MAGIC`. The text passed to `svf_draw_utf8` is read with plain loads: keep it in RAM (copy a `PROGMEM` string with `strncpy_P` first) |
| Other Arduino cores (ARM, ESP32, RP2040) | `const` array in flash | flash is memory-mapped, so no `SVF_RD8` override and no `PROGMEM` (`mkface` adds it on `__AVR__` only) |
| ESP32 (ESP-IDF) | `const` array (`.rodata` in flash), **or** a data partition mapped with `esp_partition_mmap`, **or** a file on SPIFFS streamed | the partition keeps the face out of the app image and its size; SPIFFS + `svf_open_stream` keeps it out of the address space too ([section 13.4](platforms-and-integration.md#134-esp32-esp-idf)) |
| Raspberry Pi Pico / Pico 2 | `const` array in flash, executed in place (XIP) | the faces are read through the XIP cache: a first touch of a block is a flash read ([section 13.5](platforms-and-integration.md#135-raspberry-pi-pico-and-pico-2-pico-sdk)) |
| CH582 | `const` array in CodeFlash | the linker places `.rodata` in flash; no RAM copy |
| DOS, SDL, desktop, WASM | a file read into memory (`fread`, `SDL_LoadFile`, a JavaScript `Uint8Array` copied into the module), or `mmap`ed | or streamed from the file (section 4.2); the buffer must outlive the face |

### 5.2 After opening: check the face

`svf_open_mapped` tells you the file is valid, not that this build can compose its Hangul. Check both, once, at start-up
(this is `text_cb.c`; it compiles on the host, for Cortex-M0+ and, with the Uno flags of [section 13.1](platforms-and-integration.md#131-arduino-uno-and-other-arduino-cores) but `-DSVF_TARGETS=0x10` (this example draws through the callback kind; `0x02` would make `text_init` return -3), for AVR):

```c
/* text_cb.c - draw UTF-8 with a face embedded by c/bench/mkface.py through your own pixel routine. */
#include <stdio.h>
#include <stdint.h>
#include <string.h>
#include "svf.h"

extern const uint8_t neodg16g[];            /* face.c from mkface.py --name neodg16g */
extern const uint32_t neodg16g_len;

/* Your display driver: one pixel, on/off (or a grey level from cov). */
static unsigned ink;
void lcd_set_pixel(int16_t x, int16_t y, uint8_t on)
{
    (void)x; (void)y;
    ink += on != 0;
}

static void plot(void *ctx, int16_t x, int16_t y, uint8_t cov)
{
	(void)ctx;
	lcd_set_pixel(x, y, cov >= 128);
}

static svf_face face;                       /* must outlive every draw */
static svf_face *faces[1] = {&face};
static svf_chain chain;
static svf_target target;
static uint8_t scratch[32];                 /* >= svf_chain_scratch_bytes(&chain): 16 x 16 x 1 bpp */

int text_init(int16_t lcd_w, int16_t lcd_h)
{
	if (svf_open_mapped(&face, neodg16g, neodg16g_len) != SVF_OK)
		return -1;
	memset(&chain, 0, sizeof chain);
	chain.faces = faces;
	chain.count = 1;
	chain.missing_advance = 8;
	if (svf_chain_scratch_bytes(&chain) > sizeof scratch)
		return -2;
	if (svf_target_init(&target, SVF_T_COVERAGE_CB, NULL, 0, lcd_w, lcd_h, 0) != SVF_OK)
		return -3;
	target.plot = plot;
	return svf_is_jamo(&face) && svf_status(&face) == 0 ? 0 : -4;   /* -4: opened plain: svf_status says why */
}

/* Draws s with its top-left at (x, y_top); returns the width drawn (the pen's travel). */
int text_draw(const char *s, int16_t x, int16_t y_top)
{
	svf_extent e;
	if (svf_measure_utf8(&chain, s, strlen(s), &e) != SVF_OK)
		return -1;
	if (svf_draw_utf8(&chain, s, strlen(s), x, (int16_t)(y_top + svf_ascent(&face)), &target, scratch,
	                  sizeof scratch) != SVF_OK)
		return -1;
	return e.width;
}

int main(void)
{
    int init = text_init(128, 32);
    if (init) { printf("init=%d\n", init); return 1; }
    int width = text_draw("SVF 한글", 0, 0);
    printf("status=%u width=%d ink=%u\n", (unsigned)svf_status(&face), width, ink);
    return width < 0;
}
```

`svf_is_jamo` is 1 for a face that composes Hangul and `svf_status` is 0 when nothing was dropped (section 4.3). A face
can still draw stored glyphs when its composition block is unusable. `JMAP_UNREAD` alone does not imply a plain
face: a supported fallback can still compose syllables. A precomposed face has no jamo block, so check `svf_has(&face, 0xD55C)`
for it instead.

Build `text_cb.c` with `face.c` and run it. The host pixel routine counts lit-pixel calls; replace it with display writes on a device.

```sh
cc -std=c99 -Wall -Wextra -Ic/include text_cb.c face.c c/src/*.c -o text_cb
./text_cb
# status=0 width=64 ink=248
```

### 5.3 C++ and Arduino: keep `face.c` a C file

Generate the array into a `.c` file and let the C compiler build it. In C++ a namespace-scope `const` array has
internal linkage unless declared with external linkage, so another translation unit cannot refer to it.[9] The Arduino build compiles `.c`
files in the sketch folder as C. Declare it in the C++ side with C linkage (as `c/ports/arduino/arduino.ino` does):

```cpp
#ifdef __AVR__
#include <avr/pgmspace.h>
#else
#define PROGMEM
#endif
#include "svf.h"                          /* svf.h is wrapped in extern "C" for C++ itself */

extern "C" {
extern const uint8_t neodg16g[] PROGMEM;  /* face.c, from mkface.py */
extern const uint32_t neodg16g_len;
}

static svf_face face;
bool face_ok() { return svf_open_mapped(&face, neodg16g, neodg16g_len) == SVF_OK; }
int main() { return face_ok() ? 0 : 1; }
```

### 5.4 Licences to ship

A program or image with a face in it distributes font software.[10] Ship with it: the face's own licence text (for NEODG16G,
`svf/dos/OFL.TXT` and `svf/dos/NEODGM.TXT`; for PAPLG16 and PAPLG18 `svf/dos/OFLPAPLG.TXT`; `web/LICENCES.tsv` maps every
face under `svf/` to its licence files), [NOTICE.md](../../NOTICE.md) (what is under which licence), and
[LICENSE](../../LICENSE) (MIT, for the library's code). `c/ports/FACES.md` names the source, copyright and licence of each
face the ports embed; the Pico, ESP32 and CH582 builds copy it and the licence texts to `<build>/licences/`.

---

Up: [C renderer guide index](../c-renderer-guide.md) · Next: [Choosing a face, drawing lines, targets and scaling](drawing-and-targets.md)
