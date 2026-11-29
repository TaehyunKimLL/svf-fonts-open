**English** | [한국어](using-the-app.ko.md)

# Using the app: window, inputs, routes and output

Up: [Desktop app index](../desktop-app.md) · Previous: [Quick start and launching the app](quick-start.md) · Next: [Privacy, files, messages, recovery and limits](operations-and-troubleshooting.md)

## 3. The window, step by step

The window opens at 1200 x 800 (the size and position you leave it in are remembered). The page has a top bar and, below
it: a narrow left column with the sources panel and the jobs list, the batch settings beside it (right of the left
column), the fonts table across the full width below those, and the steps table at the bottom. In a window narrower than
1000 px the areas stack in one column.

![The whole window with a finished job: the menu bar File, View, Help; the top bar with the job status and buttons; the sources panel and jobs list on the left; batch settings on the right; the fonts table starting below](../images/maker/window.png)

*The window at 1200 x 800 with the native menu bar (captured under Xvfb without a window manager, so there is no title
bar). The fonts table and the steps table continue below.*

### 3.1 First run: the acknowledgement

The first time per session you press **detect** (that is before anything is created) the page shows "before you
convert": you are responsible for having the right to convert the fonts you choose, faces are written only to your chosen output folder, and if you publish them you
should check each font's licence. Press OK to continue. The tools never check licences for you; when no licence is
chosen, every note and `BUILD.md` says "licence: not checked (user's responsibility)".

### 3.2 Sources panel (left)

1. **choose files** opens the native file dialog (multi-select). **choose folder** opens the native folder dialog. Each
   pick is added to the list of source roots shown under the buttons; you can pick several times. Fonts are read **where
   they are**: they are not copied or uploaded, and an archive is only listed, not unpacked.
2. **choose output folder** opens a folder dialog (with "create folder"); it starts in the folder you used last. The chosen
   path is shown next to the button.
3. **detect** reads the sources and fills the fonts table.

In the app the page has no "paths, one absolute path per line" box and no "output folder" text box: the page hides them
whenever the shell's dialogs exist. They appear only when the page is opened without the shell (for example the server
in a browser, see [../maker/README.md](../../maker/README.md)), and then you type absolute paths.

