**English** | [한국어](outline-fonts.ko.md)

# Outline fonts and Hangul

Up: [Hangul encodings primer](../hangul-encodings.md) · Related: [Outline recipes](../recipes/outline-fonts.md), [Windows bitmap strikes](../recipes/windows.md), [Jamo splitting](../jamo-split.md)

The main [Hangul encodings primer](../hangul-encodings.md) follows fixed-size bitmap fonts from 8-bit ROMs to X11 BDFs
and OS/2 DBCS files. From the late 1980s onward, desktop publishing (DTP), word processors and modern operating systems
shifted to **outline (vector) fonts**, which store mathematical curves instead of pixel grids so one file scales cleanly
to any print or screen resolution. Korean posed the same scale problem for outlines as for bitmaps: thousands of
syllables and Hanja had to fit inside formats originally built for 256-glyph Latin alphabets. Details that could not be
verified from primary specifications or repositories are marked *unverified*.

## Contents

1. [PostScript, Type 1, OCF and CID-keyed fonts](#1-postscript-type-1-ocf-and-cid-keyed-fonts)
2. [HWP (한/글) 2.x and its own outline fonts](#2-hwp-한글-2x-and-its-own-outline-fonts)
3. [TrueType, embedded bitmaps and composite glyphs](#3-truetype-embedded-bitmaps-and-composite-glyphs)
4. [OpenType, Hangul shaping and CJK superfamilies](#4-opentype-hangul-shaping-and-cjk-superfamilies)
5. [How outline fonts tie back to this repository](#5-how-outline-fonts-tie-back-to-this-repository)
6. [References](#6-references)

---

## 1. PostScript, Type 1, OCF and CID-keyed fonts

Adobe's **PostScript** page-description language (1984) drove the first wave of laser printers and DTP imagesetters [1][2].
Its outline formats had to be redesigned twice before East Asian fonts became practical:

- **Type 1 and Type 3 (the 256-slot bottleneck).** Standard **Type 1** fonts store hinted cubic Bézier outlines, while
  **Type 3** fonts allow arbitrary PostScript drawing procedures (including bitmaps) without Type 1 hinting [1][4]. Both
  map 8-bit character codes through a 256-entry `Encoding` vector. A Korean font holding 2,350 KS X 1001 syllables plus
  4,888 Hanja (or all 11,172 modern syllables) cannot fit inside 256 slots [2].
- **OCF / Type 0 composite fonts.** Adobe's first answer was the **Type 0** composite font (**OCF**, Original Composite
  Font format): a parent container font that routes multi-byte input codes to dozens of 256-glyph descendant Type 1
  sub-fonts [2][4]. OCF worked, but splitting one Korean face across many sub-fonts was bulky and hard to maintain [2].
- **CID-keyed fonts and `Adobe-Korea1`.** Adobe replaced OCF with **CID-keyed fonts** (`CIDFont` + `CMap` inside a Type 0
  wrapper) [2][4]. Instead of encoding-specific sub-fonts, every glyph receives a numeric **CID** (Character Identifier)
  defined by a standardised **Character Collection**, and an external **CMap** maps any byte encoding to those CIDs:
  - **`Adobe-Korea1`** (supplements `0`, `1`, `2`, later superseded for modern work by **`Adobe-KR-9`**) standardises
    the Korean CID repertoire — covering KS X 1001 symbols, Hangul syllables, jamo and Hanja [2][3].
  - **CMaps** such as **`KSC-EUC-H`** (horizontal EUC-KR) and **`UniKS-UTF16-H`** (horizontal UTF-16) translate input
    streams into `Adobe-Korea1` CIDs without duplicating outline data [2][3].
- **Korean DTP printers, foundries and "한글 폰트박스".** In 1990s Korean Macintosh DTP (QuarkXPress, PageMaker,
  Apple LaserWriter and QMS PostScript printers), first-generation Korean type foundries — **Sandoll (산돌)**, **Yoon
  Design (윤디자인)**, **Hanyang (한양)** and **Tae System (태시스템)** — supplied PostScript Type 1 / OCF / CID Korean
  families for high-resolution printing [5]. Because downloading multi-megabyte Korean outline fonts over LocalTalk or
  serial lines for every print job was painfully slow, high-end Korean PostScript laser printers ("2-byte printers") and
  imagesetters used resident Korean ROM boards or external/internal font hard-disk units commonly called **한글 폰트박스
  (Hangul Font Box)** to store printer-side PostScript outlines [5]. (In later usage, "폰트박스" also referred to boxed
  CD font packages and modern Korean mobile/web font utilities; exact hardware specifications and model lists of 1990s
  printer font boxes are *unverified* here.)

---

## 2. HWP (한/글) 2.x and its own outline fonts

Before Windows TrueType became universal in Korea, Hancom's **Hangul (아래아한글 / HWP)** word processor shipped its own
proprietary scalable font format, **`.HFT`** (starting with HWP 2.x on DOS and early Windows 3.x) [6]:

- **File names and headers.** Early HWP 2.x distributions shipped `.HFT` files such as `HANMJ.HFT` (Myeongjo),
  `HANGT.HFT` (Gothic), `HANSM.HFT` (Saemmul) and Shinmyeongjo variants (e.g. `FLSMJ.HFT` / `SPSMJ.HFT`) [6]. Direct
  inspection of HWP 3.0 CD files in this repository found 160 `.HFT` files carrying `"HWP 2.0 font file"` or `"Han
  Unified Font File 1.0"` headers ([HWP 1.x and 2.x fonts](../recipes/dos-fonts.md#hwp-1x-and-2x-fonts)).
- **Why Hancom built a jamo-combining vector format.** DOS machines of the early 1990s had tight RAM and floppy/hard
  disk limits, yet HWP supported all 11,172 modern Hangul syllables plus Old Hangul. Storing complete outlines for every
  syllable did not fit, so HWP 2.x's `.HFT` format stored scalable vector/stroke descriptions of jamo pieces and
  composed syllables on the fly for both screen display (graphics mode) and dot-matrix / laser printers [6]. (Because
  `.HFT` is closed and undocumented publicly, its exact internal curve encoding and whether later `.HFT` files mixed
  precomposed syllables with jamo pieces are *unverified* here; this repository does not decode `.HFT`.)
- **Transition to TrueType.** As Windows 95 and TrueType took over, standard `.TTF` fonts could be shared across every
  application, whereas `.HFT` worked only inside HWP. Modern Hancom Office still bundles legacy `.HFT` files (such as
  `HMKSM.HFT`) behind an optional compatibility toggle so old public-sector documents keep identical line breaks, while
  standard documents use `.TTF`/`.OTF` [6].

---

## 3. TrueType, embedded bitmaps and composite glyphs

Apple developed **TrueType** in the late 1980s and cross-licensed it to Microsoft for Windows 3.1 (1992) as an open
alternative to Adobe Type 1 [7]. TrueType stores quadratic B-spline outlines in the **`glyf`** table inside an **`sfnt`**
container, paired with a stack-based bytecode **hinting** engine (`fpgm`, `prep`, `cvt`) that snaps stems to pixel
boundaries [7][8].

- **Windows 3.1 / 95 Korean core fonts and embedded bitmaps.** Korean Windows 3.1 and Windows 95 bundled four core
  TrueType families — **Gulim (굴림)**, **Dotum (돋움)**, **Batang (바탕)** and **Gungsuh (궁서)** (distributed in
  TrueType Collections `gulim.ttc` and `batang.ttc`, designed with Hanyang Information & Communication) [9]. At 9–16 pt
  on 1990s VGA/SVGA CRT monitors (72–96 dpi), rasterising complex Hangul outlines directly looked muddy even with
  TrueType hinting. Microsoft therefore embedded hand-tuned 1 bpp bitmap **strikes** directly inside the `.ttc` files
  using the **`EBLC`** (Embedded Bitmap Location) and **`EBDT`** (Embedded Bitmap Data) tables (`bloc`/`bdat` on Apple
  Mac) [8]. At small sizes (12–21, 24, 25 ppem in Windows 95; 11–21, 24, 25 ppem in Windows XP), Windows bypassed the
  outlines and drew those embedded bitmaps directly — see [Windows TrueType embedded strikes](../recipes/windows.md#windows-truetype-embedded-strikes-95-and-xp).
- **Composite glyphs (`glyf` components) as jamo pieces.** TrueType's `glyf` table allows a **composite glyph** to
  reference other glyphs by glyph ID with per-component `(x, y)` offsets or transforms [8]. Many modern Korean TrueType
  fonts — especially the 8,822 non-KS syllables of families such as **Nanum**, **KoPub**, **D2Coding** and **Galmuri**
  — build syllables as `glyf` composites of jamo-piece sub-glyphs rather than drawing 11,172 separate outlines (whether
  specific commercial releases of KoPub or D2Coding use composites across all 11,172 or only non-KS syllables depends on
  the font build; this repository verifies composite structure per input file via `fontTools` in
  [TrueType fonts that already carry jamo](../recipes/outline-fonts.md#truetype-fonts-that-already-carry-jamo)). In this
  repository, those component outlines (and Mac 7.1.2/7.5.3 plane/strike pairs) also serve as pixel-accurate **ground
  truth** for evaluating jamo splitting — see [Jamo splitting](../jamo-split/learned-split.md#71-ground-truth).

---

## 4. OpenType, Hangul shaping and CJK superfamilies

**OpenType** (jointly developed by Microsoft and Adobe from 1996) unifies TrueType and PostScript inside the `sfnt`
container [8]:

- **`glyf` vs `CFF` outlines.** An OpenType file carries either TrueType quadratic outlines in `glyf` (usually `.ttf`)
  or PostScript Type 1-derived cubic outlines in **`CFF`** / `CFF2` (Compact Font Format, usually `.otf`, often
  CID-keyed for CJK) [2][8].
- **Hangul shaping (`ccmp`, `ljmo`, `vjmo`, `tjmo`) and Old Hangul.** Modern Hangul syllables have precomposed Unicode
  code points (`U+AC00..U+D7A3`), so a font can map them directly via `cmap`. **Old Hangul (옛한글)** has millions of
  possible archaic combinations and no precomposed block; Unicode encodes it as sequences of conjoining jamo
  (`U+1100..U+11FF`, Hangul Jamo Extended-A `U+A960..U+A97F`, Extended-B `U+D7B0..U+D7FF`). OpenType's **`GSUB`**
  table lets shaping engines (HarfBuzz, DirectWrite, Core Text) assemble those sequences into square syllable blocks
  through four features [10]:
  - **`ccmp`** (Glyph Composition/Decomposition): runs first to cluster or decompose base jamo.
  - **`ljmo`** (Leading Jamo Forms): selects the positional form of the initial consonant (초성).
  - **`vjmo`** (Vowel Jamo Forms): selects the positional form of the medial vowel (중성).
  - **`tjmo`** (Trailing Jamo Forms): selects the positional form of the final consonant (종성).
- **Pan-CJK superfamilies and variable fonts.** OpenType's 65,535-glyph limit per font enabled Pan-CJK superfamilies
  such as Adobe's **Source Han Sans** and Google's **Noto Sans CJK** (sharing the same glyph design across Korean,
  Japanese, Simplified and Traditional Chinese, including full modern Hangul and Old Hangul jamo shaping) [11].
  **OpenType Variable Fonts** (`fvar`, `gvar`/`CFF2`) store continuous design axes such as weight (`wght`) in a single
  file; static instances are cut with tools like `fontTools.varLib.instancer` before bitmap rasterisation [12].

---

## 5. How outline fonts tie back to this repository

SVF is a pre-rasterised bitmap format, so outline fonts enter this repository in two ways: (1) **rasterisation** into
precomposed 1/2/8 bpp faces (`mkfont.py`), downscaled faces (`svfscale.py`), or fitted jamo sets (`jamoset.py`,
`jamohybrid.py`, `jamovec.py`), including static instancing of variable fonts and unpacking of `.ttc`/`.otc` collections
— see [Outline fonts recipes](../recipes/outline-fonts.md); and (2) **ground-truth jamo pieces**, where composite
`glyf` outlines and `GSUB` jamo-shaping fonts provide exact piece boundaries for `jamovec.py --components`, `--mask-font`,
and learned-split evaluation — see [Jamo splitting](../jamo-split.md).

---

## 6. References

[1] [Adobe Type 1 Font Format Specification (PDF)](https://adobe-type-tools.github.io/font-tech-notes/pdfs/T1_SPEC.pdf) and [Adobe Font Technical Notes](https://adobe-type-tools.github.io/font-tech-notes/)  
[2] Ken Lunde, *CJKV Information Processing*, 2nd ed., O'Reilly Media, 2008 (PostScript Type 1/3, OCF/Type 0, CID-keyed fonts, Adobe-Korea1, CMaps, TrueType and OpenType CJK).  
[3] [Adobe CMap Resources (`KSC-EUC-H`, `UniKS-UTF16-H`)](https://github.com/adobe-type-tools/cmap-resources) and [Adobe-KR Character Collection](https://github.com/adobe-type-tools/Adobe-KR)  
[4] [Wikipedia: PostScript fonts](https://en.wikipedia.org/wiki/PostScript_fonts) and [Wikipedia: CID-keyed font](https://en.wikipedia.org/wiki/CID-keyed_font)  
[5] [ET News: Korean DTP and font history](https://www.etnews.com/201209110614)  
[6] [Hancom Office documentation](https://www.hancom.com/) and repository file inspection in [HWP 1.x and 2.x fonts](../recipes/dos-fonts.md#hwp-1x-and-2x-fonts)  
[7] [Wikipedia: TrueType](https://en.wikipedia.org/wiki/TrueType) and [Apple TrueType Reference Manual](https://developer.apple.com/fonts/TrueType-Reference-Manual/)  
[8] [Microsoft OpenType Specification: `glyf`](https://learn.microsoft.com/en-us/typography/opentype/spec/glyf), [`EBLC`](https://learn.microsoft.com/en-us/typography/opentype/spec/eblc), [`EBDT`](https://learn.microsoft.com/en-us/typography/opentype/spec/ebdt), [`CFF`](https://learn.microsoft.com/en-us/typography/opentype/spec/cff)  
[9] [Microsoft Typography: Batang](https://learn.microsoft.com/en-us/typography/font-list/batang) and [Gulim](https://learn.microsoft.com/en-us/typography/font-list/gulim)  
[10] [Microsoft OpenType: Developing OpenType Fonts for Korean Hangul (`ccmp`, `ljmo`, `vjmo`, `tjmo`)](https://learn.microsoft.com/en-us/typography/script-development/hangul)  
[11] [Adobe Source Han Sans](https://github.com/adobe-fonts/source-han-sans) and [Google Noto CJK](https://github.com/notofonts/noto-cjk)  
[12] [Microsoft OpenType Font Variations Overview](https://learn.microsoft.com/en-us/typography/opentype/spec/otvaroverview) and [fontTools `varLib.instancer`](https://fonttools.readthedocs.io/en/latest/varLib/instancer.html)

---

Up: [Hangul encodings primer](../hangul-encodings.md) · Next: [Johab and jamo sets](../jamo-sets.md)
