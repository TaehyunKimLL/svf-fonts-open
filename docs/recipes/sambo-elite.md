**English** | [한국어](sambo-elite.ko.md)

# Recipes: TriGem (Sambo) ELITE Hangul display card

The seven EPROMs of a TriGem (삼보 트라이젬) Hercules-class Hangul display card labelled "ELITE": a 조합형 font of
initial-and-vowel cells and finals addressed by the Johab code's own bits, the KS C 5601 symbols and all 4,888 Hanja
addressed by their Johab codes, and the card's English fonts, to a precomposed face, an exact jamo set and a symbol and
Hanja face.

**Before you start.** Commands run from the project root with `$OUT` set as in the [index](../recipes.md) and `$ROMS`
the folder holding the dumps; every face ends with the checks of [Checking a face](../recipes.md#checking-a-face). The
EPROMs are dumps of a proprietary card, supplied separately: this page names them by size and SHA-256 only, and the
repository holds no ROM bytes and no converted font. `$OUT/ks.txt` is written as in
[Fonts inside programs and drivers](programs-and-drivers.md#the-prompt).

Up: [Recipes index](../recipes.md) · Related: [Korean font ROMs in MAME sets](rom-mame.md),
[Korean VGA font ROMs (86Box)](rom-86box.md), [Fonts inside programs and drivers](programs-and-drivers.md).

<a id="trigem-sambo-elite-hangul-display-card"></a>

## TriGem (Sambo) ELITE Hangul display card

<a id="the-card"></a>

### The card

![The TriGem ELITE card, REV D: five EPROMs U21-U25 on the left, U18 and U19 beside them, the TA4001 mask ROM, UM6845 CRTC and TriGem TA200x ASICs, the DE-9 connector on the bracket](../images/recipes/sambo-elite/sambo-elite-card.jpg)

Seen on the board (the owner's photo, 2026-11-29): an 8-bit ISA card, "REV D", "SSE-7" on the solder side by the
bracket; a UMC UM6845 CRT controller (the MC6845 of the MDA, Hercules and CGA cards); four TriGem gate arrays TA2001,
TA2002, TA2003, TA2004; a 16.257 MHz crystal (the owner's reading); a DE-9 video connector; two KM41C464 (64K x 4 DRAM,
64 KB, the size of a Hercules card's video memory); a KM6264AL (8 KB SRAM) and two HY6116 (2 KB SRAM); a 40-pin mask ROM
"TA4001 534000P-D829" (4 Mbit, 512 KB if the part number reads as usual); seven EPROMs labelled "ELITE U18", "U19",
"U21" .. "U25" (ST 27512 and 27128, date codes of 1989); jumpers JM1 (marked S / W / J) and JM2.

Inferred: 16.257 MHz is the MDA / Hercules dot clock (882 dots a line x 18.432 kHz, the MDA's horizontal rate
[MDA](../recipes.md#ref-hangul-cards)), and with the 6845 and 64 KB of video memory it makes this a monochrome
Hercules-class card with a Hangul character generator, the kind TriGem (Sambo Computer) fitted to its own PCs. "ELITE"
matches the name a 2000 history of Korean Hangul cards gives Sambo's: "삼보컴퓨터(엘리트보드)", Sambo Computer
(the Elite board), among the makers that fitted a Hangul card to their own brand of PC
[Hangul cards](../recipes.md#ref-hangul-cards). A 1989 survey of Korean PC setups describes Sambo's "한글 모노 카드" and
"모노 한글 Enhancement 카드", built into Sambo's machines and sold separately, whose Hanja ROM came with 3,640 or 4,888
Hanja, and the "삼보 트라이젬 한글" code with 125 graphic characters [Hangul cards](../recipes.md#ref-hangul-cards). This
set has exactly 125 graphic glyphs (U19) and the 4,888 Hanja. The model name of the card is not printed on it; that it is
one of these cards is an inference, not verified.

<a id="how-a-hangul-hercules-card-used-its-character-roms"></a>

### How a Hangul Hercules card used its character ROMs

The MDA and the Hercules Graphics Card draw text from a fixed character ROM: 80 x 25 cells of 9 x 14 pixels (720 x 350),
256 glyphs of code page 437 [MDA](../recipes.md#ref-hangul-cards); the Hercules card adds a 720 x 348 graphics mode in
which software can draw anything, Hangul included ("그래픽 한글" programs such as `HP.COM`), at about 15% of a hardware
card's speed by one account [Hercules, Hangul cards](../recipes.md#ref-hangul-cards). The Korean Hangul cards of the late 1980s were Hercules cards
with a Hangul and Hanja character ROM added: "캐릭터 롬", a store of finished glyphs that the card puts on the text
screen [Hangul cards](../recipes.md#ref-hangul-cards). The program writes a two-byte code into two neighbouring text
cells; the card sees the pair and draws the left half of the 16 x 16 glyph in the first cell and the right half in the
second, from the font ROM, with the scan line as the low address bits. This card's ROMs fit that model: every 16 x 16
glyph is two 8-pixel strips (left, then right; in U21-U25 the right strip is in the chip's upper half, address line A15),
an 8 x 16 English font sits beside the Hangul for Hangul mode, and a 14-row code page 437 font for the MDA-compatible
English mode. A 조합형 card does not store syllables: it ORs an initial-and-vowel cell and a final, both addressed by the
code's bit fields. How the TA200x ASICs latch the pair and which mode JM1 selects are not visible in the dumps.

<a id="the-dumps"></a>

### The dumps

| File | Chip | Bytes | SHA-256 |
|---|---|---:|---|
| `M27128A@DIP28_ELITE_U19.BIN` | 27128 | 16,384 | `b60c00b9f8628eb7c97748c7ae564479e13c461855a3c255e5f55858acdcdac4` |
| `M27512@DIP28_ELITE_U18.BIN` | 27512 | 65,536 | `5535f49c59e3d90947867f1f91ad55774ac1544c443ac1b6980fb3bfe15aedf0` |
| `M27512@DIP28_ELITE_U21.BIN` | 27512 | 65,536 | `62ad300d466f33953fb3067ba77ed7b41093d27aff007a64f2c7b9f9ea2ed56a` |
| `M27512@DIP28_ELITE_U22.BIN` | 27512 | 65,536 | `13d54877a43728b7abfe9caaf9d3c06dd3c6d454396d95c3e6ceeaa2de9d59a2` |
| `M27512@DIP28_ELITE_U23.BIN` | 27512 | 65,536 | `1aa58446f25aa1562fcb57c3193ccf150ba81ada7c82e0cc53edbcc278e6aa14` |
| `M27512@DIP28_ELITE_U24.BIN` | 27512 | 65,536 | `62d89b844ff8a10e6f77ac9e0b817124ae00002cfde5970c6db28cd1aa57bc65` |
| `M27512@DIP28_ELITE_U25.BIN` | 27512 | 65,536 | `ff46808ab0f44301741e5fe45ca6f8b372e03f8fc33968a7d33370dbc9112b64` |

The TA4001 mask ROM was not dumped (see [Open questions](#open-questions)). Every glyph below is 16 rows; a 16 x 16
glyph is two 8-pixel strips of 16 bytes (`--order strips`). U18 and U19 store ink as 0 bits (`--invert`), U21-U25 as 1
bits. "Johab fields" are the bits of a Johab code `1iiiiivvvvvfffff`: initial i (2 = ㄱ .. 20 = ㅎ), vowel v (3 = ㅏ ..
29 = ㅣ, with gaps), final f (1 = none, 2 = ㄱ .. 29 = ㅎ, 18 unused).

<a id="what-each-chip-holds"></a>

### What each chip holds

    python3 -I tools/binscan.py info $ROMS/M27512@DIP28_ELITE_U18.BIN     # entropy 1.7-4.4 bits a byte: bitmaps throughout
    python3 -I tools/binscan.py render $ROMS/M27512@DIP28_ELITE_U18.BIN --offset $((2*64*32)) --glyph 16x16 \
        --order strips --invert --count 64 --cols 32                  # the 64 cells of initial ㄱ

| Chip | Offset | Contents |
|---|---|---|
| U19 | 0x0000 | finals: 32 slots of 16 x 16 at f x 32 (rows 10-14 only), four identical copies |
| U19 | 0x1000 | 125 full-width graphic glyphs in slots 1-125 of 128 (code page 437 pictograms and box drawing, 日月火水木金土年, ☎, Greek and maths) |
| U19 | 0x2000, 0x2800 | 8 x 16 English font, codes 0-127, twice (Hangul mode: 16-row cell, capitals on rows 4-12, ₩ at 0x5C) |
| U19 | 0x3000 | 8 x 16 slots of the code page 437 font, codes 0-255, drawn in 14 rows (box drawing on rows 0-13: the MDA's 9 x 14 English mode) |
| U18 | 0x0000-0xA7FF | initial-and-vowel cells at (i x 64 + v x 2 + (f != 1)) x 32 for i = 0..20: i = 0 and 1 the vowel alone, v = 2 the initial alone; the unused vowel codes hold more initial-alone shapes |
| U18 | 0xA800-0xFFFF | i = 21..31, no Johab syllable: 378 inked cells, a scatter of symbols and Hanja (48 identical to glyphs of U21-U25), not addressed by any syllable |
| U21 | | Johab leads D8-DF: the KS C 5601 symbols and jamo, rows 1-12 (D9-DE); D8 and DF blank |
| U22, U23, U24 | | leads E0-E7, E8-EF, F0-F7: 1,504 Hanja each (KS rows 42-89) |
| U25 | | leads F8-F9: 376 Hanja (rows 90-93); FA-FF blank |

In U21-U25 the glyph of Johab code (lead, trail) is in chip U21 + (lead - 0xD8) / 8 at
((lead & 7) x 256 + trail) x 16, its right strip 0x8000 bytes further. Joined left-then-right and the chips one after
another, the five chips are a 327,680-byte table indexed by (lead - 0xD8) x 256 + trail.

![U18: the 64 cells of initial ㄱ, Johab vowel codes 0-31 without and with a final, x2](../images/recipes/sambo-elite/sambo-elite-u18-row.png)

![U19: the 32 finals by Johab final code, x2](../images/recipes/sambo-elite/sambo-elite-u19-finals.png)

![U22: the first 64 Hanja, Johab E031 onward, x2](../images/recipes/sambo-elite/sambo-elite-hanja.png)

<a id="hangul-initial-and-vowel-cells-and-finals-exact"></a>

### Hangul: initial-and-vowel cells and finals (exact)

A syllable is the OR of two cells: U18 at (i x 64 + v x 2 + (f != 1)) x 32 and U19 at f x 32, the Johab code's fields
as the address. With U18 and U19 one after another (U19 at 0x10000) that rule is `rawcarve.py`'s built-in compose spec
`sambo-elite`: one initial set per vowel without and with a final (the cells), a blank medial, one final set
(`slots` maps Unicode's final order to the Johab codes). Any of the 11,172 syllables composes, not only KS X 1001's 2,350.

    python3 -I tools/rawcarve.py region $ROMS/M27512@DIP28_ELITE_U18.BIN $ROMS/M27128A@DIP28_ELITE_U19.BIN \
        -o $OUT/elite-hangul.bin                                                         # 81,920 bytes
    python3 -I tools/rawcarve.py eng $ROMS/M27128A@DIP28_ELITE_U19.BIN --offset 0x2000 --count 128 --invert \
        -o $OUT/elite-eng.bin
    python3 -I tools/rawcarve.py compose $OUT/elite-hangul.bin --spec sambo-elite --ascent 14 -o $OUT/elite-hangul.bdf
    python3 -I tools/rawcarve.py compose $OUT/elite-hangul.bin --spec sambo-elite --syllables all --ascent 14 \
        -o $OUT/elite-hangul-all.bdf
    python3 -I tools/rawcarve.py bdf $OUT/elite-eng.bin --glyph 8x16 --chars ascii --ascent 14 -o $OUT/elite-ascii.bdf
    python3 tools/bdfface.py --hangul $OUT/elite-hangul.bdf --ascii $OUT/elite-ascii.bdf --cell 16x16 \
        --chars-from $OUT/ks.txt -o $OUT/ELITE16.SVF
    python3 -c "import sys; open(sys.argv[1], 'w', encoding='utf-8').write(''.join(map(chr, range(0xAC00, 0xD7A4))))" $OUT/all.txt
    python3 tools/bdfface.py --hangul $OUT/elite-hangul-all.bdf --ascii $OUT/elite-ascii.bdf --cell 16x16 \
        --chars-from $OUT/all.txt -o $OUT/ELITE16A.SVF
    python3 tools/jamoset.py --layout adaptive --from-svf $OUT/ELITE16A.SVF --mask-font none --check -o $OUT/ELITE16JA.SVF
    python3 tools/jamoset.py --layout spec --spec sambo-elite $OUT/elite-hangul.bin --eng $OUT/elite-eng.bin \
        --check --jset-big -o $OUT/ELITE16J.SVF
    #   ... 845 pieces of 16x16 ... by the spec's rule (43/2/1 sets, 1x2 classes)
    #   check: all 11172 syllables identical to rawcarve.py compose

`--ascent 14` on every BDF keeps the card's own rows: the Hangul cells and the Hangul-mode English font share the
16-row cell as the card draws them. The spec's jamo set needs 43 initial sets (21 vowels x 2, and the lone initial),
more than the standard JSET's 32, so it takes `--jset-big` (a reader must accept `SVF_JSET_BIG`; `svf2to3.py` refuses it).
The adaptive fit of the 11,172-syllable face stays in the standard JSET and is exact on every syllable: the cells
factor into an initial piece and a vowel piece (every vowel's cell holds the vowel-alone cell of rows 0 and 1).

<a id="symbols-and-hanja-johab-codes-in-halves"></a>

### Symbols and Hanja (Johab codes, in halves)

Each of U21-U25 is cut into its halves, the halves joined 16 bytes at a time (left strip, right strip), and the joined
table read by each KS X 1001 code's Johab code (KS X 1001 annex 3: rows 1-12 at leads D9-DE, the Hanja at E0-F9, two
rows a lead). Python's `johab` codec moves the 51 modern jamo of row 4 to the syllable area; the ROM keeps them at
DAA1.., and `--code johab` reads them there.

    for u in 21 22 23 24 25; do
        python3 -I tools/rawcarve.py cut $ROMS/M27512@DIP28_ELITE_U$u.BIN --offset 0 --length 0x8000 -o $OUT/U$u.l
        python3 -I tools/rawcarve.py cut $ROMS/M27512@DIP28_ELITE_U$u.BIN --offset 0x8000 --length 0x8000 -o $OUT/U$u.r
    done
    python3 -I tools/rawcarve.py region --group $OUT/U21.l $OUT/U21.r --group $OUT/U22.l $OUT/U22.r \
        --group $OUT/U23.l $OUT/U23.r --group $OUT/U24.l $OUT/U24.r --group $OUT/U25.l $OUT/U25.r \
        --unit 16 -o $OUT/elite-kanji.bin                                                # 327,680 bytes
    python3 -I tools/rawcarve.py bdf $OUT/elite-kanji.bin --glyph 16x16 --order strips --chars ks-nonhangul \
        --grid 0xD8,0x00,256 --code johab --ascent 14 -o $OUT/elite-symhanja.bdf         # 5872 glyphs
    python3 -c "import sys; sys.path.insert(0, 'tools'); import rawcarve; open(sys.argv[1], 'w', encoding='utf-8').write(''.join(chr(c) for _, _, c in rawcarve.ks_codes('ks-nonhangul') if c != 0xAD))" $OUT/ks-nonhangul.txt
    python3 tools/mkfont.py $OUT/elite-symhanja.bdf $OUT/ELITE16H.SVF --size 16 --bpp 1 \
        --unicode file:$OUT/ks-nonhangul.txt --only-listed

The BDF has 5,872 glyphs: every KS C 5601-1987 symbol and jamo of rows 1-12 (984) and all 4,888 Hanja; the three KS X
1001 codes without a glyph are the ideographic space (blank) and € and ®, added to KS X 1001 in 1998, after these
EPROMs. U+00AD (the soft hyphen, A1A9) is left out of the list because Pillow's shaper drops it (as in
[OS/2](os2.md#os2-korean-fonts-완성형-to-a-precomposed-face-and-a-jamo-set)); `mkfont.py` also leaves out ¡ (U+00A1),
which the BDF has, so the face holds 5,870.

<a id="english-fonts-and-graphic-characters"></a>

### English fonts and graphic characters

`elite-eng.bin` above is the Hangul-mode font (U19 0x2000, ₩ at 0x5C). The English-mode code page 437 font at U19 0x3000
is cut the same way for a 14-row cell: `rawcarve.py eng $ROMS/M27128A@DIP28_ELITE_U19.BIN --offset 0x3000 --height 14
--invert -o $OUT/elite-cp437.bin` (rows 0-13 of each 16-byte slot). The 125 graphic glyphs at U19 0x1000 are drawn by
`binscan.py render ... --offset 0x1000 --glyph 16x16 --order strips --invert --count 128`; the code that selects them
on the card is not known, so they are not mapped to Unicode here.

<a id="results"></a>

### Results

Every line `width=144 ascent=14 descent=2`, ink 467 (`line 200 24 0 16 "안녕하세요 ABC 123"`).

| Face | Bytes | Glyphs | Notes |
|---|---:|---:|---|
| `ELITE16.SVF`, precomposed, KS X 1001 syllables | `122,280` | 2,447 | 2,350 syllables + 95 ASCII |
| `ELITE16A.SVF`, precomposed, all syllables | `573,080` | 11,269 | 11,172 syllables |
| `ELITE16JA.SVF`, adaptive jamo set of `ELITE16A` | `28,168` | 519 | 11/5/4 sets, 12 x 12 classes, IoU 1.000, 11,172 of 11,172 exact, 9 s |
| `ELITE16J.SVF`, spec jamo set (`--jset-big`) | `43,652` | 940 | 43/2/1 sets, every syllable identical to `rawcarve.py compose` |
| 8x4x4 fit of `ELITE16A` (`--layout 844`) | `16,468` | 441 | IoU 0.997, 10,848 of 11,172 exact |
| `ELITE16H.SVF`, symbols and Hanja | `295,528` | 5,870 | for a chain ahead of a Hangul face |

`fontmetrics.py` finds one glyph past its advance in the Hangul faces, U+2026 (the ellipsis `bdfface.py` adds, 1 px),
and none in `ELITE16H`; `svf2to3.py --check` passes on `ELITE16`, `ELITE16A` and `ELITE16JA`.
Checked by eye in the sheets: 가, 한, 글, 똠, 쀍 compose as the card would draw them; 伽 (KS CAA1) is Johab E031, 歌
CAA2, 大韓民國 and 漢字 read right.

![Four lines on the faces made from the ELITE EPROMs: syllables composed from U18 and U19 (also outside KS X 1001), the Hangul-mode English font, symbols and Hanja from U21-U25, x2](../images/recipes/sambo-elite/sambo-elite-text.png)

The sample images are drawn from the user's own dumps by `python3 -I tools/doc_figures_sambo.py --roms $ROMS`
(`--check` compares them with the committed ones).

<a id="open-questions"></a>

### Open questions

- The TA4001 mask ROM (512 KB) was not dumped. The EPROMs alone already hold a complete 조합형 Hangul font, the full
  KS C 5601-1987 symbol table and all 4,888 Hanja, so the mask ROM is not needed for these faces; what it holds (a
  second Hanja set such as the 3,640 Hanja of the Sambo code, a 완성형 font, code tables) is not known.
- JM1's S / W / J may select the Sambo (TriGem) code, 완성형 and 조합형 (Johab) input; not verified. The EPROMs are
  addressed by Johab fields, so another code would have to be translated before them (by the ASICs or the mask ROM).
- U19's finals are stored four times: two address lines whose source is not known.
- U18's cells for initial codes 21-31 (0xA800-0xFFFF) are not addressed by any Johab syllable; they look like left-over
  data and are not converted.
- The code that selects the 125 graphic glyphs of U19 is not known.

[Recipes index](../recipes.md) · [Tool reference](../tools.md)
