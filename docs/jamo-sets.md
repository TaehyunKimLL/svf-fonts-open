**English** | [한국어](jamo-sets.ko.md)

# Johab: the character set, the font technique, and SVF's jamo sets

**Read first:** [Hangul encodings](hangul-encodings.md) introduces SBCS vs DBCS, the KS X 1001 94 × 94 grid, CP949,
Johab bit fields, legacy font storage, and the pre-standard history. This guide picks up from there and focuses on
johab as a character set and as SVF's jamo-set format.

"Johab" (조합형, "composed form") has two related meanings. As a **character set (encoding)**, a syllable code packs the
numbers of its initial, medial and final. As a **font technique**, a font stores positional jamo [pieces](glossary.md#piece-조각) in a few [sets
(벌)](glossary.md#set-벌) and overlays the chosen pieces to draw each syllable. The two are independent: Korean MS-DOS 6.22's font file holds
no Hangul syllables because HBIOS composes them from its own jamo set
([section 1.4](jamo-sets/character-set.md#14-why-the-precomposed-set-stayed-background),
[section 3.2](jamo-sets/sets-and-systems.md#32-hangul-cards-and-vga-bios-roms)), while Korean VGA cards store syllables
in a precomposed ROM grid ([section 3.2](jamo-sets/sets-and-systems.md#32-hangul-cards-and-vga-bios-roms)).

**Figure faces.** Every pixel figure in these pages is drawn from `svf/iolo/SANS8J.SVF` (iolo SANS8J Gothic, 16x16
1 bpp, a converted legacy 8x4x4 jamo set, JSET version 1) and `svf/dos/NEODG16.SVF` (a different font used only for
comparison). SANS8J comes from iolo 8x4x4-fonts [11]; its licence is interpreted as OFL-1.1 (`svf/iolo/IOLO.TXT`).
`python3 -I tools/doc_figures_jamo.py` regenerates the figures deterministically (`--check` verifies them).

## Contents

| Document | Covers |
|---|---|
| [1. Johab as a character set](jamo-sets/character-set.md) | 2,350 vs 11,172 syllables, EUC-KR and CP949, Unicode and encoding forms, 16-bit johab bit layout, Unicode syllable formula, commercial johab history |
| [2–3. Sets and historical systems](jamo-sets/sets-and-systems.md) | Memory cost, IoU quality metric, sets (벌), 8x4x4 selection rule, comparison of 16 set systems, DOS / VGA ROM / Mac HangulTalk / SPC-1500 / MSX / OS/2 findings |
| [4–5. SVF JSET v1, v2 and BIG](jamo-sets/jset-format.md) | JSET v1 table model and block layout, worked lookup of 한 in SANS8J, precomposed comparison, validation, bit-packed JSET v2, BIG limits, Pico speed benchmarks |
| [6. Version 3: JMAP, LIST and Seoul12](jamo-sets/jmap-and-list.md) | Direct mapping tables (dense, SPARSE, LIST), exception overlays (`jamoexc.py`), status bits, rules vs tables, Seoul12 direct vs derived and Uno presets |
| [7–8. MCU constraints and choosing](jamo-sets/mcu-and-choosing.md) | Compile-time switches and build matrix, code size, load limit, streaming and syllable cache, RP2040 speed, firmware vs face size, memory-budget recommendations |

On this page: [Reference files](#9-reference-files) · [References](#references) · [Moved sections](#moved-sections).

## 9. Reference files

| File | What |
|---|---|
| [docs/hangul-encodings.md](hangul-encodings.md) | read-first primer: SBCS/DBCS, KS X 1001 grid, CP949, Johab bit fields, legacy font storage and history |
| [spec/SVF.md](../spec/SVF.md) "Jamo-set fonts", "JSET block version 2", "Version 3" | the format itself |
| [c/include/svf.h](../c/include/svf.h), [c/src/svf_jamo.c](../c/src/svf_jamo.c) | the C readers, switches, status bits |
| [c/README.md](../c/README.md) "Jamo sets: what each build reads" | the build matrix |
| [docs/c-renderer-guide.md](c-renderer-guide.md) chapters 10-13 | Hangul, memory, switches, platforms |
| [c/cross/SIZES.md](../c/cross/SIZES.md), [c/bench/MEASUREMENTS.md](../c/bench/MEASUREMENTS.md) | size and speed measurements |
| [docs/recipes.md](recipes.md) | recipes per font (the index of the [recipe documents](recipes.md#recipe-documents)) and [Choosing the number of sets (벌 수)](recipes/sets.md) |
| [docs/jamo-split.md](jamo-split.md) | jamo splitting: a jamo set from a precomposed font (the fit, cases, weaknesses, history, the 2026-11 learned split in research) |
| [docs/tools.md](tools.md) | `jamoset.py`, `macfbit_svf.py`, `jamoexc.py`, `jamomerge.py`, `doc_figures_jamo.py` |
| [tools/jamoset.py](../tools/jamoset.py) | the set system tables (`I844_*`, `F844`, `_844` and others), `pack`, `unpack`, `pieces_of` |
| [Renderer design](../spec/renderer-design.md) | layout, scaling and memory model |
| [Web renderer guide](web-renderer-guide.md) | inspect composition and coverage in the browser |
| [Desktop app](desktop-app.md), [maker desktop](maker-desktop.md) | generate faces and compare previews |
| [README](../README.md) | document and application entry points |

## References

[1] [Wikipedia: Extended Unix Code](https://en.wikipedia.org/wiki/Extended_Unix_Code)
[2] [The Open Group, XBD chapter 6: Character Set](https://pubs.opengroup.org/onlinepubs/9699919799/basedefs/V1_chap06.html)
[3] [Wikipedia: EUC-KR](https://en.wikipedia.org/wiki/EUC-KR)
[4] [Unicode: archived KS X 1001 mapping table](https://www.unicode.org/Public/MAPPINGS/OBSOLETE/EASTASIA/KSC/KSX1001.TXT)
[5] [RFC 1557, ISO-2022-KR](https://www.rfc-editor.org/rfc/rfc1557.html)
[6] [Microsoft Learn: Code page identifiers](https://learn.microsoft.com/en-us/windows/win32/intl/code-page-identifiers)
[7] [Unicode Standard, Hangul syllables](https://www.unicode.org/versions/Unicode16.0.0/core-spec/chapter-3/#G24646)
[8] [Unicode Standard, Chapter 3.12 Conjoining Jamo Behavior](https://www.unicode.org/versions/Unicode16.0.0/core-spec/chapter-3/#G24646)
[9] [Unicode Standard, Chapter 2.5 Encoding Forms](https://www.unicode.org/versions/Unicode16.0.0/core-spec/chapter-2/#G13708)
[10] [Unicode Standard, Chapter 2.6 Encoding Schemes](https://www.unicode.org/versions/Unicode16.0.0/core-spec/chapter-2/#G19273)
[11] [iolo 8x4x4-fonts](https://github.com/iolo/8x4x4-fonts)
[12] [Korean commercial johab encoding](https://ko.wikipedia.org/wiki/한글_상용_조합형_인코딩)
[13] [Hangul representations in the 1980s](https://pat.im/1150)
[14] [National Institute of Korean Language, background of the precomposed code](https://www.korean.go.kr/nkview/nklife/1990_2/21_9.html)
[15] [ET News, administrative mainframe history](https://www.etnews.com/201209110614)
[16] [Unicode CP949 mapping table](https://www.unicode.org/Public/MAPPINGS/VENDORS/MICSFT/WINDOWS/CP949.TXT)
[18] [CPython: Korean codecs, EUC-KR Hangul composition](https://github.com/python/cpython/blob/3.12/Modules/cjkcodecs/_codecs_kr.c)

## Moved sections

This guide was split into focused part pages in `docs/jamo-sets/`. Links to old section anchors land on the matching row below.

| Old anchor of `docs/jamo-sets.md` | Now in |
|---|---|
| <a id="1-johab-as-a-character-set"></a>`#1-johab-as-a-character-set` | [1. Johab as a character set](jamo-sets/character-set.md#1-johab-as-a-character-set) |
| <a id="11-two-ways-2350-and-11172-syllables"></a>`#11-two-ways-2350-and-11172-syllables` | [1.1 Two ways: 2,350 and 11,172 syllables](jamo-sets/character-set.md#11-two-ways-2350-and-11172-syllables) |
| <a id="111-euc-kr-and-cp949"></a>`#111-euc-kr-and-cp949` | [1.1.1 EUC-KR and CP949](jamo-sets/character-set.md#111-euc-kr-and-cp949) |
| <a id="112-unicode-and-encoding-forms"></a>`#112-unicode-and-encoding-forms` | [1.1.2 Unicode and encoding forms](jamo-sets/character-set.md#112-unicode-and-encoding-forms) |
| <a id="12-the-bit-layout-of-the-16-bit-johab-code"></a>`#12-the-bit-layout-of-the-16-bit-johab-code` | [1.2 The bit layout of the 16-bit johab code](jamo-sets/character-set.md#12-the-bit-layout-of-the-16-bit-johab-code) |
| <a id="13-the-unicode-formula-and-its-relation-to-johab"></a>`#13-the-unicode-formula-and-its-relation-to-johab` | [1.3 The Unicode formula and its relation to johab](jamo-sets/character-set.md#13-the-unicode-formula-and-its-relation-to-johab) |
| <a id="14-why-the-precomposed-set-stayed-background"></a>`#14-why-the-precomposed-set-stayed-background` | [1.4 Why the precomposed set stayed (background)](jamo-sets/character-set.md#14-why-the-precomposed-set-stayed-background) |
| <a id="141-commercial-johab-and-the-ks-precomposed-code-dispute"></a>`#141-commercial-johab-and-the-ks-precomposed-code-dispute` | [1.4.1 Commercial johab and the KS precomposed-code dispute](jamo-sets/character-set.md#141-commercial-johab-and-the-ks-precomposed-code-dispute) |
| <a id="2-johab-as-a-font-technique-sets"></a>`#2-johab-as-a-font-technique-sets` | [2. Johab as a font technique: sets](jamo-sets/sets-and-systems.md#2-johab-as-a-font-technique-sets) |
| <a id="21-why-pieces-memory"></a>`#21-why-pieces-memory` | [2.1 Why pieces: memory](jamo-sets/sets-and-systems.md#21-why-pieces-memory) |
| <a id="211-iou-composition-quality"></a>`#211-iou-composition-quality` | [2.1.1 IoU: composition quality](jamo-sets/sets-and-systems.md#211-iou-composition-quality) |
| <a id="22-sets-a-jamos-shape-depends-on-where-it-sits"></a>`#22-sets-a-jamos-shape-depends-on-where-it-sits` | [2.2 Sets: a jamo's shape depends on where it sits](jamo-sets/sets-and-systems.md#22-sets-a-jamos-shape-depends-on-where-it-sits) |
| <a id="23-the-selection-rule-of-8x4x4"></a>`#23-the-selection-rule-of-8x4x4` | [2.3 The selection rule of 8x4x4](jamo-sets/sets-and-systems.md#23-the-selection-rule-of-8x4x4) |
| <a id="24-set-systems-compared"></a>`#24-set-systems-compared` | [2.4 Set systems compared](jamo-sets/sets-and-systems.md#24-set-systems-compared) |
| <a id="3-real-systems-what-the-research-read"></a>`#3-real-systems-what-the-research-read` | [3. Real systems: what the research read](jamo-sets/sets-and-systems.md#3-real-systems-what-the-research-read) |
| <a id="31-dos-hangul-programs-and-games"></a>`#31-dos-hangul-programs-and-games` | [3.1 DOS Hangul programs and games](jamo-sets/sets-and-systems.md#31-dos-hangul-programs-and-games) |
| <a id="32-hangul-cards-and-vga-bios-roms"></a>`#32-hangul-cards-and-vga-bios-roms` | [3.2 Hangul cards and VGA BIOS ROMs](jamo-sets/sets-and-systems.md#32-hangul-cards-and-vga-bios-roms) |
| <a id="33-mac-rules-hangultalk-10-and-a-table-hangultalk-71x"></a>`#33-mac-rules-hangultalk-10-and-a-table-hangultalk-71x` | [3.3 Mac: rules (HangulTalk 1.0) and a table (HangulTalk 7.1.x)](jamo-sets/sets-and-systems.md#33-mac-rules-hangultalk-10-and-a-table-hangultalk-71x) |
| <a id="34-others"></a>`#34-others` | [3.4 Others](jamo-sets/sets-and-systems.md#34-others) |
| <a id="4-jamo-sets-in-svf-jset-version-1"></a>`#4-jamo-sets-in-svf-jset-version-1` | [4. Jamo sets in SVF: JSET version 1](jamo-sets/jset-format.md#4-jamo-sets-in-svf-jset-version-1) |
| <a id="41-the-model"></a>`#41-the-model` | [4.1 The model](jamo-sets/jset-format.md#41-the-model) |
| <a id="42-block-layout"></a>`#42-block-layout` | [4.2 Block layout](jamo-sets/jset-format.md#42-block-layout) |
| <a id="43-following-one-syllable-through-a-real-face-한-in-sans8j"></a>`#43-following-one-syllable-through-a-real-face-한-in-sans8j` | [4.3 Following one syllable through a real face: 한 in SANS8J](jamo-sets/jset-format.md#43-following-one-syllable-through-a-real-face-한-in-sans8j) |
| <a id="44-is-it-the-same-as-the-precomposed-face"></a>`#44-is-it-the-same-as-the-precomposed-face` | [4.4 Is it the same as the precomposed face?](jamo-sets/jset-format.md#44-is-it-the-same-as-the-precomposed-face) |
| <a id="45-validation"></a>`#45-validation` | [4.5 Validation](jamo-sets/jset-format.md#45-validation) |
| <a id="5-jset-version-2-and-big"></a>`#5-jset-version-2-and-big` | [5. JSET version 2 and BIG](jamo-sets/jset-format.md#5-jset-version-2-and-big) |
| <a id="51-version-2-the-same-tables-in-bits"></a>`#51-version-2-the-same-tables-in-bits` | [5.1 Version 2: the same tables in bits](jamo-sets/jset-format.md#51-version-2-the-same-tables-in-bits) |
| <a id="52-big-only-the-limits"></a>`#52-big-only-the-limits` | [5.2 BIG: only the limits](jamo-sets/jset-format.md#52-big-only-the-limits) |
| <a id="53-the-speed-of-version-2-pico"></a>`#53-the-speed-of-version-2-pico` | [5.3 The speed of version 2 (Pico)](jamo-sets/jset-format.md#53-the-speed-of-version-2-pico) |
| <a id="6-version-3-jmap-list-and-rules-against-tables"></a>`#6-version-3-jmap-list-and-rules-against-tables` | [6. Version 3: JMAP, LIST, and rules against tables](jamo-sets/jmap-and-list.md#6-version-3-jmap-list-and-rules-against-tables) |
| <a id="61-when-the-selection-is-not-a-function-of-the-classes"></a>`#61-when-the-selection-is-not-a-function-of-the-classes` | [6.1 When the selection is not a function of the classes](jamo-sets/jmap-and-list.md#61-when-the-selection-is-not-a-function-of-the-classes) |
| <a id="62-validation-and-status-bits"></a>`#62-validation-and-status-bits` | [6.2 Validation and status bits](jamo-sets/jmap-and-list.md#62-validation-and-status-bits) |
| <a id="63-rules-against-tables"></a>`#63-rules-against-tables` | [6.3 Rules against tables](jamo-sets/jmap-and-list.md#63-rules-against-tables) |
| <a id="64-seoul12-one-font-two-structures"></a>`#64-seoul12-one-font-two-structures` | [6.4 Seoul12: one font, two structures](jamo-sets/jmap-and-list.md#64-seoul12-one-font-two-structures) |
| <a id="7-mcu-constraints"></a>`#7-mcu-constraints` | [7. MCU constraints](jamo-sets/mcu-and-choosing.md#7-mcu-constraints) |
| <a id="71-what-each-build-reads"></a>`#71-what-each-build-reads` | [7.1 What each build reads](jamo-sets/mcu-and-choosing.md#71-what-each-build-reads) |
| <a id="72-code-size"></a>`#72-code-size` | [7.2 Code size](jamo-sets/mcu-and-choosing.md#72-code-size) |
| <a id="73-table-sizes-and-the-load-limit"></a>`#73-table-sizes-and-the-load-limit` | [7.3 Table sizes and the load limit](jamo-sets/mcu-and-choosing.md#73-table-sizes-and-the-load-limit) |
| <a id="74-streaming-and-the-syllable-cache"></a>`#74-streaming-and-the-syllable-cache` | [7.4 Streaming and the syllable cache](jamo-sets/mcu-and-choosing.md#74-streaming-and-the-syllable-cache) |
| <a id="75-composition-speed"></a>`#75-composition-speed` | [7.5 Composition speed](jamo-sets/mcu-and-choosing.md#75-composition-speed) |
| <a id="76-seoul12-separating-face-size-from-firmware-size"></a>`#76-seoul12-separating-face-size-from-firmware-size` | [7.6 Seoul12: separating face size from firmware size](jamo-sets/mcu-and-choosing.md#76-seoul12-separating-face-size-from-firmware-size) |
| <a id="77-turning-readers-on-in-an-mcu-build"></a>`#77-turning-readers-on-in-an-mcu-build` | [7.7 Turning readers on in an MCU build](jamo-sets/mcu-and-choosing.md#77-turning-readers-on-in-an-mcu-build) |
| <a id="8-choosing-recommendations-by-memory-budget"></a>`#8-choosing-recommendations-by-memory-budget` | [8. Choosing: recommendations by memory budget](jamo-sets/mcu-and-choosing.md#8-choosing-recommendations-by-memory-budget) |

---

[Project overview](../README.md) · [Jamo splitting](jamo-split.md) · [Recipes](recipes.md)
