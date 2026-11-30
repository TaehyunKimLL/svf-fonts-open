**English** | [한국어](tools.ko.md)

# Tools

Reference for command-line tools that read fonts, create or convert [SVFN](glossary.md#svf-svfn) [faces](glossary.md#face-svf-svf-file-페이스), and inspect them.
For the format and terminology, see the [SVF specification](../spec/SVF.md) and [Glossary](glossary.md);
for composition, see [jamo sets](jamo-sets.md); for coverage and bit depth, see [anti-aliasing](anti-aliasing.md).

For examples by input type, see [recipes](recipes.md). To use the resulting faces, see the
[C renderer guide](c-renderer-guide.md), [renderer design](../spec/renderer-design.md), and
[web renderer guide](web-renderer-guide.md). For conversion through a GUI, see the
[desktop app](desktop-app.md) and [Maker desktop](maker-desktop.md).
The [README](../README.md) lists all documentation.

Some tools also serve as libraries imported by other tools. The fitting modules
`jamofit.py`, `jamoaa.py`, `jamoadapt.py`, and `jamoseg.py` have no command line of their own.

## Tool reference pages

| Document | Covers |
|---|---|
| [Precomposed and synthetic face builders](tools/face-builders.md) | `mkfont.py`, `bdfface.py`, `johab844.py`, `macfbit_svf.py`, `svf_synth.py` |
| [Face transforms and export](tools/face-transforms.md) | `svfdy.py`, `svfscale.py`, `svf2to3.py`, `svf2ttf.py` |
| [Jamo-set builders and fitting libraries](tools/jamo-builders.md) | `jamoset.py`, `jamovec.py`, plus fitting modules (`jamoaa.py`, `jamoadapt.py`, `jamofit.py`, `jamoseg.py`) |
| [Learned splitting, filling, merging and exceptions](tools/jamo-hybrid-and-patch.md) | `jamohybrid.py`, `jamonet.py`, `train_jamohybrid.py`, `jamofill.py`, `jamomerge.py`, `jamoexc.py` |
| [Inspection, documentation figures, build and web tools](tools/inspection-and-build.md) | `facecheck.py`, `fontmetrics.py`, `svfline.py`, `vesa_lines.py`, `doc_figures_*.py`, `tools/build/*`, `web/*` |
| [Finding and cutting fonts out of binaries and ROMs](tools/extraction.md) | `binscan.py`, `rawcarve.py`, `msxfont.py`, `msx1_harvest.py`, `nkpspec.py`, `hangulbios.py`, `os2dbcs.py`, `tbmfont.py`, Windows/HBIOS/Sambo figures |
| [Legacy format readers (Mac and HWP)](tools/legacy-readers.md) | `macfbit3.py`, `hwpfont.py`, `macsfnt.py` |

On this page: [1. The SVFN kinds the tools produce](#1-the-svfn-kinds-the-tools-produce) · [9. Recipes](#9-recipes-input-format-to-svf) · [10. Tool limitations](#10-tool-limitations) · [11. References](#11-references) · [Moved sections](#moved-sections).

## 1. The SVFN kinds the tools produce

An **SVFN** file (magic `SVFN`, little-endian) is a bitmap font with a header, a code point table, optional
per-glyph metrics, and glyph records. SVFN writers use **version 3** through `jamoset.pack_svfn` ([specification](../spec/SVF.md)); version 2 (fixed cells) is converted by `svf2to3.py` (`jamoset.parse_svfn` refuses a v2 face with the convert message), and version 1 (code page order) is gone. Writers with selectable layouts take `--profile NAME` and `--box x|y|full`.
See each tool's options and the [`svf2to3.py`](tools/face-transforms.md#toolssvf2to3py) table for profile names, `REC,ROW,TAB,OFF`, and defaults.
`macfbit_svf.py`, `jamofill.py`, and `jamomerge.py` do not expose these options. Header bytes 17 and 18 hold the font-wide **dy** range and metrics byte 3 holds each glyph's dy (a
glyph is drawn dy rows below its cell position); only a font with a metrics table can carry one.

The tools write two kinds:

- A **precomposed face** holds one stored glyph per code point (a Hangul syllable, an ASCII letter, a symbol). It is
  written at **1, 2 or 8 bpp** (1 bpp is a stencil, 2 bpp holds four coverage levels, 8 bpp holds 256). There is no
  4 bpp. A face may have
  a metrics table (header flag bit 0) with per-glyph advance, left bearing and ink width, making it variable width.
  Faces written by `mkfont.py` from a code point list also set flag bit 2 (combining marks stored with the pen at
  `max(0, -bearingX)`).
- A **jamo set** (header flag bit 1) stores positional jamo **pieces** as glyphs at
  `U+F0000 + piece number` and composes syllables through a **JSET** block immediately after the code point table.
  Version 1 and 2 blocks use class and set tables; version 3 (JMAP) uses syllable mappings. Pieces combine by
  per-pixel maximum (equivalent to bitwise OR at 1 bpp). A JMAP may provide only some syllables.
  For example, the 16 px, 1 bpp `svf/dos/NEODG16G.SVF` composes all 11,172 syllables in 10,684 bytes (references 1–2).
  Piece builders support 1 or 2 bpp. ASCII, symbols, and individual precomposed glyphs may also be stored.
  Compatibility jamo U+3131..U+3163 use a piece when the block names one.
  An SVFN v3 reader without JSET support can use only the stored ordinary glyphs.

Both kinds may carry a **dy** range; a jamo set composes its syllables at dy 0 (a piece may not carry a dy).

A **layout** is a jamo set's set system: the lead and tail classes, the initial/medial/final set tables, and the piece
tables. The named layouts are `844` (the DOS 8x4x4 standard), `844-ihnm`, `844-hbios24`, `844-hwp3`, `hwp1`, `1044-san`, `621`, `hanterm-johab`,
`hanterm-844`, `dkb-printer-7x2x2`, `dkb-printer-12x4x4`, `kyra-lok`, `mac-fbit-45sets`, `spec` and `adaptive[:NI,NM,NF]`.

The one-paragraph map: `mkfont.py` bakes **precomposed faces** from an outline font and `bdfface.py`/`johab844.py`
from a bitmap one;
`jamoset.py`, `jamovec.py` and `svf_synth.py` write **jamo sets** and synthetic faces; `svfdy.py` edits an existing
face's **dy**; and `tools/build/build_faces.py` and the `web/` tools rebuild and serve faces. The details, one tool at a time:

- `mkfont.py` writes **precomposed faces** from a TTF/OTF (1/2/8 bpp, SVFN v3, a code point list is required).
- `bdfface.py` writes a **precomposed 1 bpp face** from a Hangul BDF plus an ASCII BDF/HBF; `johab844.py` redraws the
  Hangul of a **precomposed 16x16 1 bpp face** from a raw 8x4x4 Johab font.
- `jamoset.py` writes **jamo sets** (1 or 2 bpp) from a DOS Johab raw font, a hanterm BDF, a Dokkaebi printer FNT, a
  Kyra `.BIT`, a Mac HangulTalk `fbit` resource fork, or by fitting an outline font (`--from-ttf`) or a precomposed
  1 bpp face (`--from-svf`); `jamovec.py` writes **jamo sets** by separating a font's jamo once and rendering any size.
- `svfdy.py` edits the **dy** of an existing face; `svf_synth.py` writes synthetic faces for the C tests.
- `tools/build/build_faces.py` rebuilds the faces of `svf/` from their upstream fonts (`tools/build/faces.tsv`, [recipes/svf-faces.md](recipes/svf-faces.md)).
- The `web/` tools index and copy the faces that the WASM picker serves.

## 9. Recipes: input format to SVF

For supported inputs, examples, and Maker conversion routes, see [recipes](recipes.md).
They cover TTF/OTF, TTC, variable fonts, Mac fonts, BDF/PCF/HBF, DOS raw fonts, and existing SVF faces.

<a id="remaining-gaps-of-the-tools"></a>

<a id="remaining-gaps-of-the-tools"></a>

## 10. Tool limitations

- `mkfont.py` requires `--unicode` or `--chars-from` and always writes a metrics table,
  even when every glyph has the same advance.
- `jamoset.py` options apply according to the selected mode; see the modes table in [`tools/jamoset.py`](tools/jamo-builders.md#toolsjamosetpy).
- `jamoset.py --from-ttf --binarize mono` and the mask-font path need both freetype-py and uharfbuzz.
  Outline paths using `--binarize threshold|ridge` or `--bpp 2` without a mask use fontTools.
- Bitmap fonts opened by `mkfont.py` through FreeType use a built-in strike size.
  Use `svfscale.py` for smaller bitmaps. `maker/detect.py` provides strike detection through `bitmap_strikes`.
- `hwpfont.py` does not support HWP `.HFT`. See [`tools/hwpfont.py`](tools/legacy-readers.md#toolshwpfontpy) for the accepted `.SFT`, `.PFT`, `.FNT`, and raw-dump conditions.
- `svfscale.py --bpp 2` downsamples a larger 1 bpp bitmap. It cannot recover intermediate coverage from a 1 bpp bitmap
  at the same size. `mkfont.py --bpp 2` also opens BDF/PCF, but does not recover edge information absent from the binary
  source. `jamoset.py --bpp 2` accepts only `--from-ttf`, so it cannot directly fit a 2 bpp jamo set to a bitmap source.
- `mkfont.py --probe` finds a cell for the ink at a given size; `--fit-cell` shrinks the size to fit a given cell.
  The caller must choose the target display's line spacing and cell size.
- There is no common library API. Individual functions such as `bdfface.build`, `jamoexc.build`, and
  `svf2ttf.build_ttf` do return results. Maker runs the tools as subprocesses through `maker/toolrun.py`.
  For input detection and coverage reports, see `maker/detect.py` and [Maker desktop](maker-desktop.md).

## 11. References

1. [Unicode Standard: Hangul syllables](https://www.unicode.org/versions/Unicode16.0.0/core-spec/chapter-3/#G3307)
2. [Unicode: CP949 mapping](https://www.unicode.org/Public/MAPPINGS/VENDORS/MICSFT/WINDOWS/CP949.TXT)
3. [Pillow: ImageFont.truetype](https://pillow.readthedocs.io/en/stable/reference/ImageFont.html#PIL.ImageFont.truetype)
4. [FreeType: Glyph Retrieval](https://freetype.org/freetype2/docs/reference/ft2-glyph_retrieval.html)
5. [OpenType: EBDT](https://learn.microsoft.com/en-us/typography/opentype/spec/ebdt)
6. [OpenType: EBLC](https://learn.microsoft.com/en-us/typography/opentype/spec/eblc)
7. [OpenType: cmap](https://learn.microsoft.com/en-us/typography/opentype/spec/cmap)
8. [SIL Open Font License 1.1](https://openfontlicense.org/open-font-license-official-text/)
9. [MAME: graphics layout definitions](https://raw.githubusercontent.com/mamedev/mame/master/src/emu/drawgfx.h)
10. [MAME: SPC-1500 driver](https://raw.githubusercontent.com/mamedev/mame/master/src/mame/samsung/spc1500.cpp)
11. [Adobe: Glyph Bitmap Distribution Format (BDF) 2.2](https://adobe-type-tools.github.io/font-tech-notes/pdfs/5005.BDF_Spec.pdf)
12. [iolo: 8x4x4 fonts](https://github.com/iolo/8x4x4-fonts)

## Moved sections

This reference was split into focused pages in `docs/tools/`. Links to old section and tool anchors land on the matching row below.

| Old anchor of `docs/tools.md` | Now in |
|---|---|
| <a id="2-core-builders"></a>`#2-core-builders` | [2. Core builders](tools/face-builders.md) |
| <a id="toolsmkfontpy"></a>`#toolsmkfontpy` | [`tools/mkfont.py`](tools/face-builders.md#toolsmkfontpy) |
| <a id="toolsbdffacepy"></a>`#toolsbdffacepy` | [`tools/bdfface.py`](tools/face-builders.md#toolsbdffacepy) |
| <a id="toolsjohab844py"></a>`#toolsjohab844py` | [`tools/johab844.py`](tools/face-builders.md#toolsjohab844py) |
| <a id="toolsmacfbit_svfpy"></a>`#toolsmacfbit_svfpy` | [`tools/macfbit_svf.py`](tools/face-builders.md#toolsmacfbit_svfpy) |
| <a id="toolssvf_synthpy"></a>`#toolssvf_synthpy` | [`tools/svf_synth.py`](tools/face-builders.md#toolssvf_synthpy) |
| <a id="toolssvfdypy"></a>`#toolssvfdypy` | [`tools/svfdy.py`](tools/face-transforms.md#toolssvfdypy) |
| <a id="toolssvfscalepy"></a>`#toolssvfscalepy` | [`tools/svfscale.py`](tools/face-transforms.md#toolssvfscalepy) |
| <a id="toolssvf2to3py"></a>`#toolssvf2to3py` | [`tools/svf2to3.py`](tools/face-transforms.md#toolssvf2to3py) |
| <a id="toolssvf2ttfpy"></a>`#toolssvf2ttfpy` | [`tools/svf2ttf.py`](tools/face-transforms.md#toolssvf2ttfpy) |
| <a id="toolsjamosetpy"></a>`#toolsjamosetpy` | [`tools/jamoset.py`](tools/jamo-builders.md#toolsjamosetpy) |
| <a id="toolsjamovecpy"></a>`#toolsjamovecpy` | [`tools/jamovec.py`](tools/jamo-builders.md#toolsjamovecpy) |
| <a id="3-fitting-and-separation-modules-no-command-line"></a>`#3-fitting-and-separation-modules-no-command-line` | [3. Fitting and separation modules (no command line)](tools/jamo-builders.md#3-fitting-and-separation-modules-no-command-line) |
| <a id="toolsjamoaapy"></a>`#toolsjamoaapy` | [`tools/jamoaa.py`](tools/jamo-builders.md#toolsjamoaapy) |
| <a id="toolsjamoadaptpy"></a>`#toolsjamoadaptpy` | [`tools/jamoadapt.py`](tools/jamo-builders.md#toolsjamoadaptpy) |
| <a id="toolsjamofitpy"></a>`#toolsjamofitpy` | [`tools/jamofit.py`](tools/jamo-builders.md#toolsjamofitpy) |
| <a id="toolsjamosegpy"></a>`#toolsjamosegpy` | [`tools/jamoseg.py`](tools/jamo-builders.md#toolsjamosegpy) |
| <a id="toolsjamohybridpy"></a>`#toolsjamohybridpy` | [`tools/jamohybrid.py`](tools/jamo-hybrid-and-patch.md#toolsjamohybridpy) |
| <a id="toolsjamonetpy"></a>`#toolsjamonetpy` | [`tools/jamonet.py`](tools/jamo-hybrid-and-patch.md#toolsjamonetpy) |
| <a id="toolstrain_jamohybridpy"></a>`#toolstrain_jamohybridpy` | [`tools/train_jamohybrid.py`](tools/jamo-hybrid-and-patch.md#toolstrain_jamohybridpy) |
| <a id="toolsjamofillpy"></a>`#toolsjamofillpy` | [`tools/jamofill.py`](tools/jamo-hybrid-and-patch.md#toolsjamofillpy) |
| <a id="toolsjamomergepy"></a>`#toolsjamomergepy` | [`tools/jamomerge.py`](tools/jamo-hybrid-and-patch.md#toolsjamomergepy) |
| <a id="toolsjamoexcpy"></a>`#toolsjamoexcpy` | [`tools/jamoexc.py`](tools/jamo-hybrid-and-patch.md#toolsjamoexcpy) |
| <a id="4-inspection-and-checking"></a>`#4-inspection-and-checking` | [4. Inspection and checking](tools/inspection-and-build.md#4-inspection-and-checking) |
| <a id="toolsfacecheckpy"></a>`#toolsfacecheckpy` | [`tools/facecheck.py`](tools/inspection-and-build.md#toolsfacecheckpy) |
| <a id="toolsfontmetricspy"></a>`#toolsfontmetricspy` | [`tools/fontmetrics.py`](tools/inspection-and-build.md#toolsfontmetricspy) |
| <a id="toolssvflinepy"></a>`#toolssvflinepy` | [`tools/svfline.py`](tools/inspection-and-build.md#toolssvflinepy) |
| <a id="toolsvesa_linespy"></a>`#toolsvesa_linespy` | [`tools/vesa_lines.py`](tools/inspection-and-build.md#toolsvesa_linespy) |
| <a id="toolsdoc_figures_jamopy"></a>`#toolsdoc_figures_jamopy` | [`tools/doc_figures_jamo.py`](tools/inspection-and-build.md#toolsdoc_figures_jamopy) |
| <a id="toolsdoc_figures_splitpy"></a>`#toolsdoc_figures_splitpy` | [`tools/doc_figures_split.py`](tools/inspection-and-build.md#toolsdoc_figures_splitpy) |
| <a id="toolsdoc_figures_jamoguidepy"></a>`#toolsdoc_figures_jamoguidepy` | [`tools/doc_figures_jamoguide.py`](tools/inspection-and-build.md#toolsdoc_figures_jamoguidepy) |
| <a id="toolsdoc_figures_aapy"></a>`#toolsdoc_figures_aapy` | [`tools/doc_figures_aa.py`](tools/inspection-and-build.md#toolsdoc_figures_aapy) |
| <a id="toolsdoc_figures_x11py"></a>`#toolsdoc_figures_x11py` | [`tools/doc_figures_x11.py`](tools/inspection-and-build.md#toolsdoc_figures_x11py) |
| <a id="toolsdoc_figures_macpy"></a>`#toolsdoc_figures_macpy` | [`tools/doc_figures_mac.py`](tools/inspection-and-build.md#toolsdoc_figures_macpy) |
| <a id="5-build-scripts"></a>`#5-build-scripts` | [5. Build scripts](tools/inspection-and-build.md#5-build-scripts) |
| <a id="toolsbuildbuild_facespy"></a>`#toolsbuildbuild_facespy` | [`tools/build/build_faces.py`](tools/inspection-and-build.md#toolsbuildbuild_facespy) |
| <a id="toolsbuildfacestsv"></a>`#toolsbuildfacestsv` | [`tools/build/faces.tsv`](tools/inspection-and-build.md#toolsbuildfacestsv) |
| <a id="6-web-wasm-picker"></a>`#6-web-wasm-picker` | [6. Web (WASM picker)](tools/inspection-and-build.md#6-web-wasm-picker) |
| <a id="webbuildsh"></a>`#webbuildsh` | [`web/build.sh`](tools/inspection-and-build.md#webbuildsh) |
| <a id="webcopyfacespy"></a>`#webcopyfacespy` | [`web/copyfaces.py`](tools/inspection-and-build.md#webcopyfacespy) |
| <a id="webmkindexpy"></a>`#webmkindexpy` | [`web/mkindex.py`](tools/inspection-and-build.md#webmkindexpy) |
| <a id="7-finding-and-cutting-fonts-out-of-files"></a>`#7-finding-and-cutting-fonts-out-of-files` | [7. Finding and cutting fonts out of files](tools/extraction.md#7-finding-and-cutting-fonts-out-of-files) |
| <a id="toolsbinscanpy"></a>`#toolsbinscanpy` | [`tools/binscan.py`](tools/extraction.md#toolsbinscanpy) |
| <a id="toolsmsx1_harvestpy"></a>`#toolsmsx1_harvestpy` | [`tools/msx1_harvest.py`](tools/extraction.md#toolsmsx1_harvestpy) |
| <a id="toolsmsxfontpy"></a>`#toolsmsxfontpy` | [`tools/msxfont.py`](tools/extraction.md#toolsmsxfontpy) |
| <a id="toolsnkpspecpy"></a>`#toolsnkpspecpy` | [`tools/nkpspec.py`](tools/extraction.md#toolsnkpspecpy) |
| <a id="toolshangulbiospy"></a>`#toolshangulbiospy` | [`tools/hangulbios.py`](tools/extraction.md#toolshangulbiospy) |
| <a id="toolsrawcarvepy"></a>`#toolsrawcarvepy` | [`tools/rawcarve.py`](tools/extraction.md#toolsrawcarvepy) |
| <a id="toolsos2dbcspy"></a>`#toolsos2dbcspy` | [`tools/os2dbcs.py`](tools/extraction.md#toolsos2dbcspy) |
| <a id="toolstbmfontpy"></a>`#toolstbmfontpy` | [`tools/tbmfont.py`](tools/extraction.md#toolstbmfontpy) |
| <a id="toolsdoc_figures_windowspy"></a>`#toolsdoc_figures_windowspy` | [`tools/doc_figures_windows.py`](tools/extraction.md#toolsdoc_figures_windowspy) |
| <a id="toolsdoc_figures_sambopy"></a>`#toolsdoc_figures_sambopy` | [`tools/doc_figures_sambo.py`](tools/extraction.md#toolsdoc_figures_sambopy) |
| <a id="toolsdoc_figures_hbiospy"></a>`#toolsdoc_figures_hbiospy` | [`tools/doc_figures_hbios.py`](tools/extraction.md#toolsdoc_figures_hbiospy) |
| <a id="8-legacy-format-readers"></a>`#8-legacy-format-readers` | [8. Legacy format readers](tools/legacy-readers.md#8-legacy-format-readers) |
| <a id="toolsmacfbit3py"></a>`#toolsmacfbit3py` | [`tools/macfbit3.py`](tools/legacy-readers.md#toolsmacfbit3py) |
| <a id="toolshwpfontpy"></a>`#toolshwpfontpy` | [`tools/hwpfont.py`](tools/legacy-readers.md#toolshwpfontpy) |
| <a id="toolsmacsfntpy"></a>`#toolsmacsfntpy` | [`tools/macsfnt.py`](tools/legacy-readers.md#toolsmacsfntpy) |

---

[Project overview](../README.md) · [Recipes](recipes.md) · [SVF specification](../spec/SVF.md)
