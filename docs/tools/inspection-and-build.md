**English** | [한국어](inspection-and-build.ko.md)

# Inspection, documentation figures, build and web tools

Up: [Tools index](../tools.md) · Previous: [Learned splitting, filling, merging and exceptions](jamo-hybrid-and-patch.md) · Next: [Finding and cutting fonts out of binaries and ROMs](extraction.md)

Numbered references (1–12) are listed in [References](../tools.md#11-references).

## 4. Inspection and checking

The documentation and the agent skills are checked by tests: `python3 -B -m unittest tools.test_tools_doc
tools.test_recipes tools.test_skills`. `tools/test_skills.py` reads `skills/*/SKILL.md` and requires valid frontmatter,
tool files that exist, options `jamohybrid.py` and `jamoset.py` define, links and anchors that resolve, and no local
absolute path. Test files are outside this document's census, so they are described here rather than as sections.

### `tools/facecheck.py`

**Purpose.** Face manifest and map-face checks: record the sha256 of every committed face, verify a manifest after a
move, and check that every face a map names can be found.

**Status.** General-purpose.

**Inputs.** Git blobs (`manifest`), a manifest TSV (`verify`), map files and optionally a builtin zip (`mapfaces`).

**Outputs.** A manifest TSV, or `MISSING`/`CHANGED` lines and an exit code. It writes no font.

**Synopsis.**

    python3 tools/facecheck.py manifest --git REPO --rev REV --path DIR [--path DIR ...] [--exclude GLOB] [--exclude GLOB ...] -o OUT.tsv
    python3 tools/facecheck.py verify MANIFEST.tsv [--map OLD_PREFIX=NEW_DIR] [--map OLD_PREFIX=NEW_DIR ...]
    python3 tools/facecheck.py mapfaces --maps DIR [--maps DIR ...] --root PREFIX=DIR [--root PREFIX=DIR ...] [--builtin-zip FILE] [--builtin-zip FILE ...]

Every list option is `action="append"`: give one value per flag and repeat the flag. `manifest`: `--git`, `--rev`,
`--path` (required), `--exclude`, `-o` (required). `verify`: `MANIFEST.tsv`, `--map`. `mapfaces`: `--maps` (required),
`--root` (required), `--builtin-zip`.

**Repository modules imported.** None. **Third-party.** None (git, zipfile). **Test.** `tools/test_facecheck.py`.

### `tools/fontmetrics.py`

**Purpose.** Report whether a face's advances clear its glyphs: print the header, the advances and ink widths seen, and
list glyphs whose `bearingX + inkWidth` reaches past the advance.

**Status.** General-purpose.

**Inputs.** SVFN v3 faces, read with `jamoset.parse_svfn`.

**Outputs.** A text report (no file).

**Synopsis.** `python3 tools/fontmetrics.py FACE [FACE ...]` (no options).

**Repository modules imported.** `jamoset.py`. **Third-party.** None. **Test.** None.

### `tools/svfline.py`

**Purpose.** The Python reference for the C renderer's line drawing: decode UTF-8, pick each code point's face from a
chain, draw cells on one baseline with advances, dy and combining marks, and measure a line.

**Status.** General-purpose.

**Inputs.** SVFN faces, read with `jamoset.parse_svfn` and the engine's load rules (a dy range only when valid, a
metrics table only when it fits, a JSET block only when it unpacks and every piece has a glyph).

**Outputs.** A GRAY8 buffer on stdout (`line`) or a one-line measure (`measure`). Also a library: `layout`, `measure`,
`placements`, and the `Target` conversions.

**Synopsis.**

    python3 tools/svfline.py line W H X Y TEXT FACE...
    python3 tools/svfline.py measure TEXT FACE...

No options. `TEXT` is the argument's bytes, decoded as UTF-8 (invalid subparts become U+FFFD, or are skipped when no
face has it). The library takes `scale=(num, den)` for the renderer's scaling.

**Repository modules imported.** `jamoset.py`. **Third-party.** None. **Test.** `tools/test_c_renderer.py` and
`tools/test_web_picker.py`.

### `tools/vesa_lines.py`

