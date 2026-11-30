**English** | [한국어](face-builders.ko.md)

# Precomposed and synthetic face builders

Up: [Tools index](../tools.md) · Next: [Face transforms and export](face-transforms.md)

Numbered references (1–12) are listed in [References](../tools.md#11-references).

## Precomposed and synthetic builders

### `tools/mkfont.py`

**Purpose.** Bake a TTF or OTF into a precomposed SVFN v3 face with Pillow's FreeType rasteriser (references 3–4), from an explicit
code point list (`--unicode` or `--chars-from`; without one it exits 2 with `mkfont: version 1 (code page order) is gone:
pass --unicode SET`). A bitmap BDF or PCF also opens
through FreeType, but only at the pixel size built into the file.

**Status.** General-purpose.

**Inputs.** A TTF, OTF, BDF or PCF read with Pillow's FreeType (`PIL.ImageFont.truetype`). A bitmap BDF or PCF opens
only at the pixel size built into the file (its strike); any other size is `OSError: invalid pixel size`. `fontTools` checks the cmap (`cmap_has`), supports `--fallback-ttf`, decides which requested code points to keep,
and reads strike advances for bitmap-only TrueType fonts (`strike_advance`); `cmap_has` returns None (unknown) for a file that is not an sfnt (BDF, PCF, FNT), so those
are not rejected by the cmap check; actual loading still depends on FreeType. `--chars-from` reads files written by the games (see below).

**Outputs.** A precomposed SVFN v3 face, 1, 2 or 8 bpp, variable width (a metrics table), flag bit 2 set, in the
`--profile` layout. The v1 options `--codepage`, `--count`, `--shadow`, `--center`, `--fixed`, `--fullwidth` and
`--variable` are gone (argparse refuses them).

**Synopsis.** `python3 tools/mkfont.py INPUT OUTPUT --size N [options]`

| Option | Default | Meaning |
|---|---|---|
| `--size N` (required) | - | pixel size to render at |
| `--cell N` | 0 (= `--size`) | cell height |
| `--width N` | 0 (= cell height) | cell width |
| `--bpp {1,2,8}` | 8 | 1 stencil, 2 four levels, 8 coverage |
| `--mono-hint` | off | 1 bpp: FreeType monochrome renderer and the font's hinting |
| `--latin` | off | pick the Latin baseline rule (ascent), also under `--fit-cell`/`--clip-cell` |
| `--ink-advance` | off | take variable width from the ink, not the font metric |
| `--space-advance N` | none | variable width: fix U+0020/U+00A0 advance |
| `--punct-extra N` | 0 | variable width: add N px to `. , : ; ! ? ' …` |
| `--ascent N` | 0 (= chosen) | baseline row from the cell top |
| `--fit-cell` | off | shrink the size until all ink fits the cell |
| `--clip-cell` | off | keep one baseline, clip ink outside the cell |
| `--report FILE.json` | none | write a JSON report beside the face: per-glyph ink boxes, the rows a cell cuts (`--clip-cell`) or nudges, the counts and the chosen size/ascent (any mode); a glyph the cell cuts whole is marked `gone` (the build drops it) |
| `--probe` | off | bake in a tall cell that cuts nothing (cell height and ascent come from the ink boxes) and write the `--report`; past 255 rows only the report is written; refuses `--cell`, `--ascent`, `--clip-cell`, `--fit-cell` (exit 2) |
| `--probe-cell H` | none | with `--probe`: the caller's cell height (1..255), so the report's `auto_ascent` is the baseline `--clip-cell` would choose for that cell |
| `--unicode SPEC` | "" | the code point list (this or `--chars-from` is required): hex ranges, a named set (`ascii`, `latin1`, `hangul`, `jamo`, `cjk-punct`, `kana`, `thai`, `ksx1001`, `ksx1001-nohanja`, `ksx1001-hangul`, `ksx1001-symbols`, `cp949`, `cp949-hangul`) or `file:PATH` |
| `--chars-from FILE...` | none | union of the code points those files use |
| `--limit SPEC` | "" | intersect the result with this code point set |
| `--only-listed` | off | do not always keep ASCII and U+25A1 |
| `--fallback-ttf FILE` | "" | draw code points the main font lacks from this TTF |
| `--fail-on-drop` | off | fail if `--limit` dropped a `--chars-from` character |
| `--require` | off | fail if a requested code point is missing from the font |
| `--profile NAME` | `default` | the SVFN v3 layout profile (name or `REC,ROW,TAB,OFF` units) |
| `--box x\|y\|full` | the profile's | ink box policy of the glyph records |

`--chars-from` recognizes these four formats by file name and reads other files as plain UTF-8: `TEXT.nnn`/`text.nnn` (SCI TEXT patch: a 2-byte header then NUL-separated
UTF-8 strings), `*.str`/`sci-ko.str` (`script<TAB>id[<TAB>room]<TAB>text`, UTF-8), `*.map` (a hires_text INI's `missing=`
and `[glyphs]` absolute codes), `*.trs` (a SCUMM `SCVMTRS` bundle: UTF-8 if the body starts with a BOM, else CP949),
and otherwise plain UTF-8 text.

**Repository modules imported.** `jamoset.py` (SVFN writing and profiles); `bdfface.py` and others import this module. **Third-party.** Pillow (required);
fontTools (optional).

**Test.** `tools/test_mkfont.py`.

### `tools/bdfface.py`

**Purpose.** Bake a precomposed 1 bpp SVF from a precomposed Hangul bitmap font (a BDF) and an ASCII bitmap font (a BDF
or an HBF). It was written for the MI1/MI2 "L" faces but is not game-specific.

**Status.** General-purpose.

**Inputs.** Its own regular-expression BDF reader (KS X 1001 `ENCODING` or Unicode) and HBF reader (single-byte code
ranges with the bitmap files beside them, optionally gzipped). A Hangul BDF and an ASCII BDF/HBF. It keeps only the
Hangul syllables `--chars-from` names (so it needs a text file listing them), ASCII 0x20-0x7E from `--ascii`, and its
own U+2026/U+25A1; it takes no symbols or jamo from either bitmap face unless `--symbols` is given, which also keeps
the other characters `--chars-from` names (KS X 1001 symbols, jamo, Hanja) where the Hangul BDF has them. The cell
defaults to 24x24 whatever the BDF's own box is. An `ENCODING` outside two bytes (the -1 of an unencoded glyph) is
skipped.

**Outputs.** A precomposed SVFN v3 face, 1 bpp, variable width, flags 5 (variable width + marks at origin). It writes
U+2026 (three dots) and U+25A1 (the missing-glyph box) itself. With `--fill-absent` it composes the requested syllables
the face lacks from jamo pieces fitted to the face (through `jamoset.fit_font`).

**Synopsis.**

    python3 tools/bdfface.py --hangul HANGUL.bdf --ascii ASCII.bdf|.hbf --chars-from FILE... -o OUT.SVF [options]

| Option | Default | Meaning |
|---|---|---|
| `--hangul FILE...` (required) | - | Hangul BDF; several (syllables cut from a driver and its Hanja file) are read as one face: a character comes from the first BDF that has it, and a later BDF's glyph keeps its row in the cell (its baseline moved to the first BDF's FONT_ASCENT) |
| `--ascii FILE` (required) | - | ASCII BDF or HBF |
| `--cell WxH` | `24x24` | cell |
| `--ascent N` | ASCII face's FONT_ASCENT | cell row of the ASCII baseline |
| `--hangul-ascent N` | Hangul face's FONT_ASCENT | cell row of the Hangul baseline |
| `--chars-from FILE...` (required) | - | files naming the characters (`mkfont.py` rules) |
| `--hangul-advance N` | the BDF's DWIDTH | syllable advance |
| `--fill-absent` | off | compose the requested syllables the face lacks |
| `--symbols` | off | also take the other characters `--chars-from` names (symbols, jamo, Hanja) from the Hangul BDF, on its baseline with its DWIDTH; its own U+2026 / U+25A1 then replace the drawn ones |
| `--mask-font FILE` | `$JAMOSET_MASK_FONT` / shipped NotoSansKR | `--fill-absent` mask font (`none` = free pieces) |
| `--pylib DIR` | `$JAMOSET_PYLIB` | directory holding freetype and uharfbuzz |
| `--profile NAME`, `--box x\|y\|full` | `default`, the profile's | the SVFN v3 layout profile and ink box policy |
| `-o`, `--output` (required) | - | output path |

