**English** | [한국어](capability-records.ko.md)

# SVF maker audit records: inputs, controls, preview and sidecar

Up: [Maker capability audit](../maker-audit.md) · Next: [Closing evidence and gap history](closing-evidence.md)

## 7. 기록 / Records

This preserves the input/control audit dated 2026-11-03 and subsequent implementation/closing records from November 4–22.
Dates, commits, card IDs, test counts and unverified items describe their recorded point in time.
No execution date has been inferred where the original did not provide one.
“Today”, “none” and “must” below refer to that historical state; sections 1–5 describe current behaviour.
Later HWP additions remain in the original; Windows follows the [2026-11-27 status](../maker-desktop.md#65-windows-and-macos-status-on-2026-11-27).
Recorded commands are preserved without claiming they were rerun for this update.


Card t_c3d8c80b. A read-only audit of `maker/` (detect.py, jobs.py, routes.py, presets.py, settings.py, naming.py,
preview.py, server.py, static/*) against the recipes (then one file, now [the index](../recipes.md) and [its documents](../recipes.md#recipe-documents)), run on 2026-11-03 at `ec5c6b3` (the curated OFL-only
repository). Evidence is `file:line` at that commit (rows rewritten for this branch cite symbol names, because line numbers drift). "Not verified" marks what was read but not run.

How the maker works, in one paragraph: `detect.sniff` (maker/detect.py:84) tags a file by magic and size,
`_detect_file` (detect.py:331) turns it into font entries with a `source_kind`, `routes.routes` (maker/routes.py:253)
maps a `source_kind` to tool argv, `settings.plan_steps` (maker/settings.py:1036) builds the steps, `jobs.run_command`
(maker/jobs.py:160) runs each tool as a subprocess, `zipout` writes a zip in `svf/` layout. After branch maker-controls
the page draws every produced face and every baked source face itself with the C renderer built to WebAssembly (section
3); the server only draws the source PNG of FreeType-readable sources (`preview.source_png` with Pillow). Sections 1
and 2 below were audited at `ec5c6b3` and are kept as the rows they were, each updated where the branch changed it
("Now:" marks the current state); sections 3 and 7 are the current state.

### 7.1. Recipe input kinds

Columns: **Detect** = a `source_kind` with a route; **Convert** = the command the route runs; **Preview** = the source
preview (as audited; the result preview of any produced face is now drawn in the page by WASM, section 3).

| Recipe input (recipes.md) | Detect | Convert (tool/command) | Preview | Evidence |
|---|---|---|---|---|
| TTF (static) | yes: `ttf` -> `outline`; composite syllables -> `outline-composite` | precomposed: `mkfont.py SRC TMP --size S --bpp B --unicode ascii,ksx1001-hangul` (or `ascii,hangul`, or a list file), then `svf2to3.py TMP OUT --profile default` as `tools/build/build_faces.py` does (a face equal to a shipped one is byte-equal to it). Jamo: composite -> `jamovec.py master --components [--adaptive]` then `jamovec.py render --binarize threshold --check`; non-composite -> "experimental fit" `jamoset.py --layout 844\|adaptive --from-ttf --binarize threshold\|--bpp 2 --check` | yes, Pillow `source_png` at the first size | detect.py:91, 346-350, 851, 1108; routes.py:113-117, 119-130, 132-141, 263-272; preview.py:118 |
| OTF (CFF) | yes: `otf` -> `outline` (never composite: CFF has none) | same as TTF: mkfont; jamo only via the experimental fit | yes (Pillow/FreeType) | detect.py:93, 346; routes.py:263-272 |
| TTC / OTC | yes: every face (up to 64) is listed; a face after the first, or a face with a Mac-only cmap, carries a `prep` list (`ttc-face`) | a `source` step first: `maker/srcprep.py ttc-face SRC OUT --index N` saves the face as a plain sfnt (`.otf` for CFF), then the TTF/OTF routes read it | yes for every face (`preview.source_png` takes the face index); Now: the preview and the clipping probe read the prepared face (`settings.source_ops`) | maker/detect.py `_ttc_entries`; maker/srcprep.py; routes.py `source_commands`; branch maker-inputs, A3/B1 |
| Variable font | yes: `fvar` axes and named instances are read (`variable` on the entry, label `; variable (wght 100..900)`) | one instance per font per job: setting `instance` adds a `fontTools.varLib.instancer` source op pinning every axis (default overlaid by the choice); the page has an instance select | Now yes: the preview and the probe read the instanced copy (`work/preview/<font>/source.ttf`); as audited: the default instance | settings.py `instance`, `instance_coords`; routes.py `source_commands`; maker.js `perFontInstance`; B2/C1 |
| GSUB-decomposable outline (`ljmo`/`vjmo`/`tjmo`) | Now yes: the GSUB FeatureList is read (`gsub_jamo`, label "; conjoining jamo (GSUB)") | Now a `mask fit` route (`jamoset.py --from-ttf --mask-font SRC --no-clean`, `--pylib DIR`), offered when the font has the jamo features and the libraries load, and a `vector fit` route (`jamovec.py master` without `--components`). The free fit passes `--mask-font none`, so the worker's environment cannot turn the mask on. **No mask-fit job has ever run: freetype-py and uharfbuzz are not installed on the host that built this, so only its argv, offering and refusals are tested.** The vector fit ran on a synthetic font (1.1 s) and its master was timed once outside the maker on NanumGothic Regular: 172 s under heavy load | as TTF | routes.py:132-141; jobs.py:66; tools/jamoset.py:2297-2302, 2855 |
| BDF ISO 10646 (Unicode) | yes: `bdf-iso10646`, sizes = the strike FreeType opens | precomposed: mkfont at the strike, 1 bpp only | yes (Pillow) | detect.py:355-373, 516; routes.py:273-276 |
| BDF ISO 8859 | yes: `bdf-iso8859`, used only as a Latin companion | no route of its own | no | detect.py:516; routes.py (no branch); settings companions detect.py:1120-1130 |
| hanterm (johab BDF) | yes: `bdf-johab` (registry contains `johab`/`hanterm`) | `jamoset.py SRC --layout hanterm-johab --check [--eng]` | no: FreeType gives no Unicode charmap, `_draws_sample` refuses | detect.py:516-525; routes.py:153-158, 280-281; preview.py:236 |
| KS X 1001 BDF (KSC5601.1987 / KSX1001) | yes: `bdf-ksc5601` | precomposed: `bdfface.py --hangul SRC --ascii LATIN --cell WxH --chars-from LIST`; needs a Latin companion. Experimental jamo route "bdfface + from-svf fit": `bdfface.py -o precomposed.svf` then `jamoset.py --layout 844\|adaptive --from-svf precomposed.svf --check` | no (same reason) | routes.py `_bdfface_fit_commands`; B4 |
| PCF | yes. A KSC5601/KSX1001 or johab PCF is read by `srcprep.pcf_properties` and becomes `bdf-ksc5601` / `bdf-johab` with a `pcf-bdf` prep op; any other PCF stays a generic `bitmap` (`.pcf.gz` read by FreeType) | `source` step `srcprep.py pcf-bdf IN OUT` (the maker's own reader, no `pcf2bdf`), then the BDF routes; other PCF: mkfont at the strike | KSC/johab: no; other: yes | detect.py `_ksc_pcf_entry`; srcprep.py `pcf_to_bdf`; B3 |
| HBF | yes: `hbf`, as a Latin companion only | no route | no | detect.py:101, 375-383; routes.py (no branch) |
| DOS johab raw (`.FNT`, `*.KOR`, HBIOS, san, 621, Dokkaebi, Kyra) | yes: by exact size (`DOS_SIZES`), candidates filtered by the layout opener; the owner confirms the layout | `jamoset.py SRC --layout L --check [--eng ENG] [--face 0\|1]`; `--eng` = a 2048/4096-byte file beside it | yes: baked with the same command at the first size, then `svfline` | detect.py:29-33, 241-253, 417-436; routes.py:144-150, 277-279; preview.py:146-197; server.py:906-913 |
| DOS `johab844.py` (precomposed from raw pieces) | yes: an 11,520-byte raw font with candidate `844` (`dos_bytes`) | precomposed route `johab844`: `johab844.py SRC svf/dos/NEODG16.SVF OUT [--eng ENG]`; layout 844 and an 8x16 English font only; the chosen range is ignored and the note names the base face | n/a | routes.py `_johab844_commands`; settings.py `_route_errors`; B5 |
| a 12x24 English `.PFT` (12,288 bytes: Taebaek `GASCII24.PFT`; HWP 1.x's own `ASCII.PFT` is 14x24, 41,654 bytes, read by its header since t_d4cf7f46) / HBIOS 12x24 English (15,360) | yes: both are `eng` entries (`eng` = bytes and cell); a 15,360-byte file is HBIOS English only when `hbios_eng_like` (blank margin rows, 12 px cell, ink in `A`), else a Dokkaebi face; no UI override | `jamoset.py --eng FILE` on a DOS jamo route; refused below a 24 px face | no | detect.py `hbios_eng_like`; settings.py `_route_errors`; A5/B6 |
| HWP Hangul `.PFT` | Local mode only (Task 14): an `other` entry, format `hwp-pft`, named by its `.pft` extension (no byte rule) when its size is not an `eng` size, with the label that says to convert it elsewhere and add that file; an upload keeps `unknown (...)`. A 12,288-byte 12x24 English `.PFT` (Taebaek `GASCII24.PFT`; the tests' `ASCII.PFT` fixture) pairs with a 24 px DOS raw face from any folder of the batch (`detect.detect_file`, `HWP_PFT_LABEL`, `scan`). Since t_d4cf7f46 HWP 1.x `.SFT`/`.PFT` (its own `ASCII.PFT` is 14x24, 41,654 bytes), HWP 3.0 `.FNT` and KS X 1001 dumps are read by `tools/hwpfont.py` (kinds `hwp1`, `ks-raw`); `hwp-pft` names only a `.PFT` of no layout read here | at the time none (recipes: feed a BDF or precomposed SVF); now the `hwp1` / `hwp bdf + mkfont` / `hwp3 844` / `hwp bdf + from-svf fit` routes | no | `test_hwp_pft_label`, `test_ascii_pft_from_another_folder`, `test_8x16_eng_keeps_the_folder_rule` (test_detect_inputs.py), `test_hwp_inputs.py`; real HWP files run by hand and by `tools/test_hwpfont.py` with `JOHAB_FONTS` (recipes/dos-fonts.md) |
| Windows `.FNT` / `.FON` | yes: `fnt`/`fon` -> `bitmap`; FON face 0 only | mkfont at the strike, 1 bpp | yes | detect.py:109-112, 391-415; routes.py:273-276 |
| Mac TrueType with a Unicode cmap (`true` magic) | yes: `ttf` | as TTF | yes | detect.py:90-91 |
| Mac TrueType with only a Mac Korean (1,3) or Wansung (3,5) cmap | yes: `mac_cmap_only` gives the entry a `mac-cmap` prep op and coverage is read through it (a font that also has a Unicode subtable gets none) | `source` step: `macsfnt.py unicode IN OUT`, then the TTF routes | Now yes (the prepared copy is drawn) | detect.py `_sfnt_entry`; srcprep.py `mac_cmap_only`; B1 |
| `.dfont`, suitcase, resource fork, AppleDouble, MacBinary | yes: `mac-rsrc`; one entry per `sfnt` resource (`rsrc-sfnt` op, plus `mac-cmap` when needed); only `NFNT`/`fbit` resources: one `other` entry; a corrupt map: one `unknown` entry | `source` step: `macsfnt.py extract IN OUT --id N` (then `unicode`) | Now yes (the prepared copy is drawn) | detect.py `_mac_head`, `_mac_entries`; B1 |
| Mac HangulTalk 1.0 `fbit` (`--layout mac-fbit-45sets`) | Local mode only (Task 12): `mac-fbit1`, a fork with an `fbit` of 45 sets and its `fdef` 3 (raw fork, AppleDouble, MacBinary); a bare `fbit` resource is an `other` entry that names the missing `fdef` (`detect._mac_fbit1_entry`) | route `mac fbit 1.0`: `jamoset.py --layout mac-fbit-45sets SRC --check -o OUT` (`routes._mac10_commands`); a wrapped source ends in `<stem>.rsrc` for jamoset's golden lookup | yes: baked source face | `MacEndToEndTest.test_mac10_end_to_end_and_prepared_name`; Task 12 Step 1 outcome (a) held: the synthetic fixture (`macfx.fbit1_fork`, an all-zero `fdef`) passes `--check`. A real 1.0 font and its golden are not run (`SVF_MAKER_REAL_MAC1`, `RealMac1Test`) |
| Mac HangulTalk 7.1 type-3 `fbit` (+ HTBL) | Local mode only (Task 11): `mac-fbit3` (resource fork, AppleDouble, MacBinary, JM archive, raw `fbit`), `mac-htbl` (the HTBL 1 table, 9,612 or 9,816 bytes raw) and `mac-suitcase` (FOND + NFNT with its strikes); the HTBL and an optional suitcase are companions, each planned as its own source step once, with `needs` on the face steps | routes `mac fbit 7.1 direct` / `derived`: `macfbit_svf.py build SRC HTBL -o OUT --mode ... [--latin]`; `mac fbit 7.1 bdf + mkfont`: `macfbit3.py bdf`, `srcprep.py bdf-pixel-size` (the tool's BDF has no `PIXEL_SIZE`), `mkfont.py`, `svf2to3.py --profile default` | yes: baked source face (needs the HTBL; a chosen suitcase is baked in) | `MacEndToEndTest` (direct verified with `macfbit_svf.py verify` and facecheck, wrapped and JM, derived and bdf + mkfont, gz fork, companion cascade, source face), `LocalKindsTest`, `MacRoutesTest`, `LocalSettingsTest`. A real 7.1.2 font and HTBL are not run (`SVF_MAKER_REAL_MAC3`, `RealMac3Test`) |
| Embedded bitmap strikes (`EBDT`/`bdat`) | yes: `EBLC`/`bloc` strike sizes are listed (`strikes`); an sfnt with strikes and no outlines is a `bitmap` source at those sizes (`sizes_fixed`) | mkfont at the strike (planned and tested; a real bitmap-only font is run only by `SVF_MAKER_REAL_EBDT`) | yes for outline fonts | detect.py `_sfnt_entry`; srcprep.py `embedded_strikes`; A3/B1 |
| WOFF / WOFF2 | no: `unknown` (not a recipe input either) | none | no | detect.py:84-117 |
| SVF v3 (precomposed / jamo) | yes: `svf-precomposed` / `svf-jamo`, with JSET version and JMAP mode | copy, or `svf2to3.py --jset-version V --check`; precomposed 1 bpp also "from-svf fit" `jamoset.py --layout 844\|adaptive --from-svf --check` | yes: copied, then `svfline` | detect.py:438-451; routes.py:224-250, 286-296; preview.py:173-179 |
| SVF v2 | yes: converted to v3 | `svf2to3.py --jset-version 1 --check` | yes | detect.py:103-105, 438-451; routes.py:200-221 |
| SVF v1 | refused ("convert from the original font") | none | no | detect.py:440-441 |
| Archives (zip/tar/gz/xz) | unpacked on upload with guards; `.gz` single files decompressed (128 MiB cap) | n/a | n/a | detect.py:106-107, 120-134; maker/archive.py |

Summary (after branch maker-inputs, card t_f3ef3189): the maker covers static and variable TTF/OTF (one instance per font
per job), every TTC/OTC face, Mac-cmap TTF, dfont/suitcase/AppleDouble/MacBinary, Unicode BDF/PCF/FNT/FON, KSC/johab PCF,
hanterm, KS X 1001 BDF (precomposed, and an experimental `--from-svf` jamo route), all DOS raw layouts of `jamoset.py`,
`johab844.py`, 12x24 English companions and SVF v2/v3. It still has nothing for Mac `fbit` (both generations) and HWP
Hangul `.PFT`. Now (branch maker-controls): GSUB-decomposable fonts get the `mask fit` and `vector fit` routes (the mask
fit never ran here), and the source previews and probes show a chosen variable instance, a TTC face and a Mac font.

### 7.2. Controls missing compared with the recipes

**As audited at `ec5c6b3`** (the table below keeps the gaps as found; the "Now" column says what the branch added, the
gap list in section 7 says which task closed each): what the page offered then (maker/static/index.html;
maker/static/maker.js:62-83; maker/settings.py:32-37; maker/presets.py:16-60, 63-90): batch kinds (precomposed / jamo), layout (844 / adaptive), sizes (list), bpp (1, 2),
range (2350 / 11172 / an uploaded list), preset, and an advanced panel with `cell`, `ascent`, `space_advance`,
`mono_hint`, `clip_cell` (mkfont) and `embolden`, `symbols`, `jset_version` (jamoset).

| Recipe control | In maker? | Gap (as audited) | Now |
|---|---|---|---|
| AA 2 bpp, precomposed | yes: bpp 2 for outline sources (mkfont `--bpp 2`) | bitmap/BDF/DOS sources are 1 bpp only (routes.py:273-284), which is correct. `--bpp 8` (host faces) not offered | unchanged |
| AA 2 bpp, jamo set | yes for outline: composite route `jamovec.py render --bpp 2`, fit route `jamoset.py --bpp 2` (routes.py:126-141) | `--aa-refine N`, `--clean/--no-clean` not exposed; no level-error number shown beyond `quality.py`'s IoU (maker/quality.py) | `--aa-refine` and `clean` are options (`clean` at 2 bpp only); `binarize` threshold/ridge/mono |
| Baseline / ascent | `--ascent` for mkfont only (presets.py:69-70) | no `--ascent` for jamoset routes (DOS raw, hanterm, fit, from-svf; tools/jamoset.py:2839) nor for bdfface (`--ascent` / `--hangul-ascent`); `--latin` (cap height to the top) not exposed | ascent keys per tool (`ascent`, `jamo_ascent`, `fit_baseline`, `latin_ascent`, `hangul_ascent`), `latin`, an ascent to try in the preview |
| Vertical shift per glyph (`svfdy.py --range --dy`) | no | no step, no control; `svfdy.py` never named in maker/ | a per-font dy table and an `svfdy.py` step on precomposed faces, a dy to try in the preview |
| Top/bottom clipping | `--clip-cell` only | `--fit-cell` (lower size until no ink is cut) not exposed; the cut counts mkfont prints on stdout are only in the build log, not shown per step; no "clipped rows" view before a build | `fit_cell`; cut counts per step from mkfont `--report`; the clipping panel shows the cut rows for any ascent before the build |
| Cell width / fixed advance | only through presets (`--width` in `latin-18cell-2bpp`) | no `--width` field; `--punct-extra`, `--ink-advance`, `--only-listed`, `--fallback-ttf`, `--limit`, `--require` not in the panel; jamoset `--advance`, `--cell` (from-ttf) not exposed | `width` is an option; the other flags are still not exposed |
| Size / bpp / charset | sizes, bpp 1/2, range 2350 / 11172 / list file | named ranges past these two (`ksx1001-nohanja`, `ksx1001-symbols`, `jamo`, `cp949`, `ksx1001`) only via presets; ASCII is always added (`ascii,` prefix, routes.py:98-110) | the five named ranges are selectable (seven in all) |
| Jamo set from decomposable fonts | composite TTF route (`jamovec.py --components`) and a non-native "experimental fit" | no GSUB-mask route (`--mask-font`, `--mask-radius`, `--pylib`), no `jamovec.py master` without `--components` (vector separation at a decision size), no `--binarize mono\|ridge` choice (always `threshold`, routes.py:128, 135) | `mask fit` (never run here), `vector fit` (a master takes minutes: NanumGothic 172 s), `binarize` choice, a `jamo_route` select |
| Piece identity check | no | the routes run `--check`, which proves the table composes all 11,172 syllables, not that each piece is its jamo. `quality.py` scores IoU against the reference only. No jamo recogniser is in this repository (grep for "recogni" in tools/ finds only JMAP_RECOG flag handling); the card t_9acea7ab requirement needs one brought in or written | `maker/recog_score.py` per jamo step when `SVF_RECOG_DIR` names a recogniser; **no real recogniser was run: a stub only** (none is in this repository) |
| Mac/HWP options (`--symbols` for fbit, `--mode derived`, `jamomerge.py`, `jamoexc.py`) | no | none of these tools is called | unchanged |

### 7.3. Preview: the browser draws with the WASM renderer

**State (card t_9acea7ab).** Every produced face and every baked source face is drawn in the page by the C renderer
built to WebAssembly (`maker/build-wasm.sh` into `maker/static/wasm/`, the compile line shared with `web/build.sh`
through `c/ports/web/emcc-flags.sh`). `svfline.py` stays the byte-for-byte oracle (`tools/test_web_picker.py`
`TestModule`, which also pins the page's per-glyph compositor and its target decoders). The worker no longer writes a
result PNG.

- **Endpoints that serve bytes** (`maker/server.py`, all GET, `no-cache`, host-checked; the byte files carry an ETag and answer `If-None-Match` with 304, the generated probe JSON does not): `face/<step>.svf`
  (a done face step only), `source/<font>.svf` (the baked source of a DOS raw or SVF entry), `repo/face/<group>/<FILE>`
  (the Latin companion `dos/NEODG16.SVF`), `report/<step>.json`, `probe/<font>/<size>/<bpp>.(svf|json)`,
  `identity/<step>.json`; `/api/caps` says which optional parts exist.
- **Exports** of `c/ports/web/svf_web.c` beyond the draw path: `svfw_metrics`, `svfw_cell_bytes`, `svfw_glyph`,
  `svfw_pieces`, `svfw_cmap_cp`, `svfw_line_box` (thin calls into `svf.h`; `c/src` is unchanged).
- **The page** (`maker/static/svfview.js`, `maker.js`): a result cell per done step with the sample text, scale, target
  (GRAY8, MONO, RGB565), threshold, guides, the glyph grid, and an ascent to try (`dos raw`/`hanterm`) or a dy to try
  (precomposed) that the per-glyph compositor draws without a rebuild (`drawGlyphsInto`, which follows `walk_next`);
  applying one re-opens a finished job and saves it. The step row shows the mkfont report (`cut N`, `nudged N`, `fit at
  S px`); a jamo step shows the identity verdict and, opened, its pieces.
- **Clipping before the build** (`mkfont --probe` / `--report`, `clip.js`): the probe is baked from the step's own
  argv (`settings.face_argv` / `probe_argv`) in a cell that cuts nothing; the "clipping" panel computes the rows any
  ascent would cut with `fit_counts`' rule and draws them over the probe face.
- **What stays server-drawn:** the source PNG of FreeType-readable sources (Pillow, `preview.source_png`); the PNG of
  baked sources is still written by the server (and tested) but the page draws those with WASM.
- **Caps:** `wasm` (the module is built), `mask_libs` (freetype-py and uharfbuzz for `mask fit` and `binarize mono`),
  `recog` (`SVF_RECOG_DIR` with numpy and torch for the identity check).

### 7.4. Electron shell with a Python sidecar on 127.0.0.1

What exists and what would change:

| Area | Today | Change for Electron + sidecar |
|---|---|---|
| Bind | `SVF_MAKER_BIND`, default `127.0.0.1:8766`; no host means 127.0.0.1 (server.py:118-125, 993-997) | bind `127.0.0.1:0` and print the real port (the server already prints "listening on host:port", server.py:999); Electron reads it from stdout |
| Tailnet | only the spec says tailnet (`docs/superpowers/specs/2026-10-21-svf-maker-design.md:80-81, 504-523`, 100.78.108.85); no code assumes it | none in code; the unit/README of T15 would be the only place |
| Auth | none; state-changing requests check `Host` in {127.0.0.1, localhost, ::1, bound host} and `Origin` same host+port (server.py:380-403) | add a per-launch token (env from Electron, header on every request) since any local process can reach 127.0.0.1; a `file://` page sends `Origin: null` and would be refused, so the window must load `http://127.0.0.1:PORT/` (verified: a foreign Origin gets 403) |
| Repo dir | `SVF_MAKER_REPO`, default the checkout above `maker/` (server.py:994); the server needs `tools/` (every tool), `svf/` (name clashes, licence texts, NEODG16 Latin fallback), `web/mkindex.py` and `web/LICENCES.tsv`/`FAMILIES.tsv` readers (maker/zipout.py:273-292, 409-420; maker/naming.py:129-142; preview.py:202-216), and `git rev-parse HEAD` (zipout.py:78-88, "unknown" without git) | ship `tools/`, `svf/`(or a subset), `web/mkindex.py` as data; make the "repo head" a build id |
| Tool launch | every tool is `[sys.executable, "-P", tools/X.py]` (routes.py:20) | under PyInstaller `sys.executable` is the frozen sidecar, not python: either ship a real python, or give the sidecar a `run-tool NAME ARGS` entry point and build argv from it (card t_e64a56a7) |
| Data / temp dirs | `SVF_MAKER_DATA`, default `~/.local/share/svf-maker`; per job `upload/ work/ out/`; at most 20 jobs, 7 days (server.py:995; jobs.py:42-48) | use Electron's `app.getPath('userData')`; keep the retention |
| Upload limits | body 64 MiB, job 256 MiB, 2,000 files (server.py:41-43); `.gz` 128 MiB decompressed (detect.py:44) | keep for uploads; a path mode needs none of the copy limits but keeps the decompression cap |
| Subprocess env | explicit `ENV` with PATH/HOME/LANG only (jobs.py:66; preview.py:48) | add `JAMOSET_PYLIB`/`JAMOSET_MASK_FONT` pass-through if the GSUB route is added |
| systemd | no unit in the repository (plan Task 15 not done) | not needed for Electron (Electron owns the sidecar's life); keep the unit for the server use |
| Page | `static/` served by the sidecar, `<input type=file webkitdirectory>` uploads (static/index.html:38) | works inside Electron unchanged; native dialogs and drag-and-drop would pass paths (below) |
| Output | a zip download from `GET /api/jobs/<id>/zip` (server.py:974-983) | Electron saves it, or the sidecar writes into a chosen folder (path mode) |

**Local-only mode for proprietary inputs** (Mac fbit, HWP, other non-OFL fonts): today every input is copied into the
job's `upload/` through `PUT /api/jobs/<id>/files?path=` (server.py:567-632); previews and the zip are written under
the job directory. A local mode would: accept a list of absolute paths (from Electron's dialog) through a new endpoint
that only the token holder may call; detect and convert from those paths in place (detect already works on paths;
`plan_steps` takes `upload_dir`, settings.py:1016-1027, which would become a per-font source root); write outputs only
into the chosen output folder, with work files in a temp dir removed after the job; never copy a source into the data
dir, never write it into the zip (the zip today holds only produced faces and licence texts, zipout.py). Its test must
show the listen socket is 127.0.0.1 only and that nothing is written outside the output folder and the temp dir.

---

Up: [Maker capability audit](../maker-audit.md) · Next: [Closing evidence and gap history](closing-evidence.md)
