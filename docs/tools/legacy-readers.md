**English** | [한국어](legacy-readers.ko.md)

# Legacy format readers (Mac and HWP)

Up: [Tools index](../tools.md) · Previous: [Finding and cutting fonts out of binaries and ROMs](extraction.md)

Numbered references (1–12) are listed in [References](../tools.md#11-references).

## 8. Legacy format readers

### `tools/macfbit3.py`

**Purpose.** Read the HangulTalk 7.1.x jamo-plane bitmap fonts - Seoul12, AppleGothic12, AppleMyungjo12 and
the 24 px AppleGothic24 / AppleMyungjo24 - from the 7.1.2 Installer's 'splt' "JM" archives or from an installed
resource fork, compose their KS X 1001 syllables, and write sheets and a BDF that `bdfface.py` takes.

**Status.** Research reader. Reads resources supplied by the user.

**Inputs.** A JM archive (the data fork of `<Font>[splt]`), a resource fork, or a raw 'fbit' resource; for
composition, the InputBackSupport resource fork of the 7.1.2 CD (its 'HTBL' 1, uncompressed there) or a raw HTBL 1.
The formats are in the module docstring: JM = LHA -lh5- (ar002) stream at 0x1e with a byte-sum checksum; fbit type 3 =
482 h x h planes (2 banks x 241) from `0x4E + 6 * range_count` (0x54 for one range); HTBL 1 = one 4-byte entry [bank][g1][g2][g3] per code, the planes OR-ed.
There is no rule to recover: the table is the composition, and only the 2,350 KS syllables and 51 compatibility jamo
(A4A1..A4D3) exist.

**Outputs.** `unpack`: the unpacked resource fork. `fbit`: the 'fbit' resource. `info`: one line (type, cell, plane
count, composable codes). `sheets`: four greyscale PNGs, `PREFIX_glyphs_x1/_x4.png` (every plane, 32 a row) and
`PREFIX_ks2350_x1/_x4.png` (the 2,350 syllables composed, 94 / 47 a row). `bdf`: 2,401 glyphs, h x h cells,
`CHARSET_REGISTRY "ISO10646"`, Unicode `ENCODING`, `STARTCHAR KS<code>`.

**Synopsis.**

    python3 tools/macfbit3.py unpack SPLT.data OUT
    python3 tools/macfbit3.py fbit SRC OUT
    python3 tools/macfbit3.py info FONT [HTBLSRC]
    python3 tools/macfbit3.py sheets FONT HTBLSRC OUTPREFIX
    python3 tools/macfbit3.py bdf FONT HTBLSRC NAME OUT.bdf

**Repository modules imported.** None. **Third-party.** None.
**Test.** `tools/test_macfbit3.py` (synthetic data; `MACFBIT3_CD712=<extracted CD tree>` adds the checks on the CD
files).

### `tools/hwpfont.py`

**Purpose.** Read the bitmap fonts of Hangul (HWP) 1.x and 3.0 for DOS and headerless KS X 1001 syllable dumps: say
what a file is, compose an HWP 1.x face's syllables by HWP.EXE's rule, and write a file's glyphs as a Unicode BDF that
`mkfont.py` and `bdfface.py` take. `jamoset.py --layout hwp1` / `844-hwp3` and its HWP `--eng` read the files through it.

**Status.** Research reader. Reads bytes from user-supplied files (run with `python3 -I`). The HWP 1.x composition rules are defined by `L_CLS`, `V_CLS`, `T_CLS`, and `SEL`.

**Inputs.** HWP 1.x `.SFT` / `.PFT` (a 32-byte "HWP Font Editor v1.0" or "FE" header, the size exactly 32 + count x glyph
bytes; screen fonts row-major, printer fonts column-major): `HANGUL.SFT` (16x16, 1,193 glyphs, three faces of 10/4/4,
7/2/2, 6/2/2 initial/vowel/final sets of 31/29/31 pieces), `HANGUL1/2/3.PFT` (24x24, 980; 7/2/3, 7/2/2, 5/2/2),
`ASCII.SFT` / `ASCII.PFT` (8x16 / 14x24, 991: six faces of 147), `HANJA.SFT` (4,888), the symbol files (`other`). HWP 3.0
`.FNT` (a 72-byte "FNT" 01 header: type 0 English, 1 Hangul, 2 hanja; LE16 width and height at 6 and 8; row-major
glyphs): `HAN*.FNT` the 2,350 KS X 1001 syllables (+ a 360-glyph 8x4x4 set at 16 px), `ENG*.FNT` codes from 0x20,
`HAJ16_0.FNT` the hanja; the glyph count is the body's, and one that differs from the header's is reported by `info`
(HAN24 declares 2,710 and holds 2,350, ENG40 declares 147 and holds 96), an English FNT under the 95 codes 0x20-0x7E
refused. The glyph order follows the height, not the file name: 24-row HWP 1.x fonts are column-major. KS raw: a headerless file of exactly 2,350 square glyphs of 16, 24, 32, 40 or 48 px (75,200 /
169,200 / 300,800 / 470,000 / 676,800 bytes), its first and last glyph inked and different. Anything else is refused,
as is a file over 16 MiB. `--ascii` takes any English font `jamoset.py --eng` reads.

**Outputs.** `info`: one line (family `HWP 1.x font` / `HWP 3.0 FNT` / `KS X 1001 raw dump`, kind, glyph count and size,
the faces' set counts, an HWP 3.0 font's name, the 8x4x4 tail). `bdf`: a BDF 2.1 (`CHARSET_REGISTRY "ISO10646"`,
`PIXEL_SIZE` = the cell height, `ENCODING` = the code point, `STARTCHAR U+XXXX`): a Hangul file's syllables (the 2,350
of KS X 1001; `--syllables all` all 11,172 of an HWP 1.x face), an English file's U+0020..U+007E (advance = glyph width),
a hanja file's 4,888 hanja; with `--ascii` the English font's ASCII too (centred in height when shorter than the cell, its
own advance). The ascent is `--ascent`, else the English face's baseline (the row below the ink of `H`), else 7/8 of the
cell. A blank U+0020 (half the cell wide) is written when the file brings none: FreeType takes a BDF's first glyph as
`.notdef` and `mkfont.py` drops every glyph equal to it, which would drop U+AC00. One summary line (`wrote OUT: 2350 Hangul syllables, 95 ASCII of 14x24 from ASCII.PFT; cell 24x24, ascent 20`).

