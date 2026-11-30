**English** | [한국어](jamo-builders.ko.md)

# Jamo-set builders and fitting libraries

Up: [Tools index](../tools.md) · Previous: [Face transforms and export](face-transforms.md) · Next: [Learned splitting, filling, merging and exceptions](jamo-hybrid-and-patch.md)

Numbered references (1–12) are listed in [References](../tools.md#11-references).

## Jamo-set builders

### `tools/jamoset.py`

**Purpose.** Build a jamo-set SVF (flag bit 1 plus a JSET block) from a DOS-era source font, or fit the pieces to an
outline font or an existing precomposed face. It also writes SVFN v3 (`write_svfn`, `pack_svfn`, `--profile`, `--box`) and reads v3 (a v2 face is refused with the convert message, `tools/svf2to3.py`), packs and unpacks JSET blocks, and
composes syllables for checking.

**Status.** General-purpose. It names game-specific set systems (SAGA IHNM, hanterm, Dokkaebi printer, Kyra LoK, Mac
HangulTalk, HWP 1.x) but is not tied to one game.

**Inputs.** Depends on the mode:
- a DOS Johab raw font read by its own parser: raw 8x4x4 (`844`, 16/24/40/48 px, 11520/11522/25920/72000/103680/15584
  bytes), 10x4x4 (`1044-san`, 12800 bytes), 6x2x1 (`621`, 6144 bytes, byte-column order), HBIOS/Taebaek 24x30
  (`844-hbios24`, 243900 bytes), SAGA IHNM (`844-ihnm`), Kyra `MK15.BIT` (11550 bytes), Dokkaebi printer
  `HANGUL16/24.FNT` (15360/34560, column-major) and `HANGUL40/48.FNT` (176000/253440);
- a hanterm BDF (`hanterm-johab`) whose `ENCODING` is the johab-1 glyph number, parsed with a regular-expression
  reader; a hanterm johab844-1 BDF (`hanterm-844`: 360 glyphs, `ENCODING` = the glyph number of the DOS 8x4x4
  order, read by the same reader and composed by the `844` tables);
- a Mac HangulTalk 1.0 `fbit` resource fork (`mac-fbit-45sets`), parsed from its raw resource map;
- an HWP 1.x `HANGUL.SFT` / `HANGUL1/2/3.PFT` (`hwp1`, `--face 0..2`): the JSET tables are HWP.EXE's own rule for the
  face, read through `hwpfont.py`; an HWP 3.0 `HAN16_*.FNT` (`844-hwp3`: the 360-glyph 8x4x4 set after its 2,350
  syllables);
- any font a `rawcarve.py` compose spec describes (`spec`, with `--spec SPEC.json` or the built-in `spc1500` or `sambo-elite`): the
  positional file is the bytes the spec's offsets point into, and the JSET is the spec's own rule, exact;
- `--eng` a raw 8x16 DOS English font (2048 or 4096 bytes), a 16x16 one (8192 bytes: 256 glyphs of 16 rows of 2 bytes, as
  `rawcarve.py eng --width 16` writes; it steps by the right edge of the ink of 0-9, A-Z and a-z plus their smallest left
  margin (16 when none has ink), or by `--eng-advance`), or an HBIOS 12x24 (15360) / PFT 12x24 (12288) / Taebaek PFT 20x40 (30720, GASCII40) / 24x48 (49152, GASCII48), or an HWP English font: an HWP 1.x `ASCII.SFT` (8x16) / `ASCII.PFT` (14x24, step 14; face `--eng-face` of six) or an HWP 3.0 `ENG*.FNT` (8x16, 12x24, 20x40), recognised by its header;
- `--base` an SVFN v3 face (its non-syllable glyphs are kept; a v2 face is refused with the convert message (`tools/svf2to3.py`));
- `--from-ttf` an outline TTF/OTF, read with freetype-py for 1 bpp `mono` targets and with fontTools (via `jamoaa.py`)
  for 2 bpp and for `--binarize threshold|ridge`;
- `--from-svf` a precomposed 1 bpp SVFN v3 face (a v2 face is refused with the convert message (`tools/svf2to3.py`)).

**Outputs.** An SVFN v3 jamo-set face (flag bit 1, and bit 0 when it has metrics), 1 bpp by default or 2 bpp with
`--bpp 2`. The pieces are at `U+F0000 + n`; `--from-ttf`/`--from-svf` also carry ASCII glyphs. `--blank-compat`
rewrites an existing jamo set instead.

**Synopsis.**

    python3 tools/jamoset.py SOURCE --layout LAYOUT -o OUT.SVF [options]
    python3 tools/jamoset.py --layout LAYOUT --from-ttf FONT --size N -o OUT.SVF [options]
    python3 tools/jamoset.py --layout LAYOUT --from-svf FACE.SVF -o OUT.SVF [options]
    python3 tools/jamoset.py --layout LAYOUT --blank-compat FACE.SVF -o OUT.SVF

Options (default in parentheses). The **Modes** column says which mode the option belongs to: `source` (a positional
DOS Johab, hanterm BDF, Kyra `.BIT`, Dokkaebi FNT or HWP 3.0 HAN16 FNT file), `mac-fbit-45sets` (a positional Mac
HangulTalk `fbit` resource fork, a mode of its own: it takes no `--from-*`, `--eng` or `--base`), `hwp1` (a positional HWP
1.x Hangul file, a mode of its own: no `--from-*`; it takes `--eng` and `--base` as `source` does), `--from-ttf`,
`--from-svf`, `--bpp 2` (only with `--from-ttf`) and `--blank-compat`. Options not listed for a mode may have no effect on its output. Inputs such as `--eng` and `--base` are still read before use and can fail on invalid files. Explicit refusals are noted in the table.

| Option (default) | Modes | Meaning |
|---|---|---|
| `--layout` (required) | all | a set system: `1044-san`, `621`, `844`, `844-hbios24`, `844-hwp3`, `844-ihnm`, `dkb-printer-12x4x4`, `dkb-printer-7x2x2`, `hanterm-844`, `hanterm-johab`, `hwp1`, `kyra-lok`, `mac-fbit-45sets`, `spec`, `adaptive[:NI,NM,NF]`. `adaptive` needs `--from-ttf` or `--from-svf`; `mac-fbit-45sets` and `hwp1` are modes of their own (the positional file is the `fbit` resource fork, the HWP 1.x Hangul file) |
| `--face N` (0) | `source`, `hwp1` | typeface of a Dokkaebi printer font (0 or 1), of an HWP 1.x Hangul file (0, 1, 2) |
| `--eng FILE` (none) | `source`, `hwp1`, `--from-ttf`, `--from-svf` | raw 8x16 English font for ASCII (2048 or 4096 bytes; the 12x24, 20x40 and 24x48 faces and the HWP English fonts above also read); refused with `--bpp 2` and with `mac-fbit-45sets` |
| `--spec SPEC.json\|spc1500\|sambo-elite` (none) | `spec` | the `rawcarve.py` compose spec of the positional file (a JSON file, or the built-in `spc1500` or `sambo-elite`: that name always means the built-in, a file of that name is given as `./spc1500`); a JSET initial set per initial piece set the spec names (its `novowel` set first), a medial set per medial table (`nofinal`, `final`, and the `*_kk` tables, which make two lead classes), a final set per final piece set, two tail classes; refused with another layout |
| `--eng-advance N` (none) | where `--eng` is | the step of the `--eng` glyphs of a 16x16, 12x24, 20x40 or 24x48 English font (1..255; refused for an 8x16 one, which steps by 8) |
| `--eng-face N` (0) | where `--eng` is | the face of an HWP 1.x `ASCII.SFT` / `ASCII.PFT` given as `--eng` (0..5: Myeongjo, Gothic, superscript, subscript, italic, script by HWP's menu) |
| `--base FILE` (none) | `source`, `hwp1`, `--from-ttf` | SVFN v3 whose non-syllable glyphs are kept (same cell, 1 bpp); ignored by `--from-svf` (the input face is the base); refused with `--bpp 2` and with `mac-fbit-45sets` |
| `-o`, `--output` (required) | all | output path |
| `--profile NAME` (`default`), `--box x\|y\|full` (the profile's) | all | the SVFN v3 layout profile and ink box policy of the output (see `svf2to3.py`) |
| `--jset-version 1\|2\|auto` (1; `--blank-compat`: the input's) | all | the JSET block version written (see "JSET versions" below) |
| `--jset-big` (off) | all | allow a JSET over the standard limits (12 x 12 classes, 32/24/16 sets), up to the BIG limits (19 x 28 classes, 128/128/64 sets; the reader needs `SVF_JSET_BIG`); output within the standard limits is identical with or without it (see "JSET versions") |
| `--advance N` (none) | `source`, `mac-fbit-45sets`, `hwp1`, `--from-ttf`, `--from-svf`, `--bpp 2` | the composed syllable's step (JSET advance byte; the layout's value, 0 = cell width) |
| `--ascent N` (none) | `source`, `mac-fbit-45sets`, `hwp1` | the SVF's baseline row (the `--eng` face's baseline for a 12x24, 14x24, 20x40 or 24x48 face, else 7/8 of the cell); ignored by the fit modes, which take it from the fitted face |
| `--embolden` (off) | `source`, `mac-fbit-45sets`, `hwp1` | OR every piece and ASCII glyph with itself shifted right 1 px; ignored by the fit modes, refused with `--bpp 2` |
| `--symbols` (off) | `source`, `mac-fbit-45sets`, `hwp1`, `--bpp 2` | add U+2026 and U+25A1; ignored by 1 bpp `--from-ttf`/`--from-svf` |
| `--check` (off) | `source`, `mac-fbit-45sets`, `hwp1`, `--from-ttf`, `--from-svf`, `--bpp 2` | compose all 11,172 syllables from the output and verify (`844` and `844-hwp3` at 16 px: also against `johab844.py`; `hwp1`: also against `hwpfont.py`'s HWP rule, printing `hwp1: 11172 syllables identical to the HWP 1.x rule (hwpfont.py)`; `spec`: also every syllable against `rawcarve.py compose`, printing `all 11172 syllables identical to rawcarve.py compose`) |
| `--from-ttf FONT` (none) | mode | fit the pieces to the outline font's syllables at `--size` |
| `--from-svf FACE.SVF` (none) | mode | decompose a 1 bpp precomposed SVFN face (refused at any other bpp) |
| `--size N` (none) | `--from-ttf` | pixel size |
| `--cell WxH` (none) | `--from-ttf` | cell (default `SIZExSIZE`) |
| `--baseline N` (none) | `--from-ttf` | baseline row (default ink box centred) |
| `--present-only` / `--no-present-only` (on) | `--from-ttf` 1 bpp `mono` | fit only syllables the font draws, or also `.notdef`; `--binarize threshold\|ridge` fits the drawn syllables only and refuses `--no-present-only`; refused with `--bpp 2` |
| `--blank-compat FACE.SVF` (none) | mode | rewrite a jamo set leaving compat jamo that have a whole glyph to that glyph |
| `--mask-font FONT\|none` (alias `--mask`) | `--from-ttf`, `--from-svf` 1 bpp | mask font with OpenType `ljmo`/`vjmo`/`tjmo`; default `$JAMOSET_MASK_FONT` or the shipped NotoSansKR when freetype/uharfbuzz import, else free pieces |
| `--mask-radius N` (auto) | `--from-ttf`, `--from-svf` 1 bpp | mask dilation (1 up to 16 px, 2 up to 24, else 3) |
| `--passes N` (12) | `--from-ttf`, `--from-svf`, `--bpp 2` | most coordinate-descent passes |
| `--pylib DIR` (none) | `--from-ttf`, `--from-svf`, `--bpp 2` | directory holding freetype and uharfbuzz (also `$JAMOSET_PYLIB`) |
| `--report FILE.json` (none) | `mac-fbit-45sets`, `--from-ttf`, `--from-svf`, `--bpp 2` | write the quality report |
| `--bpp {1,2}` (1) | `--from-ttf` | 2 = anti-aliased pieces (needs fontTools) |
| `--aa-refine N` (2) | `--from-ttf --bpp 2` | level-error refinement passes (0 = median only) |
| `--binarize {mono,threshold,ridge}` (mono) | `--from-ttf` 1 bpp | FreeType monochrome, exact-area coverage, or that plus faint ridges (fontTools) |
| `--threshold F` (0.5) | `--from-ttf --binarize threshold\|ridge` | coverage cut |
| `--clean` / `--no-clean` (auto) | `--from-ttf`, `--from-svf`, `--bpp 2` | noise cleanup (on for `--bpp 2` and `--layout adaptive`, else off) |

**JSET versions.** Version 1 is the default of the general builders (`svf_synth.py` defaults to 2 for testing); version 2 (compact) is for builds and
packs aimed at memory-constrained targets ([SVF specification](../../spec/SVF.md), "When to use version 2"). `--jset-version` takes `1`, `2` or
`auto`: `auto` writes version 2 when the face's version 1 block is at least `JSET_V2_MIN_SAVING` (1,024) bytes larger
than its version 2 block, else version 1. The same flag is on `jamovec.py render` and `svf2to3.py`; `jamoaa.py` (a
library) takes it as the `jset_version` argument of its builder, which `jamoset.py --bpp 2` passes on; `jamovec.py` calls `pack_jset` itself.
As a library `jamoset.py` has: `pack(tables, big=False)` (the version 2 block, returned as `Packed(block, piece_map)`; the map
renumbers the pieces: first sight fresh, a later sight an alias), `pack_v1(tables, big=False)` (the version 1 block), `pack_jset(tables,
version, big=False)` (1, 2 or `"auto"`; the same `Packed`, with an identity map for version 1), `choose_jset_version(tables, big=False)` (what `auto` picks),
`renumber_glyphs(glyphs, piece_map)` (applies the map to the plane-15 code points of a glyph dict or list, so a
block and its glyphs cannot disagree), `jset_size(...)` (the version 2 size), `jset_line(face_bytes)` (version and both sizes) and
`unpack(block)`, which reads **both** versions (and the BIG counts, always) and returns the same `Tables` (resolved per-slot piece lists, `BLANK`
for an empty slot; compat as 51 piece numbers) for either. The SVF maker passes `--jset-version 1|2` as an extra flag
on the route it runs; without it an uploaded jamo-set face keeps its block's version.

**BIG (`--jset-big`).** The JSET limits are `jamoset.JSET_LIMITS`: standard 12 x 12 classes, 32 / 24 / 16 sets; BIG 19 x 28 classes,
128 / 128 / 64 sets (largest blocks: version 1 47,373 bytes; version 2 29,708 with NA = 0, 45,068 with every slot an alias).
`unpack` reads both rows always; a writer (`pack`, `pack_v1`, `pack_jset`, `pack_fallback`, and every CLI with `--jset-version`: `jamoset.py`,
`jamovec.py render`, `svf2to3.py`; `jamoaa.py` as `jset_big`) refuses a table over the standard row with
`JSET {name} {v} is not 1..{hi} (--jset-big allows 19 x 28 classes, 128/128/64 sets)` unless `--jset-big` / `big=True`; `svf2to3.py` applies the rule to a verbatim copy of a v2 block (or of a JMAP region's fallback) as well as to a re-encode. `--jset-big` on `jamoset.py --layout adaptive` and on `jamovec.py` only permits a BIG table to be written; the adaptive search limits are not widened by it (they follow `--adaptive` / `--class-limit`). `jamomerge.py` and `jamofill.py` have no such option and refuse a BIG table. `jamofill.py` (the skeleton read), `jamomerge.py` (`read_face`) and `jamovec.py` (`tables_json`) refuse a JMAP or LIST face (JSET version 3) with a ValueError: it has no set tables. Output within the
standard limits is byte-identical with or without the flag. `needs_big(tables)` tells whether a table needs it, `class_limits(big)` gives
the (lead, tail) class limit, and `jset_line` appends ` big=1` for such a face. `jamoadapt.FORMAT_LIMITS` / `CLASS_LIMITS` carry both rows and
`adapt(..., class_limit=)` takes an int or a (lead, tail) pair.

**JMAP (JSET version 3).** As a library `jamoset.py` also reads and writes the mapping-table block of [SVF specification](../../spec/SVF.md)
("Version 3: mapping table (JMAP)"): `Jmap` (advance, plane counts `pi`/`pm`/`pf`, `entries` syllable index -> plane
indices, `block_compat`, the effective `compat`, `fallback` Tables, `pieces(cp)`), `jmap_size(ns, four, sparse,
fallback_len)`, `pack_jmap(jmap, fallback_block)` (4B when a count is over 255, SPARSE when fewer than 11,172 entries; refuses
anything over a limit or past 65,534 bytes), `unpack_jmap(block)` (rules R1-R7 in the spec's order; ValueError text
`JMAP Rn ...`) and `jmap_from_tables(tables, syllables, glyphs, pad)` (per-plane contiguous pieces from a JSET face, and the
new piece glyphs, keyed by U+F0000 + number; the input glyphs may be keyed by piece number or by code point: a face's whole glyph dict works, its low keys ignored), and
`shift_pieces(tables, delta)` (a copy with every piece number raised: a JMAP fallback must name pieces at or above PI+PM+PF,
and `pack_jmap` refuses an overlap). `pack_fallback(tables, version, base=0, big=False)` writes a version 1 or 2 block that keeps the given piece numbers (plus `base`) for
use as a JMAP fallback; version 2 walks each row greedily from its first piece, storing the slots that count up one by one as fresh pieces and every other drawn slot as an alias (not a longest-run search), so it is larger than `pack`'s. `renumber`, `pack_v1`, `pack`, `pack_jset` and `choose_jset_version` refuse a `Jmap`
("a JMAP block has no set tables"); `blank_compat` and `blank_whole_compat` blank a JMAP's own compat entries and its fallback's (`blank_compat` re-encodes `fallback_block` with `pack_fallback`, same version and numbering, when that changed the fallback (a BIG fallback is re-encoded with its own size whether or not `--jset-big` is given, so `jamoset.py --blank-compat` preserves it); `blank_whole_compat` keeps every piece of a JMAP and drops unused pieces of set tables only). LIST mode (flag 0x08): `Jmap(..., list_mode=True)` keeps `entries` as syllable index -> three piece numbers of one shared pool (BLANK = none; `pi`/`pm`/`pf` are 0); constants `JMAP_FLAG_LIST`, `JMAP_LIST_MAX` (255), `JMAP_LIST_ENTRIES` (118), `JMAP_LIST_ENTRY` (8); `jmap_size(ns, four, sparse, fallback_len, list_mode)`; `pack_jmap` writes a LIST for a list-mode `Jmap` (no overlap refusal, over 255 entries refused with a SPARSE hint), `unpack_jmap` reads it (rules R1', L2, L3, R4, L6; L5/L7 are `parse_svfn`'s usable rule) and `jset_line` prints `list=1`. `unpack` returns a `Jmap` for a version 3 block, `pieces_of`, `used_pieces`, `compose` and
`jset_line` (`jset=v3 jmap=BYTES ns=NS fallback=v1|v2|none`, then ` big=1` when the fallback needs BIG) accept one. `jmap_list(f, exceptions, compat=None, jset_version=None, fallback=True, advance=0)` builds a LIST over a parsed jamo face `f`: `exceptions` maps a syllable index (0..11171) to 1-3 piece numbers (padded with BLANK) or a whole cell (bytes, packed rows), `compat` maps a compat index (0..50) to one piece number or a whole cell (every other k stays BLANK and falls to the fallback). A whole cell becomes a new piece numbered above the highest U+F0000 + n code point of the face (syllables in ascending s, then compat in ascending k); a number that would reach 0xFFFF is refused. With `fallback` the face's JSET (version 1 or 2) is kept verbatim as the fallback (or re-encoded by `pack_fallback`, numbers kept, when `jset_version` differs) and the LIST advance is its advance byte, `advance` being ignored; `fallback=False` builds a LIST without one, with `advance`. A field may be BLANK (0xFFFF; a compat given as the number BLANK means not given); a piece number without a glyph in the face is refused. It refuses over 255 entries, a version 3 source (also with `fallback=False`), `jset_version` with `fallback=False`, a face without a usable JSET (unless `fallback=False`), an s or k out of range, a value that is neither a cell nor a list of 1-3 pieces, and a cell of the wrong size. It returns `(Jmap, {cp: cell})`; the caller writes `pack_jmap(jm, jm.fallback_block)`. `jamoset.py` has no option that writes JMAP; `jamoexc.py build` writes a LIST.

**Repository modules imported.** `johab844.py` (for the 844 identity check), `hwpfont.py` (`hwp1`, `844-hwp3` and the
HWP English fonts), `rawcarve.py` (`spec`), `jamoaa.py`, `jamofit.py`, `jamoadapt.py`. **Third-party.** fontTools (for `--bpp 2`, `--binarize threshold|ridge`, and the `--clean` contour
donors), freetype-py and uharfbuzz (for the mask font and for `--from-ttf` at 1 bpp `mono`). These dependencies are optional:
without them, `mono` outline fitting fails. An automatic mask is skipped with a message; an explicitly requested mask fails.

**Test.** `tools/test_jamoset.py`; `tools/test_hwpfont.py` (`hwp1`, `844-hwp3`, the HWP `--eng`); `tools/test_tiles.py`
(`spec`: the built-in `spc1500` spec against an independent reading of MAME's drawing code, an 8x4x4 spec with two lead
classes against `johab844.py`, a spec with its own vowel order and a half-cell set; the 16x16 `--eng`, `--eng-advance`).

### `tools/jamovec.py`

**Purpose.** Separate a font's jamo once, as outlines, into a master JSON, then render any size from it without fitting
again.

**Status.** General-purpose.

**Inputs.** `master` reads a TTF/OTF with fontTools (via `jamoaa.OutlineFace`; `--components` reads the `glyf`
composite components). `render` reads the master JSON.

**Outputs.** `master` writes a JSON master; `render` writes an SVFN v3 jamo-set face at 1 or 2 bpp.

**Synopsis.**

    python3 tools/jamovec.py master FONT -o MASTER.json [options]
    python3 tools/jamovec.py render MASTER.json --size N -o OUT.SVF [options]

`master` options: `-o`/`--output` (required); `--adaptive [NI,NM,NF]` (none; const `32,24,12`);
`--decision-px N` (48); `--class-limit N` (12, the engine's limit); `--components` (off); `--pylib DIR` (none).
`render` options: `--size N` (required); `--bpp {1,2}` (2); `--binarize {threshold,ridge}` (threshold);
`--cell WxH` (none); `--baseline N` (none); `--symbols` (off); `--check` (off); `--profile NAME` (`default`);
`--box x|y|full` (the profile's); `--jset-version 1|2|auto` (1); `--jset-big` (off); `-o`/`--output` (required).

**Repository modules imported.** `jamoaa.py`, `jamoset.py`, `jamoadapt.py`, `jamofit.py`. **Third-party.** fontTools
(required for `master`; the rasteriser is its own).

**Test.** `tools/test_jamoaa.py`.

## 3. Fitting and separation modules (no command line)

`jamofit.py`, `jamoaa.py` and `jamoadapt.py` are imported by `jamoset.py` and `jamovec.py`; `jamoseg.py` is imported
by no tool, only by `tools/test_jamoaa.py`. None of them has a `main`.

### `tools/jamoaa.py`

**Purpose.** Anti-aliased (2 bpp) jamo sets from an outline font, and the shared outline rasteriser/contour logic for
`jamoset.py --from-ttf --bpp 2` and `jamovec.py`.

**Status.** General-purpose.

**Inputs.** An outline font read with fontTools (glyf or CFF, composites decomposed), through a fontTools pen.

**Outputs.** None directly; it returns coverage rasters, packed levels, fitted pieces and tables that the callers write.

**CLI.** None. Its functions are called by `jamoset.main_aa` and `jamovec.py`.

**Repository modules imported.** `jamofit.py`, `jamoset.py`, `jamoadapt.py` (lazily). **Third-party.** fontTools
(required for its outline paths; looked up via `--pylib` or `$JAMOSET_PYLIB`).

**Test.** `tools/test_jamoaa.py`.

### `tools/jamoadapt.py`

**Purpose.** Adaptive set systems for fitted jamo sets: start from 844 and split sets where the syllables that share a
piece disagree, up to the engine's JSET limits (12 lead and 12 tail classes, 32/24/16 sets).

**Status.** General-purpose.

**Inputs.** "Donors": each present syllable's own raster per slot, from `jamoaa.contour_donors` (outline) or
`jamoaa.pixel_donors` (bitmap).

**Outputs.** A `jamoset.Layout` named `adaptive` whose tables encode the mapping (no file).

**CLI.** None; reached through `jamoset.py --layout adaptive` and `jamovec.py --adaptive`.

**Repository modules imported.** `jamoset.py`. **Third-party.** None.

**Test.** Exercised by `tools/test_jamoaa.py` (the `--layout adaptive` cases).

### `tools/jamofit.py`

**Purpose.** Fit jamo-set pieces to precomposed 1 bpp syllables with a masked coordinate descent, and score the fit
(IoU, 1 px tolerant F1, blob and stray-ink metrics).

**Status.** General-purpose.

**Inputs.** Glyph rasters as Python integers ("gints"); an optional outline mask font (NotoSansKR with OpenType jamo
variants) read with freetype-py and shaped with uharfbuzz.

**Outputs.** Fitted pieces and quality numbers (no file).

**CLI.** None; used by `jamoset.py --from-ttf`/`--from-svf` and `bdfface.py --fill-absent`.

**Repository modules imported.** None. **Third-party.** freetype-py and uharfbuzz (optional: only the mask font and the
outline `mono` targets need them).

**Test.** `tools/test_jamoset.py` (imports it directly) and `tools/test_jamoaa.py`.

### `tools/jamoseg.py`

**Purpose.** Vector jamo segmentation: split a syllable's outline into its initial, medial and final as outlines, in
font units, by contour grouping, peers and region clipping.

**Status.** General-purpose.

**Inputs.** Syllable outlines in font units (from a fontTools pen).

**Outputs.** Per-syllable lists of closed polylines per slot and how each group was decided (no file).

**CLI.** None. **Repository modules imported.** None. **Third-party.** skia-pathops (`pathops`, optional: its
`load_pathops` returns None without it) for clipping merged outlines.

**Test.** `tools/test_jamoaa.py`.

---

Up: [Tools index](../tools.md) · Previous: [Face transforms and export](face-transforms.md) · Next: [Learned splitting, filling, merging and exceptions](jamo-hybrid-and-patch.md)
