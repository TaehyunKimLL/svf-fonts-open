**English** | [한국어](omni-blackbox.ko.md)

# Recipes: OMNI BLACKBOX Plus (a Hangul font card and its BIOS disk)

The OMNI BLACKBOX Plus BIOS 3.01 disk (다우기술, 1992-12): what is on it, why its Hangul, Hanja and English fonts are not
(they live in the ROM of the BLACKBOX Plus font card), the card's ROM map and Hangul composition rule as the drivers read
them, the commands that turn a dump of that ROM into faces, and the one font the disk does hold (a Lotus 1-2-3 graph
font).

**Before you start.** Commands run from the project root with `$OUT` set as in the [index](../recipes.md); every face
ends with the checks of [Checking a face](../recipes.md#checking-a-face). The disk's programs are proprietary and
supplied separately; they are read as bytes only (`python3 -I`, `objdump`), never run. The method is the one of
[Fonts inside programs and drivers](programs-and-drivers.md), which also writes `$OUT/ks.txt`.

Up: [Recipes index](../recipes.md) · Related: [Fonts inside programs and drivers](programs-and-drivers.md),
[Korean VGA font ROMs (86Box)](rom-86box.md), [DOS-era raw fonts](dos-fonts.md), [Tool reference](../tools.md).

<a id="omni-blackbox-plus-bios-301"></a>

## OMNI BLACKBOX Plus BIOS 3.01

<a id="omni-blackbox-the-product"></a>

### The product

BLACKBOX was a Hangul card of the early 1990s: a 1996 etnews column on the Hangul BIOS names 옴니테크's 「블랙박스」
among the popular Hangul cards of the 386 era, beside Samsung's 마이한글, 한메소프트's 한메한글 and 태백무른모's 태백한글
(etnews, "[용어로 보는 컴퓨터 역사 31] 한글 바이오스", 1996-11-23, https://m.etnews.com/199611230037). The disk itself
says what the "Plus" is: a font card plus a software BIOS. `BBPVGA.COM` prints "BLACKBOX Plus FONT_CARD cannot be found",
"Your BLACKBOX FONT_CARD is old version. Please exchange this card for BLACKBOX Plus FONT_CARD" and "BLACKBOX Plus VGA
HANGUL/HANJA EXTENDED BIOS Version 3.01, Copyright (C) 1991, 1992. Daou Tech Inc.", and the README (CP949, `iconv -f
cp949`) lists 9 English and 5 Hangul typefaces, KS 완성형 Hangul and Hanja to the 행정전산망 / 교육전산망 specs, KSSM 8-bit
조합형 and 7-bit 완성형, printers and a pop-up menu. The card carries no display hardware of its own: the drivers draw
through the VGA (`BBPVGA`) or Hercules (`BBPHER`) adapter already in the machine and read every glyph from the card.

Not verified: how 옴니테크 (the etnews maker) and 다우기술 (the copyright holder of the BIOS; the volume label is
`DAOUTECH`) shared the product, and whether "OMNI" links it to the 큐닉스 (Qnix) 옴니 line of Hangul cards named in an
Economy21 retrospective (2000-08-02, http://www.economy21.co.kr/news/articleView.html?idxno=1247; not read here: the
site's certificate had expired). Daou's own timeline lists "1991.01 Developed Korea VGA Board"
(https://en.wikipedia.org/wiki/Daou_Technology_Inc.), which does not name BLACKBOX. The README's `/U` paragraph says
`IPVGA.COM` where it means `BBPVGA.COM`, a trace of another product name.

<a id="omni-blackbox-the-disk"></a>

### The disk

`BLACKBOX.IMG` (368,640 bytes, sha256 `4ade99a8...8352b`) is a 360 KB FAT12 floppy formatted by PC Tools, volume label
`DAOUTECH`, nine files and no deleted entries (the 5 free clusters are blank):

| File | Bytes | sha256 (first 8) | What it is | Fonts |
|---|---:|---|---|---|
| `BBPVGA.COM` | 59,284 | `70c75fcb` | VGA Hangul/Hanja BIOS TSR, 3.01 (1992-12-07) | none: two 16x16 glyphs (below) |
| `BBPVGA.SYS` | 59,092 | `6f8a3681` | the same as a `CONFIG.SYS` driver | the same two glyphs |
| `BBPHER.COM` | 53,988 | `5c035a93` | Hercules Hangul/Hanja BIOS TSR | the same two glyphs |
| `BBPHER.SYS` | 53,812 | `17638db0` | the same as a driver | the same two glyphs |
| `BBPSETUP.EXE` | 57,460 | `eed1fc32` | setup program (Borland C++ 1991), writes `C:\BBPSETUP.CNF` | none |
| `123VGA.SET` | 33,206 | `5b661d31` | Lotus 1-2-3 R2 driver set, Hangul (`HTEXT` "Hangul Text Display (MONO/VGA 80x25)", `HEPSON`, `HXLAT`, `HKEYCTRL`, graph drivers) | a 5x7 graph font in 8x9 cells |
| `123MONO.SET` | 32,053 | `2daa2afe` | the same for monochrome ("Hangul Graph Display (640 x 400)") | the same graph font |
| `README.TXT` | 4,651 | `bffd1427` | version 3.01 notes (CP949) | |

<a id="omni-blackbox-where-the-fonts-are"></a>

### Where the fonts are: the card

A 59 KB TSR cannot hold 2,350 16x16 syllables (75,200 bytes), let alone five typefaces and 4,888 Hanja, and these do
not: every search comes back empty.

    python3 -I tools/binscan.py info BBPVGA.COM --block 4096    # 1.3-5.4 bits a byte up to 0x5000, then 6.3-7.0
    python3 -I tools/binscan.py sets BBPVGA.COM                 # none (no 8x4x4 font)
    python3 -I tools/binscan.py ascii BBPVGA.COM                 # none (also --height 14 and 8)
    python3 -I tools/binscan.py runs BBPVGA.COM --glyph 16x16   # 0x2476 (253) and 0x540c (43): tables, not glyphs

The 6-7 bits from 0x5000 to the end are code, not packed data: `objdump -D -b binary -m i8086 --adjust-vma=0x100
BBPVGA.COM` decodes them as subroutines (few invalid opcodes, hundreds of `call` / `ret` a 4 KB block), and the entry
point `call 0x9827` is there. Below 0x5000 lie tables: the Hanja reading lists (the syllables 가 각 간 ... and their
Hanja in KS order), the KS symbol table of the pop-up, menu text and a blank 4,096-byte buffer at file 0x26d (address
0x36d) into which the TSR copies the English 8x16 font from the card. `BBPHER.COM` and the `.SYS` files have the same
layout; `BBPSETUP.EXE` has no glyph data. The fonts are in the ROM of the BLACKBOX Plus font card, which is not on the
disk: without a dump of that ROM no Hangul, Hanja or English face of the product can be built.

The two 16x16 glyphs the drivers do carry are fixes drawn instead of the card's: KS A6D5 `┵` at file 0x126e and DCDC
`複` at 0x128e (`binscan.py render BBPVGA.COM --offset 0x126e --glyph 16x16 --count 2`). The 16 bytes at 0x144c are the
card probe's signature (below): the lower half of record 1, ㄲ.

![The two glyphs inside BBPVGA.COM and the probe signature: ┵ (A6D5), 複 (DCDC), and the lower half of ㄲ](../images/recipes/omni-blackbox/bbpvga-glyphs.png)

<a id="omni-blackbox-the-card-rom-map"></a>

### The card and its ROM map

Read from the disassembly of `BBPVGA.COM` (addresses are memory addresses: file offset = address - 0x100); the same
tables sit in all four drivers (`BBPHER.COM` keeps the port in `cs:0x382` instead of `cs:0x361`).

- Probe (0x8270): for each I/O base 0x256, 0x266, 0x286, 0x296 it writes the word 1 to the base and compares the 16
  bytes read from base + 0x4000, base + 0x4400, ... base + 0x7c00 with the signature at 0x154c. An old BLACKBOX card is
  found instead through port 0x257 (write 0x20) and the same 16 bytes at memory D000:0030.
- Read (0xd94b): a glyph is a 32-byte record. The driver writes the record number (16 bits) to the base port and reads
  byte k of the record from port base + k x 0x400 (k = 0..31). The card thus decodes the I/O address lines above A9 as the
  byte number; a 16-bit record number allows 2 MB.
- A dump in record order (record r at file offset r x 32) is what the commands below read. Read on real hardware: for r
  = 0 .. 0x3fff, write r to the base port and read the 32 ports (the highest record the drivers use is about 0x3a28, so
  16,384 records = 524,288 bytes, a 4 Mbit ROM, is the likely size; not verified).

| Records | What (from the routine that reads them) |
|---|---|
| t x 0x400 + 0x000 .. 0x032 | Hangul typeface t (0..4): the 51 compatibility jamo ㄱ .. ㅣ (KS A4A1 .. A4D3), whole 16x16 glyphs |
| t x 0x400 + 0x05e .. 0x37b | initial + medial glyphs: 0x5e + L x 42 + V x 2 (no final, 16 rows), + 1 (with a final, rows 0..9 used) |
| t x 0x400 + 0x37c .. 0x3e7 | finals: 0x37c + (T - 1) x 4 + c, rows 9..15 (bytes 18..31) used; c = vowel class below |
| 0x1400 + e x 0x80 (e = 0..5), 0x1800 + (e - 6) x 0x80 (e = 6..8) | English typeface e: 256 glyphs of 8x16 (4,096 bytes, two glyphs a record) |
| 0x1980 + (lead - 0xA1) x 94 + (trail - 0xA1) | KS symbol rows A1, A2 |
| 0x1c00 + (lead - 0xA3) x 94 + (trail - 0xA1) | KS symbol rows A3 .. AC |
| 0x2000 + (r div 10) x 0x400 + (r mod 10) x 94 + (trail - 0xA1), r = lead - 0xCA | Hanja rows CA .. FD (4,888), ten rows a 1,024-record block |
| 0x3800 .. | two bytes per KS X 1001 code (row x 94 + column): a code table of the printer and conversion routines |

L, V, T are the Unicode jamo numbers (L 0..18, V 0..20 in ㅏ .. ㅣ order, T 1..27). The Hangul typeface number t follows
the menu order of the driver's strings, 명조체, 고딕체, 가는체, 샘물체, 명샘물체 (t = 0..4; the order is the strings', not
checked against a card). Each typeface spans records 0x000 .. 0x3e7 of its 1,024 (32 KB), 957 of them read (51 + 798 +
108); records 0x033 .. 0x05d are not read by the Hangul routine.

<a id="omni-blackbox-composition-rule"></a>

### The Hangul composition rule

The Hangul routine (0xd76b) takes a 조합형 code (a 완성형 code is converted first) and builds one 16x16 cell:

- no final: the whole initial + medial record 0x5e + L x 42 + V x 2;
- with a final: bytes 0..17 (rows 0..8) of record 0x5f + L x 42 + V x 2, its bytes 18..19 (row 9) ORed over the final,
  and bytes 18..31 (rows 9..15) of the final record 0x37c + (T - 1) x 4 + c, where c is the medial's class: 0 for ㅏ ㅑ
  ㅘ, 1 for ㅓ ㅕ ㅚ ㅝ ㅟ ㅢ ㅣ, 2 for ㅐ ㅒ ㅔ ㅖ ㅙ ㅞ, 3 for ㅗ ㅛ ㅜ ㅠ ㅡ (tables at 0xd756, 0xd759, 0xd760, 0xd766).

So the card stores 798 initial + medial glyphs (19 x 21, without and with a final) and 108 finals (27 x 4 classes):
every syllable without a final is a glyph of its own, and a syllable with a final is two. That is a
`rawcarve.py compose` spec with one "initial" set per vowel and an empty medial; this writes it for typeface `T`:

    python3 - 0 > $OUT/bb0.json <<'EOF'
    import json, sys
    t = int(sys.argv[1]); B = t * 0x400 * 32
    CLS = [0, 2, 0, 2, 1, 2, 1, 2, 3, 0, 2, 1, 3, 3, 1, 2, 1, 3, 3, 1, 1]       # the final's class by V
    sets = {"none": {"offset": 0, "stride": 1, "width": 1, "height": 1, "x": 16}}  # outside the cell: draws nothing
    for v in range(21):
        sets[f"cv{v}"] = {"offset": B + (0x5e + 2 * v) * 32, "stride": 42 * 32}
        sets[f"cv{v}f"] = {"offset": B + (0x5f + 2 * v) * 32, "stride": 42 * 32, "height": 10}
    for c in range(4):
        sets[f"t{c}"] = {"offset": B + (0x37c + c) * 32 + 18, "stride": 128, "y": 9, "height": 7}
    print(json.dumps({"cell": [16, 16], "sets": sets,
        "initial": {"nofinal": [f"cv{v}" for v in range(21)], "final": [f"cv{v}f" for v in range(21)], "novowel": "cv20"},
        "medial": {"nofinal": [["none", 0]] * 21, "final": [["none", 0]] * 21},
        "final": {"by_vowel": [f"t{CLS[v]}" for v in range(21)]}}))
    EOF

<a id="omni-blackbox-converting-a-card-dump"></a>

### Converting a card dump

With a dump `BLACKBOX.ROM` (record order, as above), typeface 0 and English typeface 0:

    python3 -I tools/rawcarve.py eng BLACKBOX.ROM --offset $((0x1400 * 32)) -o $OUT/bbeng0.raw
    python3 -I tools/rawcarve.py bdf BLACKBOX.ROM --offset $((0x1400 * 32)) --glyph 8x16 --chars ascii -o $OUT/bbeng0.bdf
    python3 -I tools/rawcarve.py compose BLACKBOX.ROM --spec $OUT/bb0.json -o $OUT/bb0.bdf
    python3 tools/bdfface.py --hangul $OUT/bb0.bdf --ascii $OUT/bbeng0.bdf --cell 16x16 --chars-from $OUT/ks.txt -o $OUT/BB0.SVF
    python3 tools/jamoset.py --layout spec --spec $OUT/bb0.json BLACKBOX.ROM --jset-big --eng $OUT/bbeng0.raw --check -o $OUT/BB0J.SVF

English typeface e is at record 0x1400 + e x 0x80 (e = 0..5) or 0x1800 + (e - 6) x 0x80 (e = 6..8); Hangul typeface t
at `python3 - t`. `--syllables all` on the `compose` line writes all 11,172 syllables. The jamo set is exact (the
spec's own rule) but needs `--jset-big`: 42 initial sets are more than the 32 of a plain JSET. The KS symbols and the
Hanja, stored in rows of 94 with gaps, go through one table in KS order (rows A1 .. FD, the Hangul rows left blank),
then `rawcarve.py bdf --grid` and `mkfont.py`:

    ROM=BLACKBOX.ROM
    dd if=$ROM of=$OUT/bbks.bin bs=32 skip=$((0x1980)) count=188 status=none
    dd if=$ROM bs=32 skip=$((0x1c00)) count=940 status=none >> $OUT/bbks.bin
    dd if=/dev/zero bs=32 count=$((29 * 94)) status=none >> $OUT/bbks.bin
    for k in 0 1 2 3 4 5; do n=940; [ $k = 5 ] && n=188
        dd if=$ROM bs=32 skip=$((0x2000 + k * 0x400)) count=$n status=none >> $OUT/bbks.bin; done
    python3 -I tools/rawcarve.py bdf $OUT/bbks.bin --glyph 16x16 --chars ks-all --grid 0xA1,0xA1,94 -o $OUT/bbks.bdf
    python3 -c "import sys; open(sys.argv[2], 'w', encoding='utf-8').write(''.join(chr(int(l.split()[1])) for l in open(sys.argv[1]) if l.startswith('ENCODING') and int(l.split()[1]) != 0xAD))" $OUT/bbks.bdf $OUT/bbks.txt
    python3 tools/mkfont.py $OUT/bbks.bdf $OUT/BBKS16.SVF --size 16 --bpp 1 --unicode file:$OUT/bbks.txt --only-listed

`bbks.bin` is 279,744 bytes (93 rows of 94 records); U+00AD (A1A9) is left out of the list as in
[OS/2 Korean fonts](os2.md#os2-korean-fonts-완성형-to-a-precomposed-face-and-a-jamo-set). Chain `BBKS16.SVF` before or
after `BB0.SVF` for the symbols and Hanja.

No dump was at hand: these commands were run on a synthetic 524,288-byte ROM of random bytes (2026-11-29). There
`rawcarve.py compose --syllables all` agreed with an independent re-implementation of the driver's record arithmetic on
all 11,172 syllables, `jamoset.py --layout spec --jset-big --check` printed `all 11172 syllables identical to rawcarve.py
compose` (907 pieces: 798 + 108 + the empty medial, 42/2/4 sets), and the table step gave 5,875 glyphs (987 symbols +
4,888 Hanja). Sizes and ink of the real typefaces are not known until a dump exists.

<a id="omni-blackbox-the-lotus-graph-font"></a>

### The font on the disk: the Lotus 1-2-3 graph font

`123VGA.SET` and `123MONO.SET` are Lotus 1-2-3 Release 2 driver sets (the files 1-2-3's Install writes) with Hangul
drivers in them. Their graph display driver holds a 256-glyph font, 5x7 in an 8x9 cell (two descender rows), the
upper half in the Lotus International Character Set: at 0x53d0 in `123VGA.SET` and 0x28ba in `123MONO.SET`
(the same 2,304 bytes). `binscan.py runs --glyph 8x16` finds it one row off (0x55bb); a row of 9 bytes from 0x53cf
reads every descender into the next glyph's first row, so the offset is 0x53d0. The ASCII half as a face:

    python3 -I tools/rawcarve.py bdf 123VGA.SET --offset 0x53d0 --glyph 8x9 --chars ascii --ascent 7 -o $OUT/lotus.bdf
    python3 -c "print(''.join(chr(c) for c in range(0x20, 0x7f)))" > $OUT/ascii.txt
    python3 tools/mkfont.py $OUT/lotus.bdf $OUT/LOTUS9.SVF --size 9 --width 8 --bpp 1 --unicode file:$OUT/ascii.txt --only-listed

`2,704 bytes`, 95 glyphs, `svfline.py measure "ABC 123"` `width=56 ascent=7 descent=2`, ink 87 (`line 200 17 0 9`),
every glyph inside its advance, `svf2to3.py --check` equal. This is Lotus's font, not one of the card's nine English
typefaces.

![The Lotus 1-2-3 graph font of 123VGA.SET (8x9 cells), drawn from LOTUS9.SVF](../images/recipes/omni-blackbox/lotus-graph-8x9.png)

<a id="omni-blackbox-open-questions"></a>

### Open questions

- A dump of the BLACKBOX Plus font card ROM (its size, and whether it matches the map above) is needed for every
  Hangul, Hanja and English face; the map is read from the drivers' code only.
- The typeface numbering (명조 0 .. 명샘물 4) and the nine English typeface names are not confirmed. `BBPSETUP.EXE`
  holds three five-name lists, one with 필기체 in place of 가는체; whether that is a printer (24x24, offered in the
  setup's printer menu) typeface set is unknown, and no 24x24 data was found on the disk.
- Records 0x033 .. 0x05d (43) and 0x3e8 .. 0x3ff (24) of each typeface, and the 0x3800 table, are not interpreted.
- The maker relationship (옴니테크, 다우기술, 큐닉스 옴니) needs a period source (a manual, an advertisement).

[Recipes index](../recipes.md) · [Tool reference](../tools.md)