**Synopsis.**

    python3 -I tools/hwpfont.py info FILE
    python3 -I tools/hwpfont.py bdf FILE [--face N] [--syllables ks|all] [--ascii ENG [--ascii-face N]] [--ascent A] [--name NAME] -o OUT.bdf

`--face` is the Hangul face (0..2) of an HWP 1.x Hangul file or the face (0..5) of an HWP 1.x ASCII file. Exit 0, or 1
with `hwpfont.py: <reason>` (not one of the formats, a size that does not match the header, a face out of range, a
file with nothing to write).

As a library: `read(data)` (a `Font`: `family`, `kind`, `w`, `h`, `count`, `glyph(i)` as row ints, `jamo844`, `table`),
`Hwp1Hangul(font, face)` (`pieces(cp)`, `syllable(cp)`, and the rule as JSET set functions `lead_class`, `init_set`,
`med_set`, `fin_set`, `init_src`, `med_src`, `fin_src`), `syllables`, `ascii_glyphs`, `hanja_glyphs`, `english(path)`,
`ks_hangul()`, `ks_hanja()`, `ks_raw_px(size)`.

**Repository modules imported.** `rawcarve.py` (`bdf_text`), `jamoset.py` (`read_eng`, for `--ascii`). **Third-party.**
None. **Test.** `tools/test_hwpfont.py` (synthetic files; `JOHAB_FONTS=<research tree>` adds hash checks of the real
HWP 1.20, HWP 3.0 and Taebaek files).

### `tools/macsfnt.py`

**Purpose.** Make Mac-format TrueType usable by the other tools: list and extract the 'sfnt' resources of a resource fork
(.dfont, a suitcase's fork, AppleDouble `._` files, MacBinary), report a font's cmap subtables, and add a Unicode cmap
to a font that has only a Mac Korean (platform 1, script 3) or Windows Wansung (3, 5) one.

**Status.** General-purpose. Reads files supplied by the user.

**Inputs.** A resource fork as a plain file (or wrapped in AppleDouble / MacBinary); an sfnt font for `cmap` and `unicode`.

**Outputs.** `list`: one line a font resource (`TYPE<TAB>ID<TAB>NAME<TAB>BYTES`, types sfnt, NFNT, FONT, FOND, fbit).
`extract`: the 'sfnt' resource as a .ttf. `cmap`: `platform=P encoding=E format=F entries=N hangul=H` a subtable.
`unicode`: a copy of the font with a (3,1) format 4 subtable (and (3,10) format 12 when a code point is past U+FFFF)
built by decoding each two-byte code as EUC-KR (KS X 1001); refused when the font already has a Unicode subtable.

**Synopsis.**

    python3 tools/macsfnt.py list FILE
    python3 tools/macsfnt.py extract FILE OUT.ttf [--id N]
    python3 tools/macsfnt.py cmap FONT
    python3 tools/macsfnt.py unicode FONT OUT.ttf

Exit 0, or 1 with a message (not a resource fork, no 'sfnt' resource, no Korean cmap, a Unicode cmap already there).

**Repository modules imported.** None. **Third-party.** fontTools (`cmap`, `unicode`). **Test.** `tools/test_macsfnt.py`
(a synthetic font with a Mac Korean cmap and a resource fork built in the test; also checked against fontTools'
own resource reader).

---

Up: [Tools index](../tools.md) · Previous: [Finding and cutting fonts out of binaries and ROMs](extraction.md)