**Repository modules imported.** `jamoset.py` (and `mkfont.py`, for `collect_chars_from_files`). **Third-party.** None
(the BDF/HBF readers are its own; `--fill-absent` with a mask font uses freetype/uharfbuzz through `jamoset.py`).

**Test.** `tools/test_bdfface.py`.

### `tools/johab844.py`

**Purpose.** Put the Hangul of a raw 8x4x4 Johab bitmap font into an existing 16x16 1 bpp SVFN base, redrawing each stored
syllable as the OR of its pieces and keeping the base's other glyphs.

**Status.** General-purpose.

**Inputs.** A raw 8x4x4 Johab font (11520 bytes, 360 pieces; read by its own reader) and an SVFN v3 16x16 1 bpp base (`jamoset.parse_svfn`; a v2 face is refused with the convert message (`tools/svf2to3.py`)).
`--eng` reads a raw 8x16 DOS English font (2048 or 4096 bytes).

**Outputs.** The base as SVFN v3 (`jamoset.pack_svfn`) with its Hangul syllables redrawn (still a precomposed 1 bpp face); glyphs are stored in code point order.

**Synopsis.** `python3 tools/johab844.py JOHAB.KOR BASE.SVF OUTPUT [--eng ENG] [--profile NAME] [--box x|y|full]`

