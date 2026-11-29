**English** | [한국어](c-renderer-guide.ko.md)

# SVF C renderer: integration guide

This guide shows how to put the [SVF](glossary.md#svf-svfn) C renderer (`c/`) into your own program: how to get the source, open [faces](glossary.md#face-svf-svf-file-페이스), embed a face in
firmware, choose a face that fits your target, draw [UTF-8](glossary.md#utf-8-utf-8) text with Hangul syllables composed from [jamo sets](glossary.md#jamo-set-자모-세트), choose a
drawing [target](glossary.md#kind-타깃-종류), budget memory, build for supported platforms, and what to check when
something draws wrong. It is a tutorial. The reference is [c/README.md](../c/README.md) (API tables, compile-time
switches, ports) and, above all, the comments in [c/include/svf.h](../c/include/svf.h), which state the exact contract
of every function. The file format is [spec/SVF.md](../spec/SVF.md); the design is
[spec/renderer-design.md](../spec/renderer-design.md).

The portable C programs in sections 3–12 can be copied into separate files and built with `cc -std=c99 -Wall -Wextra -Ic/include EXAMPLE.c c/src/*.c -o EXAMPLE`.
The embedded example additionally links the generated `face.c`; the SDL example uses the flags in section 13.6; the C++ example compiles the C sources with `cc` first, then links with `c++`.
Run file-based examples with `svf/dos/NEODG16A.SVF`. No font bytes need to be written into application source by hand.
For browser integration, continue with the [web renderer guide](web-renderer-guide.md).

## Contents

| Document | Covers |
|---|---|
| [2–5. Getting started](c-renderer-guide/getting-started.md) | Adding `c/` to CMake/Make, complete first program, mapped vs streamed faces, embedding faces (`mkface.py`), AVR `PROGMEM`, C++/Arduino, licences |
| [6–9. Drawing and targets](c-renderer-guide/drawing-and-targets.md) | Choosing a face by target, fallback chains, combining marks and UTF-8, measuring, 9 buffer targets + 32-bit colour + callback adapter, scaling |
| [10–12. Hangul and memory](c-renderer-guide/hangul-and-memory.md) | Jamo faces and syllable composition, build-flag matrix, composed-syllable cache, RAM/flash memory budget, three compile-time switch recipes |
| [13–16. Platforms and integration](c-renderer-guide/platforms-and-integration.md) | Arduino, CH582, DOS (DJGPP), ESP32, Pico/Pico 2, SDL2/SDL3, Web/WASM, integrating into existing text paths, testing and troubleshooting |

On this page: [1. The model in five words](#1-the-model-in-five-words) · [17. Related documents](#17-related-documents) · [References](#참고-문헌--references) · [Moved sections](#moved-sections).

## 1. The model in five words

**Face, chain, target, scratch, line.**

- A **face** (`svf_face`) is one opened `.SVF` file: a cell size, a bit depth (1, 2 or 8 bits per pixel), a table of
  glyphs, and optionally a jamo set that lets it compose Hangul syllables (all 11,172, or the ones its table lists). You allocate the struct; the library never
  allocates.
- A **chain** (`svf_chain`) is an ordered list of faces. Each code point is drawn by the first face that has it, so
  `{ ascii_face, hangul_face }` draws a mixed line with two faces.
- A **target** (`svf_target`) is where pixels go: a byte buffer in one of nine buffer formats, or a callback that receives
  one `(x, y, coverage)` per pixel.
- **Scratch** is a caller-supplied temporary byte buffer for glyph decoding, composition and scaling; `svf_chain_scratch_bytes()` says how big.
- A **line** is one call, `svf_draw_utf8()`: UTF-8 bytes in, pixels out, drawn along a baseline.

Everything is C99, uses only `<stdint.h>`, `<stddef.h>` and `<string.h>`, never calls `malloc`, and draws byte-identical
pixels to the Python reference (`tools/jamoset.py`, `tools/svfline.py`).

### Terms used in this guide

Additional terms used in this guide (full definitions in the [SVF glossary](../spec/SVF.md#glossary)):

| Term | Meaning |
|---|---|
| **cell** | Reconstructed bitmap of one glyph (`cell_w x cell_h` pixels). |
| **coverage** | How much ink a pixel carries (`0..255`): `255` for 1 bpp ink, `k * 85` for 2 bpp level `k`, or the raw byte at 8 bpp. |
| **baseline / ascent** | Shared row aligning multiple faces vertically; ascent is the number of rows from cell top to baseline, so a cell's top row is `y_baseline - ascent + dy`. |
| **advance** | Horizontal pen travel after drawing a glyph before the next glyph (may differ from actual ink width). |

## 17. Related documents

Start with the [project overview](../README.md), [SVF glossary](../spec/SVF.md#glossary),
[renderer design](../spec/renderer-design.md) and [jamo sets](jamo-sets.md) for data and composition rules.
Use [recipes](recipes.md) and the [tools guide](tools.md) to create and convert faces,
and [anti-aliasing](anti-aliasing.md) to choose coverage, colours and output depth.
The [web guide](web-renderer-guide.md), [desktop app](desktop-app.md) and [maker app](maker-desktop.md) describe application workflows.

## 참고 문헌 / References

1. Arduino, Sketch build process: https://docs.arduino.cc/arduino-cli/sketch-build-process/
2. AVR-LibC, Program Space Utilities: https://avrdudes.github.io/avr-libc/avr-libc-user-manual/group__avr__pgmspace.html
3. Arduino UNO R3 datasheet (ATmega328P SRAM): https://docs.arduino.cc/resources/datasheets/A000066-datasheet.pdf
4. DJGPP FAQ mirror (DPMI, binary files): https://djgpp.mirror.garr.it/v2faq/faq6_2.html ; https://djgpp.mirror.garr.it/v2faq/faq9_4.html
5. ESP-IDF v5.5, build system, partitions and SPIFFS; CMake compile definitions: https://docs.espressif.com/projects/esp-idf/en/v5.5/esp32/api-guides/build-system.html ; https://docs.espressif.com/projects/esp-idf/en/v5.5/esp32/api-reference/storage/partition.html ; https://docs.espressif.com/projects/esp-idf/en/v5.5/esp32/api-guides/partition-tables.html ; https://docs.espressif.com/projects/esp-idf/en/v5.5/esp32/api-reference/storage/spiffs.html ; https://cmake.org/cmake/help/latest/command/target_compile_definitions.html
6. Raspberry Pi, Pico C/C++ SDK and Pico/Pico 2 datasheets: https://datasheets.raspberrypi.com/pico/raspberry-pi-pico-c-sdk.pdf ; https://datasheets.raspberrypi.com/pico/pico-datasheet.pdf ; https://datasheets.raspberrypi.com/pico/pico-2-datasheet.pdf
7. SDL3, pixel formats and surfaces: https://wiki.libsdl.org/SDL3/SDL_PixelFormat ; https://wiki.libsdl.org/SDL3/SDL_LockSurface ; https://wiki.libsdl.org/SDL3/SDL_SaveBMP
8. Emscripten, module options and memory access: https://emscripten.org/docs/api_reference/module.html ; https://emscripten.org/docs/porting/connecting_cpp_and_javascript/Interacting-with-code.html
9. C++ linkage: https://en.cppreference.com/cpp/language/storage_duration#Internal_linkage
10. SIL Open Font License 1.1: https://openfontlicense.org/open-font-license-official-text/

## Moved sections

This guide was split into focused pages in `docs/c-renderer-guide/`. Links to old section anchors land on the matching row below.

| Old anchor of `docs/c-renderer-guide.md` | Now in |
|---|---|
| <a id="2-getting-the-library-into-your-build"></a>`#2-getting-the-library-into-your-build` | [2. Getting the library into your build](c-renderer-guide/getting-started.md#2-getting-the-library-into-your-build) |
| <a id="21-setting-options-in-cmake-and-makefiles"></a>`#21-setting-options-in-cmake-and-makefiles` | [2.1 Setting options in CMake and Makefiles](c-renderer-guide/getting-started.md#21-setting-options-in-cmake-and-makefiles) |
| <a id="3-a-complete-first-program"></a>`#3-a-complete-first-program` | [3. A complete first program](c-renderer-guide/getting-started.md#3-a-complete-first-program) |
| <a id="4-faces-mapped-and-streamed"></a>`#4-faces-mapped-and-streamed` | [4. Faces: mapped and streamed](c-renderer-guide/getting-started.md#4-faces-mapped-and-streamed) |
| <a id="41-mapped-the-whole-file-is-addressable"></a>`#41-mapped-the-whole-file-is-addressable` | [4.1 Mapped: the whole file is addressable](c-renderer-guide/getting-started.md#41-mapped-the-whole-file-is-addressable) |
| <a id="42-streamed-the-file-stays-on-disk-an-sd-card-or-the-network"></a>`#42-streamed-the-file-stays-on-disk-an-sd-card-or-the-network` | [4.2 Streamed: the file stays on disk, an SD card or the network](c-renderer-guide/getting-started.md#42-streamed-the-file-stays-on-disk-an-sd-card-or-the-network) |
| <a id="43-what-the-face-tells-you"></a>`#43-what-the-face-tells-you` | [4.3 What the face tells you](c-renderer-guide/getting-started.md#43-what-the-face-tells-you) |
| <a id="5-embedding-a-face"></a>`#5-embedding-a-face` | [5. Embedding a face](c-renderer-guide/getting-started.md#5-embedding-a-face) |
| <a id="51-where-the-array-goes-per-platform"></a>`#51-where-the-array-goes-per-platform` | [5.1 Where the array goes, per platform](c-renderer-guide/getting-started.md#51-where-the-array-goes-per-platform) |
| <a id="52-after-opening-check-the-face"></a>`#52-after-opening-check-the-face` | [5.2 After opening: check the face](c-renderer-guide/getting-started.md#52-after-opening-check-the-face) |
| <a id="53-c-and-arduino-keep-facec-a-c-file"></a>`#53-c-and-arduino-keep-facec-a-c-file` | [5.3 C++ and Arduino: keep `face.c` a C file](c-renderer-guide/getting-started.md#53-c-and-arduino-keep-facec-a-c-file) |
| <a id="54-licences-to-ship"></a>`#54-licences-to-ship` | [5.4 Licences to ship](c-renderer-guide/getting-started.md#54-licences-to-ship) |
| <a id="6-choosing-a-face-for-your-target"></a>`#6-choosing-a-face-for-your-target` | [6. Choosing a face for your target](c-renderer-guide/drawing-and-targets.md#6-choosing-a-face-for-your-target) |
| <a id="7-lines-of-text-chains-metrics-measuring"></a>`#7-lines-of-text-chains-metrics-measuring` | [7. Lines of text: chains, metrics, measuring](c-renderer-guide/drawing-and-targets.md#7-lines-of-text-chains-metrics-measuring) |
| <a id="71-fallback-chains"></a>`#71-fallback-chains` | [7.1 Fallback chains](c-renderer-guide/drawing-and-targets.md#71-fallback-chains) |
| <a id="72-marks-advances-invalid-utf-8"></a>`#72-marks-advances-invalid-utf-8` | [7.2 Marks, advances, invalid UTF-8](c-renderer-guide/drawing-and-targets.md#72-marks-advances-invalid-utf-8) |
| <a id="73-measuring-before-drawing"></a>`#73-measuring-before-drawing` | [7.3 Measuring before drawing](c-renderer-guide/drawing-and-targets.md#73-measuring-before-drawing) |
| <a id="8-targets-where-the-pixels-go"></a>`#8-targets-where-the-pixels-go` | [8. Targets: where the pixels go](c-renderer-guide/drawing-and-targets.md#8-targets-where-the-pixels-go) |
| <a id="81-colour-text-on-a-32-bit-surface"></a>`#81-colour-text-on-a-32-bit-surface` | [8.1 Colour text on a 32-bit surface](c-renderer-guide/drawing-and-targets.md#81-colour-text-on-a-32-bit-surface) |
| <a id="82-the-callback-target-the-universal-adapter"></a>`#82-the-callback-target-the-universal-adapter` | [8.2 The callback target: the universal adapter](c-renderer-guide/drawing-and-targets.md#82-the-callback-target-the-universal-adapter) |
| <a id="9-scaling"></a>`#9-scaling` | [9. Scaling](c-renderer-guide/drawing-and-targets.md#9-scaling) |
| <a id="10-hangul-jamo-faces-and-syllable-composition"></a>`#10-hangul-jamo-faces-and-syllable-composition` | [10. Hangul: jamo faces and syllable composition](c-renderer-guide/hangul-and-memory.md#10-hangul-jamo-faces-and-syllable-composition) |
| <a id="101-what-your-build-reads"></a>`#101-what-your-build-reads` | [10.1 What your build reads](c-renderer-guide/hangul-and-memory.md#101-what-your-build-reads) |
| <a id="102-the-composed-syllable-cache"></a>`#102-the-composed-syllable-cache` | [10.2 The composed-syllable cache](c-renderer-guide/hangul-and-memory.md#102-the-composed-syllable-cache) |
| <a id="11-memory-budget"></a>`#11-memory-budget` | [11. Memory budget](c-renderer-guide/hangul-and-memory.md#11-memory-budget) |
| <a id="12-compile-time-switches-three-recipes"></a>`#12-compile-time-switches-three-recipes` | [12. Compile-time switches: three recipes](c-renderer-guide/hangul-and-memory.md#12-compile-time-switches-three-recipes) |
| <a id="13-platforms"></a>`#13-platforms` | [13. Platforms](c-renderer-guide/platforms-and-integration.md#13-platforms) |
| <a id="131-arduino-uno-and-other-arduino-cores"></a>`#131-arduino-uno-and-other-arduino-cores` | [13.1 Arduino Uno and other Arduino cores](c-renderer-guide/platforms-and-integration.md#131-arduino-uno-and-other-arduino-cores) |
| <a id="132-wch-ch582-risc-v-bare-metal"></a>`#132-wch-ch582-risc-v-bare-metal` | [13.2 WCH CH582 (RISC-V, bare metal)](c-renderer-guide/platforms-and-integration.md#132-wch-ch582-risc-v-bare-metal) |
| <a id="133-dos-djgpp"></a>`#133-dos-djgpp` | [13.3 DOS (DJGPP)](c-renderer-guide/platforms-and-integration.md#133-dos-djgpp) |
| <a id="134-esp32-esp-idf"></a>`#134-esp32-esp-idf` | [13.4 ESP32 (ESP-IDF)](c-renderer-guide/platforms-and-integration.md#134-esp32-esp-idf) |
| <a id="135-raspberry-pi-pico-and-pico-2-pico-sdk"></a>`#135-raspberry-pi-pico-and-pico-2-pico-sdk` | [13.5 Raspberry Pi Pico and Pico 2 (pico-sdk)](c-renderer-guide/platforms-and-integration.md#135-raspberry-pi-pico-and-pico-2-pico-sdk) |
| <a id="136-sdl2-and-sdl3"></a>`#136-sdl2-and-sdl3` | [13.6 SDL2 and SDL3](c-renderer-guide/platforms-and-integration.md#136-sdl2-and-sdl3) |
| <a id="137-web-webassembly-emscripten"></a>`#137-web-webassembly-emscripten` | [13.7 Web (WebAssembly, Emscripten)](c-renderer-guide/platforms-and-integration.md#137-web-webassembly-emscripten) |
| <a id="14-integrating-into-an-application-with-its-own-text-path"></a>`#14-integrating-into-an-application-with-its-own-text-path` | [14. Integrating into an application with its own text path](c-renderer-guide/platforms-and-integration.md#14-integrating-into-an-application-with-its-own-text-path) |
| <a id="15-testing-your-integration"></a>`#15-testing-your-integration` | [15. Testing your integration](c-renderer-guide/platforms-and-integration.md#15-testing-your-integration) |
| <a id="16-troubleshooting"></a>`#16-troubleshooting` | [16. Troubleshooting](c-renderer-guide/platforms-and-integration.md#16-troubleshooting) |

---

[Project overview](../README.md) · [C API reference](../c/README.md) · [SVF specification](../spec/SVF.md)
