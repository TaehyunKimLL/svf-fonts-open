**English** | [한국어](mcu-and-choosing.ko.md)

# MCU constraints and choosing a jamo format

Up: [Johab and jamo sets index](../jamo-sets.md) · Previous: [Version 3: JMAP, LIST and Seoul12](jmap-and-list.md)

## 7. MCU constraints

### 7.1 What each build reads

Readers are compiled in or out with preprocessor switches ([c/include/svf.h](../../c/include/svf.h) "Size switches",
lines 375-462). Defaults:

| Switch | Default | Off or on |
|---|---|---|
| `SVF_JSET_V1` | 1 | 0: a version 1 face is `JSET_UNREAD` |
| `SVF_JSET_V2` | 1, **0 on AVR** (the CH582 port pins it to 0 too: it embeds a version 1 face) | 0: a version 2 face is `JSET_UNREAD` |
| `SVF_JSET_BIG` | 1 on desktop, DOS, WASM (`__unix__ _WIN32 __APPLE__ __DJGPP__ __EMSCRIPTEN__`), **0 on every MCU**, 0 under `SVF_SMALL` | 0: a block over the standard limits is `JSET_BAD` |
| `SVF_JMAP` | 1 on the same list as BIG, **0 on every MCU** | 0: version 3 is `JSET_BAD` (without RECOG) |
| `SVF_JMAP_LIST` | the value of `SVF_JMAP` | 0: a LIST block is `JMAP_UNREAD` and its fallback JSET is read |
| `SVF_JMAP_RECOG` | 1 on the same list as BIG, 0 on MCUs | 1: recognises version 3 without `SVF_JMAP` and reads its fallback JSET |
| `SVF_JSET_POP4` | 1, 0 on AVR and under `SVF_SMALL` | version 2 popcount by a 16-entry table |
| `SVF_JSET_TRUSTED` | 0 | 1: skips the table content checks. **Only for faces the developer builds into flash** |

How defaults resolve ([c/include/svf.h](../../c/include/svf.h) lines 104-109, 424-481):

```mermaid
flowchart TD
  S{"-DSVF_X=0/1<br/>given explicitly?"} -->|yes| E["that value wins"]
  S -->|no| A{"__AVR__?"}
  A -->|yes| AV["V1 1, V2 0, POP4 0<br/>JMAP 0, LIST 0, RECOG 0, BIG 0"]
  A -->|no| SM{"SVF_SMALL?"}
  SM -->|yes| SS["V1 1, V2 1, POP4 0<br/>JMAP 0, LIST 0, RECOG 0, BIG 0"]
  SM -->|no| D{"__unix__ / _WIN32 / __APPLE__<br/>/ __DJGPP__ / __EMSCRIPTEN__?"}
  D -->|yes| DT["V1 1, V2 1, POP4 1<br/>JMAP 1, LIST 1, RECOG 1, BIG 1"]
  D -->|"no (MCU)"| MC["V1 1, V2 1, POP4 1<br/>JMAP 0, LIST 0, RECOG 0, BIG 0"]
```

`SVF_JMAP_LIST` always defaults to the final value of `SVF_JMAP`, so `-DSVF_JMAP=1` alone on an MCU enables LIST as
well. Builds with `SVF_JMAP=1` do not compile RECOG.

Setting `SVF_JSET_V1`, `SVF_JSET_V2` and `SVF_JMAP` all to 0 triggers `#error`. `SVF_JMAP` is the only switch that
changes `sizeof(svf_face)` (+9 B on AVR, +12 B on Cortex-M), so every translation unit must use the same value.

Resulting compatibility matrix ([c/README.md](../../c/README.md) "Jamo sets: what each build reads"; the over-limits
case is split by version following `jset_part` in [c/src/svf_jamo.c](../../c/src/svf_jamo.c), because a version without
a compiled reader reports `JSET_UNREAD` before checking counts):

| Face carries | default host / DOS / WASM / SDL | AVR default | other MCU default |
|---|---|---|---|
| v1, standard limits | composed | composed | composed |
| v2, standard limits | composed | plain, `JSET_UNREAD` | composed |
| v1 over the standard limits | composed (BIG) | plain, `JSET_BAD` | plain, `JSET_BAD` |
| v2 over the standard limits | composed (BIG) | plain, `JSET_UNREAD` (no v2 reader, counts not checked) | plain, `JSET_BAD` |
| v3 JMAP, dense or SPARSE | composed | plain, `JSET_BAD` (unknown version) | plain, `JSET_BAD` |
| v3 JMAP LIST | composed | plain, `JSET_BAD` | plain, `JSET_BAD` |