Every path is checked: it must be absolute, must not be a symbolic link, must not be the app's own data folder, must not
overlap the output folder or another source, and, when `SVF_MAKER_ROOTS` is set, must be inside one of its folders
(the output folder too: `SVF_MAKER_ROOTS=$HOME/fonts:$HOME/svf-out` allows sources under `~/fonts` and an output
folder under `~/svf-out`; an output folder outside every root is refused with `output folder: outside SVF_MAKER_ROOTS`). A refused
path is listed with its reason ([section 11](operations-and-troubleshooting.md#11-messages-you-may-see)).

While a job lives the app keeps intermediate files in `.svf-maker-<id>/` inside the output folder (permissions 0700; on
Windows an ACL that grants only you and SYSTEM) and removes them when the job ends, is deleted or the app quits. Choose an
output folder that is **not synced** by a cloud client.

Below the panel, **jobs** lists the jobs of this session so you can switch between them.

![The jobs heading with one entry, "0000000000a1 done (24)"](../images/maker/jobs-list.png)

*The jobs list: the job id, its state and the number of detected entries.*

### 3.3 Fonts table (full width, below the settings)

After detection every font (or every face of a collection) is a row: its file, family and style, its kind (see section
4), the pixel sizes it offers if the font is a bitmap, a per-row include box, and a drawn preview of Hangul syllables made
by the WASM renderer. A row with no route stays disabled and unchecked, with the reason shown (for instance a Hangul
font that has no companion table). The page also lists refused files (not a font, unreadable, outside the rules) in a
"refused" list instead of hiding them.

The columns are: id, use, preview, label, family/style, sizes, coverage, jamo, licence, layout and override.

![The fonts table after detection of the sample set: TTF rows with drawn Hangul previews and pre-ticked use boxes, licence text rows disabled, and the first Mac rows](../images/maker/detected.png)

*The fonts table after **detect**: each OFL TTF has a drawn preview and is pre-ticked because its licence file was picked
with it; the licence files themselves are listed as disabled rows.*

![More rows of the same table: a HangulTalk 7.1 fbit (needs HTBL 1), a Mac suitcase, a HangulTalk 1.0 fbit, an HWP Latin companion, a probable DOS Johab font whose layout cell says "confirm", and a .PFT of an unknown layout that is not read](../images/maker/fonts-mac-hwp.png)

*Synthetic Mac and HWP inputs: the HTBL table and the suitcase are companions, not fonts of their own; the HWP 3.0
`HAN24.FNT` is detected as "probable DOS Johab (844)" and waits for its layout; `HANGUL24.PFT` is listed with why it is
not read.*

![Rows for other kinds: an SVF v3 jamo set, an SVF v3 precomposed face, a DOS raw font with "confirm" in the layout column, a known Trigem Korean VGA ROM, its BIOS labelled "read with tg_ksc5601.rom", and a file labelled "unknown"](../images/maker/detected-kinds.png)

*Other kinds in one job: two SVF files, a synthetic DOS raw font with its English font, the synthetic 86Box Trigem ROM pair
(the ROM is one row "known: ...", the BIOS is read with it) and an unrecognised file ("unknown", no route).*

![A DOS raw font row with its layout list opened: confirm, 844 and 844-ihnm](../images/maker/dos-layout-confirm.png)

*A DOS raw font's **layout** cell: pick one of the candidate layouts before the run.*

- **use** includes the row in the run. A row is pre-ticked only when a licence file was found with its font; a DOS raw
  font is never pre-ticked, because its layout must be confirmed first.
- **layout** is a DOS raw font's own control: it shows "confirm" until you pick one of the candidate layouts the detector
  found for that file size (layout names such as `844`). The run is refused with "confirm the DOS Johab layout" until you have
  chosen one; the source face is not drawn before that either. For any other kind of font the cell shows a dash.
- **override** opens a per-font panel under the row. It repeats the batch controls for this one font (dest, kinds,
  layout, sizes, bpp, range, preset; an empty value means "(batch)") and adds: **jamo route** (which of the routes
  of section 5 makes this font's jamo face; "(default)" is the first native route, and `vector fit` is marked "minutes per
  font"); **precomposed route** (only for an SVF source: `copy` or `svf2ttf`, which writes the SVF's TTF / BDF only);
  **also write** (this font's own TTF / BDF choice: "(batch)" or on / off); **experimental** (allows the routes marked experimental: with it off, a route that needs it is listed but
  refused, with the reason "needs experimental"); **latin companion** (a BDF or HBF of the batch whose Latin letters are
  added; for a Mac 7.1 `fbit` the suitcases with a strike of its size); **HTBL table** (a Mac 7.1 `fbit`'s composition
  table); **instance** (a variable font's named instance); **licence name** and **note name**; **advanced options** (the
  advanced panel of section 3.4, for this font only); the per-glyph vertical-shift editor and the output names.

![The override panel of neodgm.ttf opened under its row: dest, kinds, layout, sizes, bpp, range, preset, jamo route, also write, experimental, latin companion, licence name, note name, advanced options, dy, clipping and the output names](../images/maker/font-override.png)

*The per-font panel opened with the **override** tick. "(batch)" means the batch value applies; the output names at the
bottom are the suggested file names per kind, size and bpp.*

![The override panel of johab.bdf: the jamo route list shows "(default)" and "hanterm" and the also write selects are set to TTF on and composites on, both outlined in red](../images/maker/font-override-jamo-route.png)

*Route selection for a jamo set (outlined): a Johab BDF offers the `hanterm` route; its own **also write** turns on the
TTF and writes it as composites.*

![The override panel of an SVF file, NEODG16.SVF, with the precomposed route list opened: (default), copy and svf2ttf (TTF / BDF only)](../images/maker/font-override-svf2ttf.png)

*An SVF source's **precomposed route**: `copy` or `svf2ttf`, which writes only the SVF's TTF / BDF.*

![The licence column of the neodgm.ttf row opened as a list: none, LICENSE.txt with its copyright line, and the licence files of the repository's svf tree](../images/maker/licence-picker.png)

*The **licence** picker of a row: the licence files picked with the font come first, then the repository's licence
texts; "paste..." (not shown) takes a pasted text.*

### 3.4 Batch settings (right of the left column)

One set of settings applies to the whole batch; a row can opt out.

![The batch settings: dest dos, kinds precomposed, layout 844, sizes 16, bpp 1 and 2, range 2350, preset plain, and "also write" with TTF, BDF and TTF as composites ticked and outlined in red](../images/maker/batch-settings.png)

*The batch settings with **also write** TTF, BDF and TTF as composites ticked (outlined).*

![The batch settings with the advanced panel opened: cell, ascent, width, space advance, mono hint, clip cell, fit cell, Latin top, embolden, symbols, JSET version, header ascent, fit baseline, AA refine, clean noise, binarize, Latin ascent, Hangul ascent](../images/maker/batch-advanced.png)

*The **advanced panel** opened.*

| Control | Meaning |
|---|---|
| dest | The sub-folder of the output's `svf/` tree the faces go to. Only these forms are accepted: `dos`, `jamo-extra`, `games/<name>` or `new/<name>`, where `<name>` is lower-case letters, digits and `-` (for example `new/my-set`). Pick one from the list, or "new..." and type `new/<name>`. A name such as `my/set` is refused. |
| kinds | **precomposed**: a stored glyph for each included character (SVF v3; advance may be fixed or variable). **jamo**: a face that carries jamo pieces and composes syllables at draw time (JSET block). Tick one or both. |
| layout | For jamo: the piece layout (for example `844`, `adaptive`, `621`, or a Mac or Hanterm layout when the source needs it). |
| sizes | Pixel sizes to produce, such as `16, 20`. Bitmap fonts offer only the sizes they contain. |
| bpp | 1 bit or 2 bits per pixel; tick one or both. |
| range | The set of characters to include. |
| preset | A named recipe (section 5). "plain" uses the tools' defaults. |
| also write TTF / BDF | Every face the run makes is also written beside its SVF as `<NAME>.ttf` (a TrueType font with the face's pixels as outlines and an embedded bitmap strike) and / or `<NAME>.bdf`, by `tools/svf2ttf.py` ([recipes/svf-and-ttf.md](../recipes/svf-and-ttf.md#an-svf-face-back-to-a-ttf-bitmap-font)). Off by default; a font's override can turn it on or off for that font alone. **TTF as composites** (off by default) writes a jamo set's TTF with `--composite`: its pieces once as glyphs and every syllable a composite of them (smaller, as the recipe describes); a precomposed face's TTF is unchanged. |
| advanced panel | Fine controls: cell, ascent, width, space advance, mono hint, clip cell, fit cell, Latin top, embolden, symbols, JSET version, header ascent, fit baseline, AA refine, clean noise, binarize (threshold, ridge, mono), Latin ascent, Hangul ascent. A value here wins over the preset's. Controls that a route cannot use are hidden or disabled. |

### 3.5 Buttons in the top bar

| Button | Does |
|---|---|
| save settings | Stores the current settings on the job (and reads them back for checking). |
| run | Saves the current settings first (when you changed anything), then queues the job. The status line shows its state and, if the server is busy, its position. |
| cancel | Stops the running job and kills its tool processes. |
| edit and re-run | After a run, returns to the settings with the same sources. |
| open folder | Shows the output folder in the system file manager (only for a folder you picked in this app). |
| download zip | Used by upload mode of the plain web page; the desktop app writes into the output folder instead and has no zip. |
| delete job | Forgets the job and frees its output folder; faces already written stay. |

### 3.6 Steps table (bottom)

Each job is a list of steps (detect, convert, check, preview...). The columns are id, font, kind, size, bpp, name, state,
seconds, quality, stderr and result, so you can see which step ran for which font and what it printed. A face's TTF / BDF
is a step of its own (kind `export`) right after the face: its result cell says how many glyphs the file holds (read back
and checked against the face's characters) and where it was written; when the face step fails, its exports fail with
"face step failed". The commands
themselves are not in this table: `build-<id>/BUILD.md` in the output folder lists what was run, with which commands (the route table: [recipes/desktop-routes.md](../recipes/desktop-routes.md#desktop-app-and-maker-routes)).
Every result face is
drawn on a canvas by the renderer, so you can see what was made. (That the canvas has ink is something the repository's
tests assert, not something the app checks.)

The result cell of a face has its own controls: the sample text, the scale (1/1 to 4/1), the render target (GRAY8, MONO,
RGB565), the MONO threshold, **guides**, **glyphs** (the glyph grid) and, depending on the kind, **dy** or **ascent** to
try before applying it to the font.

![A precomposed 1 bpp step: NEODU16.SVF done, "nudged 0", with the sample line drawn in one-bit pixels](../images/maker/preview-precomposed-1bpp.png)

*A precomposed 1 bpp face (NeoDunggeunmo, 16 px).*

![A precomposed 2 bpp step: NANUM17A.SVF done, "nudged 1,685", with the sample line drawn in grey levels](../images/maker/preview-precomposed-2bpp.png)

*A precomposed 2 bpp face (NanumGothic Bold, 17 px): the grey levels are the face's 2 bpp pixels drawn to GRAY8.*

![A jamo 1 bpp step: JOHA16J.SVF from a synthetic Johab BDF, with the identity-check line and the check line "composed 11172 syllables from 368 glyphs"](../images/maker/preview-jamo-1bpp.png)

*A jamo set made from a synthetic Johab BDF. Its pieces are synthetic bars, so the syllables are drawn as bars; the
check line says how many syllables it composes.*

![A jamo 2 bpp step: GOTHA16A.SVF copied from an SVF jamo set, drawn in grey levels](../images/maker/preview-jamo-2bpp.png)

*A 2 bpp jamo set (an OFL SVF from the repository, route `copy`) drawn by composing its pieces.*

![The NanumGothic step with its glyph grid opened: page 1/10, the ASCII glyphs and the first Hangul syllables](../images/maker/glyph-grid.png)

*The **glyphs** button opens the face's glyph grid, page by page.*

![The export steps: JOHA16J.ttf with "TTF: 11,223 glyphs ... written svf/jamo-extra/JOHA16J.ttf", KSC16.ttf with 2,446 glyphs and KSC16.bdf with 2,446 glyphs](../images/maker/export-ttf-bdf.png)

*TTF / BDF exports are steps of kind `export`: each result line gives the glyph count read back, the size and where it
was written.*

![The steps of an SVF picked with route svf2ttf: NEODG16.SVF "read for its TTF / BDF only", then NEODG16.ttf and NEODG16.bdf with 2,905 glyphs each](../images/maker/export-svf2ttf.png)

*Route `svf2ttf`: the SVF is only read; the job writes its TTF and BDF.*

![The steps of a known ROM set: TGVGA16.SVF drawn from the synthetic Trigem ROM pair, and its TTF export with 2,447 glyphs](../images/maker/preview-known-rom.png)

*A known ROM set (the synthetic 86Box Trigem pair drawn from NEODG16.SVF): a 16 px precomposed face and its TTF.*

![The steps table of the second job: a 2 bpp jamo set copied from SVF, the svf2ttf exports, a DOS raw jamo set and the known ROM face](../images/maker/done-kinds.png)

*The whole second job.*

## 4. Inputs the app understands

| Input | Notes |
|---|---|
| TrueType, OpenType, collections (`.ttf`, `.otf`, `.ttc`), variable fonts | Outline fonts. A variable font is converted at the instance you choose. |
| BDF, PCF bitmap fonts | ISO 10646 (a bitmap face, converted by `mkfont`), KS C 5601 and Johab BDF (Hangul faces). |
| HBF fonts and ISO 8859 BDF | Not converted by themselves: they have no route of their own. They are offered only as **Latin companions** of a KS C 5601 BDF Hangul font (the `bdfface` route). |
| DOS raw Hangul fonts | Johab 8x4x4 / 6x2x1 style raw fonts (and 24 px HBIOS), and headerless KS X 1001 syllable dumps (Taebaek `GHAN24.PFT`). A 12x24 English font (`GASCII24.PFT`) is used as a companion for a 24 px face. |
| HWP fonts (local mode) | HWP 1.x `HANGUL.SFT` / `HANGULn.PFT` (three faces a file, a jamo set by HWP's own rule or a precomposed face) with `ASCII.SFT` / `ASCII.PFT`; HWP 3.0 `HAN*.FNT` with `ENG*.FNT`. The `.HFT` outline fonts are not read. |
| Classic Mac HangulTalk 7.1 type-3 `fbit` | From a resource fork, an AppleDouble `._Name`, a MacBinary `.bin`, a JM archive or a raw `fbit` resource; needs the HTBL 1 table (`InputBackSupport` or `<Name>.htbl1`, picked as another source) and may use a Latin suitcase (FOND + NFNT). |
| Classic Mac HangulTalk 1.0 fonts | The fork with its `fdef`; a raw 1.0 `fbit` without `fdef` is listed with what is missing. |
| Hanterm Johab fonts | Layout `hanterm-johab` (a Johab BDF). |
| SVF files (`.svf`, v2/v3, 1 or 2 bpp) | Copied (when allowed by the route) or used as the source for a jamo fit; v3 keeps its JSET block unless a block-version change is requested; v2 is converted to v3. The `svf2ttf` route turns the SVF into a TTF and / or a BDF only (tick "also write TTF" or "BDF"). |
| Known ROM sets (local mode) | Font ROMs recognised by their size and SHA-256 from the built-in recipes of `maker/recipes/`: the three 86Box Korean VGA cards, each a 512 KB KS C 5601 font ROM with its 32 KB VGA BIOS (Trigem `tg_ksc5601.rom` + `tgkorvga.bin`, Kasan `kasan_ksc5601.rom` + `et4000_kasan16.bin`, ATI `ati_ksc5601.rom` + `atikorvga.bin`). Pick the folder that holds both files: the font ROM is one row, "known: <card>", and the BIOS is labelled as read with it. With one file only the row says "part of <card>: also needs <file>; pick the folder" and offers nothing; a file with the right name and size but another hash is "looks like <card>, another revision" and is not converted. The faces are a 16 px precomposed face (Hangul from the ROM, English from the BIOS's 8x16 font) and, experimental, its 8x4x4 jamo fit ([recipes/rom-86box.md](../recipes/rom-86box.md#korean-vga-font-roms-86box)). Four MAME sets the same way (pick the unpacked set's folder; a zip is not read): Samsung SPC-1500 (`ss150fnt.bin` .. `ss153fnt.bin`: a precomposed face and an exact jamo set, route `spec`), Date Quiz Go Go (`uor1` .. `uor4`), X Se Dae Quiz (`obj-1.u0811`, `obj-2.u082`: a jamo set, route `dos raw`) and Quiz King of Fighters (Korea) (`vic-080-c1.c1` .. `c4.c4`) ([recipes/rom-mame.md](../recipes/rom-mame.md#korean-font-roms-in-mame-sets)). An upload job only labels them. |

No proprietary font, bitmap or table is distributed with the app. The tests use synthetic inputs.

A licence file next to a font is used only when it is picked too (or the whole folder is picked). The app can record the
licence you choose in the face's note; it never decides on its own that a font is free to convert.

## 5. Routes and presets

For each font the maker offers the routes that fit its kind. A route is a fixed sequence of the repository's tools. The
routes marked (experimental) are usable only when the font's **experimental** box is ticked; the rest are native. Native classifies the route; it does not promise lossless preservation of the entire source.

| Kind | Routes |
|---|---|
| precomposed | `mkfont` (outline or ISO 10646 bitmap to SVF); `johab844` (DOS raw, 16 px); `bdfface` (KS C 5601 BDF plus a Latin companion, or a known ROM set's carved Hangul and English); `mac fbit 7.1 bdf + mkfont`; `hwp bdf + mkfont` (HWP/KS raw); `copy` (copy v3 or convert v2 to v3); `svf2ttf` (an SVF written as its TTF / BDF only) |
| jamo | `spec` (a known set's exact jamo set: SPC-1500); `composite` (a composite-glyph outline font); `experimental fit` (outline fonts; 1 or 2 bpp, slow, quality-bound; experimental); `mask fit` (1 bpp, experimental; needs `freetype-py`, `uharfbuzz` and a mask font with OpenType jamo substitution, see [section 9](operations-and-troubleshooting.md#9-where-files-live-logs-and-environment-variables)); `vector fit` (experimental; takes minutes per font); `dos raw`; `hanterm`; `hwp1`; `hwp3 844` (16 px); `hwp bdf + from-svf fit` (experimental); `mac fbit 1.0`; `mac fbit 7.1 direct` (native) and `derived` (experimental); `bdfface + from-svf fit` and `from-svf fit` (experimental); `copy` (an SVF that already has jamo pieces); `svf2ttf` (a jamo SVF written as its TTF / BDF only) |

Presets are named starting points. The advanced panel overrides them.

| Preset | Recipe | Reproduces |
|---|---|---|
| `plain` | the tools' defaults | |
| `dos-l-1bpp` | cell 16, 1 bpp, ASCII + KS X 1001 without hanja + 7 extras | `svf/dos/NEODG16.SVF` (one glyph fewer than the shipped file) |
| `dos-u-2bpp` | cell 16, 2 bpp, clip cell, ascent size-2 | `svf/dos/GBATB17.SVF` (byte-identical at size 17), `NGOTB16.SVF` (one glyph fewer) |
| `latin-18cell-2bpp` | cell 18, width 18, 2 bpp, listed characters only | `svf/dos/PAPLG16.SVF` |
| `jamo-844`, `jamo-844-symbols`, `jamo-844-hbios24`, `jamo-621` | jamo layouts from DOS raw fonts | the layouts named in `maker/presets.py` |

## 6. What a run writes

Conversion results are written under the output folder as follows. Job metadata, shell state and logs are
kept separately in the app data folder ([section 9](operations-and-troubleshooting.md#9-where-files-live-logs-and-environment-variables)).

    <output>/
      svf/<dest>/<NAME>.SVF          the face
      svf/<dest>/<NAME>.ttf, .bdf    its TTF / BDF, when "also write" asks for them (the svf2ttf route: these only)
      svf/<dest>/<NOTE>.TXT          its note (how it was made, the licence you chose or "not checked")
      svf/<dest>/<licence file>      when a licence text was chosen
      build-<id>/
        BUILD.md                     what was converted, with which commands
        LICENCES.tsv.lines           lines for the repository's web/LICENCES.tsv
        FAMILIES.tsv.lines           lines for its families table
        FACES.TSV.lines              lines for its faces table

- A name the job did not write itself is never replaced. If a file is already there the run skips or refuses; it does not
  overwrite your files. The same rule holds for a `.ttf` / `.bdf`.
- A TTF / BDF carries the licence the job knows for its font (the licence file you chose, and the `.TXT` files it names
  that you picked too, in its name table or its `COMMENT` lines; a licence in CP949 is read as CP949, one in any other
  encoding than UTF-8 is embedded with its unreadable bytes replaced); without one it says that the licence of the font it was made from applies (for an SVF
  converted by `svf2ttf`, the note picked beside it: only the picked files are consulted, so a face picked from a
  repository's `svf/` tree with no licence chosen does not get the files `web/LICENCES.tsv` names, as `svf2ttf.py` run by
  hand would; choose its licence file in the row). A file a licence names that you did not pick, or a link out of the
  folder you picked, is never read. It is listed in `BUILD.md`
  (its `svf2ttf.py` command and a "written" line) but has no row in the `.lines` files and is not named in the face's
  note: those describe SVF faces. TTF timestamps use the current time in desktop mode: the shell does not forward `SOURCE_DATE_EPOCH`. A server started directly or `svf2ttf.py` run directly can use that variable.
- The `.lines` files are fragments that you merge into the repository's tables by hand (the repository's
  `web/mkindex.py --check` accepts the merged result).
- The page draws every written face with the renderer so you can look at it. The repository's own checks of a face
  (`facecheck.py`, a manifest and map checker, and `web/mkindex.py --check`) are separate: run them yourself on a face you
  add to the repository (they are not part of the app).

## 7. Menu, zoom and window state

- **File**: Open output folder; Quit.
- **View**: Reload; Actual size; Zoom in and Zoom out (Ctrl and `+` or `-`, from 50% to 300%).
- **Help**: About shows the app version, build id, Electron, Chromium and Node versions, the sidecar's version and Python,
  the renderer sandbox state, and a button for the third-party licences (`THIRD-PARTY.txt`).

![The View menu opened from the menu bar: Reload (Ctrl+R), Actual size, Zoom in (Ctrl++), Zoom out (Ctrl+-)](../images/maker/menu-view.png)

*The **View** menu.*

![The About dialog: SVF maker 0.1.0, build unknown, Electron 45.2.3, Chromium, Node, "renderer sandbox: off (--no-sandbox; user namespaces unavailable)", with the buttons Ok and Third-party licences](../images/maker/about.png)

*Help > About from a development run (so "build unknown" and no sidecar version line), on a host where user namespaces
are unavailable: the renderer sandbox is off ([section 8](operations-and-troubleshooting.md#8-privacy-and-security)).*

The app has no tray icon (the toolset's indicator libraries are removed, see
[maker-desktop.md](../maker-desktop.md#4-licences-and-corresponding-sources)).

The shell remembers four things in `shell-state.json`: the window position and size, the zoom factor, the last output
folder, and the output folders it handed out (the last 32, as real paths; only those can be opened by "Open output
folder"). It stores no token and no input path.

---

Up: [Desktop app index](../desktop-app.md) · Previous: [Quick start and launching the app](quick-start.md) · Next: [Privacy, files, messages, recovery and limits](operations-and-troubleshooting.md)
