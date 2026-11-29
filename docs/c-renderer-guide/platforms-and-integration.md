**English** | [한국어](platforms-and-integration.ko.md)

# Platforms, existing text paths, testing and troubleshooting

Up: [C renderer guide index](../c-renderer-guide.md) · Previous: [Hangul composition, memory budget and compile-time switches](hangul-and-memory.md)

Numbered references (1–10) are in [References](../c-renderer-guide.md#참고-문헌--references).

## 13. Platforms

Use each port's build settings and display driver as a starting point. Commands below start at the project root.
Check both the build and the actual panel. Memory use depends on the toolchain, SDK, faces and flags; inspect `size`
and the link map for the final image. See the [build size tables](../../c/cross/SIZES.md) for individual configurations.

### 13.1 Arduino Uno and other Arduino cores

Arduino compiles `.c` files in the sketch folder as C.[1] This Uno configuration enables `MONO_PAGE` only.
Install `arduino-cli` and the `arduino:avr` core first.

```sh
mkdir -p ~/Arduino/libraries/svf
cp c/include/svf.h c/src/*.c c/src/*.h ~/Arduino/libraries/svf/
python3 -I c/bench/mkface.py svf/dos/NEODG16G.SVF c/ports/arduino/face.c --name svf_face_data --profile mcu-strict
F='-include avr/pgmspace.h "-DSVF_RD8(p)=pgm_read_byte(p)" -DSVF_NO_SCALE -DSVF_TARGETS=0x02 -DSVF_NO_STREAM -DSVF_LAYOUTS=SVF_LAYOUT_MCU_STRICT -DSVF_JSET_V2=0'
arduino-cli compile -b arduino:avr:uno c/ports/arduino \
    --build-property "compiler.c.extra_flags=$F" --build-property "compiler.cpp.extra_flags=$F"
```

Put generated `face.c` beside the `.ino` and declare its symbols with C linkage as in [section 5.3](getting-started.md#53-c-and-arduino-keep-facec-a-c-file).
Pass the same flags through `compiler.c.extra_flags` and `compiler.cpp.extra_flags`. Avoid `build.extra_flags` for
`-include avr/pgmspace.h`: it also reaches assembler sources. AVR `PROGMEM` reads require the `SVF_RD8` override.[2]
Keep text in RAM or copy it with a function such as `strncpy_P` before drawing.

[arduino.ino](../../c/ports/arduino/arduino.ino) draws into a 128 x 64, 1,024-byte page buffer and sends 16-byte chunks
through `Wire`. The Uno has 2 KiB SRAM,[3] shared by the frame buffer, Wire buffers, globals and stack. The flags above
remove scaling and streaming. On the Mega, this port cannot read faces outside the address range of `pgm_read_byte`.
Do not apply the AVR `SVF_RD8` flags to other cores with memory-mapped flash. See the
[Arduino port](../../c/ports/arduino/README.md) for details.

### 13.2 WCH CH582 (RISC-V, bare metal)

The [CH582 port](../../c/ports/ch582/README.md) uses WCH CH583 EVT startup and peripheral code with
`riscv32-esp-elf-gcc`. Set `CH583_SDK` and `CROSS` in the [Makefile](../../c/ports/ch582/Makefile) to change the SDK
and compiler paths.

```sh
sh c/cross/install-toolchains.sh "$HOME/opt" esp ch583 wchisp
make -C c/ports/ch582
# BOOT held while connecting USB / USB 연결 시 BOOT 버튼 누름
make -C c/ports/ch582 flash
```

The library uses `-std=c99`; the port uses `-std=gnu99`. Library switches match the Uno:
`SVF_NO_SCALE`, `SVF_NO_STREAM`, `SVF_LAYOUTS=SVF_LAYOUT_MCU_STRICT`, `SVF_TARGETS=0x02`, `SVF_JSET_V2=0`.
The face is a flash `const` array. [link.ld](../../c/ports/ch582/link.ld) allocates 448 KiB flash, 32 KiB RAM and a
2,048-byte stack. `.highcode` lives in RAM, so include it in both flash and RAM budgets.

The 128 x 64 SH1106 uses I2C on PB20 (SDA) and PB21 (SCL), address 0x3C, with a 1,024-byte `MONO_PAGE` buffer.
`display_show(buf, y, rows)` sends it through the bounded `ch582_i2c_write`.
`FREQ_SYS=24000000` must match `SetSysClock(CLK_SOURCE_PLL_24MHz)` in `main.c`.

### 13.3 DOS (DJGPP)

DJGPP produces 32-bit protected-mode executables. Real DOS needs a DPMI host; `CWSDPMI.EXE` can be placed beside
the executable or on `PATH`.[4]

```sh
DJ="$HOME/opt/djgpp/bin/i586-pc-msdosdjgpp"
"$DJ-gcc" -std=gnu99 -O2 -Ic/include c/ports/dos/svfdemo.c c/src/*.c -o SVFDEMO.EXE
"$DJ-gcc" -std=gnu99 -O2 -Ic/include -Ic/ports/dos c/ports/dos/svfvesa.c c/ports/dos/vbe_select.c \
    c/ports/dos/vesa_lines.c c/src/*.c -o SVFVESA.EXE
```

The library uses the full `__DJGPP__` defaults. Use `-std=gnu99` so the headers declare the port's POSIX functions.
Without long-filename support use 8.3 names such as `NEODG16A.SVF` and `VESALINE.TXT`.
Open with `fopen(path, "rb")`, or `O_RDONLY | O_BINARY` for the low-level file API.[4]

`svfdemo.c` streams PAPLG16 and PAPLG18 with 16 and 64 cache slots respectively, using 1 KiB blocks.
Its 320 x 200 GRAY8 screen is 64,000 bytes, copied to VGA mode 13h with a grey palette.
`svfvesa.c` supports 8, 15, 16, 24 and 32 bpp VBE targets. Use [section 4.2](getting-started.md#42-streamed-the-file-stays-on-disk-an-sd-card-or-the-network) for large streamed faces.
See the [DOS port](../../c/ports/dos/README.md) for execution details.

### 13.4 ESP32 (ESP-IDF)

The [ESP32 port](../../c/ports/esp32/README.md) targets ESP32-C3 and ESP32-S3. Activate the ESP-IDF environment first.
Use a build directory per profile and chip; also check the shared `sdkconfig` when switching chips.

```sh
cd c/ports/esp32
idf.py -B build-colour -DSVF_PROFILE=colour set-target esp32c3
idf.py -B build-colour build flash monitor
```

`main/CMakeLists.txt` generates face arrays with `mkface.py --profile mcu-strict`.
A custom component includes `svf.h`, `svf_internal.h`, `svf_*.c` and generated `face.c`, all with the same definitions.
Use `PUBLIC` definitions and include paths if other components also include `svf.h`.[5]

```cmake
# main/CMakeLists.txt; svf/ contains headers and sources / 헤더와 소스는 svf/에 둔다
file(GLOB SVF_SRCS svf/*.c)
idf_component_register(SRCS main.c face.c ${SVF_SRCS} INCLUDE_DIRS svf)
target_compile_definitions(${COMPONENT_LIB} PUBLIC SVF_NO_SCALE SVF_TARGETS=0x08)
```

Open flash `const` arrays with `svf_open_mapped`. For a data partition, use `esp_partition_find_first`, then
`esp_partition_mmap(..., ESP_PARTITION_MMAP_DATA, &ptr, &handle)` and open with the actual file length.
Call `esp_partition_munmap(handle)` after the face is no longer used. Mount SPIFFS with `esp_vfs_spiffs_register`
and stream through the stdio callback in [section 4.2](getting-started.md#42-streamed-the-file-stays-on-disk-an-sd-card-or-the-network). Declare `esp_partition` and `spiffs` dependencies when the
custom component uses those APIs.[5]

The colour profile sends 320 x 24 RGB565 bands (15,360 bytes) to an ILI9341 through `spi_device_polling_transmit`.
Set `SVF_TF_RGB16_BIGENDIAN` to match the driver; the QEMU `esp_rgb` driver uses flags 0.
Check the final image against the selected partition table to determine whether the face fits.

### 13.5 Raspberry Pi Pico and Pico 2 (pico-sdk)

Set the pico-sdk path; add `-DPICO_BOARD=pico2` for the Pico 2's Arm cores. With `PICO_NO_PICOTOOL=1`, this project
skips `pico_add_extra_outputs`, so it does not produce a `.uf2`.[6]

```sh
cmake -S c/ports/pico -B build-pico-mono -DSVF_PROFILE=mono -DPICO_SDK_PATH="$HOME/opt/pico-sdk-2.3.1" -DPICO_NO_PICOTOOL=1 -DCMAKE_BUILD_TYPE=Release
cmake --build build-pico-mono
cmake -S c/ports/pico -B build-pico2-mono -DSVF_PROFILE=mono -DPICO_BOARD=pico2 -DPICO_SDK_PATH="$HOME/opt/pico-sdk-2.3.1" -DPICO_NO_PICOTOOL=1 -DCMAKE_BUILD_TYPE=Release
cmake --build build-pico2-mono
```

For a custom target, add `c/src/*.c` and generated `face.c`, with `c/include` on the include path. Use
`target_compile_definitions` to give the app and library the same switches, then link `pico_stdlib` and the bus
library. The [port's CMakeLists.txt](../../c/ports/pico/CMakeLists.txt) is a complete example.

SSD1306 uses I2C on GP4/GP5 (`i2c_write_blocking`); ST7789 uses SPI on GP16..GP20 (`spi_write_blocking`).
The colour profile uses 240 x 24 RGB565 bands (11,520 bytes), with `SVF_TF_RGB16_BIGENDIAN`.
Faces are read from XIP flash.[6] Emulator execution time alone does not establish real flash, cache or bus timings.
See the [Pico port](../../c/ports/pico/README.md) for wiring and flashing.

### 13.6 SDL2 and SDL3

The [SDL port](../../c/ports/sdl/README.md) supports SDL2 and SDL3 through `sdl_compat.h`.
This SDL3 example loads a face, draws at scale 2/1 and saves `out.bmp`.
`SDL_PIXELFORMAT_BGRX32` specifies memory bytes B, G, R, X regardless of host byte order.[7]

  ```c
  /* sdl_min.c - SDL3: a face file mapped from disk, one line drawn into an XRGB8888 surface, saved as BMP. */
  #include <SDL3/SDL.h>
  #include <string.h>
  #include "svf.h"

  int main(int argc, char **argv)
  {
      size_t len;
      void *bytes = SDL_LoadFile(argc > 1 ? argv[1] : "NEODG16A.SVF", &len);   /* keep it while the face is used */
      static svf_face face;
      svf_face *faces[1] = {&face};
      svf_chain chain = {0};
      svf_target t;
      uint8_t scratch[2048];                               /* 2/1 of 16x16: 2*32 + 32*32 = 1,088 */
      const char *s = "SDL 한글 렌더링";

      if (!bytes || svf_open_mapped(&face, bytes, len) != SVF_OK)
          return 1;
      chain.faces = faces;
      chain.count = 1;
      chain.scale_num = 2;                                   /* 2/1: crisp double size */
      chain.scale_den = 1;
      if (svf_chain_scratch_bytes(&chain) > sizeof scratch)
          return 1;
      SDL_Surface *surf = SDL_CreateSurface(320, 48, SDL_PIXELFORMAT_BGRX32); /* memory bytes B G R X */
      if (!surf || !SDL_FillSurfaceRect(surf, NULL, SDL_MapSurfaceRGB(surf, 0, 0, 0x20)) || !SDL_LockSurface(surf))
          return 1;
      if (svf_target_init(&t, SVF_T_XRGB8888, surf->pixels, (size_t)surf->pitch * surf->h, (int16_t)surf->w,
                          (int16_t)surf->h, (uint16_t)surf->pitch) != SVF_OK)
          return 1;
      t.fg888 = 0x00FFC000;
      t.bg888 = 0x00000020;                                  /* the colour the surface was filled with */
      svf_err e = svf_draw_utf8(&chain, s, strlen(s), 4, (int16_t)(4 + 2 * svf_ascent(&face)), &t, scratch, sizeof scratch);
      SDL_UnlockSurface(surf);
      bool saved = SDL_SaveBMP(surf, "out.bmp");
      SDL_DestroySurface(surf);
      SDL_free(bytes);
      return e == SVF_OK && saved ? 0 : 1;
  }
  ```
```sh
export PKG_CONFIG_PATH="$HOME/opt/sdl3/lib/pkgconfig${PKG_CONFIG_PATH:+:$PKG_CONFIG_PATH}"
cc -std=c99 -Wall -Wextra -Ic/include sdl_min.c c/src/*.c $(pkg-config --cflags --libs sdl3) \
    -Wl,-rpath,$(pkg-config --variable=libdir sdl3) -o sdl_min
SDL_VIDEODRIVER=dummy ./sdl_min svf/dos/NEODG16A.SVF
```

Pass `surf->pitch` as the stride. Lock the surface while drawing and first fill it with the colour used for `bg888`.
16-bit SDL surfaces follow host byte order; set `SVF_TF_RGB16_BIGENDIAN` on a big-endian host.
`make -C c/ports/sdl SDL=2` or `SDL=3` builds the complete example;
`sh c/ports/sdl/check.sh` compares the supported surface formats against Python output.

### 13.7 Web (WebAssembly, Emscripten)

The [web renderer guide](../web-renderer-guide.md) has HTML and Node examples and memory cleanup order.
The shared build function includes `EMSCRIPTEN_KEEPALIVE` APIs, `_malloc`, `_free`, heap views and memory growth.[8]

```sh
mkdir -p /tmp/svf-module
. c/ports/web/emcc-flags.sh
svf_web_compile "$PWD" /tmp/svf-module
```

The wrapper exposes GRAY8, MONO_PAGE, MONO_ROW and RGB565, with up to four face slots.
`svfw_draw` starts with 65,536 bytes of static scratch and allocates dynamically if more is needed. GBATB47 at 16/1
needs `2*648 + (46*16)*(54*16) = 637200` bytes. The C core does not allocate dynamically.
Call `svfw_reset` before freeing face memory; reacquire heap views after calls that may grow WASM memory.[8]

## 14. Integrating into an application with its own text path

Most applications already have a "draw this string at x, y with this colour" routine and a "how wide is this string"
routine. The renderer maps onto both:

| Application needs | Library call |
|---|---|
| Open the font at start-up | `svf_open_mapped` (face loaded into memory) or `svf_open_stream` (large faces, low RAM) |
| Width and height of a string | `svf_measure_utf8` (`width` is the pen's travel, not the ink; height = `ascent + descent`, or the face's `cell_h`) |
| Draw a string | `svf_draw_utf8` into a target |
| Draw into the application's own surface | `SVF_T_COVERAGE_CB` with the surface in `ctx` ([section 8.2](drawing-and-targets.md#82-the-callback-target-the-universal-adapter)), or the target kind that matches its pixel format |
| Same string drawn every frame | the syllable cache ([section 10.2](hangul-and-memory.md#102-the-composed-syllable-cache)), and cache your own rendered string bitmap |
| Per-glyph advance for your own layout | `svf_metrics_of`, or `svf_measure_utf8` on a single character |

Points that routinely cause trouble:

1. **Text encoding.** The library takes UTF-8. Applications that store text as CP949/EUC-KR, UHC or a game-specific
   code page must convert to UTF-8 (or to code points) before calling. There is no byte-pair guessing in the library.
2. **Baseline, not top.** `y_baseline` is the row under the glyph's ascent. To draw a line with its top at `top`, pass
   `top + e.ascent` (with `e` from `svf_measure_utf8`), or `top + svf_ascent(&face)`.
3. **Line height.** The extent's `ascent + descent` is the rows the cells of the measured text reach above and below the
   baseline (a cell's ascent and `cell_h - ascent`, moved by its `dy`), not the rows that have ink. For uniform line
   spacing use the faces' `cell_h`.
4. **Several sizes.** One face is one cell size. Use one face per size (`svf/dos` has many), or draw one size scaled
   with an integer ratio, which keeps pixels crisp.
5. **Face lifetime.** The face struct, the data buffer (mapped) or tables/cache/`ctx` (streamed) must outlive every draw.
   Do not put a `svf_face` in memory you will move.
6. **Threads.** Independent faces/chains can be used in parallel. Do not share mutable state such as a streamed face or
   syllable cache concurrently. Use independent scratch and targets for each call.
7. **Clipping.** Set the target's clip rectangle (`clip_x0..clip_y1`) to your dialogue box; the library will not write
   outside it and does not read glyphs for cells wholly outside.
8. **Validate user-supplied faces.** `svf_open_*` is built to reject hostile files (it is fuzz-tested), but never build
   with `-DSVF_JSET_TRUSTED=1` for faces that do not come from your own build.
9. **Same switches everywhere** ([section 2](getting-started.md#2-getting-the-library-into-your-build)).

A wrapper can hold the face, chain, scratch and syllable cache, with `width(str)`
and `draw(str, x, y_top)` methods calling `svf_measure_utf8` and `svf_draw_utf8`.

## 15. Testing your integration

- **The reference.** `tools/svfline.py` draws the same line in Python; its output must equal the C output byte for byte.
  [tools/test_c_renderer.py](../../tools/test_c_renderer.py) shows how to drive and compare both renderers.
- **The gate.** `make -C c check` runs the unit programs under sanitizers, verifies that no object references `malloc`,
  `calloc`, `realloc` or `free`, and runs the Python comparison.
- **Your own checks.** A tiny program that draws a known string into a `SVF_T_GRAY8` buffer and prints it ([section 3](getting-started.md#3-a-complete-first-program)) is
  the fastest way to see a layout problem. Compile your tests with `-fsanitize=address,undefined`.
- **Faces.** To see what a face file holds, run `c/build/svfdump FACE info` (header values, layout units, and the status
  bits `jset_bad`, `jset_unread`, `jmap_bad`, `jmap_unread`; `svfdump FACE has U+AC00 U+D55C` says whether each code
  point draws; `svfdump FACE syllables` dumps every composed syllable cell, the C side of the Python identity tests), or
  `jamoset.parse_svfn` in Python. `tools/facecheck.py` is **not** a face checker: it checks manifests and the faces
  a font map names. See the [maker app](../maker-desktop.md) for production and the [desktop app](../desktop-app.md) for inspection and previews.

## 16. Troubleshooting

| Symptom | Likely cause | What to do |
|---|---|---|
| `svf_open_mapped` returns `SVF_E_MAGIC` | not an SVFN file, or the file was read in text mode or truncated | open in binary mode; compare the length |
| `SVF_E_VERSION` | a version 2 file | convert with `tools/svf2to3.py` |
| `SVF_E_LAYOUT` | the build was compiled with `-DSVF_LAYOUTS=...` and the face uses another layout | write the face with the profile the build reads, or widen `SVF_LAYOUTS` |
| Hangul draws nothing but Latin works | the face is plain: check `svf_status` for `SVF_FACE_JSET_BAD`, `JSET_UNREAD`, `JMAP_BAD`, `JMAP_UNREAD` | build with the readers the face needs ([section 10.1](hangul-and-memory.md#101-what-your-build-reads)) or rewrite the face |
| Hangul draws as missing-glyph spacing | no face in the chain has the code point | `svf_has(face, cp)`; add a face, set `missing_advance` |
| `svf_draw_utf8` returns `SVF_E_NOMEM` | scratch smaller than `svf_chain_scratch_bytes` (recompute after changing scale or faces) | enlarge scratch |
| `SVF_E_ARG` from `svf_target_init` | kind not in `SVF_TARGETS`, `buf_len < rows * stride`, stride too small, or w/h 0 | check each; for GRAY set `gray_bits` after init |
| `SVF_E_ARG` from `svf_draw_utf8` | a chain without faces; a scale ratio outside 1..16 or `SVF_NO_SCALE`; `INDEXED8` with a bad ramp; `COVERAGE_CB` without `plot` | check them |
| Text is missing on an `INDEXED8` target | the background index is not below the ink ramp (max rule) | renumber the palette |
| Colour text has a halo | `bg565`/`bg888` is not the real background | set the true background, or use the callback target |
| Glyphs one row too high or low | passed the top row instead of the baseline | `y_baseline = top + ascent` |
| `svf_open_mapped` returns `SVF_E_MAGIC` on an AVR build, the face being a `PROGMEM` array | the library was built without `-DSVF_RD8(p)=pgm_read_byte(p)`, so it reads flash addresses as RAM | build every library source with `-include avr/pgmspace.h '-DSVF_RD8(p)=pgm_read_byte(p)'` ([section 5.1](getting-started.md#51-where-the-array-goes-per-platform)) |
| The face array eats RAM, or the link overflows RAM | the array was made with `xxd -i` (not `const`, so `.data`) | generate it with `c/bench/mkface.py` ([section 5](getting-started.md#5-embedding-a-face)); check `size` shows the face under text, not data |
| Hangul draws nothing after adding `-DSVF_SMALL` | `SVF_SMALL` turns the defaults of `SVF_JMAP`, `SVF_JMAP_LIST`, `SVF_JMAP_RECOG` and `SVF_JSET_BIG` off: a version 3 or BIG face opens plain (`JSET_BAD`; `JMAP_UNREAD` only with `-DSVF_JMAP_RECOG=1`) | add `-DSVF_JMAP=1 -DSVF_JSET_BIG=1`, or write the face in a form the build reads ([section 10.1](hangul-and-memory.md#101-what-your-build-reads), [section 12](hangul-and-memory.md#12-compile-time-switches-three-recipes)) |
| Only some Hangul syllables draw, the rest are missing | the face's JMAP is SPARSE or LIST with no fallback block: it composes only the syllables it lists | `svf_has(face, cp)` per syllable; rebuild the face with a fallback or a dense table ([section 10](hangul-and-memory.md#10-hangul-jamo-faces-and-syllable-composition)) |
| Text ends cut off at the right of the buffer | the buffer was sized from `e.width`, the pen's travel, but the last glyph's ink reaches past it | `e.width + svf_cell_w(face)` ([section 3](getting-started.md#3-a-complete-first-program)) |
| Crashes or garbage after upgrading | translation units built with different `-D` switches (`SVF_JMAP` changes `svf_face`) | rebuild everything with one flag set |
| `SVF_E_IO` on a streamed face | the read callback returned a short or negative count | return exactly `len` bytes or a negative value; check the file position logic |

---

Up: [C renderer guide index](../c-renderer-guide.md) · Previous: [Hangul composition, memory budget and compile-time switches](hangul-and-memory.md)
