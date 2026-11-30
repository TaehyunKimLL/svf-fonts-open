**English** | [한국어](extraction.ko.md)

# Finding and cutting fonts out of binaries and ROMs

Up: [Tools index](../tools.md) · Previous: [Inspection, documentation figures, build and web tools](inspection-and-build.md) · Next: [Legacy format readers (Mac and HWP)](legacy-readers.md)

Numbered references (1–12) are listed in [References](../tools.md#11-references).

## 7. Finding and cutting fonts out of files

The worked examples are in [recipes/programs-and-drivers.md](../recipes/programs-and-drivers.md#finding-a-font-inside-a-program-or-data-file-with-claude) (a
DOS TSR, a DOS driver), [recipes/rom-86box.md](../recipes/rom-86box.md#korean-vga-font-roms-86box) (Korean VGA font ROMs), [recipes/hangul-drivers.md](../recipes/hangul-drivers.md#hangul-drivers-summary) (DOS Hangul BIOS drivers) and [recipes/os2.md](../recipes/os2.md#os2-korean-fonts-완성형-to-a-precomposed-face-and-a-jamo-set)
(OS/2). These tools read bytes and never run the file's code; run them with `python3 -I` on downloads.

### `tools/binscan.py`

**Purpose.** Find where a bitmap font sits inside any file (a `.COM`/`.EXE`, a TSR, a ROM dump) and draw what is at an
offset, so a person or an assistant can see where a font starts and how it is stored.

**Status.** General-purpose.

**Inputs.** Any file. Glyph geometry: `--glyph WxH`, `--stride B` (default the glyph's bytes), `--order rows` (row-major,
ceil(W/8) bytes a row), `strips` (8-pixel-wide strips of H bytes one after another: the Korean VGA font ROMs and the
6x2x1 fonts, jamoset's `g_bytecols`), `cols` (column-major, MSB at the top: the Dokkaebi printer layout), `bytecols`
(8-row bands of W bytes, one byte a column, bit 7 the band's top row), `--lsb` (bit 0 = the left pixel, or the top one
in `cols` / `bytecols`), `--invert` (ink is the 0 bits: ROMs stored as paper, such as the Samsung SPC-1500's).
Multi-bit tiles (arcade sprite and tile ROMs): `--gfx LAYOUT`, a preset `WxHxN_packed_lsb` / `WxHxN_packed_msb` (N bits a
pixel row after row; `_lsb` puts a byte's first pixel in its low bits, MAME's `gfx_16x16x4_packed_lsb`) or the driver's
MAME `gfx_layout` as `planes=..;x=..;y=..;inc=N` (bit offsets from the tile's start, bit 0 the MSB of its first byte,
`planes` from the pen's high bit; MAME's `STEP2` .. `STEP1024(start,step)` and their `_INV` forms (the same offsets
reversed; MAME defines `STEP2_INV` and `STEP4_INV`, the larger ones are accepted too), `RGN_FRAC(a,b)` = a/b of the file in bits, `+ - * /`, decimal numbers without a leading 0 and 0x hex; copy
the lists without their braces and without C comments; at most 1,024 offsets a list and 32 levels of nesting, offsets
up to 2^36); the file is then the ROM region (`rawcarve.py region`). A pixel is ink when its pen is not `--bg PEN` (0), or, with
`--fg PEN[,PEN...]`, when it is one of those (the body of an outlined glyph; `--bg` and `--fg` are two rules: give one,
and only with `--gfx`); `--invert` swaps ink and paper. `--glyph`
defaults to the tile's size and `--stride` to its `inc`. `render` reads only the bytes it draws (`--count` 1..4096, `--cols` 1..64, `--scale` 1..32),
`info` a block at a time.

**Outputs.** Text on stdout; `render --png` writes a grey PNG (zlib, no Pillow).

**Synopsis.**

    python3 tools/binscan.py info FILE [--block B]
    python3 tools/binscan.py runs FILE (--glyph WxH | --gfx LAYOUT [--bg PEN | --fg PENS]) [--invert] [--min N] [--max-change C] [--start O] [--length N]
    python3 tools/binscan.py sets FILE [--sets NI,NM,NF] [--slots SI,SM,SF] [--glyph WxH] [--invert] [--min-inked F] [--start O] [--length N]
    python3 tools/binscan.py ascii FILE [--height H] [--invert] [--start O] [--length N]
    python3 tools/binscan.py render FILE --offset O (--glyph WxH | --gfx LAYOUT [--bg PEN | --fg PENS]) [--invert] [--count N] [--cols C] [--png OUT --scale S]

Defaults: `info --block 4096`, `runs --max-change 2.5`, `sets --sets 8,4,4 --slots 20,22,28`,
`ascii --height 16`. `--limit N` on `sets` and `ascii` limits the candidate groups printed (20).
`render` defaults to offset 0, up to 64 glyphs, 8 columns above 12 px width (otherwise 16), and scale 3.

| Command | What it prints |
|---|---|
| `info` | size, kind (DOS MZ with its load image and an LZEXE / PKLITE mark, `.COM`, ARJ, ZIP, option ROM `55 AA`), the layouts whose byte size the file matches, an entropy map a block (near 8 bits a byte = packed) |
| `runs` | runs of at least `--min` (32) inked glyph-like windows (ink 2-60 %, rows that change little) |
| `sets` | offsets where every set's slot 0 of a raw jamo-piece font is blank and at least `--min-inked` (0.8) of the other slots have ink; of a cluster of nearby passing reads the one whose rows hold together across the byte seams (x = 7 / 8), listing reads a whole row apart, which score the same, together and unranked (decide from the driver's code or a loose copy) |
| `ascii` | offsets of 8xH English fonts: space blank, `_` in the bottom third, `-` in the middle, 0x21-0x7E inked; of a cluster the alignment with the fewest glyphs inked in their first or last row |
| `render` | the glyphs from an offset, as `#`/`.` text labelled with index and file offset, or as a PNG |

`sets` and `ascii` try every byte offset of the scan window. `runs` tries phases spaced by `--step`: by default `ceil(W/8)` for `rows`, `ceil(H/8)` for the other 1 bpp orders, and one tile stride for `--gfx`. Use `--step 1` to try every byte offset: `--start O` / `--length N` name the window (offsets
printed stay file offsets), and a window above 16 MiB is refused (scan a large file in overlapping windows); `runs --gfx` reads the whole file (also limited to 16 MiB) and scans the window; `runs` and `render` (its default
`--count`) take only tiles whose whole footprint is in the file; `sets` refuses `--gfx`, `--bg` and `--fg` (write an
ink map with `rawcarve.py ink` first). Use `--order strips` for the Korean VGA font ROMs. Exit 0; argparse errors
(a `--gfx` layout that does not parse, lacks one of its four keys, has an `inc` that is not whole bytes, a background or
ink pen outside the planes, a `--glyph` that is not the tile's, `--fg` without `--gfx`; a zero or negative `--block`, `--step`,
`--stride`, `--glyph`, `--count`, ...) exit 2. **Repository modules imported.** None. **Third-party.** None. **Test.**
`tools/test_extract.py`; `tools/test_tiles.py` (`--invert`, `--gfx` presets and a driver's layout string against tiles
built by hand, `--bg`, `--fg`, the refusals).

### `tools/msx1_harvest.py`

**Purpose.** Read the syllable layout of a Korean MSX1 Hangul ROM (모아쓰기 mode) off the running machine in openMSX:
the emulator types a BASIC program that prints every syllable, and the name table of each screen is dumped (recipes/rom-msx.md,
Korean MSX fonts, MSX1).

**Status.** Special-purpose (the Daewoo / Goldstar MSX1 family); a template for other machines.

**Inputs.** An openMSX machine name and an output prefix outside the repository; the emulator as `--emu DIR` (an
openMSX unpacked into `DIR/root`, system ROMs in `DIR/userdata/share/systemroms`) or `--openmsx BIN`. `--first`,
`--count` pick the syllables (all 11,172 by default).

**Outputs.** `PREFIX.tcl` (the openMSX script), `PREFIX.index` (one hex code point a line), `PREFIX.names` (768 bytes a
screen of 77 syllables, the last screen padded with its last syllable), `PREFIX.patterns` (2,048 bytes), `PREFIX.png`
(a raw screenshot of the last screen), for `msxfont.py msx1-verify`.

**Synopsis.** `python3 tools/msx1_harvest.py MACHINE PREFIX (--emu DIR | --openmsx BIN) [--first N] [--count N]
[--timeout 600] [--script-only]`. It runs `timeout T xvfb-run -a openmsx -machine MACHINE -script PREFIX.tcl`; ROM code
runs only inside the emulator. Exit 1 with a message on a prefix inside the repository or with a space or Tcl special
character, no emulator given, or an incomplete harvest (with the emulator's last lines).

**Repository modules imported.** None. **Third-party.** openMSX and `xvfb-run` (the run only). **Test.**
`tools/test_msx1_harvest.py` (stored bytes, screens and padding, the typed program and the Tcl script, refusals; no
emulator).

### `tools/msxfont.py`

**Purpose.** The Korean MSX fonts that are not a plain glyph table: the code-to-slot map of the Daewoo CPC-400 / 400S
precomposed font ROM, and the Korean MSX1 syllables built from the BIOS's 8x8 cells by the Hangul ROM's layout rule
(recipes/rom-msx.md, Korean MSX fonts).

**Status.** Special-purpose (one machine family).

**Inputs.** `kfn-map`: the 64 KB `CPC-400S.U44` image (or its last 16 KB, the "Kanji control ROM"). `msx1`: a Korean
MSX1 BIOS (the character table at `--offset`, default 0x1B49). `msx1-verify`: an emulator harvest `PREFIX.index`,
`PREFIX.names`, `PREFIX.patterns` (and `--bios` for the cell check).

**Outputs.** `kfn-map`: `SLOT U+XXXX` lines (the syllables the driver's lists A and B reach) for `rawcarve.py bdf
--chars map`. `msx1`: a Unicode BDF of the 11,172 syllables (8x16 or 16x16, advance = width) and ASCII 0x20-0x7E (the
8x8 cells, `--ascii-top` rows down, default 8; `--ascent` 16). `msx1-verify`: the number of syllables whose cells the
machine drew as the rule says, and the pattern-table cells equal to the BIOS's.

**Synopsis.** `python3 tools/msxfont.py kfn-map U44 -o MAP.txt`, `python3 tools/msxfont.py msx1 BIOS [--offset O]
[--ascii-top N] -o OUT.bdf`, `python3 tools/msxfont.py msx1-verify PREFIX [--bios BIOS]`. Exit 1 with a message on a
file of the wrong size (refused before it is read), start offsets that are not a sorted list, an `--ascii-top` outside
0..8 or `--ascent` outside 0..16, an empty harvest index or one naming a code point that is not a syllable, short name
tables, a pattern table that is not 2,048 bytes, a syllable that differs, or (with `--bios`) a cell other than the
cursor 0xFF that differs.

**Repository modules imported.** `binscan.py`, `rawcarve.py`. **Third-party.** None. **Test.** `tools/test_msxfont.py`
(synthetic control ROM, cell table and harvest; the layout cases; `rawcarve.py bdf --chars map`).

### `tools/nkpspec.py`

**Purpose.** Write the `rawcarve.py compose` spec of an NKP Hangul TSR (the 1989 Hercules Hangul drivers NKP.COM V3.00,
NKP3.COM) from the driver's own tables: the piece-set records, the jamo tables and the initial-set and medial selection
tables of its Hangul routine (recipes/programs-and-drivers.md, NKP).

**Status.** Special-purpose (one driver family); it shows the shape of a driver-table-to-spec script for other drivers.

**Inputs.** The driver's .COM image. Table addresses are found by the instruction bytes that use them (`find`), or given
as memory addresses (`--desc`, `--cho`, `--jung`, `--jong`, `--iset`, `--med`; file offset = address - 0x100).

**Outputs.** `find`: one line a table (memory address, file offset; the English font's too). `spec`: the JSON spec
(offsets and rules only): a record with flag bit 0 set is a 16-pixel piece of (end - first) / 2 rows, one with it clear
a right- (or left-) half piece of (end - first + 1) / 2 rows of one byte; the initial-set and medial tables name records
by byte offset (record = value / 6); the final set is record 96.

**Synopsis.** `python3 tools/nkpspec.py find FILE`, `python3 tools/nkpspec.py spec FILE [--desc A ...] -o SPEC.json`. Exit
1 with a message when a table is missing, outside the file, or not in the NKP shape (jamo tables not in Unicode order,
a record offset not a multiple of 6, a piece address below 0x100, a 16-pixel record of no row).

**Repository modules imported.** None. **Third-party.** None. **Test.** `tools/test_extract.py` (a synthetic .COM with the
instruction patterns and tables; the spec's geometry and a composed syllable).

### `tools/hangulbios.py`

**Purpose.** Write the `rawcarve.py compose` specs and the `rawcarve.py bdf --chars map` glyph maps of three DOS Hangul
BIOS drivers from their own tables ([recipes/hangul-drivers.md](../recipes/hangul-drivers.md#hangul-drivers-summary)): the Eugene "Graphic Hangul BIOS for VGA" 3.10a
(`HANGUL.COM`, an 8x2x4 jamo set; its `HANJA.FNT`) and Daewoo HECON 4.00 (`HECON.EXE`'s 16 px font generator module,
row-cropped 10x4x4; the 24-dot 12x2x4 set of `EH24.SYS`; `HJ24.SYS`).

**Status.** Special-purpose (two driver families), like `nkpspec.py`.

**Inputs.** `eugene`: the .COM image; the table addresses come from the instruction bytes of its two Hangul routines.
`hecon16`: `HECON.EXE`; the module is found by its banner "HanGeul font generator module for DAEWOO HECON" (the
segment starts 0x10 bytes before it). `hecon24`: `HECON.EXE`; the two 21-byte vowel tables follow the set bases
`00 1B 36 51 00 13 26 39 4C 5F`; `EH24.SYS` is named too, and must be the layout's 51,240 bytes. `eugene-hanja`:
`HANJA.FNT` (196,608 bytes; slots that hold the missing-glyph box are left out). `hj24`: `HJ24.SYS` (416,232 bytes; only
its size is read). `ksrows` takes no file. Nothing is trusted from a signature alone: `eugene` checks every table value
against the 8x2x4 rule and that the 316-glyph font lies inside the file; `hecon16` checks the module header (u16 size
inside the file, u16 0x10, entry 0x98, the row A4 table), that the selector tables use 5 initial and 4 final sets, and
that the 18 piece sets have rows inside the 16-row cell, follow one another and end exactly at the record table;
`hecon24` needs an MZ program that passes the whole `hecon16` check, and the set bases exactly once, in the load image and outside the generator module.

**Outputs.** A JSON spec (offsets and rules only, no glyph), or a map ("GLYPH U+XXXX" lines). `eugene-hanja`: 64 rows of
96 slots, rows CA..FD then A1..AC, slot s = trail A0 + s. `hj24`: glyph 1.. the KS C 5601-1987 symbols of rows A1..AC
without row A4 (A2 to A2E5), then the 4,888 Hanja. `ksrows --rows A4[,A6]`: glyph 0, 1, ... the defined codes of the
rows in order (KS X 1001 decoded as CP949, so A4D4 is U+3164).

**Synopsis.** `python3 tools/hangulbios.py eugene|hecon16 FILE -o SPEC.json`, `python3 tools/hangulbios.py hecon24
HECON.EXE EH24.SYS -o SPEC.json`, `python3 tools/hangulbios.py eugene-hanja HANJA.FNT -o MAP`, `python3
tools/hangulbios.py hj24 HJ24.SYS -o MAP`, `python3 tools/hangulbios.py ksrows --rows A4 -o MAP`. Exit 1 with a message,
and no output file, when a routine, banner, header or table is missing or not in the expected shape, an offset falls
outside the file, or a file is not its layout's size.

**Repository modules imported.** None. **Third-party.** None. **Test.** `tools/test_hangulbios.py` (synthetic images
with the instruction patterns, the module header, banner and tables; a syllable composed by `rawcarve.py compose`; the
maps; refusals: a banner without the module, truncated modules, broken headers, records and selector tables, sets out of
range or with gaps, a bare signature blob, a duplicated signature, wrong file sizes, random bytes).

### `tools/rawcarve.py`

**Purpose.** Cut a font found with `binscan.py` out of its file into what the other tools read: raw bytes, a raw 8x16
English font, a Unicode BDF of ASCII or of KS X 1001 syllables, or the syllables of a jamo-piece font composed by a
rule written as a JSON spec.

**Status.** General-purpose.

**Inputs.** Any file; for `region` the ROM files of a MAME region; for `compose` a spec (below). Geometry options as
`binscan.py` (with `--invert`, `--gfx`, `--bg`, `--fg`).

**Outputs.** `cut`: the bytes. `eng`: 4,096 bytes (256 glyphs of 8x16; an 8xH font padded to 16 rows, `--top` rows
above), or with `--width 16` 8,192 bytes (256 glyphs of 16x16, 2 bytes a row); `--first C` is the code of the glyph at
the offset and `--count N` how many are read (the other codes stay blank), `--invert` reads the 0 bits as ink. `region`: the files of each group (`A,B[,C,D]`) interleaved `--unit` 1, 2
or 4 bytes at a time (MAME's `ROM_LOAD16_BYTE` / `ROM_LOAD32_BYTE` = 1, `ROM_LOAD32_WORD` / `ROM_LOAD64_WORD` = 2), or
8, 16 or 32 (glyph halves: the TriGem ELITE card keeps a glyph's left strip in a chip's low half and its right strip in
the high half, cut apart with `cut` and joined with `--unit 16`), the
groups one after another, `--swap` swapping the bytes of each word (`ROM_LOAD16_WORD_SWAP`); files of a group must have
the same size, a whole number of units; at most 64 MiB (checked from the files' sizes before reading; an empty group is refused). `ink`: the glyphs from
`--offset` (`--count`, default all that fit; more than fit is refused) as plain 1 bpp row-major glyphs one after another, ceil(W/8) x H bytes each: an inverted, strip-ordered or
multi-bit font made into the bytes `binscan.py sets`, `rawcarve.py cut` / `eng` / `bdf` and `jamoset.py --layout 844`
read. `bdf`, `compose`: a BDF with `CHARSET_REGISTRY "ISO10646"`, `CHARSET_ENCODING "1"`, `PIXEL_SIZE` = the glyph
height, `FONT_ASCENT` = `--ascent` (default 7/8 of the height, rounded up), every glyph the full cell; blank KS glyphs
are left out.

**Synopsis.**

    python3 tools/rawcarve.py cut FILE --offset O --length N -o OUT
    python3 tools/rawcarve.py eng FILE --offset O [--height H] [--top T] [--first C] [--count N] [--width 8|16] [--invert] -o OUT
    python3 tools/rawcarve.py region FILE[,FILE...] [FILE[,FILE...] ...] [--unit 1|2|4|8|16|32] [--swap] -o OUT
    python3 tools/rawcarve.py ink FILE (--glyph WxH [--order O] | --gfx LAYOUT [--bg PEN | --fg PENS]) [--invert] \
        [--offset O] [--count N] -o OUT
    python3 tools/rawcarve.py bdf FILE [--offset O] (--glyph WxH | --gfx LAYOUT) [--invert] \
        --chars ascii|ks-hangul|ks-nonhanja|ks-nonhangul|ks-all [--first C] [--count N] \
        [--dense | --grid L0,T0,PITCH [--code euc|johab]] [--ascent A] -o OUT.bdf
    python3 tools/rawcarve.py bdf FILE [--offset O] --glyph WxH --chars map --map MAP.txt [--ascent A] -o OUT.bdf
    python3 tools/rawcarve.py compose FILE --spec SPEC.json|spc1500|sambo-elite [--invert] [--syllables ks|all] \
        [--eng FILE2 --eng-offset O --eng-height H --eng-top T] [--ascent A] -o OUT.bdf

`bdf --chars ks-*` places each KS X 1001 code by `--dense` (glyph i = the i-th code of the set: a 2,350-syllable dump)
or `--grid L0,T0,PITCH` (glyph = (lead - L0) x PITCH + (trail - T0): `0xA1,0xA1,94` a full table, `0x80,0x80,128` the
Korean VGA ROMs; a code whose lead is below L0 or whose trail is outside T0 .. T0 + PITCH - 1 is refused).
`ks-nonhangul` is the symbols, jamo and Hanja without the syllable rows. `--code johab` (with `--grid`) indexes each
symbol's or Hanja's Johab code (KS X 1001 annex 3: rows 1-12 at leads D9-DE, the Hanja at E0-F9, two rows a lead, the
first on trails 31-7E and 91-A0, the second on A1-FE; row 4's jamo keep their table place DAA1..) instead of its EUC-KR
bytes: `--grid 0xD8,0x00,256` for a ROM addressed by those codes; a syllable code is refused (it has no such code). `--chars map`
places glyph GLYPH at U+XXXX for each `GLYPH U+XXXX` line of `--map` (a font in a machine's own order; `msxfont.py
kfn-map` writes one; UTF-8, `#` comments; a malformed line or a glyph past the file's end is refused with the file and
line). Negative
offsets, a `--length` / `--stride` / `--count` below 1, a negative `--first` and `--top` + `--height` past 16 rows are
refused; `cut`, `eng` and `bdf` read only the bytes they use (through the last glyph's whole footprint, also with a
`--stride` shorter than a glyph), `compose` reads the whole file (up to 64 MiB). A compose
spec with a cell outside 1..256, a negative piece, an unknown set or `--eng-top` + `--eng-height` past the cell is
refused with a message. The compose spec names piece sets (`offset`, `stride`, and where the stored piece goes in the cell:
`x`, `y`, `width`, `height`, `order`, and optionally `lsb`, `invert`, `gfx` with `bg` / `fg`, and `slots`, a list
that renumbers the set's pieces when the font's numbering skips stored slots; a top-level `"invert": true`
or `--invert` inverts every set that does not say `"invert": false`, and the `--eng` font), the initial set per vowel without and with a final, the medial (set, piece) per
vowel (optionally another table for ㄱ / ㅋ, the 8x4x4 rule), the final set per vowel or one set, and the font's own
vowel order; jamo are numbered as Unicode numbers them (the module docstring has the format). `--spec spc1500` (the name always
means it; a JSON file of that name is `./spc1500`) is the built-in spec of the Samsung SPC-1500 Hangul ROMs (`spc1500_spec`, from MAME's
`spc1500.cpp`), for the 32 KB region of `ss150fnt.bin` .. `ss153fnt.bin` one after another; `--spec sambo-elite`
(`sambo_elite_spec`) is the TriGem (Sambo) ELITE Hangul card's: initial-and-vowel cells in U18 at
`(i * 64 + v * 2 + has_final) * 32` by the Johab fields, the finals in U19 at `f * 32`, for the 80 KB region `region U18
U19` writes ([recipes/sambo-elite.md](../recipes/sambo-elite.md)); `tools/specs/msx2-daewoo.json`
is the spec of the Daewoo MSX2 jamo-set font (the 9,280-byte block cut from a CPC-300 / 400S ext ROM, see the recipes);
`jamoset.py --layout spec` reads the same specs. Exit 1 with a message on
a bad offset, spec or empty result.

`region --group FILE...` is a repeatable group input. `bdf --name` defaults to `carved`;
`compose --name` defaults to `composed`. `bdf` and `ink` also accept `--stride`, `--order`, and `--lsb`
(defaults: glyph byte size, `rows`, off). Writing commands also accept `--output` for `-o`.

**Repository modules imported.** `binscan.py`. **Third-party.** None. **Test.** `tools/test_extract.py` (a carved
8x4x4 font builds with `jamoset.py`; a KS grid ROM; a compose spec of the 8x4x4 rule equals jamoset's composition;
`tools/specs/msx2-daewoo.json` equals the Daewoo rule written out independently on a synthetic block, `slots`);
`tools/test_tiles.py` (inverted fonts through `eng`, `ink`, `bdf` and `compose`; `region` interleaves, groups and swaps;
`ink` and `bdf` of packed and planar tiles; the built-in `spc1500` spec; with `MAME_ROMS` set, the real SPC-1500, Date
Quiz Go Go and X Se Dae Quiz ROMs by hash).

### `tools/os2dbcs.py`

**Purpose.** Decode an OS/2 "System DBCS" font (`$korZN16.FNT`, `$korZN24.FNT`; the Japanese and Chinese ones share the
format) into its glyph table.

**Status.** General-purpose. The module docstring describes the decoding format.

**Inputs.** A System DBCS file (header "System DBCS NN"): 512-byte blocks of records from 0x1A00, each a Huffman-coded
nibble stream undone through a context table of the two rows above. A record never crosses its block, and the rest of a
block is 0xFF padding (glyph number 0xFFFF). The header is checked from the first 0x1A00 bytes before the rest is read
(files over 16 MiB are refused). Refused with a message: a file shorter than its tables, a cell outside 1..64 or bytes
a glyph other than ceil(w / 8) x h, a record running past its block or the file, glyph numbers out of order, a code
running past its record's payload or ending before its last byte (a record length that does not match its data:
the length of every record of the two OS/2 Warp 4 fonts matches), bytes other than 0xFF after a block's padding mark
or a record header cut off by the block end. A corrupted length that still matches some valid code stream cannot be
told from a real one.

**Outputs.** `info`: the header (cell, bytes a glyph, lead bytes, glyph number ranges, records, syllables present).
`table`: every glyph number 256..8997 in order (8,742 slots, absent ones blank), row-major: the KS X 1001 94 x 94 table
from A1A1, for `rawcarve.py bdf --grid 0xA1,0xA1,94`.

**Synopsis.** `python3 tools/os2dbcs.py info FILE`, `python3 tools/os2dbcs.py table FILE -o OUT.bin`. Exit 1 with a
message for a file without the header.

**Repository modules imported.** None. **Third-party.** None. **Test.** `tools/test_extract.py` (a synthetic font with
its own code table: escape-coded nibbles, a context table that is not the identity, sparse glyph numbers over several
blocks, and the bad-file refusals; with `JOHAB_FONTS` naming the research tree, hashes of the decoded real
`$korZN16.FNT` and of 가, 각, 힝, and 가 / 힝 against the renders in its notes).

### `tools/tbmfont.py`

**Purpose.** Read the header of a Korean Windows 3.1 / Windows 95 `.TBM` bitmap font (`BT16.TBM`, `BT20.TBM`,
`GULIM16.TBM`, `GULIM12.TBM`) and print where its glyph blocks start, for `rawcarve.py bdf`; write the KS X 1001 slot
map of its symbol and hanja blocks. Worked example: [recipes/windows.md](../recipes/windows.md).

**Status.** Special-purpose (one font format). The module docstring describes the file layout.

**Inputs.** A TBM file (signature "TTBITMAP VARIABLE-PITCH HANGEUL", files over 16 MiB are refused): the cell size,
the range records and the 7-byte glyph table. Refused with a message: no signature, a range whose two size fields
differ, that runs past the file or does not follow the one before, a glyph table that is not whole entries, a glyph
that does not fit its range or does not follow the one before.

**Outputs.** `info`: the size, cell, ranges, glyphs, the data's span and the bytes after it, the glyphs grouped by
size, and for the 128 + 8,366 layout the offset of the ASCII, symbol, syllable and hanja blocks. `map`: "GLYPH U+XXXX"
lines for `rawcarve.py bdf --chars map` over the named blocks (`--blocks symbols,hangul,hanja`, the default; slots no
code point decodes to are left out).

**Synopsis.** `python3 -I tools/tbmfont.py info FILE`, `python3 -I tools/tbmfont.py map [--blocks B,...] -o MAP.txt`.
Exit 1 with a message for a file it refuses.

**Repository modules imported.** None. **Third-party.** None. **Test.** `tools/test_tbmfont.py` (synthetic 12, 16 and
20 px TBM files: the layout, the refusals, the slot map, the recipe's commands to a face, and
`doc_figures_windows.py --check`).

### `tools/doc_figures_windows.py`

**Purpose.** Draws the sample images of [recipes/windows.md](../recipes/windows.md): one per face the recipe builds (the
Windows 3.1 TBM fonts BT16 and BT20, the Windows 95 TBM fonts GULIM16 and GULIM12, Gulim 16 and 12 px strikes of the
Windows 95 `gulim.ttc`, the Gulim 12 px and Batang 16 px strikes of the Windows XP fonts).

**Status.** Special-purpose (documentation).

**Inputs.** The font files as arguments (`--bt16`, `--bt20`, `--gulim16`, `--gulim12`, `--win95-gulim`, `--xp-gulim`,
`--xp-batang`); no path to a font is written in the script, and only the fonts given are drawn. Each face is built in
a temporary directory by the recipe's commands (`tbmfont.py`, `rawcarve.py bdf --invert`, `bdfface.py`, `mkfont.py`),
run with `python3 -I`.

**Outputs.** PNG files in `docs/images/recipes/windows/` (8-bit grey, black on white, every pixel doubled, no
metadata): four lines (two Korean pangrams, an English line, ASCII symbols and 16 KS X 1001 symbols) per face, and one
line per image with its size and any sample character the face lacks.

**Synopsis.**

    python3 -I tools/doc_figures_windows.py [--bt16 F] [--bt20 F] [--gulim16 F] [--gulim12 F] [--win95-gulim F] [--xp-gulim F] [--xp-batang F] [--out DIR] [--check]

`--check` renders in memory and compares with the files in `DIR` byte for byte (exit 1 on a difference or a missing
file). The TTC images depend on Pillow and its FreeType (printed); the images in the repository were made with Pillow
10.2.0 and FreeType 2.13.2.

**Repository modules imported.** `tbmfont.py`, `svfline.py`, `binscan.py` (and the tools it runs). **Third-party.**
Pillow (through `mkfont.py`). **Test.** `tools/test_tbmfont.py` (a synthetic BT16), `--check`.

### `tools/doc_figures_sambo.py`

**Purpose.** Draws the sample images of [recipes/sambo-elite.md](../recipes/sambo-elite.md): four lines on the faces the
recipe makes from the TriGem (Sambo) ELITE Hangul card's EPROMs, and three glyph sheets (U18's cells of initial ㄱ,
U19's finals, the first Hanja of U22).

**Status.** Special-purpose (documentation). A sibling of `tools/doc_figures_windows.py` (its `draw` and
`write_or_check`; the drawing is x2, black on white).

**Inputs.** `--roms DIR`, the folder with the seven dumps under the recipe's names (`M27512@DIP28_ELITE_U18.BIN`,
`M27128A@DIP28_ELITE_U19.BIN`, `M27512@DIP28_ELITE_U21.BIN` .. `U25.BIN`); no path is written in the script. The faces
are built in a temporary directory by the recipe's commands (`rawcarve.py region`, `eng`, `compose --spec sambo-elite`,
`cut`, `region --unit 16`, `bdf --code johab`, `bdfface.py`, `mkfont.py --only-listed`), run with `python3 -I`.

**Outputs.** `sambo-elite-text.png`, `sambo-elite-u18-row.png`, `sambo-elite-u19-finals.png`, `sambo-elite-hanja.png`
in `docs/images/recipes/sambo-elite/` (8-bit grey, no metadata), and one line per image.

**Synopsis.**

    python3 -I tools/doc_figures_sambo.py --roms DIR [--out DIR] [--check]

`--check` renders in memory and compares with the files in `--out` byte for byte (exit 1 on a difference or a missing
file).

**Repository modules imported.** `doc_figures_windows.py` (and through it `svfline.py`, `binscan.py`).
**Third-party.** Pillow (through `mkfont.py`). **Test.** `tools/test_recipes.py` (`SamboElite`, synthetic chips),
`--check`.

### `tools/doc_figures_hbios.py`

**Purpose.** Draws the sample images of the "IBM PC DOS 한글 (HBIOS V3.0)" section of
[recipes/dos-fonts.md](../recipes/dos-fonts.md#ibm-pc-dos-한글-hbios-v30): the gothic 16 px, myeongjo 16 px and myeongjo
24 px jamo sets of an IBM Korea HBIOS V3.0 disk, and the 2,350 precomposed syllables of the same 24 px file.

**Status.** Special-purpose (documentation). A sibling of `tools/doc_figures_windows.py`: the same four lines, drawing
and `--check` (its `draw` and `write_or_check`).

**Inputs.** `--disk DIR`, the folder with the disk's font files under their own names (`$KGOZN16.FNT`, `$KMYZN16.FNT`,
`$KMYZN24.FNT`, `$KSAHN16.FNT`, `$KROHN16.FNT`, `$KROHN24.FNT`, `$KSPHJ16.FNT`, `$KSPHJ24.FNT`); no path is written in
the script, and an image whose files are missing is skipped. Each face is built in a temporary directory by the
recipe's commands (`jamoset.py --layout 844` / `844-hbios24 --eng ... --symbols`, `rawcarve.py bdf`, `bdfface.py`, and
`tbmfont.py map` + `rawcarve.py bdf --chars map` + `mkfont.py --only-listed` for the symbols), run with `python3 -I`.
`HBIOS.EXE` and the drivers are never read.

**Outputs.** `hbios-gothic16.png`, `hbios-myeongjo16.png`, `hbios-myeongjo24.png`, `hbios-myeongjo24-precomposed.png`
in `docs/images/recipes/dos/` (8-bit grey, black on white, x2, no metadata), and one line per image.

**Synopsis.**

    python3 -I tools/doc_figures_hbios.py --disk DIR [--out DIR] [--check]

`--check` renders in memory and compares with the files in `--out` byte for byte (exit 1 on a difference or a missing
file).

**Repository modules imported.** `doc_figures_windows.py` (and through it `tbmfont.py`, `svfline.py`, `binscan.py`).
**Third-party.** Pillow (through `mkfont.py`). **Test.** `tools/test_tbmfont.py` (a synthetic HBIOS disk), `--check`.

---

Up: [Tools index](../tools.md) · Previous: [Inspection, documentation figures, build and web tools](inspection-and-build.md) · Next: [Legacy format readers (Mac and HWP)](legacy-readers.md)
