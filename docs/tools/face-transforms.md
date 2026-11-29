**English** | [한국어](face-transforms.ko.md)

# Face transforms and export

Up: [Tools index](../tools.md) · Previous: [Precomposed and synthetic face builders](face-builders.md) · Next: [Jamo-set builders and fitting libraries](jamo-builders.md)

Numbered references (1–12) are listed in [References](../tools.md#11-references).

## Face transforms and export

### `tools/svfdy.py`

**Purpose.** Set or clear the per-glyph dy of an existing SVFN face: read with `jamoset.parse_svfn`, rewritten as v3 with `jamoset.pack_svfn`, so every glyph, metric, JSET block and flag is kept and only the dy fields change (glyphs end up in code point order, in the `--profile` layout).

**Status.** General-purpose.

**Inputs.** An SVFN v3 face with a metrics table, read with `jamoset.py` (a v2 face is refused with the convert message (`tools/svf2to3.py`)). `--json` reads a JSON object of code point to
dy.

**Outputs.** The face as v3 with the dy bytes and header range changed (same kind, bpp and pixels as the input).

**Synopsis.**

    python3 tools/svfdy.py INPUT [OUTPUT] [--range CPS --dy N] [--set CPS=N]... [--json FILE] [--clear] [--show] [--profile NAME] [--box x|y|full]

| Option | Default | Meaning |
|---|---|---|
| `--range CPS` | none | code points (e.g. `0x20-0x7e,0x2026`) given `--dy` |
| `--dy N` | none | the dy for `--range` |
| `--set CPS=DY` | none (repeatable) | code points and their dy |
| `--json FILE` | none | a JSON object `{code point: dy}` |
| `--clear` | off | every glyph's dy to 0 first |
| `--show` | off | print the range and the glyphs with a dy (no output needed) |
| `--profile NAME`, `--box x\|y\|full` | the input's layout, the profile's box | the SVFN v3 layout profile and ink box policy of the output (without `--profile` the input's own layout is kept) |

A dy on a jamo piece (`U+F0000..`) is refused. Code points the font lacks are counted and skipped.

**Repository modules imported.** `jamoset.py`. **Third-party.** None. **Test.** `tools/test_jamoset.py`.

### `tools/svfscale.py`

**Purpose.** Draw a bitmap face at a smaller pixel size (a 40 / 48 px DOS or printer face, a 24 px BDF, down to 16 px),
1 bpp by a threshold or 2 bpp by quantizing coverage to four levels. Downsampling a bitmap creates intermediate coverage.

**Status.** General-purpose.

**Inputs.** A 1 bpp SVFN v3 face (precomposed or a jamo set: every glyph is drawn through `svfline.py`, so a jamo set's
syllables are composed first) or a BDF (`bdfface.read_bdf`: KS X 1001 or Unicode encoding).

**Outputs.** A precomposed SVFN v3 face (variable width; flag bit 2, marks at origin, only when the source SVF has it,
since without it a negative bearing_x is no mark origin) of cell w x h, w = `round(W x h / H)`. Heights (ascent, per-glyph dy)
scale by h / H, widths (advances, a combining mark's negative bearing_x) by w / W, each rounded. Each glyph is resampled
from its own bitmap (`svfline.Face.coverage`: no dy shift, no mark origin, nothing clipped). An output pixel is the
exact share of its source footprint that is inked; 1 bpp keeps share >= `--threshold` (0 < threshold <= 1), 2 bpp
rounds the share to a coverage c of 0..255 and stores `(c x 3 + 127) // 255` (mkfont's rule). Sources over 64 MiB are
refused. `--compare` draws both faces on one baseline on a canvas that also holds every glyph's dy.

**Synopsis.** `python3 tools/svfscale.py SRC --size H [--bpp 1|2] [--threshold 0.5] [--chars ks|face|all|FILE] [--compare FACE.SVF] [--profile NAME] -o OUT.SVF`

| Option | Default | Meaning |
|---|---|---|
| `--size H` | required | the new cell height (below the source's) |
| `--bpp 1\|2` | 1 | threshold or four levels |
| `--threshold F` | 0.5 | 1 bpp: the inked share that keeps a pixel |
| `--chars` | `ks` | `ks`: ASCII 0x20-0x7E, the 2,350 KS X 1001 syllables and the source's other code points (not a jamo set's pieces in plane 15); `face`: what the source lists; `all`: with all 11,172 syllables; or a file of characters |
| `--compare FACE.SVF` | none | after writing a 1 bpp result, print its overlap with another 1 bpp face (mean IoU of the KS syllables both draw, both faces on one baseline, at the best shift within 2 px) |
| `--profile NAME`, `--box x\|y\|full` | `default`, the profile's | v3 layout profile and ink box policy |

Exit 1 with a message (not 1 bpp, `--size` below 1 or not below the source, a threshold outside (0, 1], `--compare`
with `--bpp 2`, a BDF `bdfface.py` cannot read). **Repository modules imported.** `jamoset.py`,
`svfline.py`, `bdfface.py`. **Third-party.** None. **Test.** `tools/test_extract.py` (box-filter levels of a synthetic
32 px BDF at 16 px, the 2 bpp level rule at 48 to 16 px, 24 to 16 px with a rounded ascent, scaled advances and a
dy, advances by w / W and a mark's bearing_x on a 29-wide cell, the overlap of faces of different ascent and of ink a
dy moves below the cell).

### `tools/svf2to3.py`

**Purpose.** Convert SVFN v2 faces to v3, and re-layout v3 faces into another profile, with a proof that no pixel,
metric or composed syllable changed.

**Status.** General-purpose. Every other writer writes v3 only; `jamoset.parse_svfn` reads v3 only (a v2 face is refused with the convert message, which names this tool); `svf2to3.py` holds the only v2 parser.

**Inputs.** An SVFN v2 or v3 face, or with `--tree` a folder searched recursively for `*.SVF` (any case).

**Outputs.** A v3 face written by `jamoset.pack_svfn`; with `--tree` the same relative paths below DST (SRC may equal
DST; other files are not copied). Each face is written to a temporary file beside its target, checked there when
`--check` is given, and renamed over the target only if the check passed.

**JSET version.** `--jset-version` defaults to 1 (v2 is for memory-constrained targets only): a v1 block stays v1 and a v2 block is written as v1; `2` writes v2, `auto` writes v2 when it is at least 1024 B smaller; an existing v2 block stays byte-identical under `2` or `auto`; `--jset-big` lets a re-encoded or verbatim-copied block (a v2 block, or the fallback of a JMAP region) exceed the standard limits. `--check` reports a face whose jamo set the parser refused as `composed=unchecked`. A JMAP region (JSET version 3) is copied verbatim (the output's region bytes equal the input's, piece numbers and all); `--jset-version` applies to nothing there and a note on stderr says so; `--check` composes both faces through `svfline.py` (a JMAP-only miss is not composed: the cmap glyph or none, as for a plain face) and the output line reads `jset=3 jmap=BYTES` (` list=1` more for a LIST region, flag 0x08, which is copied the same way and never re-encoded). The same reading applies in `svfline.py`, `maker/detect.py` (kind `svf-jamo`, `jset_version` 3, `jmap_mode` `dense` / `sparse` / `list`, usable only when plane pieces, fallback pieces and compat all have glyphs; `maker/quality.py` `face_facts` reports `pool` for a LIST: the number of distinct pieces the LIST block itself names, its entries and its own compat entries, not the fallback's) and `web/mkindex.py` (`jamo` true for such a face).

**Synopsis.**

    python3 -I tools/svf2to3.py IN OUT [--profile P | --units R,W,T,O] [--box x|y|full] [--jset-version 1|2|auto] [--jset-big] [--check]
    python3 -I tools/svf2to3.py --tree SRC DST [same options]

| Option | Default | Meaning |
|---|---|---|
| `--profile P` | `default` | a writer preset from the table below |
| `--units R,W,T,O` | none | log2 record, row and table units and the offset width 16 or 32 (box `x`) |
| `--box B` | the profile's | box policy: `x` (x-boxed), `y`, `full` (full cells) |
| `--check` | off | compare output with input through `svfline.Face`: has, metrics and cell of every code point and every composed syllable (U+AC00..U+D7A3, U+3131..U+3163) |
| `--tree` | off | convert a folder; prints `REL in= out= data_in= data_out=` per face and a last `total faces= ... data_out= v3_faces= v3_jset= v1_faces= ... failed=` line (`v3_*`: JMAP faces and their region bytes; a LIST region, copied verbatim like any version 3 block, adds ` list=1` to its line: ` jset=3 jmap=BYTES list=1`) |

| Profile | REC / ROW / TAB (log2) | Box | Offsets |
|---|---|---|---|
| `mcu-strict` | 4 / 1 / 4 bytes (2 / 0 / 2) | x | u16, u32 when the data passes `65535 << REC` |
| `default` | 4 / 1 / 4 bytes | x | u32 |
| `dos` | 1 / 1 / 1 bytes | x | u16, u32 past 64 KB |
| `wasm` | 1 / 1 / 1 bytes | x | u16, u32 past 64 KB |
| `full` | 4 / 1 / 4 bytes | full cells | u32 |
| `simd16` | 16 / 1 / 16 bytes | x | u32 |

Exit status: 0 every face passed; 1 a check difference (naming the first differing code point, or the marks-at-origin
flag); 2 an unreadable or invalid input, a SRC that is not a directory, or an unreadable subdirectory. A face that fails
leaves its target untouched and the run goes on. The last line's `faces=`, `in=`, `out=`, `data_in=` and `data_out=`
count converted faces only; `failed=` counts the others. SIGTERM removes the temporary file before exiting.

**Repository modules imported.** `jamoset.py`, `svfline.py`. **Third-party.** None. **Test.** `tools/test_svf2to3.py`
(fixtures in `tools/testdata/v2/`).

### `tools/svf2ttf.py`

**Purpose.** Turn an SVF face, precomposed or a jamo set, back into a bitmap font: a TrueType font (pixel outlines and
an embedded bitmap strike; references 5–8) or a BDF (reference 11); and compare two faces glyph by glyph (the round-trip check).

**Status.** General-purpose.

**Inputs.** An SVFN v3 face, read as the C library loads it (`svfline.Face`): its glyphs (a jamo set's pieces in U+F0000..U+FFFFF
left out, a precomposed face's private-use glyphs kept; surrogates and U+FFFF never) and, for a jamo set, every syllable
and compatibility jamo its table gives (composed by `jamoset.compose`). A face with nothing to export is an error. The licence note beside the
face (see Outputs) unless `--licence` names one.

**Outputs.**

- `ttf`: a TrueType font with `unitsPerEm` = ppem x 64 (ppem defaults to the cell height). `glyf`: each glyph's pixels
  of coverage >= `--threshold` (default 128: every 1 bpp pixel, 2 bpp levels 2 and 3) traced into contours, exact at ppem
  and its multiples, no hinting (a `prep` of one no-op keeps FreeType from autohinting it, so other sizes render the
  outlines with FreeType). `EBLC`/`EBDT`: one strike at ppem in the face's bit depth (1, 2 or 8; image format 1,
  index format 1), each glyph cut to its ink box with its bearings and advance (signed bytes: an ascent, descent, glyph
  bearing x or ink top, or a strike-wide least side bearing or ink extreme past -128..127 is an error that names the field and suggests `--no-strike`, which leaves the strike out, except a least right side bearing above 127, stored as 127;
  `--apple` adds it as `bloc`/`bdat` too). At most 65,534 glyphs. `cmap` (4, and 12 past U+FFFF), `hmtx` (the face's advances; a combining mark advance 0
  at its origin, as `svfline.py` places it), `hhea` / OS/2 typo metrics = ascent and cell height - ascent, OS/2 win
  metrics covering ink moved by a dy, `post` format 3, `head`, `maxp`, `gasp`, `name` (family, style, version, a
  description naming the face, and the licence: for a face of `svf/` the files its row of
  `web/LICENCES.tsv` names (a face under `svf/` with no row is an error unless `--licence` is given); elsewhere the
  `*.TXT` beside the face whose title line names its file or a pattern matching it plus the licence files it names,
  else the licence column of a `FACES.TSV` beside it; as name 13; the OFL file's copyright paragraph above its header
  as name 0; the OFL URL as name 14 when an OFL text is embedded). No GSUB, GPOS or conjoining-jamo
  shaping: the output is precomposed. Timestamps from `$SOURCE_DATE_EPOCH` when set. `--composite` (a jamo set): each
  jamo piece one glyph, every syllable a `glyf` composite of its pieces (`OVERLAP_COMPOUND`) and an `EBDT` compound
  bitmap (image format 8, its own index subtable); the compatibility jamo map to their piece glyphs. 2 and 8 bpp: piece bitmaps start at the pen, and a syllable whose
  pieces overlap with levels whose OR is not their maximum keeps an expanded bitmap (FreeType ORs compound
  components), as does one whose component offset would pass a signed byte (a cell over 128 px); the summary line
  counts them.
- `bdf`: BDF 2.1 (1 bpp) or 2.3 (2 / 8 bpp: the bit depth as the fourth field of `SIZE`; `--bpp1` cuts it to 1 bpp),
  ISO10646-1, each glyph its ink box (BBX) and advance (DWIDTH), `FONT_ASCENT` / `FONT_DESCENT` the face's, 72 dpi
  (`SIZE ppem 72 72`, `POINT_SIZE` ppem x 10, `SWIDTH` advance x 1000 / ppem), `AVERAGE_WIDTH`, the licence note as
  `COMMENT` lines and the copyright as `COPYRIGHT`, in UTF-8.
- `compare`: one line, `compared N glyphs: mismatches M (pixels P, advance A, inked only in A X, only in B Y); blank
  glyphs only one face has Z`, then the first differing code points. Glyphs are placed as `svfline.py` places them
  (pixels as coverage relative to the pen and baseline, and the advance); a blank glyph only one face has counts apart,
  except U+0020, U+00A0 and U+3000, which are mismatches.
- `cps`: the face's code points as `mkfont.py --unicode` ranges.

**Synopsis.**

    python3 tools/svf2ttf.py ttf FACE.SVF OUT.ttf [--family F] [--style S] [--version V] [--ppem N] [--threshold C]
                                                  [--licence FILE|none] [--no-strike] [--apple] [--composite]
    python3 tools/svf2ttf.py bdf FACE.SVF OUT.bdf [--family F] [--style S] [--version V] [--ppem N] [--threshold C]
                                                  [--licence FILE|none] [--bpp1]
    python3 tools/svf2ttf.py compare A.SVF B.SVF
    python3 tools/svf2ttf.py cps FACE.SVF

| Option | Default | Meaning |
|---|---|---|
| `--family F` | `<FACE STEM> SVF` | family name (the default never repeats the source font's name, which an OFL Reserved Font Name may forbid) |
| `--style S` | `Regular` | style name; "Bold" / "Italic" / "Oblique" set the corresponding OS/2 and `head` style bits; weight is 700 for Bold, otherwise 400 |
| `--version V` | `1.000` | name 5; numeric versions also set `head.fontRevision`, otherwise it is 1.0 |
| `--ppem N` | the cell height | the strike's size and the em (1..255) |
| `--threshold C` | 128 (1..255) | coverage a pixel needs to be in the outline (and in a `--bpp1` BDF) |
| `--licence FILE\|none` | the note beside the face | the licence note to embed; `none` embeds none |
| `--no-strike` (ttf) | off | outlines only |
| `--apple` (ttf) | off | also write the strike as `bloc`/`bdat` |
| `--composite` (ttf) | off | a jamo set: pieces once, syllables composite glyphs (glyf composites, EBDT format 8); a no-op with a note for a precomposed face |
| `--bpp1` (bdf) | off | a 2 or 8 bpp face as a 1 bpp BDF |

Exit status: 0; 1 an unreadable face (every subcommand), a value out of range (`--ppem` outside 1..255, a strike
field), a face with nothing to export (`compare`: 1 when mismatches > 0); 2 a usage error. A face
under `svf/` that `web/LICENCES.tsv` does not cover exits 1 unless `--licence` is given; a face
elsewhere with no licence note beside it prints a warning and gets a line saying its source font's licence applies.

The round trip and its results on six faces (precomposed and jamo sets, 1 and 2 bpp, 16 and 24 px, an HWP 1.x face):
[recipes/svf-and-ttf.md, An SVF face back to a TTF bitmap font](../recipes/svf-and-ttf.md#an-svf-face-back-to-a-ttf-bitmap-font); `--composite`
on six jamo sets (sizes, expanded bitmaps, limits): [Composite glyphs](../recipes/svf-and-ttf.md#composite-glyphs---composite).

**Repository modules imported.** `jamoset.py`, `svfline.py`. **Third-party.** fontTools (`ttf`). **Test.**
`tools/test_svf2ttf.py` (on faces of `svf/`: glyph set and composition count, metrics and names, the strike against the
face, 2-bit strike, FreeType renders at 1 x, 1.5 x (unhinted) and 2 x, the `mkfont.py` round trip with and without the strike, dy, BDF;
`--composite`: component counts and offsets, `maxp`, the compound strike resolved as FreeType does, the 2 bpp
expanded-bitmap set, renders, the 2 bpp round trip, fontTools recompile, the precomposed no-op).

---

Up: [Tools index](../tools.md) · Previous: [Precomposed and synthetic face builders](face-builders.md) · Next: [Jamo-set builders and fitting libraries](jamo-builders.md)