```mermaid
flowchart TD
  O["svf_open_*: header flag bit 1"] --> V{"JSET version"}
  V -->|1| A{"SVF_JSET_V1?"}
  A -->|yes| A2{"counts within the build's limits?<br/>(BIG or not)"}
  A2 -->|yes| A3{"table contents valid?"}
  A3 -->|yes| OK["jamo face: composed"]
  A3 -->|no| BAD
  A2 -->|no| BAD["plain: JSET_BAD"]
  A -->|no| UN["plain: JSET_UNREAD"]
  V -->|2| B{"SVF_JSET_V2?"}
  B -->|yes| A2
  B -->|no| UN
  V -->|3| C{"SVF_JMAP?"}
  C -->|yes| C2{"LIST and SVF_JMAP_LIST=0?"}
  C2 -->|no| C3{"R1-R8, or<br/>R1', L2, L3, R4, L5-L7 pass?"}
  C3 -->|yes| OK2["composed by the JMAP<br/>(a miss: fallback JSET)"]
  C3 -->|no| JB["plain: JMAP_BAD"]
  C2 -->|yes| H{"header rules pass?"}
  C -->|no| D{"SVF_JMAP_RECOG?"}
  D -->|yes| H
  D -->|no| BAD
  H -->|yes| UNR["JMAP_UNREAD:<br/>a fallback JSET, if any, judged<br/>by the version 1/2 path above"]
  H -->|no| JB
  V -->|0 or 4 and up| BAD
```

