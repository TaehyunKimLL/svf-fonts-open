**English** | [한국어](README.ko.md)

# svf-fonts

A bitmap font environment: the SVF (SVFN) format, the fonts in it, and the tools that make and check them.
It started as the font side of the ScummVM Korean hi-res text work; ScummVM is one user of it (as a git submodule),
and it is meant to serve others, such as embedded targets (ESP32, Raspberry Pi Pico, Arduino), where a jamo-set face draws
all 11,172 Hangul syllables from a compact collection of pieces (the Arduino Uno example's face, `svf/dos/NEODG16G.SVF`, is 10,124 B in the `mcu-strict` layout, `c/cross/SIZES.md`).
Development status: [docs/STATUS.md](docs/STATUS.md).

## 1. Licence

The code, the specification and the documentation are MIT ([LICENSE](LICENSE)). The fonts and the faces made from them
are all under the SIL Open Font License 1.1, each with its licence text beside it; [NOTICE.md](NOTICE.md) lists them
and how this repository reads their Reserved Font Names. [docs/recipes.md](docs/recipes.md), the recipes index, and its
per-topic documents in [docs/recipes/](docs/recipes.md#recipe-documents) say how every face is made from its upstream
font, and how to convert other kinds of Korean fonts (TrueType/OpenType outlines, X11 BDF/PCF, DOS johab, classic
Mac) to SVF, by input kind.

## 2. Documents

### 2.1. Start here

- [Glossary](docs/glossary.md) — plain definitions of encoding, font and SVF terms.
- [Status](docs/STATUS.md) — development status, timeline and known gaps.
- [Specification](spec/SVF.md) — the SVFN v3 file format and reader contracts.

### 2.2. Fonts and formats

- [Hangul encodings](docs/hangul-encodings.md) — **read first**: SBCS vs DBCS, KS X 1001's 94 × 94 grid, CP949, Johab bit fields, how legacy fonts store glyphs, East Asian DBCS comparison, and pre-standard / non-PC history.
- [Johab and jamo sets](docs/jamo-sets.md) — Hangul encodings, jamo-set rules and SVF JSET worked examples.
- [Jamo splitting](docs/jamo-split.md) — making a jamo set from a precomposed font: the fit, case by case, what fits poorly, what earlier attempts taught.
- [Hands-on guide to jamo splitting](docs/jamo-split-guide.md) — step-by-step walkthrough with three OFL fonts, commands, measured outputs and piece sheets.
- [Anti-aliasing](docs/anti-aliasing.md) — coverage and grey levels, 1/2/8 bpp, how levels become colours on each target, making AA faces, choosing a bpp.

### 2.3. Tools and recipes

- [Tools](docs/tools.md) — command reference for font conversion and inspection.
- [Recipes](docs/recipes.md) — conversion workflows for outlines, bitmaps, DOS, ROM/MAME, OS/2, HWP, TTF jamo and existing SVF faces.
- [Agent skills](docs/skills.md) — the instruction files in `skills/`: what each covers with example prompts, how to load them in Claude Code and other agents, and the checks that keep them current.

### 2.4. C renderer and applications

- [C renderer guide](docs/c-renderer-guide.md) — integration, targets, memory and Hangul rendering.
- [Desktop app](docs/desktop-app.md) — build and use the SVF maker desktop application.
- [Maker desktop](docs/maker-desktop.md) — desktop maker implementation and packaging.
- [Renderer design](spec/renderer-design.md) — architecture and drawing contracts.
- [Web renderer guide](docs/web-renderer-guide.md) — WASM and Canvas integration.
- [Maker capability audit](docs/maker-audit.md) — inputs, routes, controls and verification boundaries.

## 3. Face management

- Update generation recipes and verification baselines when changing distributed faces.
- Choose explicit output paths for conversion tools and keep generated faces with their licences.
- Every face travels with its licence text.

## 4. Layout

| Path | What |
| --- | --- |
| [spec/SVF.md](spec/SVF.md) | the SVFN v3 format (header, layout bytes, tables, glyph records, profiles, jamo sets JSET v1/v2, BIG, JMAP and LIST, per-glyph dy; v1 and v2 retired) |
| [docs/STATUS.md](docs/STATUS.md) | development status: components, implementation history, features, sizes, speeds, limitations and checks |
| [docs/tools.md](docs/tools.md), `docs/tools/` | command reference index plus seven per-topic pages (`face-builders`, `face-transforms`, `jamo-builders`, `jamo-hybrid-and-patch`, `inspection-and-build`, `extraction`, `legacy-readers`), and tool limits; conversion recipes are in `docs/recipes.md` and `docs/recipes/` |
| [docs/desktop-app.md](docs/desktop-app.md), `docs/desktop-app/` | SVF maker desktop app user guide index plus three parts (`quick-start`, `using-the-app`, `operations-and-troubleshooting`) |
| [docs/maker-desktop.md](docs/maker-desktop.md) | desktop maker implementation, packaging, third-party notices, automated checks and platform status |
| [docs/maker-audit.md](docs/maker-audit.md), `docs/maker-audit/` | maker capability audit index (current summary) plus two historical record pages (`capability-records`, `closing-evidence`) |
| [docs/c-renderer-guide.md](docs/c-renderer-guide.md), `docs/c-renderer-guide/` | C renderer integration guide index plus four parts (`getting-started`, `drawing-and-targets`, `hangul-and-memory`, `platforms-and-integration`) |
| [docs/web-renderer-guide.md](docs/web-renderer-guide.md) | web renderer guide: emsdk build, WASM loading, canvas and Node examples, colours, measurement, memory, picker API |
| [docs/hangul-encodings.md](docs/hangul-encodings.md), `docs/hangul-encodings/` | Hangul encodings primer (**read first**): SBCS vs DBCS, KS X 1001 94 × 94 grid, CP949, Johab bit fields, legacy font storage, East Asian DBCS comparison, 8-bit/PC/Mac/X11/OS/2 history, plus [outline fonts](docs/hangul-encodings/outline-fonts.md) |
| [docs/glossary.md](docs/glossary.md) | plain definitions of encoding, font and SVF terms with links into the docs |
| [docs/jamo-sets.md](docs/jamo-sets.md), `docs/jamo-sets/` | johab (조합형) index plus five parts (`character-set`, `sets-and-systems`, `jset-format`, `jmap-and-list`, `mcu-and-choosing`) |
| [docs/jamo-split.md](docs/jamo-split.md), `docs/jamo-split/` | jamo splitting (자모 분리) index plus four parts (`fitting`, `sets-and-cases`, `limits-and-lessons`, `learned-split`; figures from `tools/doc_figures_split.py`) |
| [docs/jamo-split-guide.md](docs/jamo-split-guide.md) | hands-on guide to jamo splitting: three OFL font walkthroughs (Neo Dunggeunmo 16, NanumGothic 12/16 px, Galmuri11 12 px) with copy-pasteable commands, measured tables, sample images and piece breakdowns (figures from `tools/doc_figures_jamoguide.py`) |
| [docs/anti-aliasing.md](docs/anti-aliasing.md) | anti-aliasing: coverage, gamma, no subpixel rendering; 1/2/8 bpp and the 2 bpp levels; level-to-colour rules of each target; maximum (not OR) in 2 bpp jamo sets; making AA faces from outlines and by downscaling; memory, speed and choice of bpp (figures from `tools/doc_figures_aa.py`) |
| [docs/recipes.md](docs/recipes.md), `docs/recipes/` | recipes index (quick start by input kind, face checks, KS X 1001 and encoding reference) plus per-source recipe documents, choosing set counts, maker routes and how each face of `svf/` is made |
| `docs/superpowers/specs/`, `docs/superpowers/plans/` | design documents and implementation plans for each feature |
| `svf/dos/` | precomposed and jamo-set faces (first made for the ScummVM Korean maps), with their licence `.TXT` files |
| `svf/jamo-extra/` | extra jamo-set faces from composite-glyph fonts (`FACES.TSV`) |
| `ttf/<family>/` | TrueType faces the maps use (`FONTS.md`) |
| `c/` | the portable C renderer ([c/README.md](c/README.md): API, switches, gates), its tests (`make -C c check`), the port examples `c/ports/{pico,esp32,arduino,ch582,dos,web,sdl}` with their host checks `c/ports/check`, and the emulated benches `c/bench` |
| `maker/` | the SVF maker: an HTTP server that runs the tools to convert uploaded or locally selected fonts into faces (`maker/server.py`) |
| `desktop/` | the SVF maker desktop app: an Electron shell around the maker and the build of its Linux AppImage (`docs/desktop-app.md`, `docs/maker-desktop.md`) |
| `web/` | the WASM font picker page, its face index and tests ([web/README.md](web/README.md)) |
| `skills/` | agent skills for coding agents: the four `SKILL.md` files, their [README](skills/README.md) and [docs/skills.md](docs/skills.md) |
| `tools/` | font tools and their tests (`python3 -m unittest discover -s tools -p 'test_*.py'`); the SVF maker's tests: `python3 -m unittest discover -s maker/test -p 'test_*.py'`; `facecheck.py` checks faces against a manifest and maps; `macfbit3.py`, `macfbit_svf.py` and `macsfnt.py` convert classic Mac fonts the user supplies (no such font is distributed) |
| `tools/build/` | `build_faces.py` and its recipe table `faces.tsv`: rebuild the faces of `svf/` from the fonts in `ttf/` and compare |
| `manifest/` | the sha256 baseline of every face (`facecheck.py verify`) |

Game-side checks that read a game's translation bundle (`facecoverage.py`, `bake-supplements.py`, `charsetchars.py`)
stay with the games (ScummVM `tools/korean`) and import these tools from the submodule.

The examples of the C renderer (Pico, ESP32-C3, ESP32-S3 in colour, grey and mono profiles, the Arduino Uno and Mega,
the WCH CH582M with an SH1106 OLED, DOS, WASM and SDL2/SDL3) build with `sh c/cross/build-all.sh --ports`, which also runs
their host checks and, when the required emulators are available, screen checks; the original ESP32 has size rows only. Sizes are in `c/cross/SIZES.md`, speeds
in `c/bench/MEASUREMENTS.md`.

## 5. 참고 문헌 / References

- SIL Open Font License 1.1 — <https://openfontlicense.org/open-font-license-official-text/>
- Unicode Hangul syllable composition — <https://www.unicode.org/versions/Unicode16.0.0/core-spec/chapter-3/>