**Purpose.** The Python reader of `c/ports/dos/vesa-lines.txt` (the DOS VESA example's table of colours and lines) and
the oracle of that example: the back buffer `c/ports/dos/svfvesa.c` should hold after drawing the file's lines. Its
parser matches `c/ports/dos/vesa_lines.c` (same table, palette and refusal message at the same line); change the two
together.

**Status.** Special-purpose (the DOS VESA example).

**Inputs.** A `vesa-lines.txt` file (format in `c/ports/dos/vesa_lines.h` and `c/ports/dos/README.md`) and, for
`--expect`, a directory of the faces it names (8.3 upper-case `.SVF` names).

**Outputs.** `--print-table`: the parsed table and palette as `c/tests/vesa-lines-dump` prints it. `--expect`:
`sum=<FNV-1a of the expected back buffer, 8 hex digits>`. A refusal prints `line N: message` and exits non-zero.

**Synopsis.**

    python3 tools/vesa_lines.py --print-table FILE [--dac 6|8]
    python3 tools/vesa_lines.py --expect FILE --faces DIR W H BPP

`BPP` is 8, 15, 16, 24 or 32 (INDEXED8, RGB555, RGB565, RGB888, XRGB8888).

**Repository modules imported.** `svfline.py` (and through it `jamoset.py`). **Third-party.** None. **Test.**
`tools/test_c_renderer.py` (`TestVesaLines`); used by `c/ports/dos/vesa-shots.sh`.

### `tools/doc_figures_jamo.py`

**Purpose.** Draws the pixel figures of [jamo-sets.md](../jamo-sets.md) (pieces and composition, the sets of one jamo,
precomposed against jamo set, the JSET version 1 lookup of one syllable).

**Status.** Special-purpose (documentation).

**Inputs.** Only the OFL faces `svf/iolo/SANS8J.SVF` (reference 12) (8x4x4 jamo set) and `svf/dos/NEODG16.SVF` (precomposed); it
refuses any other path, so no Apple or ROM data can reach a published figure.

**Outputs.** `compose.png`, `sets.png`, `precomposed.png`, `lookup.png` in `docs/images/jamo-sets/` (indexed PNG, fixed
palette: the same bytes on every run), and one line comparing the two faces over the 2,350 KS X 1001 syllables.

**Synopsis.**

    python3 -I tools/doc_figures_jamo.py [--out DIR] [--check]

`--check` renders in memory and compares with the files in `DIR` byte for byte (exit 1 on a difference).

**Repository modules imported.** `jamoset.py`. **Third-party.** Pillow. **Test.** `--check`.

### `tools/doc_figures_split.py`

**Purpose.** Draws the pixel figures of [jamo-split.md](../jamo-split.md) (a precomposed syllable with its fitted pieces,
recomposition and difference; an exact against an approximate fit; the blank medial ㅡ pieces of `NEODG16A`; touching
strokes of an outline font at 12, 16 and 24 px; mean IoU against bytes for each set system) and prints the measurements
the document quotes. The set-system chart plots the fit results recorded in the script's `BUDGET` table (measured with
`jamoset.py --from-ttf`, about 10 minutes); it does not re-run those fits.

**Status.** Special-purpose (documentation).

**Inputs.** Only the allowed OFL fonts: `ttf/nanumgothic/NanumGothic-Regular.ttf` (baked by `mkfont.py`'s `render()` at
16 px, `--clip-cell`, and fitted to 8x4x4 by `jamoset.fit_font` in memory), `svf/dos/NEODG16.SVF` (comparison and
labels), `svf/dos/NEODG16A.SVF` and `svf/jamo-extra/NDGPR16.SVF`; it refuses any other path, so no Apple, ROM or
proprietary data can reach a published figure.

**Outputs.** `split.png`, `exact.png`, `blank.png`, `touch.png` (indexed PNG, fixed palette) and `budget.png` (RGB) in
`docs/images/jamo-split/` (no metadata: the same bytes on every run with the same Pillow and FreeType, both printed), and lines with the fit's bytes,
exact count and mean IoU over the 2,350 KS X 1001 syllables, the comparison of `NEODG16A` with `NEODG16`, the syllables
whose medial ㅡ piece is inkless, and the ink component counts of the touch figure.