In a RECOG build, "header rules" are only flags and NS (R1 or R1', R3 or L3), the fallback advance check, and the check
for a region of exactly 65,535 bytes ([spec/SVF.md](../../spec/SVF.md)); `SVF_JMAP_LIST=0` checks R1', L2, L3 and R4.

An unsupported block version does not fail `svf_open_*`: stored glyphs (including any precomposed Hangul glyphs) remain
usable, and an unread JMAP still uses a readable fallback; otherwise Hangul composition is disabled. Check `svf_status`
after opening ([C renderer guide 10.1](../c-renderer-guide/hangul-and-memory.md#101-what-your-build-reads)). `SVF_SMALL` sets the **defaults** of `SVF_JMAP`,
`SVF_JMAP_LIST`, `SVF_JMAP_RECOG` and `SVF_JSET_BIG` to 0 even on desktop hosts, so a `SVF_SMALL` build opens JMAP or
BIG faces plain ([section 12](../c-renderer-guide/hangul-and-memory.md#12-compile-time-switches-three-recipes)).

### 7.2 Code size

Reader code size (`.text` bytes, `-Os`; [c/cross/SIZES.md](../../c/cross/SIZES.md) "JSET v1 + v2 readers", "Size
switches", feature-gate sections, and [c/include/svf.h](../../c/include/svf.h)):

| Configuration | Cortex-M0+ (P1) | AVR (P1) | Source |
|---|---:|---:|---|
| version 1 reader alone (`SVF_JSET_V2=0`, the AVR default) | 6,146 (-48 against BASE) | 12,910 (-4) | SIZES.md "JSET v1 + v2 readers" |
| version 2 reader alone | 6,729 (+535) | 13,404 (+490) | the same |
| both (M0+ default, POP4 on) | 7,441 (+1,247) | 15,332 (+2,418) | the same |
| both, `SVF_JSET_TRUSTED=1` | 6,764 (+570) | 12,354 (-560, v1 only) | the same |
| the `SVF_JSET_POP4` table | +28 | (0 on AVR) | `svf.h` |
| BIG | v1: -4, v1+v2: -12 | v1: +26, v1+v2: +72 | SIZES.md Task 17, `svf.h` |
| `SVF_JMAP_RECOG` (`minimal+RECOG`) | 6,358 (+196) | 13,238 (+308) | `docs/STATUS.md`, SIZES.md feature gate (`svf.h` comment estimate +164 / +280 is older) |
| `minimal` (Uno flags) -> `minimal+JMAP` (LIST included) | 6,162 -> 7,646 | 12,930 -> 15,370 | size table of `docs/STATUS.md` |
| `ksonly` (JMAP only, no v1/v2) | 6,822 | 13,460 | the same |

Because `SIZES.md` re-measured tables at different points, baselines differ slightly between rows (for instance, v1-only
appears as 6,146 in one table and 6,162 in another); each row quotes its source verbatim. The Arduino Uno example notes
that adding the v2 reader costs "about 2.4 KB" of flash (`c/ports/arduino/README.md`). Compiling every reader
(`SVF_TARGETS=0x1FF -DSVF_JSET_V2=1 -DSVF_JMAP=1 -DSVF_JSET_BIG=1`) overflows ATmega328P's 32 KB flash and links at
40,508 bytes on ATmega2560 (Mega) (`c/ports/arduino/README.md` "Mega 2560").

### 7.3 Table sizes and the load limit

| Block | Formula or value | Maximum |
|---|---|---:|
| JSET v1 | `59 + 63 x LC x TC + 2 x (19 NI + 21 NM + 27 NF + 51)` | 12,321 (BIG 47,373) |
| JSET v2 | `63 + S + NI x RI + NM x RM + NF x RF + 2 NA + 51` | NA 0: 5,782 (BIG 29,708); every slot an alias: 9,246 (BIG 45,068) |
| JMAP SPARSE 3B, KS 2,350 | 8,654 | |
| JMAP dense 3B / 4B | 33,634 / 44,806 | |
| JMAP LIST | 118 + 8 NS | 2,158 + the fallback block |
| JMAP region | | 65,534 |

When streaming, a region larger than the build's load limit is read only up to its 16-byte header and is not used for
composition (opening still succeeds). `SVF__JSET_LOAD_MAX` is 65,534 with `SVF_JMAP`, 47,373 with `SVF_JSET_V1` + BIG,
12,321 with `SVF_JSET_V1`, and 9,246 (45,068 with BIG) in a v2-only build without v1
(`c/src/svf_internal.h` lines 33, 50-51, 58-66). A streamed face never loads more than its own region.

### 7.4 Streaming and the syllable cache

A mapped face (`svf_open_mapped`) reads directly in place. Font bytes stored in flash or AVR `PROGMEM` need no RAM copy;
plain `const` alone does not guarantee flash-only storage on AVR ([C renderer guide, section 11](../c-renderer-guide/hangul-and-memory.md#11-memory-budget)). A streamed face (`svf_open_stream`) reads all tables once at open into a caller-provided buffer
(`svf_stream_tables_size`) holding the code point table, metrics table, **entire readable JSET region**, and glyph
offset table ([c/include/svf.h](../../c/include/svf.h) lines 229-230). That makes JSET block size a direct RAM cost:
the difference between 8x4x4 v1 (1,101 B) and v2 (272 B), or 12 x 12 v1 (11,681 B) and v2 (5,324 + aliases), comes
straight out of RAM.

Composing reads 2 or 3 pieces. Without a block cache, a streamed face needs two cells of scratch space (the composed
cell and the piece being read; `svf_compose` in `svf.h`). For repeated text, attach a **syllable cache** to the chain
(each slot takes `8 + largest cell bytes`):

```c
static uint8_t syl[4096];
svf_chain_cache(&chain, syl, sizeof syl);
```

Path of one syllable through `svf_draw_utf8` (`c/src/svf_draw.c` lines 1275-1336, `svf_compose` in
[c/src/svf_jamo.c](../../c/src/svf_jamo.c)):

```mermaid
flowchart TD
  A["decode UTF-8, pick the face of the chain"] --> B{"cell outside the clip?"}
  B -->|yes| N["skipped, not read"]
  B -->|no| C{"chain cache<br/>and a composed cp?"}
  C -->|yes| D{"cache_find(face, cp)"}
  D -->|hit| M["copy the cached cell to scratch"]
  D -->|miss| G
  C -->|no| G["svf_glyph -> svf_compose<br/>2 or 3 pieces from svf_jamo_pieces"]
  G --> P["svf__expand per piece:<br/>mapped from memory,<br/>streamed through the block cache or rd()"]
  P --> R{"read failed?"}
  R -->|yes| IO["this glyph skipped<br/>SVF_E_IO at the end"]
  R -->|no| PUT["cache_put when there is a cache"]
  PUT --> SC
  M --> SC{"ratio 1/1?"}
  SC -->|no| SL["svf__scale_cell"]
  SC -->|yes| BL["blit -> target"]
  SL --> BL
```

Calls when a streamed face without a block cache composes one syllable (`svf_open_stream` in
[c/include/svf.h](../../c/include/svf.h): one read per glyph if its record fits the cell, else two — header and rows):

```mermaid
sequenceDiagram
  participant App as application
  participant D as svf_draw_utf8
  participant J as svf_compose
  participant T as tables buffer (RAM)
  participant Rd as rd() (SD, flash, network)
  App->>D: "한"
  D->>J: svf_glyph(U+D55C)
  J->>T: read the JSET tables (loaded at open)
  T-->>J: pieces 113, 215, 239
  loop each piece
    J->>T: record position from the code point and offset tables
    J->>Rd: read the record (into the second half of the caller's cell buffer)
    Rd-->>J: bytes
    J->>J: merge into the first cell by maximum coverage
  end
  J-->>D: the composed cell
  D->>App: blit to the target
```

A block cache eliminates `rd()` calls on cached blocks; a syllable-cache hit bypasses `svf_compose` altogether.

Rendered pixels are identical with or without caching. On a streamed 16x16 face, drawing `"한글 ab"` at 3/2 scale made
10 `rd()` calls on the first draw and 0 on the cached redraw. Because the cache is round-robin with linear scan, tens of
slots fit small targets best ([C renderer guide 10.2](../c-renderer-guide/hangul-and-memory.md#102-the-composed-syllable-cache)).

### 7.5 Composition speed

On RP2040 (rp2040js at 125 MHz, MONO_PAGE `-Os`), a version 1 face takes 6,049 cycles (48.39 µs) for 가 (2 pieces) and
7,279 cycles (58.23 µs) for 뷁 (3 pieces) (re-measured 2026-10-27,
[c/bench/MEASUREMENTS.md](../../c/bench/MEASUREMENTS.md) lines 125-129). Per [docs/STATUS.md](../STATUS.md), `syl_ga`
meets the 50 µs budget, while `syl_bwelk` misses at `-Os` and meets it at `-O2` (47.18 µs). In the earlier 2026-10-26
run, a version 2 copy was 6-10 % slower than the same build's v1 face ([section 5.3](jset-format.md#53-the-speed-of-version-2-pico):
6,091 / 7,321 cycles). All of these benchmarks used `HGKEY6J` (6x2x1, not in the public set) and were not re-run with
`NEODG16G` ([docs/STATUS.md](../STATUS.md)). Results are emulated and do not model the hardware XIP cache
([C renderer guide 13.5](../c-renderer-guide/platforms-and-integration.md#135-raspberry-pi-pico-and-pico-2-pico-sdk)).

### 7.6 Seoul12: separating face size from firmware size

The direct and derived files of [section 6.4](jmap-and-list.md#64-seoul12-one-font-two-structures) differ by 5,300 bytes
both without Latin (`15,016 - 9,716`) and with Latin (`17,924 - 12,624`). That difference is **face-file size only**;
total firmware size also depends on compiled readers, layout profile, linker and application code, so measure with your
actual build. Direct JMAP requires `SVF_JMAP=1` on an MCU and covers only the KS 2,350 syllables, whereas the derived
JSET also extrapolates the other 8,822 syllables.

### 7.7 Turning readers on in an MCU build

- **CMake (Pico SDK, ESP-IDF):** attach switches to the target with `target_compile_definitions`, as in
  `c/ports/pico/CMakeLists.txt` line 75 ([C renderer guide 13.5](../c-renderer-guide/platforms-and-integration.md#135-raspberry-pi-pico-and-pico-2-pico-sdk)):

  ```cmake
  target_compile_definitions(app PRIVATE SVF_NO_SCALE SVF_TARGETS=0x02 SVF_JMAP=1)
  ```

  Avoid setting `CMAKE_C_FLAGS` globally, which also affects SDK files; scope reader switches to the target that
  compiles the application and renderer.
- **Same value in every translation unit:** pass identical switches to the library sources and every file that includes
  `svf.h` ([C renderer guide sections 2](../c-renderer-guide/getting-started.md#2-getting-the-library-into-your-build) and [12](../c-renderer-guide/hangul-and-memory.md#12-compile-time-switches-three-recipes)). `SVF_JMAP` changes `svf_face`'s struct layout.
- **Arduino (`arduino-cli`):** use `compiler.c.extra_flags` and `compiler.cpp.extra_flags`, not `build.extra_flags`
  (which also reaches assembler sources; `c/ports/arduino/README.md`).
- **Verify:** after opening, inspect `SVF_FACE_JSET_BAD`, `JSET_UNREAD`, `JMAP_BAD` and `JMAP_UNREAD` in `svf_status`;
  use `gcc -dM -E` to check toolchain defaults ([C renderer guide, section 12](../c-renderer-guide/hangul-and-memory.md#12-compile-time-switches-three-recipes)).

## 8. Choosing: recommendations by memory budget

| Budget (flash for the face) | Recommended form | Reader | Example |
|---|---|---|---|
| about 6-11 KB, 2 KB of RAM (Uno class) | a JSET v1 with few sets (6x2x1, or a shrunk 8x4x4) | v1 only (the AVR default) | `NEODG16G` 6x2x1: file 10,684, 10,124 in `mcu-strict`, Uno image 23,676 text (`c/ports/arduino/README.md`); Seoul S5K-S8K 5,548-8,160 |
| about 16-20 KB | 8x4x4 JSET v1 | v1 | `SANS8J` 15,740; 16 px 8x4x4 sets made from DOS raw fonts, ROMs and OS/2: 15,556-18,576 ([dos-fonts](../recipes/dos-fonts.md#other-dos-era-korean-fonts), [rom-86box](../recipes/rom-86box.md), [rom-mame](../recipes/rom-mame.md), [os2](../recipes/os2.md)) |
| a face with big tables (12 x 12 classes) in flash or RAM | the same face as JSET v2 | v2 (+535 B on M0+) | 11,681 -> 5,324 + aliases; composition 6-10 % slower ([section 5.3](jset-format.md#53-the-speed-of-version-2-pico)) |
| streaming (SD and the like), tight RAM | v2 + a syllable cache | v2 | the JSET region sits in the tables buffer |
| a large MCU (hundreds of KB of flash) | an adaptive JSET v1, BIG if needed | v1 (+BIG) | `svf/jamo-extra/GOTHA16.SVF` 60,992 |
| a font without a rule (Mac 7.1.x), KS only | JMAP SPARSE | `SVF_JMAP=1` explicitly | Seoul12 original structure 15,016 (no Latin); face file +5,300 B against the derived JSET ([section 7.6](#76-seoul12-separating-face-size-from-firmware-size)) |
| a rule that nearly fits + a few fixes | 8x4x4 + LIST exceptions | `SVF_JMAP=1` (LIST included) | LIST 118 + 8 NS |
| quality first, memory to spare | precomposed | (no jamo reader needed) | `NEODG16` 133,720 |

Decision tree:

```mermaid
flowchart TD
  A{"does the precomposed face<br/>fit the flash?<br/>(NEODG16: 133,720 bytes)"} -->|"yes, quality first"| PC["precomposed<br/>(a character subset if needed)"]
  A -->|no| B{"was the original drawn as pieces?<br/>(DOS, ROM, pixel font)"}
  B -->|yes| C{"its system within<br/>12 x 12 / 32 / 24 / 16?"}
  C -->|yes| V1["JSET v1, its own system"]
  C -->|no| BG["JSET v1 + BIG<br/>(on an MCU -DSVF_JSET_BIG=1)"]
  B -->|"no: no rule (Mac 7.1.x)"| JM["JMAP SPARSE<br/>(-DSVF_JMAP=1)<br/>or a derived JSET v1"]
  B -->|"no: fitted to a precomposed face"| D{"8x4x4 IoU >= about 0.98?"}
  D -->|yes| V1b["8x4x4 JSET v1"]
  D -->|no| E["adaptive, or<br/>8x4x4 + LIST exceptions<br/>(-DSVF_JMAP=1)"]
  V1 --> F{"tight RAM or flash<br/>and big tables?"}
  V1b --> F
  E --> F
  F -->|yes| V2["the same tables as JSET v2<br/>(+535 B reader, 6-10 % slower)"]
  F -->|no| K["keep"]
  K --> G{"over the budget?"}
  V2 --> G
  G -->|yes| MG["jamomerge.py merge --points"]
  G -->|no| OK["done: open, check svf_status"]
  MG --> OK
```

In order:

1. **Original drawn as pieces** (DOS, ROM, pixel fonts): carry **its own system** into JSET v1 — exact output with small
   tables (SPC-1500: 10,652 bytes, all 11,172 syllables exact).
2. **Fitted from a precomposed face:** try 8x4x4 first and check IoU. At ~0.98 or above, keep 8x4x4; below that, try
   `adaptive:12,8,6`, or for an outline raster consider precomposed or a few LIST exceptions
   ([Choosing the number of sets](../recipes/sets.md#choosing-the-number-of-sets-벌-수)). Full fitting behavior and
   weaknesses are in [Jamo splitting](../jamo-split.md).
3. **Fixed byte budget:** fit generously and let `tools/jamomerge.py merge --points` shrink down to budget (as used for
   the Seoul presets).
4. **Target compatibility:** check the matrix in [section 7.1](#71-what-each-build-reads) — on MCUs, JMAP, LIST and BIG
   are **off by default**.
5. **Runtime verification:** open the face and check `svf_status`; a plain face cannot compose syllables, though it can
   still draw any stored Hangul glyphs.

---

[Johab and jamo sets index](../jamo-sets.md) · Previous: [Version 3: JMAP, LIST and Seoul12](jmap-and-list.md)
