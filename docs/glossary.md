**English** | [한국어](glossary.ko.md)

# Glossary: encoding, font and SVF terms

Plain definitions for the character-encoding, typography and repository-specific terms used across `svf-fonts`.
Each entry names the English and Korean terms, defines it in 1–3 sentences with a short example where helpful, and links
to where this repository uses it. Start with [Hangul encodings](hangul-encodings.md) for narrative context.

## Contents

1. [Text and encodings](#1-text-and-encodings)
2. [Fonts and rendering](#2-fonts-and-rendering)
3. [Terms of this repository](#3-terms-of-this-repository)

---

## 1. Text and encodings

### Character (문자)
An abstract unit of text such as the letter `A`, the Hangul syllable `한`, or a space. A character is a meaning, not a
particular picture or byte sequence. See [Hangul encodings](hangul-encodings.md#1-sbcs-and-dbcs).

### Character set (문자 집합)
A finite collection of characters chosen for a script or standard, without yet assigning numbers to them. For example,
the 11,172 modern Hangul syllables form a character set. See [Johab as a character set](jamo-sets/character-set.md#11-two-ways-2350-and-11172-syllables).

### Coded character set (부호화 문자 집합)
A character set in which every character is assigned a unique integer code point. KS X 1001 and Unicode are coded
character sets (for example, `한` = `U+D55C` in Unicode). See [Hangul encodings](hangul-encodings.md#2-ks-x-1001-and-euc-kr-the-94-x-94-grid).

### Code page (코드 페이지: CP437, CP949, CP1361)
A numbered legacy encoding table used by DOS, OS/2 and Windows. `CP437` is the original 1-byte IBM PC ASCII + box-drawing
set; `CP949` is Korean extended Wansung (11,172 Hangul syllables); `CP1361` is Windows Johab. See
[Hangul encodings](hangul-encodings.md#3-cp949-uhc-adding-the-other-8822-syllables).

### Code point (코드 포인트)
The integer number assigned to a character in a coded character set. Unicode writes code points in hex after `U+`, such
as `U+0041` (`A`) or `U+AC00` (`가`). See [Unicode and encoding forms](jamo-sets/character-set.md#112-unicode-and-encoding-forms).

### Code unit (코드 단위)
The fixed-width storage element an encoding uses to represent a code point: 8-bit bytes in UTF-8, 16-bit words in
UTF-16, or 32-bit words in UTF-32. `U+F0000` takes four code units in UTF-8 (`F3 B0 80 80`) and two in UTF-16 (`DB80 DC00`).
See [Unicode and encoding forms](jamo-sets/character-set.md#112-unicode-and-encoding-forms).

### Encoding (인코딩)
The rule that turns characters or code points into raw bytes and back. The same character `한` encodes as `C7 D1` in
EUC-KR/CP949, `D0 65` in Johab, and `ED 95 9C` in UTF-8. See [Hangul encodings](hangul-encodings.md).

### SBCS, DBCS and MBCS (SBCS·DBCS·MBCS)
Single-, double- and multi-byte character sets. An **SBCS** uses 1 byte per character (at most 256 slots, like ASCII or
CP437); a **DBCS** mixes 1-byte ASCII with 2-byte East Asian characters (EUC-KR, CP949); an **MBCS** generalizes to
variable byte lengths (1–4 bytes in UTF-8). See [SBCS and DBCS](hangul-encodings.md#1-sbcs-and-dbcs).

### Lead byte and trail byte (선행 바이트와 후행 바이트)
The first and second bytes of a 2-byte DBCS character. In EUC-KR `한` (`C7 D1`), `0xC7` is the lead byte and `0xD1` is
the trail byte. See [SBCS and DBCS](hangul-encodings.md#1-sbcs-and-dbcs).

### Row and cell (구와 점 / 행과 열)
The two coordinates of an ISO 2022 94 × 94 grid (1–94 each). In KS X 1001, `가` sits at row 16, cell 1 (`0x3021` in GL,
`0xB0A1` in EUC-KR). See [KS X 1001 and EUC-KR](hangul-encodings.md#2-ks-x-1001-and-euc-kr-the-94-x-94-grid).

### EUC-KR (EUC-KR)
Extended Unix Code for Korean: 1-byte ASCII (`0x00–0x7F`) paired with KS X 1001 shifted to `0xA1–0xFE × 0xA1–0xFE`. It
assigns two-byte codes to 2,350 precomposed Hangul syllables plus symbols and 4,888 Hanja. See
[KS X 1001 and EUC-KR](hangul-encodings.md#2-ks-x-1001-and-euc-kr-the-94-x-94-grid).

### UHC (통합형 한글 코드, CP949)
Unified Hangul Code, Microsoft's superset of EUC-KR (Windows CP949) that adds the remaining 8,822 modern Hangul syllables
using lead bytes `0x81–0xC6` and ASCII-overlapping trail bytes. See [CP949 (UHC)](hangul-encodings.md#3-cp949-uhc-adding-the-other-8822-syllables).

### Johab (조합형, CP1361)
A 16-bit Korean encoding (KS C 5601-1992 Annex 3, CP1361) packing initial, medial and final jamo into `1 + 5 + 5 + 5`
bits so all 11,172 syllables fit directly (for example, `한` = `0xD065`). The word also refers to jamo-combining fonts.
See [Johab (CP1361)](hangul-encodings.md#4-johab-cp1361-a-16-bit-bit-field-not-a-grid) and [Johab and jamo sets](jamo-sets.md); a Hangul display card that keeps a Johab font in ROM is read in [TriGem (Sambo) ELITE](recipes/sambo-elite.md#trigem-sambo-elite-hangul-display-card).

### Unicode (유니코드)
The universal coded character set (`U+0000..U+10FFFF`), jointly maintained with ISO/IEC 10646. It defines both all 11,172
precomposed Hangul syllables (`U+AC00..U+D7A3`) and conjoining jamo (`U+1100..U+11FF`). See
[Unicode and encoding forms](jamo-sets/character-set.md#112-unicode-and-encoding-forms).

### UTF-8 (UTF-8)
A variable-length (1–4 byte) Unicode encoding that keeps ASCII unchanged and is self-synchronizing. Every Korean syllable
in `U+AC00..U+D7A3` takes 3 bytes (`한` = `ED 95 9C`). The C and web renderers accept UTF-8 input; see
[C renderer guide](c-renderer-guide/drawing-and-targets.md#72-marks-advances-invalid-utf-8).

### UTF-16 (UTF-16)
A Unicode encoding using one 16-bit code unit for BMP characters (`U+0000..U+FFFF`) and a surrogate pair (two 16-bit
units) for supplementary planes (`U+10000..U+10FFFF`, such as SVF's plane-15 piece IDs). See
[Unicode and encoding forms](jamo-sets/character-set.md#112-unicode-and-encoding-forms).

### Precomposed and combining (완성형과 조합형)
A **precomposed (완성형)** code or font stores each Hangul syllable as one indivisible unit (`가`, `각`, ...). A
**combining (조합형)** code or font represents a syllable from its initial, medial and final jamo (`ㄱ` + `ㅏ`). See
[Johab and jamo sets](jamo-sets.md).

### Jamo (자모: 초성·중성·종성)
The individual consonant and vowel letters of Hangul: **initial** (초성, 19 modern), **medial** (중성, 21 modern) and
optional **final** (종성, 27 modern + none = 28). Combining `ㅎ` + `ㅏ` + `ㄴ` forms `한`. See
[Johab as a character set](jamo-sets/character-set.md#11-two-ways-2350-and-11172-syllables).

### Syllable block (음절 블록 / 모아쓰기)
The square 2D cluster formed when an initial, a medial and an optional final jamo are arranged together into one Hangul
character, such as `한` or `쀍`. See [Sets: a jamo's shape depends on where it sits](jamo-sets/sets-and-systems.md#22-sets-a-jamos-shape-depends-on-where-it-sits).

### Fill code (채움 코드 / 채움 문자)
A placeholder value meaning "no jamo in this slot". In Johab bit fields, fill values are initial `1`, medial `2` and
final `1` (no final); in KS X 1001, `0xA4D4` (`U+3164`) is the Hangul Filler starting an 8-byte composition sequence.
See [Johab (CP1361)](hangul-encodings.md#4-johab-cp1361-a-16-bit-bit-field-not-a-grid).

### Compatibility jamo (호환 자모)
Standalone Hangul letters in Unicode `U+3131..U+318E` (inherited from KS X 1001 row 4), used when writing isolated
letters like `ㄱ` or `ㅡ` rather than conjoining jamo sequences. See [KS X 1001](recipes.md#ks-x-1001).

### Locale (로케일)
An operating-system setting naming language, region and character encoding, such as `ko_KR.EUC-KR` or `ko_KR.UTF-8`. It
controls character classification, sorting, message translation and font fallback. See
[X Window and Unix](hangul-encodings.md#82-x-window-and-unix).

### IME / input method (입력기)
Software that turns sequences of keystrokes (such as 2-beolsik or 3-beolsik keys) into composed Hangul syllables or Hanja
before passing text to an application. Examples include `ibus-hangul`, `fcitx-hangul` and Classic Mac's KLK input
methods. See [Beyond the PC](hangul-encodings.md#8-beyond-the-pc-classic-mac-x-window--unix-and-os2).

### XIM (XIM)
X Input Method, the X11 client-server protocol that connects X applications to external input-method servers such as Ami
and Nabi. See [X Window and Unix](hangul-encodings.md#82-x-window-and-unix).

### Transcoding (트랜스코딩 / 인코딩 변환)
Converting text bytes from one character encoding to another without changing the underlying characters, for example
decoding EUC-KR bytes to Unicode and re-encoding as UTF-8 (`iconv`). See [X Window and Unix](hangul-encodings.md#82-x-window-and-unix).

### Mojibake (모지바케 / 문자 깨짐)
Garbled text produced when bytes encoded in one scheme (such as EUC-KR, CP949 or MacKorean) are decoded with a different
one (such as ISO 8859-1 or UTF-8). See [Classic Mac OS](hangul-encodings.md#81-classic-mac-os-hangultalk-worldscript-and-mackorean).

---

## 2. Fonts and rendering

### Glyph (글리프)
A specific visual shape stored in a font, such as one pixel bitmap or vector outline. One character can map to several
glyphs (positional variants, ligatures), and several characters can share one glyph. See [SVF specification](../spec/SVF.md#glossary).

### Glyph index / glyph ID (GID, 글리프 인덱스·글리프 ID)
The 0-based integer slot number identifying a glyph inside a font file (distinct from its Unicode code point). In
TrueType/OpenType, GID `0` is `.notdef`. See [Outline fonts and Hangul](hangul-encodings/outline-fonts.md#3-truetype-embedded-bitmaps-and-composite-glyphs).

### `cmap` / character-to-glyph mapping (문자-글리프 매핑)
The table inside a font that translates character codes (such as Unicode code points or MacKorean codes) into glyph IDs.
Legacy raw DOS fonts and Windows `.FNT` files often lack a Unicode `cmap`. See [Bitmap fonts recipe](recipes/bitmap-fonts.md#windows-fnt-and-fon).

### Bitmap font and outline font (비트맵 폰트와 아웃라인 폰트)
A **bitmap font** stores fixed-size grids of pixels for specific pixel sizes (such as BDF, PCF, `fbit`, SVF). An
**outline font** stores scalable mathematical curves (PostScript, TrueType, OpenType) rasterised on demand. See
[Outline fonts and Hangul](hangul-encodings/outline-fonts.md).

### Strike (스트라이크)
One complete bitmap size inside a multi-size font (for example, the 16 ppem bitmap set embedded in `gulim.ttc`). See
[Embedded bitmap strikes](recipes/bitmap-fonts.md#embedded-bitmap-strikes).

### `ppem` (pixels per em)
The target rasterisation size measured in pixels across one `em` square (for example, `16 ppem` draws a 16-pixel nominal
body height). See [Windows TrueType embedded strikes](recipes/windows.md#windows-truetype-embedded-strikes-95-and-xp).

### `em` and units per em (em과 UPM)
The design coordinate square of an outline font, divided into integer **units per em (UPM)** (typically 1,000 in CFF/Type
1 or 2,048 in TrueType). Scaling multiplies design coordinates by `ppem / UPM`. See
[Outline fonts and Hangul](hangul-encodings/outline-fonts.md#3-truetype-embedded-bitmaps-and-composite-glyphs).

### Advance (전진 폭)
The horizontal distance in pixels the drawing pen moves right after drawing a glyph. Advance can be smaller than ink
width on overhanging or italic glyphs; see [fontmetrics.py](tools/inspection-and-build.md#toolsfontmetricspy).

### Bearing (베어링: LSB / RSB)
The horizontal offset between the pen position and the glyph's ink box: **LSB** (left side bearing, `bearing_x`) from pen
x to the left ink edge, and **RSB** from the right ink edge to the next pen x. See [SVF specification](../spec/SVF.md#per-glyph-dy-header-bytes-17-and-18-metrics-byte-3).

### Baseline (기준선)
The horizontal line that characters sit on (`y` passed to `svf_draw_utf8`). Latin letters rest on the baseline with
descenders (`g`, `p`) hanging below; Korean syllables align their bottom slightly below or on it. See
[Baseline, vertical shift and clipping](recipes/outline-fonts.md#baseline-vertical-shift-and-clipping).

### Ascent and descent (어센트와 디센트)
**Ascent** is the distance in pixels above the baseline to the top of the cell; **descent** is the distance below the
baseline (`cell_h = ascent + descent`, e.g. `14 + 2 = 16`). See
[Measuring before drawing](c-renderer-guide/drawing-and-targets.md#73-measuring-before-drawing).

### Cell and bounding box (셀과 경계 상자)
The **cell** (`cell_w × cell_h`) is the nominal grid box of an SVF face; the **bounding box** (ink box) is the tightest
rectangle holding a glyph's non-zero pixels, which SVF crops to save space. See [SVF specification](../spec/SVF.md#cells-layout-bytes-and-reserved-bytes).

### Monospace and proportional (고정폭과 가변폭)
A **monospace** font gives glyphs a fixed advance (often 8 px Latin and 16 px Hangul in terminal/DOS faces). A
**proportional** font gives each glyph its own advance (`i` narrower than `W`). See [Renderer design](../spec/renderer-design.md).

### 1 bpp, grey (2 bpp, 8 bpp) and anti-aliasing (비트 깊이와 안티앨리어싱)
Bits per pixel stored for each glyph pixel: **1 bpp** is on/off monochrome, **2 bpp** stores 4 coverage levels (0, 85,
170, 255), and **8 bpp** stores 256 coverage levels. **Anti-aliasing** uses intermediate levels on edges to soften jagged
diagonals and curves. See [Anti-aliasing](anti-aliasing.md).

### Hinting (힌팅)
Instructions (TrueType bytecode) or heuristics (FreeType auto-hinter) that nudge outline strokes onto the pixel grid so
small text stays crisp and even (`mkfont.py --mono-hint`). See [Why small text looks jagged at 1 bpp](anti-aliasing.md#12-why-small-text-looks-jagged-at-1-bpp).

### Rasteriser (래스터라이저)
The engine (such as FreeType) that converts scalable vector outlines into a pixel bitmap or coverage buffer at a given
`ppem`. See [What anti-aliasing is](anti-aliasing.md#11-coverage-how-much-of-a-pixel-the-glyph-covers).

### Composite glyph / component (합성 글리프 / 컴포넌트)
A TrueType `glyf` entry built by referencing two or more sub-glyphs (**components**) with offsets rather than repeating
their outlines. Many Korean TTFs compose syllables from jamo components; see
[TrueType fonts that already carry jamo](recipes/outline-fonts.md#truetype-fonts-that-already-carry-jamo).

### Embedded bitmap (`EBLC`/`EBDT`, `bloc`/`bdat`, 내장 비트맵)
Hand-tuned pixel strikes stored inside a TrueType/OpenType font (`EBLC`/`EBDT` on Windows/OpenType, `bloc`/`bdat` on
Apple) so small sizes look sharp without outline rasterisation. See
[TrueType, embedded bitmaps and composite glyphs](hangul-encodings/outline-fonts.md#3-truetype-embedded-bitmaps-and-composite-glyphs).

### `sfnt` (`sfnt`)
The table-based binary container format shared by TrueType (`.ttf`), OpenType (`.otf`), and collections (`.ttc`,
`.otc`, `.dfont`). A header directory points to named 4-byte tables such as `cmap`, `glyf`, `CFF `, `GSUB` and `EBDT`.
See [Outline fonts and Hangul](hangul-encodings/outline-fonts.md#3-truetype-embedded-bitmaps-and-composite-glyphs).

### TrueType (TrueType)
Apple/Microsoft's outline font format using quadratic B-splines (`glyf`) and bytecode hinting inside an `sfnt` file
(`.ttf`, `.ttc`). See [Outline fonts and Hangul](hangul-encodings/outline-fonts.md#3-truetype-embedded-bitmaps-and-composite-glyphs).

### OpenType (OpenType)
Microsoft/Adobe's extension of `sfnt` supporting either TrueType (`glyf`) or PostScript (`CFF`/`CFF2`) outlines plus
advanced layout tables (`GSUB`, `GPOS`) and variable font axes. See
[Outline fonts and Hangul](hangul-encodings/outline-fonts.md#4-opentype-hangul-shaping-and-cjk-superfamilies).

### `CFF` (Compact Font Format)
Adobe's compact binary representation of PostScript Type 1/CID cubic Bézier outlines stored inside `.otf` OpenType
files. See [OpenType CFF (`.otf`)](recipes/outline-fonts.md#opentype-cff-otf).

### Type 1 (Type 1)
Adobe's original hinted PostScript cubic outline font format, limited to 256-entry encoding vectors until wrapped by OCF
(Type 0) or replaced by CID-keyed fonts and OpenType CFF. See
[PostScript, Type 1, OCF and CID-keyed fonts](hangul-encodings/outline-fonts.md#1-postscript-type-1-ocf-and-cid-keyed-fonts).

### CID (문자 식별자)
Character Identifier: a numeric glyph index defined by an Adobe Character Collection such as `Adobe-Korea1`, decoupled
from text encoding by external CMaps (`KSC-EUC-H`, `UniKS-UTF16-H`). See
[PostScript, Type 1, OCF and CID-keyed fonts](hangul-encodings/outline-fonts.md#1-postscript-type-1-ocf-and-cid-keyed-fonts).

### BDF (BDF)
Adobe's human-readable text Bitmap Distribution Format (`.bdf`), storing each glyph as hex rows with `ENCODING` and
`DWIDTH`. Used widely in X11 and as an intermediate format in this repository (`bdfface.py`, `rawcarve.py bdf`). See
[Bitmap fonts recipe](recipes/bitmap-fonts.md).

### PCF (PCF)
Portable Compiled Format (`.pcf`, `.pcf.gz`), the binary compiled form of X11 bitmap fonts. `maker/srcprep.py pcf-bdf`
converts PCF back to BDF. See [Korean fonts from X Window and Unix](recipes/x-window.md).

### FNT / FON (FNT·FON)
Legacy Microsoft Windows raster bitmap font files (`.FNT` single strike; `.FON` DLL container). FreeType exposes no
Unicode map for Korean `.FNT`/`.FON` files; see [Windows FNT and FON](recipes/bitmap-fonts.md#windows-fnt-and-fon).

### `NFNT` (`NFNT`)
Classic Mac OS bitmap font resource (successor to `FONT`), used for Latin strikes alongside Korean `fbit` resources in
HangulTalk. See [Classic Mac Korean bitmap fonts](recipes/classic-mac.md).

### `fbit` (`fbit`)
Classic Mac OS HangulTalk bitmap font resource storing Korean jamo pieces (653 pieces with `fdef` rules in HangulTalk
1.0; type-3 `fbit` + `HTBL` table in HangulTalk 7.1.x). See [Classic Mac Korean bitmap fonts](recipes/classic-mac.md).

### XLFD (XLFD)
X Logical Font Description, the 14-field hyphen-separated font name used in classic X11, ending in `CHARSET_REGISTRY` and
`CHARSET_ENCODING` (for example `-daewoo-gothic-medium-r-normal--16-120-100-100-c-160-ksc5601.1987-0`). See
[X Window and Unix](hangul-encodings.md#82-x-window-and-unix).

### Fontset (`XFontSet`, 폰트셋)
An Xlib grouping of multiple XLFD fonts so one draw call (`XmbDrawString`) draws both ASCII (`iso8859-1`) and Korean
(`ksc5601.1987-0`) for the active locale. See [X Window and Unix](hangul-encodings.md#82-x-window-and-unix).

### Fallback font (대체 폰트)
A secondary font consulted automatically when the primary font lacks a requested character (managed by `fontconfig` on
modern Linux or by a fallback chain in SVF). See [Fallback chains](c-renderer-guide/drawing-and-targets.md#71-fallback-chains).

### Face (서체 개체)
In typography, one specific style and weight of a family (such as *NanumGothic Bold*). For SVF's file meaning, see
[Face (SVF `.SVF` file)](#face-svf-svf-file-페이스) below.

### Family (패밀리 / 서체 가족)
A group of related typefaces sharing a design across weights and styles, such as *NanumGothic* (Regular, Bold,
ExtraBold). See [Faces of svf/](recipes/svf-faces.md#families).

### Weight (굵기)
Stroke thickness of a typeface (Light, Regular, Medium, Bold, Black; numeric OpenType `wght` axis 100–900). See
[Variable fonts](recipes/outline-fonts.md#variable-fonts).

### Style (스타일)
Visual variant within a family, such as Upright (Regular/Roman), Italic or Oblique.

### Ligature (합자)
A single glyph replacing two or more adjacent characters (such as `fi` in Latin or conjoined forms via `GSUB`). SVF does
not perform general ligature shaping; see [Renderer design](../spec/renderer-design.md).

### Shaping (셰이핑)
The layout step (performed by engines like HarfBuzz) that maps character sequences to positioned glyph IDs using OpenType
rules (such as assembling Old Hangul jamo via `ljmo`/`vjmo`/`tjmo`). See
[OpenType, Hangul shaping and CJK superfamilies](hangul-encodings/outline-fonts.md#4-opentype-hangul-shaping-and-cjk-superfamilies).

### `GSUB` (`GSUB`)
The OpenType Glyph Substitution table that replaces input glyphs with alternate or composed glyphs under language/script
features (`ccmp`, `ljmo`, `vjmo`, `tjmo`). See [OpenType, Hangul shaping and CJK superfamilies](hangul-encodings/outline-fonts.md#4-opentype-hangul-shaping-and-cjk-superfamilies).

---

## 3. Terms of this repository

### SVF (SVFN)
The repository's binary bitmap font format (current version **SVFN v3**, magic `SVFN`), supporting 1/2/8 bpp precomposed
faces and jamo-set faces with cropped glyph records and per-glyph `dy`. See [SVF specification](../spec/SVF.md).

### Face (SVF `.SVF` file, 페이스)
One compiled `.SVF` file at one pixel size and bit depth (for example `svf/dos/NEODG16.SVF`), which may be precomposed or
a jamo set and travels alongside its licence `.TXT`. See [SVF specification](../spec/SVF.md#glossary).

### Kind (타깃 종류)
An `svf_target_kind` pixel output format supported by the C renderer: `MONO_PAGE`, `MONO_ROW`, `GRAY8`, `GRAY` (1/2/4/8
bits), `INDEXED8`, `RGB565`, `RGB555`, `XRGB8888`, `RGB888`, or `COVERAGE_CB`. See
[Targets: where the pixels go](c-renderer-guide/drawing-and-targets.md#8-targets-where-the-pixels-go).

### Piece (조각)
One stored jamo bitmap (an initial, medial or final variant) inside a jamo-set SVF face, keyed in plane 15 (`U+F0000+n`)
and overlaid with two other pieces to draw a Hangul syllable. See [SVF JSET format](jamo-sets/jset-format.md#41-the-model).

### Set (벌)
A positional variant group of jamo pieces chosen according to the neighbouring jamo in a syllable (for example, `8×4×4`
has 8 initial sets, 4 medial sets and 4 final sets). See [Sets: a jamo's shape depends on where it sits](jamo-sets/sets-and-systems.md#22-sets-a-jamos-shape-depends-on-where-it-sits).

### `JSET` (`JSET`)
The jamo-set composition block inside an SVF file that maps each `(initial, medial, final)` triple to piece glyph IDs.
Version 1 stores byte tables (default), version 2 bit-packs them, and version 3 holds `JMAP`/`LIST`. See
[SVF JSET v1, v2 and BIG](jamo-sets/jset-format.md).

### `JMAP` (`JMAP`)
JSET version 3's direct syllable-to-piece lookup table (dense for all 11,172 syllables or `SPARSE` for a subset such as
KS 2,350), used when piece selection does not reduce cleanly to class rules (for example HangulTalk 7.1 `HTBL`). See
[Version 3: JMAP, LIST and Seoul12](jamo-sets/jmap-and-list.md).

### `LIST` (`LIST`)
An optional small exception overlay (at most 255 entries, built with `jamoexc.py`) inside a `JMAP` block that overrides
specific awkward syllables with custom piece triples or whole glyphs while a base JSET handles the rest. See
[Version 3: JMAP, LIST and Seoul12](jamo-sets/jmap-and-list.md) and [`jamoexc.py`](tools/jamo-hybrid-and-patch.md#toolsjamoexcpy).

### `BIG` (`SVF_JSET_BIG`)
Extended JSET table limits (up to 128/128/64 sets and 19×28 classes, vs standard 32/24/16 sets and 12×12 classes),
enabled in `jamohybrid.py --big` and read by C builds with `SVF_JSET_BIG=1`. See
[BIG: only the limits](jamo-sets/jset-format.md#52-big-only-the-limits).

### Lead class and tail class (초성 갈래와 종성 갈래)
Groupings of initial consonants (**lead classes**, up to 12 standard / 19 BIG) and final consonants (**tail classes**,
up to 12 standard / 28 BIG) that share the same set-selection behaviour, keeping JSET tables compact. See
[Sets and systems](jamo-sets/sets-and-systems.md) and [JSET block layout](jamo-sets/jset-format.md#42-block-layout).

### Split (자모 분리)
Decomposing a precomposed Korean font into a jamo set of reusable initial, medial and final pieces (`jamoset.py`,
`jamovec.py`, `jamohybrid.py`). See [Jamo splitting](jamo-split.md) and [Hands-on guide](jamo-split-guide.md).

### Jamo set (자모 세트)
An SVF face with flags bit 1 set that stores jamo pieces plus a `JSET` block and composes all 11,172 modern Hangul
syllables on the fly (typically ~1/6 the size of a 2,350-syllable precomposed face). See [Johab and jamo sets](jamo-sets.md); DOS Hangul BIOS drivers that hold one are in [DOS Hangul BIOS drivers](recipes/hangul-drivers.md#hangul-drivers-summary).

### Recipe (레시피)
A documented, tested command sequence in `docs/recipes/` turning one kind of source font (outline, BDF, DOS raw, ROM,
OS/2, Windows, Classic Mac) into an SVF face with measured outputs; a font card's ROM is the case of [OMNI BLACKBOX Plus](recipes/omni-blackbox.md). See [Recipes index](recipes.md).

### Maker (`SVF maker`)
The local HTTP server (`maker/server.py`) and Electron desktop app (`desktop/`) that detect input font formats, run the
repository's conversion tools, and preview output faces via WebAssembly. See [Desktop app](desktop-app.md) and
[Maker desktop](maker-desktop.md).

### Approach P (`approach P`)
A 2026-10 experimental small-size splitting attempt that placed native prototype pieces within ±1 px under 228 features;
discarded after visual inspection showed an automatic judge had favoured broken pieces. See
[Problems met and what was learned](jamo-split/limits-and-lessons.md#6-problems-met-and-what-was-learned).

### Identity gate (정체 관문)
Hard structural checks in `jamohybrid.py` (mass, extent, holes, bars, ticks, stubs, slant, `ㄲ`/`ㄸ`/`ㅃ` bar separation)
that refuse piece merges which distort a jamo into a different letter. See
[Identity gates](jamo-split/learned-split.md#75-identity-gates).

### Union / orphan ink (합집합 잉크·고아 잉크)
During jamo splitting and bounding-box calculation, **union ink** is the combined ink envelope across all syllables (or
pieces overlaid in a cell), while **orphan ink** refers to source pixels not cleanly claimed by any jamo piece (for
example, strokes touching across jamo boundaries or a blank medial `ㅡ` whose bar was absorbed into the initial). See
[Fitting a jamo set](jamo-split/fitting.md) and [Why pixel fitting splits wrongly](jamo-split/learned-split.md#72-why-pixel-fitting-splits-wrongly).

### Oracle (오라클)
A trusted reference implementation whose exact pixel bytes verify another implementation — for example, `tools/svfline.py`
and `tools/vesa_lines.py` serve as byte-for-byte pixel oracles for the C renderer and DOS/WASM ports. See
[`tools/vesa_lines.py`](tools/inspection-and-build.md#toolsvesa_linespy) and [`c/README.md`](../c/README.md).

---

[Hangul encodings primer](hangul-encodings.md) · [Johab and jamo sets](jamo-sets.md) · [Project overview](../README.md)
