**English** | [한국어](hangul-drivers.ko.md)

# Recipes: DOS Hangul BIOS drivers

Four DOS Hangul drivers of 1989-1996, read for their fonts: the Eugene "Graphic Hangul BIOS for VGA" (an 8x2x4 jamo set inside the program and a Hanja file), the Hyundai Super-PC driver (no font: the display hardware has it), Daewoo HECON 4.00 (a row-cropped 16 px jamo set inside the program, 24-dot jamo, symbol and Hanja files) and the Samsung SVB-6120A VGA driver (no font: the card's font ROM has it, read here from the 86Box ROM set).

**Before you start.** Commands run from the project root with `$OUT` set as in the [index](../recipes.md); every face ends with the checks of [Checking a face](../recipes.md#checking-a-face). The method, the tools and the prompt are those of [Fonts inside programs and drivers](programs-and-drivers.md), which also writes `$OUT/ks.txt` (the 2,350 KS X 1001 syllables). `$OUT/ksall.txt` is the same one-liner with `NAMED_RANGES['ksx1001']` (symbols, jamo, syllables and Hanja). The programs and font files are proprietary and supplied separately; this page names them by name, size and SHA-256 only. They were read as bytes (`python3 -I`, `objdump -D -b binary -m i8086`) and never run.

Up: [Recipes index](../recipes.md) · Related: [Fonts inside programs and drivers](programs-and-drivers.md), [Korean VGA font ROMs (86Box)](rom-86box.md), [DOS-era raw fonts](dos-fonts.md), [Tool reference](../tools.md).

<a id="hangul-drivers-summary"></a>

## Summary

The inputs, uploaded by the owner on 2026-11-29:

| Item | File | Bytes | SHA-256 |
|---|---|---:|---|
| 1. Eugene Graphic Hangul BIOS 3.10a (`hangul.rar`, 128,409 B) | `HANGUL.COM` | 52,502 | `acf24afa07919f5a54a27cddf162fd65353ed407281d5f3a935991a9e8797e58` |
| | `HANJA.FNT` | 196,608 | `064030a3d544dd45bfd01d324107e4f5215350c52ead91ac0cf936f6e5fd7ce1` |
| 2. Hyundai Super-PC Hangul device driver 2.00 | `HECON.SYS` | 39,763 | `37528444d8a3772dda99dfee237beec19bbca789f3a05ff1dc4ccac7dbfa2d61` |
| 3. Daewoo HECON 4.00 (`hecon4.rar`, 247,705 B) | `HECON.EXE` | 83,040 | `85854f286b251c809ac4244b56054a6ff42ab1d502298f592bdf6a2a08adec56` |
| | `EH24.SYS` | 51,240 | `131b0c50cad125c5b0c57cedf8fd4e1b11cc56f0e9d85ef374d367cc98fe3de1` |
| | `HJ24.SYS` | 416,232 | `41cb731f72e81c836ff33932ce5aa7856b918b5fbad93379fa1a9b80d6d23d3f` |
| 4. Samsung SVB-6120A VGA (`SVB-6120A.7z`, 22,483 B) | `KVGACON.COM` | 50,356 | `41b34764ca254fefc737b1ef41c10b0618fa58b59a044acc0e9abe354483bc0f` |
| | `KVGACON.SYS` | 50,448 | `172968f666460404152ed10b062bbfac813e94ffcd32a1a62af4fa2c73cae5a8` |

What each holds and what came out of it (sizes are the SVF files; "exact" = the jamo set composes all 11,172 syllables
identically to `rawcarve.py compose` of the driver's own rule):

| Item | Fonts found | Faces made |
|---|---|---|
| 1 | in `HANGUL.COM`: 8x16 English, 16 px 8x2x4 jamo set (316 glyphs, 10,112 B); `HANJA.FNT`: 16x16 Hanja, symbols and jamo (6,144 slots) | `EUGENE16J` 13,824 B exact; `EUGENE16` 122,652 B; with Hanja `EUGENE16H` 419,496 B |
| 2 | none (the display adapter's character generator holds it) | none |
| 3 | in `HECON.EXE`: 16 px 10x4x4 row-cropped jamo set (382 pieces), rows A4 and A6; `EH24.SYS`: 12x24 English, 24-dot 12x2x4 jamo set, rows A4 and A6; `HJ24.SYS`: 24x24 symbols and Hanja (5,781 glyphs) | `HECON16J` 16,868 B exact; `HECON24J` 23,172 B exact; `HECON16` 122,968 B; `HECON24H` 740,440 B |
| 4 | none in the driver; the card's 512 KB font ROM (`svb6120a_font.rom`, 86Box ROM set) | `SVB16` 124,772 B; `SVB16H` 421,724 B; fitted `SVB16J` 18,480 B |

The jamo-set rules come from the drivers' code through `tools/hangulbios.py`, which reads the tables and writes the
`rawcarve.py compose` spec (offsets and rules, no glyph) and the glyph maps of the Hanja files.

<a id="eugene-graphic-hangul-bios"></a>

## 1. Eugene Graphic Hangul BIOS for VGA 3.10a (HANGUL.COM)

**Identification.** `HANGUL.COM` (1995-05-05) prints "Graphic Hangul BIOS for VGA. Version 3.10a, Copyright (C) Eugene
Electronics Corp. 1995" and "HANGUL BIOS already installed"; options /K1-/K3 (Hangul and Hanja keys), /M0 완성형, /M1
조합형, /C, /U. It is a graphics-mode Hangul TSR for VGA. No web source names Eugene Electronics (유진전자?) or this
program: the maker and its bundle are unverified. It shares long runs of code with Samsung's `KVGACON.COM` (item 4):
4,802 identical bytes at `HANGUL.COM` 0x838 / `KVGACON.COM` 0xba4, and the same KS-to-Johab table, so one code base
served both (inferred).

**Files it opens.** `HANGUL.CFG` (10 bytes), then `HANGUL.FNT`: it seeks to (byte 4 of the CFG) x 10,112 and reads
10,112 bytes over its built-in Hangul font; `ENGLISH.FNT`: (byte 3) x 1,536, read over glyphs 0x20-0x7F of its 8x16
font; then `HANJA.FNT` into allocated memory ("HANJA.FNT file was not loaded."). `HANGUL.FNT`, `ENGLISH.FNT` and
`HANGUL.CFG` are not in the upload. That costs nothing for the Hangul: they are optional libraries of alternative faces
in the same layout, and `HANGUL.COM` carries a complete default face of its own.

**Fonts inside.**

    python3 -I tools/binscan.py ascii HANGUL.COM                  # offset 0x83bf, edge 5: 8x16, 256 glyphs
    python3 -I tools/binscan.py sets HANGUL.COM --sets 8,2,4      # 0x93bd, 0x93bf tie (a row apart)

The font is 8 initial sets of 20 slots, 2 medial sets of 22 and 4 final sets of 28, 32 bytes a glyph, slot 0 of each
set blank: 316 glyphs, 10,112 bytes at file 0x93bf, right after the English font (0x83bf + 4,096). The code decides
the tie: both Hangul routines add 0x94bf (address = file + 0x100) to the piece offset, and the loader reads
`HANGUL.FNT` to 0x94bf. The routines (memory addresses 0x6d9c and 0x6dcc, as are the table addresses that follow) split the Johab code into 5-bit fields and look each up
in tables of 32 words: initial set by vowel (0x6c1a without a final, 0x6c5a with), initial piece (0x6cda), vowel
piece (0x6d1a; medial set 0 at 0xa8bf without a final, set 1 at 0xab7f with), final set by vowel (0x6c9a), final
piece (0x6d5a; finals from 0xae3f). The rule (Unicode vowel order ㅏㅐㅑㅒㅓㅔㅕㅖㅗㅘㅙㅚㅛㅜㅝㅞㅟㅠㅡㅢㅣ):

| | ㅏ..ㅖ, ㅣ | ㅗ ㅛ ㅡ | ㅜ ㅠ | ㅘ ㅙ ㅚ ㅢ | ㅝ ㅞ ㅟ |
|---|---|---|---|---|---|
| initial set, no final | 0 | 1 | 2 | 3 | 4 |
| initial set, with a final | 5 | 6 | 6 | 7 | 7 |

The medial set is 0 without a final and 1 with one (no ㄱ/ㅋ variant); the final set is 0 after ㅏㅑㅘ, 1 after
ㅓㅕㅚㅝㅟㅢㅣ, 2 after ㅐㅒㅔㅖㅙㅞ, 3 after ㅗㅛㅜㅠㅡ. It is the 8x4x4 rule without its ㄱ/ㅋ medial sets; HECON's 16 px
font (item 3) has the same tables without a final and for the final set.

![The 14 piece sets of HANGUL.COM, one row each](../images/recipes/hangul-drivers/eugene-pieces.png)

`HANJA.FNT` is 6,144 glyphs of 16x16 (32 B, rows of 2 bytes): 64 rows of 96 slots, rows CA..FD (the 4,888 Hanja)
then A1..AC (symbols and the jamo of row A4); slot s is trail A0 + s, and slots 0 and 95 (and the codes the font
lacks: A2E6 €, A2E7 ®) hold a missing-glyph box. Read from the content (glyph 0 is the box, glyph 1 is 伽 CAA1, the
blanks are A1A1 and A4D4), not from the code.

**Convert.**

    python3 -I tools/hangulbios.py eugene HANGUL.COM -o $OUT/eugene.json
    python3 -I tools/rawcarve.py compose HANGUL.COM --spec $OUT/eugene.json --eng HANGUL.COM --eng-offset 0x83bf -o $OUT/eugene-ks.bdf
    python3 -I tools/rawcarve.py eng HANGUL.COM --offset 0x83bf -o $OUT/eugene-eng.raw
    python3 tools/bdfface.py --hangul $OUT/eugene-ks.bdf --ascii $OUT/eugene-ks.bdf --cell 16x16 --chars-from $OUT/ks.txt -o $OUT/EUGENE16.SVF
    python3 tools/jamoset.py --layout spec --spec $OUT/eugene.json HANGUL.COM --eng $OUT/eugene-eng.raw --check -o $OUT/EUGENE16J.SVF
    python3 -I tools/hangulbios.py eugene-hanja HANJA.FNT -o $OUT/eugene-hanja.map
    python3 -I tools/rawcarve.py bdf HANJA.FNT --offset 0 --glyph 16x16 --chars map --map $OUT/eugene-hanja.map -o $OUT/eugene-hanja.bdf
    python3 tools/bdfface.py --hangul $OUT/eugene-ks.bdf $OUT/eugene-hanja.bdf --ascii $OUT/eugene-ks.bdf --cell 16x16 \
        --chars-from $OUT/ksall.txt --symbols -o $OUT/EUGENE16H.SVF
    python3 tools/jamoset.py --layout spec --spec $OUT/eugene.json HANGUL.COM --eng $OUT/eugene-eng.raw \
        --base $OUT/EUGENE16H.SVF --check -o $OUT/EUGENE16JH.SVF

| Face | Bytes | Glyphs | Notes |
|---|---:|---:|---|
| `EUGENE16J` (jamo set, the driver's rule) | 13,824 | 397 | 302 pieces (8/2/4 sets), 95 ASCII; all 11,172 syllables exact; ink 572 |
| `EUGENE16` (precomposed) | 122,652 | 2,447 | 2,350 syllables; `width=144 ascent=14 descent=2`, ink 572 |
| 8x4x4 fit of `EUGENE16` (`--layout 844 --from-svf`) | 16,476 | 441 | IoU 1.000, all 2,350 exact (8x2x4 is inside 8x4x4) |
| `EUGENE16H` (precomposed + `HANJA.FNT`) | 419,496 | 8,317 | + 4,888 Hanja, 891 symbols, 93 jamo (`map` 5,874 glyphs, 5,872 inked) |
| `EUGENE16JH` (jamo set + `HANJA.FNT`) | 310,744 | 6,269 | all 11,172 syllables exact |

![EUGENE16JH: 가 한 글 뷁 똠방각하 ABC 123 / 大韓民國 漢字 ①②③ ㉠㉡ ←→](../images/recipes/hangul-drivers/eugene16-line.png)

<a id="hyundai-super-pc-hecon-sys"></a>

## 2. Hyundai Super-PC Hangul device driver 2.00 (HECON.SYS)

**Identification.** A DOS device driver (header `CON`): "HYUNDAI SUPER-PC HANGUL DEVICE DRIVER 2.00", "Copyright:
Hyundai Electronics Industries Co.,Ltd. 1989" ("현대전자 SUPER-PC 한글 DEVICE DRIVER 2.00"), "Programmed by Han, Yong
Hee"; it reads `UDCCON.SYS` (user-defined characters) and warns to run "MODE CO80" before colour software in mono mode.
The Hyundai Super-16 line were Korean XT/AT compatibles of 1988 onwards
([Super-16TE, tietokonemuseo](https://www.tietokonemuseo.net/?p=8489)); a 1994 article recounts that ten PC makers,
Hyundai among them, agreed a Hangul BIOS standard in 1989 ([etnews](https://m.etnews.com/199408260005)). No source
names this driver or the Super-PC's Hangul display hardware: unverified.

**No font inside.** `binscan.py sets` (8x4x4, 8x2x1, 8x2x4, 10x2x4, 6x2x1), `ascii` (heights 16, 14, 8) and `runs`
(16x16, 8x16) find nothing, and strips of the whole file show code and tables only (the entropy is 5.8-7.2 throughout).
The code draws through the hardware: it uses the MDA/Hercules ports 0x3B8 (mode), 0x3BA (status) and a port 0x3BD,
and two routines read and write glyphs in segment A000: at 0x53c8 it reads a glyph row by row (each `out 0x3bd` selects
a row, then a byte is read at A000:code), at 0x5470 it writes 32 bytes for the user-defined codes (lead C9 and FE)
from `UDCCON.SYS`. The Hangul font is therefore in the display adapter's character generator (ROM, with RAM for the
user-defined characters), not in this file. Ports 0x3E0-0x3EE are the real-time clock ("Invalid RTC date").

**Missing.** The font ROM of the Hyundai Super-PC Hangul display adapter, and `UDCCON.SYS`. The 86Box ROM set has the
Hyundai Super-16T machine BIOS without a Hangul font ([Korean VGA font ROMs](rom-86box.md#korean-vga-font-roms-86box)).
Nothing to convert.

<a id="daewoo-hecon-4"></a>

## 3. Daewoo HECON 4.00 (HECON.EXE, EH24.SYS, HJ24.SYS)

**Identification.** `HECON.EXE` (MZ, 83,040 bytes, internal name "DaewooHbios"): "Hangeul/Hanja BIOS v4.00.17,
Copyright (C) 1991 DAEWOO TELECOM", version "DAEWOO 4.00.17", "KS C 5842-1993"; it opens `EXTCON.SYS`, `UDCCON.SYS`,
`HMYUNGJO.SYS`, `HGOTHIC.SYS`, `EH24.SYS` and `HJ24.SYS`. Daewoo Telecom (대우통신) made the Daewoo PCs; it signed the
1994 extended Hangul BIOS standard ([etnews](https://m.etnews.com/199408260005)). No source describes HECON itself:
unverified beyond the strings.

**The program.** The MZ header is 512 bytes (file offset = image offset + 0x200). Its installer links a chain of 7 video
modules (image 0x10470-0x13dd0; they read a Daewoo font ROM through ports 0x258 / 0x658, not a font in this file) and,
at file 0xe0d0, the "HanGeul font generator module for DAEWOO HECON v1.00, (C) 1991 DAEWOO TELECOM" (0x2592 bytes:
`u16 size, u16 0x10`, version 01 00 00, entry 0x98, row A4 table 0x19d2). The generator takes initial 0..18, vowel
0..20, final 0..27 and ORs row-cropped pieces into a cleared 16x16 cell:

- records of 4 bytes (`u8` y byte offset = 2 a row, `u8` rows, `u16` module offset) at module 0x198a (10 initial sets),
  0x19b2 (4 medial) and 0x19c2 (4 final);
- initial set = table 0x6e by vowel (+5 with a final): without a final the classes of item 1, with one the same five
  classes (item 1 merges them into three); medial set = ㄱ/ㅋ or not, with or without a final; final set = table 0x83
  by vowel (as item 1);
- sets (file offset / rows / from row): I0 0xe248 10/2, I1 0xe3c4 8/2, I2 0xe4f4 7/1, I3 0xe5fe 8/2, I4 0xe72e 8/1,
  I5 0xe85e 8/2, I6 0xe98e 7/1, I7 0xea98 7/1, I8 0xeba2 6/1, I9 0xec86 6/1; M0 0xed6a, M1 0xefb6 14/1; M2 0xf202, M3
  0xf3a6 10/1; F0-F3 0xf54a, 0xf68e, 0xf7d2, 0xf916 6/9. 382 pieces; the set sizes fill the space between the records
  exactly.

Also inside: row A4 (94 glyphs of 16x16, A4D4 blank) at file 0xfaa2, a missing-glyph box at 0x9ac0 and row A6 (68
box-drawing glyphs) at 0x9ae0. No English font: HECON takes the VGA BIOS's 8x16 font (INT 10h AX=1130h BH=6) and loads
29 glyphs of its own (464 bytes at file 0x77b8) into text codes 0x00-0x1C. The 16x16 "runs" at 0xaddf and 0xadfa
are tables.

![The 18 row-cropped piece sets of HECON.EXE, each drawn at its row](../images/recipes/hangul-drivers/hecon-pieces.png)

`EH24.SYS` (no header): 256 English glyphs of 16x24 (48 B, ink in the left 12 columns, CP437 with ₩ at 0x5C) to
0x3000, then 541 glyphs of 24x24 (72 B): 2 medial sets of 21 (0, 21), 4 final sets of 27 (42 + 27k), 12 initial sets
of 19 (150 + 19k), row A4 (378-471, A4D4 blank), a box (472) and row A6 (473-540). Its rule is `HECON.EXE`'s 24-dot
routine (image 0x9404): medial set = has a final; final set and initial set by vowel from two 21-byte tables that follow
the set bases `00 1B 36 51 00 13 26 39 4C 5F` (file 0x96d8); initial +6 with a final. `HJ24.SYS` (no header): 5,781
glyphs of 24x24: glyph 0 the box, 1-892 the KS C 5601-1987 symbols of rows A1-AC in code order without row A4 (row
A2 to A2E5), 893-5780 the 4,888 Hanja CAA1-FDFE (大 D3DE is glyph 1800).

![The 24-dot pieces of EH24.SYS](../images/recipes/hangul-drivers/eh24-pieces.png)

**Missing.** `HMYUNGJO.SYS` and `HGOTHIC.SYS`: the loader reads 16 bytes and requires word 0 = the file length (under
64 KB) and copies header bytes 4-6 into the version text, the header of the built-in generator module: replacement
Myeongjo and Gothic generator modules (code and pieces), inferred. `UDCCON.SYS` must be 7,568 or 21,104 bytes, read from
offset 0x610: 188 user-defined characters at 16x16, plus 24x24 in the larger file (inferred). `EXTCON.SYS` is read
from offset 0x10, layout unknown. What "KS C 5842-1993" refers to in the program is not resolved.

**Convert.** `atikorvga.bin` (the ATI Korean VGA BIOS of the 86Box set, English at 0x4d59) stands in for "the VGA BIOS
font" HECON uses.

    python3 -I tools/hangulbios.py hecon16 HECON.EXE -o $OUT/hecon16.json
    python3 -I tools/rawcarve.py compose HECON.EXE --spec $OUT/hecon16.json -o $OUT/hecon16-ks.bdf
    python3 -I tools/rawcarve.py bdf atikorvga.bin --offset 0x4d59 --glyph 8x16 --chars ascii -o $OUT/vga-ascii.bdf
    python3 -I tools/rawcarve.py eng atikorvga.bin --offset 0x4d59 -o $OUT/vga-eng.raw
    python3 -I tools/hangulbios.py ksrows --rows A4 -o $OUT/a4.map
    python3 -I tools/hangulbios.py ksrows --rows A6 -o $OUT/a6.map
    python3 -I tools/rawcarve.py bdf HECON.EXE --offset 0xfaa2 --glyph 16x16 --chars map --map $OUT/a4.map -o $OUT/hecon16-a4.bdf
    python3 -I tools/rawcarve.py bdf HECON.EXE --offset 0x9ae0 --glyph 16x16 --chars map --map $OUT/a6.map -o $OUT/hecon16-a6.bdf
    python3 tools/bdfface.py --hangul $OUT/hecon16-ks.bdf --ascii $OUT/vga-ascii.bdf --cell 16x16 --chars-from $OUT/ks.txt -o $OUT/HECON16.SVF
    python3 tools/bdfface.py --hangul $OUT/hecon16-ks.bdf $OUT/hecon16-a4.bdf $OUT/hecon16-a6.bdf --ascii $OUT/vga-ascii.bdf \
        --cell 16x16 --chars-from $OUT/ksall.txt --symbols -o $OUT/HECON16S.SVF
    python3 tools/jamoset.py --layout spec --spec $OUT/hecon16.json HECON.EXE --eng $OUT/vga-eng.raw --check -o $OUT/HECON16J.SVF
    python3 tools/jamoset.py --layout spec --spec $OUT/hecon16.json HECON.EXE --eng $OUT/vga-eng.raw \
        --base $OUT/HECON16S.SVF --check -o $OUT/HECON16JS.SVF

    python3 -I tools/hangulbios.py hecon24 HECON.EXE EH24.SYS -o $OUT/eh24.json
    python3 -I tools/rawcarve.py compose EH24.SYS --spec $OUT/eh24.json -o $OUT/eh24-ks.bdf
    python3 -I tools/rawcarve.py bdf EH24.SYS --offset 0 --glyph 12x24 --stride 48 --chars ascii -o $OUT/eh24-ascii.bdf
    python3 -I tools/rawcarve.py cut EH24.SYS --offset 0 --length 12288 -o $OUT/eh24-eng.raw
    python3 -I tools/rawcarve.py bdf EH24.SYS --offset $((0x3000 + 378 * 72)) --glyph 24x24 --chars map --map $OUT/a4.map -o $OUT/eh24-a4.bdf
    python3 -I tools/hangulbios.py hj24 HJ24.SYS -o $OUT/hj24.map
    python3 -I tools/rawcarve.py bdf HJ24.SYS --offset 0 --glyph 24x24 --chars map --map $OUT/hj24.map -o $OUT/hj24.bdf
    python3 tools/bdfface.py --hangul $OUT/eh24-ks.bdf --ascii $OUT/eh24-ascii.bdf --cell 24x24 --chars-from $OUT/ks.txt -o $OUT/HECON24.SVF
    python3 tools/bdfface.py --hangul $OUT/eh24-ks.bdf $OUT/eh24-a4.bdf $OUT/hj24.bdf --ascii $OUT/eh24-ascii.bdf \
        --cell 24x24 --chars-from $OUT/ksall.txt --symbols -o $OUT/HECON24H.SVF
    python3 tools/jamoset.py --layout spec --spec $OUT/eh24.json EH24.SYS --eng $OUT/eh24-eng.raw --check -o $OUT/HECON24J.SVF
    python3 tools/jamoset.py --layout spec --spec $OUT/eh24.json EH24.SYS --eng $OUT/eh24-eng.raw \
        --base $OUT/HECON24H.SVF --check -o $OUT/HECON24JH.SVF

| Face | Bytes | Glyphs | Notes |
|---|---:|---:|---|
| `HECON16J` (jamo set, the driver's rule) | 16,868 | 477 | 382 pieces (10/4/4 sets, 2x2 classes); all 11,172 exact; ink 515 |
| `HECON16` (precomposed) | 122,968 | 2,447 | `width=144 ascent=14 descent=2`, ink 515 |
| `HECON16S` / `HECON16JS` (+ rows A4, A6) | 129,620 / 23,596 | 2,608 / 640 | 93 jamo, 68 box drawing; the jamo set all 11,172 exact |
| 8x4x4 fit of `HECON16` | 16,592 | 441 | IoU 0.991 (p5 0.966), 2,198 of 2,350 exact |
| adaptive fit of `HECON16` | 35,780 | 742 | 15/12/4 sets, IoU 1.000, all 2,350 exact |
| `HECON24J` (24-dot jamo set) | 23,172 | 473 | 378 pieces (12/2/4 sets); all 11,172 exact; `width=216 ascent=21 descent=3`, ink 859 |
| `HECON24` (24-dot precomposed) | 218,648 | 2,447 | ink 859 |
| `HECON24H` / `HECON24JH` (+ `HJ24.SYS`, row A4) | 740,440 / 545,064 | 8,317 / 6,345 | 4,888 Hanja, 891 symbols (€ and ® absent), 93 jamo |

![HECON16JS: 가 한 글 뷁 똠방각하 ABC 123 / ㄱㄴㄷ ㆆㅿㆁ ─┼┐](../images/recipes/hangul-drivers/hecon16-line.png)

![HECON24JH: 가 한 글 뷁 똠방각하 ABC 123 / 大韓民國 漢字 ①②③ ㉠㉡ ←→](../images/recipes/hangul-drivers/hecon24-line.png)

<a id="samsung-svb-6120a"></a>

## 4. Samsung SVB-6120A VGA (KVGACON.COM, KVGACON.SYS)

**Identification.** `KVGACON.COM` and `KVGACON.SYS` (1996-04-08; a TSR and a device-driver build of the same code):
"KS 완성형 한글/한자 VGA(SVB-6120A) BIOS Rev 2.00 Aug. 06, 1993, (C)Copyright SAMSUNG Electronics Co.,Ltd.". The
SVB-6120A is the Korean ATI 28800 VGA of the Samsung SPC-4620P and SPC-6033P PCs: 86Box emulates both as "ATI Korean
VGA On-Board" and loads the card's font ROM `svb6120a_font.rom`
([86Box `vid_ati28800.c`](https://raw.githubusercontent.com/86Box/86Box/master/src/video/vid_ati28800.c)). The 86Box
ROM set holds that ROM for both machines (one blob) and the SPC-4620P BIOS, whose first 32 KB is the on-board VGA
BIOS: "SVB-6120A ROM BIOS VER 1.02, (C) 1988-91, SAMSUNG Electronics" (an earlier revision than the 2.00 the driver
names).

**No font inside.** `binscan.py sets`, `ascii` and `runs` find nothing (the 16x16 run at 0x66c4 is tables). The driver
programs the ATI extended registers (port 0x1CE) and reads glyphs from the card: at 0x585c it writes the code through
port 0x3DD and reads 2 x 16 bytes from port 0x3DE, the two 8-pixel strips of the ROM's layout. It loads user-defined
characters from `UDCCON.SYS` (not uploaded).

**The font ROM.** Downloaded from the 86Box ROM set (commit 1ac40f2) like the other Korean VGA ROMs:

| File | Bytes | SHA-256 |
|---|---:|---|
| `machines/spc4620p/svb6120a_font.rom` (also `machines/spc6033p/`) | 524,288 | `d2e431f2da919c9d58e631af194bbf43238733e2c2a104ee36d701c536166137` |
| `machines/spc4620p/31005h.u8` | 65,536 | `c44e04537c6455870bde00920cecb33073d91bc9ff02ad59f353099d82d648d6` |
| `machines/spc4620p/31005h.u10` | 65,536 | `0c1857698a07229c092554a765a79648c9c7aeff53ce5d8c08f50722a8007fb4` |

It is the same 128 x 128 grid of two 8-pixel strips as the ATI 28800 ROM ([Korean VGA font ROMs](rom-86box.md#korean-vga-font-roms-86box)),
but another design: none of the 2,350 syllable slots or 4,888 Hanja slots equals `ati_ksc5601.rom`'s.

    python3 -I tools/rawcarve.py region 31005h.u8,31005h.u10 -o $OUT/spc4620p.bin      # even/odd bytes; VGA BIOS in the first 32 KB
    python3 -I tools/binscan.py ascii $OUT/spc4620p.bin                                  # offset 0x4c6f, edge 0
    python3 -I tools/rawcarve.py bdf $OUT/spc4620p.bin --offset 0x4c6f --glyph 8x16 --chars ascii --ascent 12 -o $OUT/svb-ascii.bdf
    python3 -I tools/rawcarve.py bdf svb6120a_font.rom --glyph 16x16 --order strips --chars ks-hangul --grid 0x80,0x80,128 --ascent 12 -o $OUT/svb-hangul.bdf
    python3 -I tools/rawcarve.py bdf svb6120a_font.rom --glyph 16x16 --order strips --chars ks-all --grid 0x80,0x80,128 --ascent 12 -o $OUT/svb-all.bdf
    python3 tools/bdfface.py --hangul $OUT/svb-hangul.bdf --ascii $OUT/svb-ascii.bdf --cell 16x16 --chars-from $OUT/ks.txt -o $OUT/SVB16.SVF
    python3 tools/bdfface.py --hangul $OUT/svb-all.bdf --ascii $OUT/svb-ascii.bdf --cell 16x16 --chars-from $OUT/ksall.txt --symbols -o $OUT/SVB16H.SVF
    python3 tools/jamoset.py --layout 844 --from-svf $OUT/SVB16.SVF --mask-font none --check -o $OUT/SVB16J.SVF
    python3 tools/jamoset.py --layout adaptive --from-svf $OUT/SVB16.SVF --mask-font none --check -o $OUT/SVB16JA.SVF

| Face | Bytes | Glyphs | Notes |
|---|---:|---:|---|
| `SVB16` (precomposed) | 124,772 | 2,447 | `width=144 ascent=12 descent=4`, ink 503 |
| `SVB16H` (+ symbols, jamo, Hanja) | 421,724 | 8,319 | 4,888 Hanja, 986 symbols and jamo |
| `SVB16J` (8x4x4 fit) | 18,480 | 441 | IoU 0.884 (p5 0.679), 279 of 2,350 exact; ink 495 |
| `SVB16JA` (adaptive fit) | 62,296 | 1,407 | 32/18/12 sets, IoU 0.979, 1,541 exact; ink 499 |

A precomposed ROM fits a jamo set only roughly (as the other Korean VGA ROMs do): use `SVB16` / `SVB16H`.

![SVB16H: 가 한 글 방각하 ABC 123 / 大韓民國 漢字 ①②③ ㉠㉡ ←→ (똠 is not in KS X 1001)](../images/recipes/hangul-drivers/svb16-line.png)

<a id="hangul-drivers-checks"></a>

## Checks and open questions

Every face above passes `svf2to3.py --check` (the same bytes back); `fontmetrics.py` flags only the drawn U+2026 of
the faces without symbols (one pixel past the advance), as on every `bdfface.py` face. The two items without a font in
the driver need the display hardware's font: the Hyundai Super-PC adapter ROM is not known to be dumped anywhere; the
SVB-6120A ROM is the 86Box one. Open: the maker of the Eugene driver and what `HANGUL.FNT` libraries shipped with it;
the contents of HECON's `HMYUNGJO.SYS`, `HGOTHIC.SYS` and `EXTCON.SYS`; the Daewoo font ROM read by HECON's hardware
modules.

[Recipes index](../recipes.md) · [Tool reference](../tools.md)