**Synopsis.**

    python3 -I tools/doc_figures_split.py [--out DIR] [--check]

`--check` renders in memory and compares with the files in `DIR` byte for byte (exit 1 on a difference or a missing file).
It takes about a second.

**Repository modules imported.** `jamoset.py`, `jamofit.py` (through `jamoset`), `mkfont.py`. **Third-party.** Pillow.
**Test.** `--check`.

### `tools/doc_figures_jamoguide.py`

**Purpose.** Draws the sample and piece figures of [jamo-split-guide.md](../jamo-split-guide.md) and [jamo-split-guide.ko.md](../jamo-split-guide.ko.md): precomposed against split comparisons and initial/medial/final piece sheets for Neo Dunggeunmo 16, NanumGothic 12 / 16 px and Galmuri11 12 px.

**Status.** Special-purpose (documentation).

**Inputs.** OFL font paths as arguments: `--neodg` (default `svf/dos/NEODG16.SVF`), `--nanumgothic FILE` (`NanumGothic.ttf`), `--galmuri11 FILE` (`Galmuri11.ttf`), plus optional `--pylib DIR` for `numpy` / `freetype-py`. No private font path is written in the script; any omitted or missing font skips its case. Each face is built in a temporary directory by the guide's commands (`jamohybrid.py`, `jamoset.py`, `mkfont.py`), run with `-I`.

**Outputs.** Six indexed PNGs in `docs/images/jamo-split-guide/` (fixed palette, no metadata): `case1-neodg16-sample.png`, `case1-neodg16-pieces.png`, `case2-nanumgothic-sample.png`, `case2-nanumgothic-pieces.png`, `case3-galmuri11-sample.png`, `case3-galmuri11-pieces.png`. Sample images are black on white at 2x; piece sheets colour initial, medial and final pieces at 4x with labels from `NEODG16.SVF`.

**Synopsis.**

    OMP_NUM_THREADS=4 python3 -I tools/doc_figures_jamoguide.py --nanumgothic FONT --galmuri11 FONT [--neodg FILE] [--pylib DIR] [--out DIR] [--check]

`--check` regenerates in memory and compares with the files in `DIR` byte for byte (exit 1 on a difference, a missing file, or any skipped face; skipped faces are listed so a partial run never reports `ok`).

**Repository modules imported.** `jamoset.py`, `svfline.py` (and runs `jamohybrid.py`, `jamoset.py`, `mkfont.py`). **Third-party.** Pillow, numpy, freetype-py. **Test.** `--check`.

### `tools/doc_figures_aa.py`

**Purpose.** Draws the pixel figures of [anti-aliasing.md](../anti-aliasing.md) (one syllable at 1/2/8 bpp, the 2 bpp
levels on each target, 2 bpp jamo composition by maximum against OR, outline to coverage to levels, downscaling from a
36 px face, one line on MONO, GRAY, GRAY8, RGB565 and XRGB8888).

**Status.** Special-purpose (documentation).

**Inputs.** Only the allowed OFL fonts: `svf/jamo-extra/GOTHA16.SVF`, `GOTHA16A.SVF`, `SGDAY16A.SVF`,
`NSQRR16.SVF`, `svf/dos/NSQRR36.SVF`, `NSQRR16A.SVF`, `PAPLG16.SVF`, `PAPLG18.SVF`, `NEODG16.SVF` (labels) and
`ttf/nanumgothic/NanumGothic-Regular.ttf`; it refuses any other path, so no Apple or ROM data can reach a published
figure. Glyphs are read and drawn through `svfline.py` (faces, line layout, `Target`) and, for the outline figures,
`mkfont.py`'s `render()` packed by `jamoset.pack_svfn`.

**Outputs.** `bpp.png`, `levels.png`, `compose.png`, `outline.png`, `downscale.png`, `targets.png` in
`docs/images/anti-aliasing/` (RGB PNG, no metadata: the same bytes on every run with the same Pillow and FreeType,
both printed), and one line saying whether the 2 bpp downscale equals the draw-time scale quantised to 4 levels.

**Synopsis.**

    python3 -I tools/doc_figures_aa.py [--out DIR] [--check]

`--check` renders in memory and compares with the files in `DIR` byte for byte (exit 1 on a difference).