| Option | Default | Meaning |
|---|---|---|
| `--eng FILE` | none | raw 8x16 English font for ASCII 0x21-0x7E |
| `--profile NAME`, `--box x\|y\|full` | the base's layout, the profile's box | the SVFN v3 layout profile and ink box policy (without `--profile` the base's own layout is kept) |

**Repository modules imported.** `jamoset.py`. **Third-party.** None. **Test.** `tools/test_jamoset.py`.

### `tools/macfbit_svf.py`

**Purpose.** Convert a Mac HangulTalk 7.1.x type-3 'fbit' jamo-plane font (Seoul12, AppleGothic12/24, AppleMyungjo12/24)
into an SVF v3 jamo-set face, with every KS X 1001 syllable exactly as the Mac draws it.

**Status.** Special-purpose (HangulTalk type-3 fbit). Reads resources supplied by the user.

**Inputs.** The 'fbit' resource (482 glyph slots, 2 banks x 241) and InputBackSupport 'HTBL' 1 (4 bytes per KS code:
bank and three glyph bytes; the format is described in `tools/macfbit3.py` and [recipes/classic-mac.md](../recipes/classic-mac.md#classic-mac-hangultalk-71)). `--latin` reads
the family suitcase's resource fork ('FOND' + 'NFNT') for ASCII 0x20-0x7E at the cell's point size.

**Method.** The Mac picks its medial (and the ㄱ ㄹ ㅇ finals) by the initial more finely than 12 lead classes allow
when every Mac slot is one piece (`slot_conflicts`), so pieces are cell caps of the Mac planes: medial = AND of the
cell's Mac medials, final = AND of its Mac finals, initial = the rest of each syllable (the Mac initial plus the
lead-specific strokes the shared medial leaves out; reported as residual pixels). `search_classes` merges lead and tail
classes while no KS syllable stops being exact and no residual pixel is added (or a count is above 12);
`fit_limits` moves single jamo between classes when a table needs more than 32 / 24 / 16 sets. Sets: per domain
(lead class / vowel / tail class) the cells' partial rows merge where they agree (`cluster`). The 8,822 syllables
outside KS are extrapolated: "regular" when each of the syllable's cells holds KS syllables and the set fixes its jamo
from KS data, "guess" otherwise (a cell no KS syllable reaches takes the nearest observed cell's set; a jamo a set
lacks is filled with a plain Mac glyph of the nearest context). Extrapolated syllables are not Mac output.

**Direct mode (default, `--mode direct`).** The Mac structure itself, no extrapolation: a JMAP block (JSET version 3,
spec "Jamo-set fonts") whose pieces are the Mac slots (`direct_jmap`): per plane in slot order (initial, medial, final;
a slot referenced in two planes is refused), byte-identical bitmaps of one plane folded (never across planes) unless
`--no-dedup`, an entry per KS syllable (field = piece in the plane, 0 = no plane), the one-plane compat jamo as a piece
of their kind's plane, a compat jamo with more than one plane stored whole at U+3131 + k. Only the 2,350 KS syllables and
the 51 compat jamo compose (the other syllables are plain missing glyphs); `--with-jset` also derives the extrapolated
JSET as above (`--classes` or the search) and stores it as the JMAP fallback (`--jset-version` applies to it; its pieces
are numbered above the JMAP's, its compat entries blank), so all 11,172 compose (sizes of `--with-jset` on real Mac faces have not been measured); the JMAP block (fallback included)
must stay within 65,534 bytes. `--mode derived` writes the extrapolated face of the Method section above, byte for
byte what the tool wrote before direct mode. `verify` takes the mode from the face (a direct face needs no
`--classes`) and compares every code of `macfbit3.Fbit3(fbit, htbl).compose` (2,350 + 51) in Python and, with
`--svfdump`, in the C reader (build it with `-DSVF_JMAP=1`); the report of `build` gains `mode`, `jmap` (block bytes),
`pieces` (plane pieces), `fallback_pieces`, `pieces_as_slots` (one plane piece per referenced Mac slot) and `fallback`
(bytes). `verify_direct` refuses a LIST face (`verify: a LIST face (JSET version 3 flag 0x08) is not a direct-mode face`; the builder here is plane-only) and reports `non_ks_present` (syllables outside KS the face has pieces for), the C check
`non_ks_ink` (those whose cell has ink). `--sheets` / `--name` belong to `--mode derived`; direct refuses them.

**Optional tests with real inputs.** `tools/test_macfbit_svf.py` class `RealFaces` runs the five faces when `SVF_MAC71_INPUTS` names a
directory holding `Seoul12`, `AppleGothic12`, `AppleGothic24`, `AppleMyungjo12`, `AppleMyungjo24` as `<Name>.fbit` (the
decoded 'fbit' resource) and `<Name>.htbl1` (InputBackSupport 'HTBL' 1, the same file for every face). Fill it from your own decoded resources: the 'fbit' resource of
each font's resource fork (`python3 tools/macfbit3.py fbit FORK OUT`) and the 'HTBL' 1 resource of InputBackSupport:

```sh
DST=/path/to/mac71-inputs; mkdir -p "$DST"
for n in Seoul12 AppleGothic12 AppleGothic24 AppleMyungjo12 AppleMyungjo24; do
  python3 tools/macfbit3.py fbit "/path/to/forks/$n.rsrc" "$DST/$n.fbit"; cp /path/to/HTBL1.bin "$DST/$n.htbl1"; done
SVF_MAC71_INPUTS=$DST python3 -m unittest tools.test_macfbit_svf.RealFaces
```

**Outputs.** SVFN v3, 1 bpp, cell h x h (12 or 24), ascent h - h/6, JSET flag; pieces at U+F0000 + n; the
compatibility jamo by compat piece where the Mac glyph is a piece of its natural table, else stored whole; Latin with
per-glyph dy (a glyph wider than the cell is shifted into it, noted). `--report` writes JSON (classes, sets, sizes for
JSET v1 and v2, extrapolation counts, verification); `--sheets` writes PNG sheets (Mac vs face vs XOR, KS 1x/3x,
extrapolated samples, pieces; needs PIL).

**Synopsis.**
`python3 tools/macfbit_svf.py analyse FBIT HTBL1 [-o OUT.json]`
`python3 tools/macfbit_svf.py build FBIT HTBL1 -o FACE.SVF [--mode direct|derived] [--no-dedup] [--with-jset] [--classes OUT.json] [--latin SUITCASE.rsrc] [--latin-size N] [--report R.json] [--sheets DIR] [--name P] [--jset-version 1|2|auto] [--jset-big]`
`python3 tools/macfbit_svf.py verify FACE.SVF FBIT HTBL1 [--classes OUT.json] [--svfdump PATH ...]`

| Option | Default | Meaning |
|---|---|---|
| `--mode direct\|derived` | direct | JMAP face of the Mac structure (KS only), or the extrapolated JSET face |
| `--no-dedup` | dedup on | direct: one piece per Mac slot instead of one per distinct bitmap of a plane |
| `--with-jset` | off | direct: the derived JSET becomes the JMAP fallback (all 11,172 syllables compose) |
| `--classes FILE` | search | take `lc` / `tc` from an `analyse` JSON (derived, `--with-jset`, verify of a derived face) |
| `--latin FILE`, `--latin-size N` | none, the cell size | ASCII from the family's 'NFNT' strike |
| `--jset-version 1\|2\|auto` | 1 | JSET block version (`jamoset.pack_jset`; direct: of the `--with-jset` fallback; auto = `jamoset.choose_jset_version`) |
| `--jset-big` | off | derived and `--with-jset`: search up to 19 x 28 classes and fit to 128 / 128 / 64 sets; the JSET is written with `big=True` |
| `--svfdump PATH` | none | also compare the C renderer's syllables (`c/tests/svfdump.c`), repeatable |

`analyse` and `build` also accept `--out` for `-o`.

**Repository modules imported.** `jamoset`, `macfbit3`. **Third-party.** PIL for `--sheets` only. **Test.** `tools/test_macfbit_svf.py` (synthetic fbit / HTBL / NFNT fixtures).

### `tools/svf_synth.py`

**Purpose.** Write synthetic SVFN faces for the C renderer's tests, built with `jamoset.write_svfn`.

**Status.** Test/support-only.

**Inputs.** `--from` a valid jamo-set face for every kind but `--marks`.

**Outputs.** A synthetic SVFN face: a jamo set with a broken JSET block (one bad kind), a valid face with a JMAP (JSET
version 3) block or a broken one, an 8 bpp face, or a 16 px 1 bpp flag-bit-2 marks face.

**Synopsis.** `python3 tools/svf_synth.py (--jset-bad KIND | --reencode | --jset-variant V | --jmap-variant V | --jmap-bad KIND |
--jset-unused-finset | --jset-cut N | --bpp8 | --marks | --layout-bad KIND) [--from FACE] [--jset-version 1|2] OUT`

`--jset-version` is the JSET block version of every JSET written and, unlike the shipped writers, **defaults to 2**:
this is a test tool and most of its cases exercise the version 2 reader and its refusals. `--jset-bad KIND` breaks one
rule of the block: the version 2 kinds are `lc13`, `tc13`, `ni33`, `nm25`, `nf17`, `length`, `leadclass`, `finset`,
`initset`, `missing_piece`, `magic`, `version`, `version4`, `short`, `na_over`, `reserved`, `pad_bits`,
`alias_no_presence`, `abase_over`, `alias_blank`, `missing_alias_piece`, `base_wrap`, `compat_set_over`,
`compat_slot_blank`, `compat_bits56` and the `compat_*_bit7` kinds; with `--jset-version 1` the version 1 kinds are
`lc13`, `tc13`, `ni33`, `nm25`, `nf17`, `length`, `leadclass`, `finset`, `missing_piece`, `magic`, `version`, `short`.
The five count kinds `lc13` ... `nf17` (`BAD_KINDS_STD`) are bad only for the narrow readers: a BIG reader and
`jamoset.unpack` read them as valid tables. The BIG kinds `lc20`, `tc29`, `ni129`, `nm129`, `nf65` (`BAD_KINDS_BIG`,
both versions) are one past one BIG cap each and refused by every reader
(`python3 tools/svf_synth.py --help` and the module docstring describe each). `--reencode` rewrites FACE's JSET block in
the `--jset-version` (1: `pack_v1`, piece numbers kept; 2: `pack`, pieces renumbered). `--jset-variant V` writes a
valid version 2 block of another shape (`alias`, `bit7`, `overlap`, `limits`, `w0`; version 2 only) or, for
BIG readers, `limits_big` (19 x 28 classes, 128/128/64 sets, no alias: 29,708 B in version 2, 47,373 B with
`--jset-version 1`) and `limits_big_alias` (the same with every slot an alias, 45,068 B; version 2 only), each with a
glyph for every piece.
`--jmap-variant V` writes a valid JSET version 3 (JMAP) block built from FACE's tables by `jamoset.jmap_from_tables`
(`sparse3`, `sparse4`, `dense3`, `dense4`, `hybrid1`, `hybrid2` with 16 exception syllables over a version 1 or 2
fallback, `dhybrid1` / `dhybrid2` (dense, 3 / 4 byte entries, over a version 1 / 2 fallback: a 34 / 45 KB region), `hybrid_big1`, `hybrid_big2` (BIG fallbacks), `adv0`, `adv0fb` (advance 0 in the JMAP and in its version 1 fallback), `sparse_full` (the SPARSE flag with all 11,172 entries, assembled by hand because `pack_jmap` writes that count dense), `blanks`, `pi2047`); `--jmap-bad KIND` breaks one JMAP rule (the 23 `JMAP_BAD_KINDS`, the module
docstring names the rule of each; `jmap_missing_piece` and `jmap_region_max` have a valid block and fail the piece-glyph
rule and the 65,534 byte region cap in the reader; `v2_as_v3` is the first rule its fields break, R3 for NEODG16G).
LIST variants and kinds are their own lists (`LIST_VARIANTS`, `LIST_BAD_KINDS`; `JMAP_VARIANTS` and `JMAP_BAD_KINDS` keep their 15 and 23 names, `--jmap-variant` / `--jmap-bad` accept both): `--jmap-variant list1` (38 entries, s = 0, 300, ..., 11,100: whole cells and recombinations differing from the fallback's own, over the source's own fallback version re-encoded with advance 16), `list2` (version 2 fallback, pieces renumbered 5, 3, 9, ...), `list_nofb` (one entry, no fallback), `list_blank`, `list_zero`, `list_compat`, `list_max` (255 entries, keys 0 and 11,171, no fallback, 2,158 bytes) and `list_big` (over the `limits_big` tables); `--jmap-bad` takes 22 `jlist_*` kinds, byte edits of `list1` (`jlist_short_nofb`, `jlist_length` of `list_nofb`), each breaking one rule of `unpack_jmap` (R1, L2, L3, R4, L6; the module docstring names them) except `jlist_field_noglyph`, `jlist_field_fffe`, `jlist_compat_noglyph` (`parse_svfn` marks the face bad) and `jlist_region_max` (header JSET size 0x10000).
Both ignore `--jset-version`, need a FACE with JSET tables (not itself a JMAP face), and drop the piece glyphs' dy (the
planes are written without dy); the 3 byte kinds refuse a FACE that gives a 4 byte block and the 4 byte kinds one that gives
a 3 byte block (a clear error). `sparse4`/`dense4` pad all three planes past 255 and name padded pieces from index 256;
`pi2047` is built by hand; `hybrid1` blanks one JMAP compat entry so the fallback's answers it. `--from FACE` is required by every kind but `--marks`. `--profile P` / `--units R,W,T,O` and `--box`
choose the v3 layout (default: the `default` profile; not with `--layout-bad`). There is no default output path.

**Repository modules imported.** `jamoset.py`. **Third-party.** None. **Test.** `tools/test_c_renderer.py`.

---

Up: [Tools index](../tools.md) · Next: [Face transforms and export](face-transforms.md)