**Repository modules imported.** `jamoset.py`, `svfline.py`, `mkfont.py`, `svfscale.py`. **Third-party.** Pillow.
**Test.** `--check`.

### `tools/doc_figures_x11.py`

**Purpose.** Draws the sample images of [recipes/x-window.md](../recipes/x-window.md): one per face the recipe builds
(Daewoo Gothic 16, Daewoo Mincho 16 and 24, Baekmuk Gulim, Batang and Dotum 16 and Gulim 12, the hanterm johab844-1
font `dkbgoth` and johab-1 font `johabm16`, Hanyang Gothic 16, KAIST newmj 16, iyagi 16 and philgi 16).

**Status.** Special-purpose (documentation).

**Inputs.** Folders and files as arguments: `--misc DIR` (the X11 core fonts folder: the Daewoo PCFs and the ASCII fonts
`8x16.pcf.gz`, `12x24.pcf.gz`, `6x12.pcf.gz`, required), `--baekmuk DIR`, `--hanterm DIR`, `--hanyang DIR`, `--newmj F`,
`--iyagi F`, `--philgi F`; no path to a font is written in the script, and a face whose files are not there is
skipped. Each face is built in a temporary directory by the recipe's commands (`maker/srcprep.py pcf-bdf`,
`bdfface.py --symbols`; `mkfont.py` for the ASCII face and `jamoset.py --layout hanterm-844 / hanterm-johab --base
--check` for the hanterm fonts), run with `python3 -I`.

**Outputs.** PNG files in `docs/images/recipes/x-window/` (8-bit grey, black on white, every pixel doubled, no
metadata): per face four lines, two Korean pangrams, an English line, the ASCII symbols and the KS X 1001 symbols
`※☆★○●◎◇◆□■△▲→←↑↓`. A character the face lacks is left out of its line and printed (the jamo sets have no symbols).

**Synopsis.**

    python3 -I tools/doc_figures_x11.py --misc DIR [--baekmuk DIR] [--hanterm DIR] [--hanyang DIR] [--newmj F] [--iyagi F] [--philgi F] [--out DIR] [--check]

`--check` renders in memory and compares with the files in `DIR` byte for byte (exit 1 on a difference or a missing
file, and when a face was skipped because its option was not given or its file is not there; it lists them, so a
partial run never reports `ok`). The images depend only on the font files.

**Repository modules imported.** `svfline.py`, `binscan.py` (and the tools it runs). **Third-party.** Pillow (through
`mkfont.py`, for the ASCII face of the hanterm fonts). **Test.** `--check`.

### `tools/doc_figures_mac.py`

**Purpose.** Draws the sample images of [recipes/classic-mac.md](../recipes/classic-mac.md): one per face (the HangulTalk 1.0
'fbit' fonts Gotic12 and Munjo24; the HangulTalk 7.1.2 type-3 'fbit' fonts Seoul12, AppleGothic12 and AppleMyungjo24;
the 'bloc'/'bdat' strikes of the Korean System 7.5.3 bitmap-only fonts AppleGothic 12 and 16, AppleMyungjo 16 and 24,
Seoul 12 and 16, #신명조 16 and #궁서체 16; Hangang 16 of Mac OS 8.5), and 7.5.3 Seoul at its eight strikes.

**Status.** Special-purpose (documentation).

**Inputs.** Folders as arguments: `--ht10 DIR` (the HangulTalk 1.0 System Folder: `Gotic12.rsrc`, `Munjo24.rsrc`),
`--ht712 DIR` with `--htbl FILE` (the 7.1.2 CD's `[splt]` archives and family suitcases, and its
`InputBackSupport[INIT].rsrc`), `--kh753 DIR` (the 7.5.3 CD's bitmap font install folder, `NAME/NAME[FFIL].rsrc`),
`--kh85 DIR` (the Mac OS 8.5 font folder, `한강체[FFIL].rsrc`). No path to a font is written in the script, and a face
whose files are not there is skipped. Each face is built in a temporary directory by the recipes' commands
(`jamoset.py --layout mac-fbit-45sets --check`; `srcprep.py mac-htbl`, `macfbit3.py unpack` / `fbit`,
`macfbit_svf.py build --latin` and `verify`; `macsfnt.py extract` / `unicode` and `mkfont.py --size N --bpp 1` at a
strike's size, which the script reads from the font's `bloc` / `EBLC` table with a bounds-checked reader), run with
`python3 -I`; a short bootstrap puts the tool's own folder first on its path and appends the user site-packages
folder, so that `macsfnt.py` and `mkfont.py` find a user-installed fontTools. The script computes that folder
(`site.getusersitepackages()`, which follows `PYTHONUSERBASE` and the home folder, so it comes from the caller's
environment) and passes it in; the working directory is not on the path.

**Outputs.** PNG files in `docs/images/recipes/mac/` (8-bit grey, black on white, every pixel doubled, no metadata): per
face the four lines of `tools/doc_figures_x11.py`. A character the face lacks is left out of its line and printed, and
a line left empty is dropped (the HangulTalk 1.0 fonts hold Hangul only; the 7.1.2 faces have no KS X 1001 symbols). A
face without U+0020 advances half a cell at a space. Each line printed gives the face's cell, size in bytes and the
first line's `width ascent descent`. One more image, `kh753-seoul-sizes.png`, draws `<ppem> 다람쥐 헌 쳇바퀴에 타고파 ABC 123`
once per strike of 7.5.3 Seoul (9, 10, 12, 14, 16, 18, 20, 24), each line on that strike's face.

**Synopsis.**

    python3 -I tools/doc_figures_mac.py [--ht10 DIR] [--ht712 DIR --htbl F] [--kh753 DIR] [--kh85 DIR] [--out DIR] [--check]

`--check` renders in memory and compares with the files in `DIR` byte for byte (exit 1 on a difference or a missing
file, and when a face was skipped because its option was not given or its file is not there; it lists them, so a
partial run never reports `ok`). The 'fbit' images depend only on the font files; the strike images also on Pillow and
its FreeType (printed); the images in the repository were made with Pillow 10.2.0 and FreeType 2.13.2.

**Repository modules imported.** `doc_figures_x11.py`, `svfline.py`, `binscan.py` (and the tools it runs).
**Third-party.** Pillow and fontTools (through `mkfont.py` and `macsfnt.py`). **Test.** `tools/test_doc_figures_mac.py`
(the strike reader on synthetic and truncated tables, the skip report, the sizes image's height on two synthetic faces, the bootstrap's path: run from a working
directory with a planted module, the directory is not on the path and the user site comes last), `--check`.

## 5. Build scripts

### `tools/build/build_faces.py`

**Purpose.** Rebuild the faces of `svf/` from their upstream fonts with the [face builders](face-builders.md) and [jamo builders](jamo-builders.md), as the recipe table
`tools/build/faces.tsv` says, and compare each result with the face in `svf/`.

**Status.** General-purpose (the provenance check of the shipped faces; [recipes/svf-faces.md](../recipes/svf-faces.md) explains every recipe).

**Inputs.** `tools/build/faces.tsv` (face, method, source, args, codepoints, expect, note; one row for every face of
`svf/`), the code point lists under `tools/build/cps/`, and the source fonts in `ttf/`. A row whose source is
`ext:NAME` names an externally supplied font; `--ext NAME=PATH` supplies it, else the row is reported
`skipped`.

**Outputs.** `OUT/<face>` for every row it builds, and one line a face on stdout: `identical` (the same bytes as
`svf/`), `pixels` (the same glyphs, metrics and header values in another byte layout) or `differs: ...` (what differs),
then a `build_faces:` total line. Writes nothing outside `OUT`.

**Synopsis.** `python3 tools/build/build_faces.py --out DIR [FACE ...] [--ext NAME=PATH ...] [--list]`. FACE is a row's
face (`dos/NGOTB15.SVF`) or its file name; none means every row with a recipe. Exit 0 when every built face matches its
row's `expect` (an `identical` row must be identical), 1 otherwise, 2 for a usage error. `mkfont` rows run
`tools/mkfont.py SOURCE OUT ARGS --unicode CODEPOINTS` and then `tools/svf2to3.py --profile default` (the canonical
record order of `svf/`); `jamoset` rows run `mkfont.py` with the arguments before `|` and `tools/jamoset.py --from-svf`
with those after it.

**Repository modules imported.** `tools/jamoset.py` (and it runs `mkfont.py`, `svf2to3.py`, `jamoset.py`).
**Third-party.** Those of `mkfont.py` (Pillow, fontTools). **Test.** `tools/test_build_faces.py`.

### `tools/build/faces.tsv`

**Purpose.** The recipe table of `tools/build/build_faces.py`: one row for every face of `svf/` (face, method, source,
args, codepoints, expect, note). `method` is `mkfont`, `jamoset` or `none` (no recipe with those builders;
the note says why). `codepoints` names a `mkfont.py --unicode` set or a file under `tools/build/cps/` (one hex code point
or range a line, the face's own code point list). [recipes/svf-faces.md](../recipes/svf-faces.md) explains every row; `tools/test_build_faces.py`
keeps the table complete.

## 6. Web (WASM picker)

### `web/build.sh`

**Purpose.** Build the WASM font picker: the C renderer as `svf.js` + `svf.wasm`, the face index, and the face and
licence files.

**Status.** General-purpose.

**Inputs.** The C sources under `c/`, `svf/`, and the page sources. It needs emcc from emsdk.

**Outputs.** Under `OUT` (default `web/dist`): `svf.js`, `svf.wasm`, `faces.json`, `faces/<group>/<FILE>.SVF`,
`licences/<group>/<FILE>`, and copies of `index.html`, `picker.js`, `style.css`.

**Synopsis.** `bash web/build.sh [OUT]`. Env: `EMSDK` (default `~/opt/emsdk`). It calls `web/mkindex.py` and
`web/copyfaces.py`.

**Repository modules imported.** None (it runs `web/mkindex.py` and `web/copyfaces.py`). **Third-party.** emscripten
(`emcc` from emsdk). **Test.** `tools/test_web_picker.py` (through `web/build.sh`).

### `web/copyfaces.py`

**Purpose.** Copy the faces and licence files a `faces.json` names from `SVF_DIR` into `OUT`, checking every path
stays under the roots.

**Status.** General-purpose.

**Inputs.** `SVF_DIR` and a `faces.json` (read with the standard `json` module).

**Outputs.** The copied face and licence files under `OUT` (no font is changed).

**Synopsis.** `python3 web/copyfaces.py SVF_DIR FACES_JSON OUT` (no options). It prints `F faces, N MB copied` and
exits 2 on the first bad path.

**Repository modules imported.** None. **Third-party.** None. **Test.** `tools/test_web_picker.py` (through
`web/build.sh`).

### `web/mkindex.py`

**Purpose.** Write `faces.json` (format `svf-fonts-web-index/1`), the face index of the picker, from `svf/` and the
licence and family tables.

**Status.** General-purpose.

**Inputs.** Every `svf/**/*.SVF`, read with `tools/jamoset.py parse_svfn` and `tools/svfline.py Face` (loaded by path);
`LICENCES.tsv` and `FAMILIES.tsv` (and `svf/jamo-extra/FACES.TSV`).

**Outputs.** `faces.json`, one entry per face (key, url, group, label, cell, px, bpp, ascent, glyphs, jamo, flags,
bytes, licences, hangul, latin_only, subset, family, style, variant). It writes no font.

**Synopsis.** `python3 web/mkindex.py SVF_DIR OUT_JSON [--licences TSV] [--families TSV]` or
`python3 web/mkindex.py SVF_DIR --check [--licences TSV] [--families TSV]`.

| Option | Default | Meaning |
|---|---|---|
| `--check` | off | run every check, write nothing |
| `--licences TSV` | `LICENCES.tsv` beside this script | face-to-licence table |
| `--families TSV` | `FAMILIES.tsv` beside this script | face-to-family table |

**Repository modules imported.** `tools/svfline.py` (and through it `tools/jamoset.py`). **Third-party.** None.
**Test.** `tools/test_web_picker.py`.

---

Up: [Tools index](../tools.md) · Previous: [Learned splitting, filling, merging and exceptions](jamo-hybrid-and-patch.md) · Next: [Finding and cutting fonts out of binaries and ROMs](extraction.md)
