**English** | [한국어](quick-start.ko.md)

# Quick start and launching the app

Up: [Desktop app index](../desktop-app.md) · Next: [Using the app: window, inputs, routes and output](using-the-app.md)

<a id="quick-start"></a>

## 0. Quick start

There is no download on Linux (x86_64): the app is built from a git checkout of this repository, as below. On Windows
(x64) take the two `.exe` files the build workflow makes ([Windows (x64)](#windows-x64) below). macOS is not supported yet
([section 13](operations-and-troubleshooting.md#13-limits-and-what-has-not-been-verified)).

**You need**

| What | Notes |
|---|---|
| A git checkout | The build reads `git log` and `git describe`; a plain source archive does not work. |
| Python 3.12 with pip | `python3 --version` must say 3.12 and `python3 -m pip` must work: the sidecar's pinned wheels are cp312 (3.12.3 last used). `python3-venv` is not needed. |
| Pillow and fontTools for the system `python3` | The build's frozen tests and the development run (below) import the maker's own Python code with the system `python3`, and that code imports `PIL` and `fontTools` (`maker/detect.py`). The packaged app does not need them (it carries pinned wheels: Pillow 10.2.0, fontTools 4.66.1). Install them with apt (below). numpy, torch, freetype-py, uharfbuzz and pathops are optional; capability detection may probe for them at start-up. |
| node 22 and npm | Node.js 22.12 or newer (required by dependencies in `desktop/package-lock.json`) and npm. npm 12 is a recorded build environment, not a required version. |
| emsdk | The build compiles the preview module (WebAssembly) itself. It looks for `emcc` in `$EMSDK/upstream/emscripten/emcc`; `$EMSDK` defaults to `~/opt/emsdk`. Without one: `sh c/cross/install-toolchains.sh "$HOME/opt" emsdk` (emcc 6.0.13 last used). |
| `xvfb-run` and `flock` | The last build step starts the new AppImage once under a virtual display (a smoke check). Without `xvfb-run` that check fails and the script exits 1, but the AppImage already exists (see below); it is only unchecked. `flock` is from util-linux. |
| Network, first build only | pip downloads the pinned wheels (hash-checked), npm and Electron download their packages, electron-builder downloads its AppImage toolset. Later builds reuse the caches. |
| Disk | A few GB: `desktop/node_modules`, the scratch directory and `desktop/dist` (the unpacked tree is about 335 MB). |

For an Ubuntu 24.04 build host, install the following packages. Also ensure `flock` (util-linux),
`fusermount3` (fuse3) and the Python shared library `libpython3.12t64` are available:

    sudo apt install git curl xz-utils python3-pip python3-pil python3-fonttools xvfb

The packaged dependencies are pinned independently in `desktop/build/requirements.lock`; system apt packages
can have different versions. `curl`, `xz-utils` and `git` are needed by `install-toolchains.sh` to fetch emsdk.
Install Node.js 22.12 or newer separately.

**Build** (the working directory is written in front of each command; the commands are run once, in this order)

    # in the checkout root
    mkdir -p ~/work/tmp                          # the release check keeps its lock file there
    cd desktop && npm ci && node node_modules/electron/install.js && cd ..
    bash desktop/build/build-appimage.sh

- npm settings may block install scripts. Run `node node_modules/electron/install.js` explicitly
  to ensure the Electron binary is fetched.
- `build-appimage.sh` changes into the checkout root by itself; use its absolute path when starting elsewhere. All other
  commands here start in the checkout root. It builds the WebAssembly module, the frozen sidecar (with its tests), the
  notices file and the AppImage, then prints `CHECK <name> ok` lines for successful checks and `CHECK sources skipped` without `--release`. A failing check ends the script with exit
  status 1.
- The build keeps its scratch (pip downloads, PyInstaller work directory, extractions) in `$SVF_DESKTOP_TMP`, by default
  `~/work/tmp/svf-desktop-build`; set the variable to another folder if you like. Delete it when no build is running.
- The build and release-check scripts acquire `$HOME/work/tmp/svf-browser.lock` for the smoke test. Do not wrap
  either in a `flock` on that same file: it would deadlock.

**Where the AppImage lands**: `desktop/dist/svf-maker-0.1.0.AppImage` (the version is `desktop/package.json`'s), about
133 to 134 MiB (140 MB). Measure your own build; the number depends on the toolchain. Copy it anywhere; it is one
self-contained file.

**Start it** (a graphical session is needed; the first conversion below is done in the app). From the checkout root, right
after the build:

    chmod +x desktop/dist/svf-maker-0.1.0.AppImage
    desktop/dist/svf-maker-0.1.0.AppImage

or copy it first:

    mkdir -p "$HOME/Apps"
    cp desktop/dist/svf-maker-0.1.0.AppImage "$HOME/Apps/"
    cd "$HOME/Apps" && ./svf-maker-0.1.0.AppImage

Later sections write `./svf-maker-0.1.0.AppImage` for the file in the current directory.

**First conversion**

The screenshots in this guide were taken by `desktop/test/doc-shots.js` (see [maker-desktop.md](../maker-desktop.md#52-documentation-screenshots))
from synthetic and OFL inputs only. The page's labels are in English. Paths are shown under `/home/user/...`, job ids as
`0000000000a1` and step times as `·.· s`, so the pictures stay the same from run to run.

1. The window "SVF maker" opens. In the sources panel press **choose files** (or **choose folder**) and pick a font, for
   example a `.ttf`.

   ![The SVF maker window after start: the top bar says "no job", the sources panel has the buttons choose files, choose folder, choose output folder and detect; batch settings, fonts and steps are empty](../images/maker/start.png)

   *The window right after start: no job yet. The left column holds the sources panel and the jobs list.*

2. Press **choose output folder** and pick an empty folder that is not synced by a cloud client.

   ![The sources panel with nine picked source roots listed under the buttons and the chosen output folder shown under "choose output folder"](../images/maker/sources-chosen.png)

   *Nine sources picked (four OFL font folders of the repository and five synthetic ones) and the output folder.*

3. Press **detect**, read the "before you convert" note and press OK. The fonts table fills.

   ![A modal dialog "before you convert" over the dimmed window, with the licence responsibility text and an OK button](../images/maker/acknowledge.png)

   *The note shown once per session before anything is created.*

4. Tick the **use** box of each row you want (a row is pre-ticked only when a licence file was found with its font, and a
   DOS raw font never is), look at the batch settings (the preset `plain` is fine for a first try), and press **run**. The steps table shows each step's state, seconds and stderr (the commands themselves
   are written to `build-<id>/BUILD.md` in the output folder; [recipes/desktop-routes.md](../recipes/desktop-routes.md#desktop-app-and-maker-routes) maps each route to its command line).

   ![The steps table while a job runs: two precomposed steps are done with drawn previews, one is running and the rest are pending](../images/maker/running.png)

   *A run in progress: finished faces are drawn at once; the top bar says "running" and offers cancel.*

5. When the job is done, press **open folder**: the faces are in `<output>/svf/<dest>/` ([section 6](using-the-app.md#6-what-a-run-writes)).

   ![The top bar of a finished job: "done — written to /home/user/svf-shots/sample/out" with the buttons open folder, edit and re-run and delete job; below, the steps table with every step done](../images/maker/done.png)

   *The finished job: the status line names the output folder; every face is drawn in the result column.*

**Run from the checkout without packaging** (for development; no AppImage, no PyInstaller; it needs the same Python, node,
emsdk and network as above, but only once, and it also needs the apt packages above: the shell starts the maker with the
system `python3`, which must import Pillow and fontTools):

    # in the checkout root
    cd desktop && npm ci && node node_modules/electron/install.js
    bash ../maker/build-wasm.sh                  # still in desktop/: builds maker/static/wasm/svf.wasm
    node_modules/.bin/electron --no-sandbox .    # still in desktop/

The shell finds no packaged sidecar, so it starts `python3 -P maker/server.py` from the checkout (data folder
`~/.config/svf-maker/maker-dev`). `--no-sandbox` is for hosts that deny user namespaces; omit it on hosts where they are available. Logs go to `~/.config/svf-maker/logs/shell.log` (`SVF_MAKER_SHELL_LOG=stderr` also prints them).

**Remove it**: delete the AppImage and `~/.config/svf-maker/` ([section 12](operations-and-troubleshooting.md#12-recovery-desktop-integration-and-uninstall)).

### Windows (x64)

**Get it.** The repository's workflow `windows` (`.github/workflows/windows.yml`, on GitHub Actions) builds both Windows
packages on every push to its branch and on demand; open a green run and download its artifact `svf-maker-windows` (a zip,
kept 14 days). It holds:

| File | What it is |
|---|---|
| `svf-maker-0.1.0-setup.exe` | The installer: one click, for your user only (no administrator rights), installs to `%LOCALAPPDATA%\Programs\svf-maker` and adds "SVF maker" to the Start menu. Uninstall from Settings > Apps (or "Add or remove programs"). |
| `svf-maker-0.1.0-portable.exe` | One file that runs without installing: every start unpacks the app to a temporary folder first (a few seconds) and removes it at the end. |
| `THIRD-PARTY.txt` | The notices of everything bundled (the installed app carries the same file). |

To build them yourself on Windows see [maker-desktop.md](../maker-desktop.md#65-windows-and-macos-status-on-2026-11-27).

**Unsigned: SmartScreen.** Neither file is code-signed. When you start one that came from the internet (a downloaded zip
marks its contents), Windows SmartScreen shows "Windows protected your PC". Choose **More info**, check that the file is
the one you downloaded from the run, then **Run anyway**. The browser may also warn on the download itself
("not commonly downloaded"). An antivirus may take a while to scan the portable file the first time. Nothing else asks for
permission: the installer does not elevate, and the app makes no network connection (Windows Firewall is never asked).

**Use it.** Start "SVF maker" from the Start menu (or the portable file). The window and the steps are the same as on Linux
(First conversion above; [sections 3 to 7](using-the-app.md)). Paths are Windows paths (`C:\Users\you\Fonts`, `\\server\share\fonts`);
a whole drive (`C:\`) cannot be the output folder.

**Where things are.** The app's data is in `%APPDATA%\svf-maker\` (`maker\` holds the jobs, `logs\shell.log` the log;
[section 9](operations-and-troubleshooting.md#9-where-files-live-logs-and-environment-variables)). **Remove it**: uninstall (installer) or delete the portable file, then delete `%APPDATA%\svf-maker\` ([section 12](operations-and-troubleshooting.md#12-recovery-desktop-integration-and-uninstall)).

## 2. Starting the app

On Linux the package is one file, `svf-maker-<version>.AppImage` (about 133 to 134 MiB; build it as in the Quick start).

    chmod +x svf-maker-0.1.0.AppImage
    ./svf-maker-0.1.0.AppImage

- The AppImage mounts itself with its own statically linked FUSE 3 code; it needs only `fusermount` or `fusermount3` on
  the machine (present on Ubuntu 24.04), not `libfuse.so.2`.
- The recorded build used glibc 2.39; older glibc versions have not been verified. The required symbol versions depend on the libraries collected on the build host.
- `/tmp` must allow execution: the image is mounted under `/tmp/.mount_*` ([section 12](operations-and-troubleshooting.md#12-recovery-desktop-integration-and-uninstall)).
- A graphical session is required. Without `$DISPLAY` the app stops with Electron's "Missing X server" message.
- The AppImage installs nothing: no menu entry, no icon theme entry. [Section 12](operations-and-troubleshooting.md#12-recovery-desktop-integration-and-uninstall) says how to add one.
- Only one app per user runs at a time. Starting it again focuses the existing window (and its second process quits
  before it spawns anything). Two servers can never share one data folder (`instance.lock`).
- On systems where the launcher's user-namespace probe fails the launcher adds `--no-sandbox`, and the
  renderer runs without Chromium's sandbox (automatically; you need not pass anything); Help > About says so. See [section 8](operations-and-troubleshooting.md#8-privacy-and-security).

On Windows the package is the installer or the portable `.exe` (Quick start, [Windows (x64)](#windows-x64)). The same
rules hold: one app per user at a time, one server per data folder. Chromium's renderer sandbox is on there (Help > About
says "renderer sandbox: on"). The sidecar runs without a console window; its tools too.

Start-up sequence: the shell takes the single-instance lock, opens its log, starts the sidecar with a
fresh random token and `127.0.0.1:0`, waits for the line `svf-maker listening on 127.0.0.1:<port>` (up to 75 s; recorded normal
starts printed it within 2 s), opens the window and loads the page. The page asks `/api/caps` once to learn whether
it runs in local mode and which optional parts exist.

---

Up: [Desktop app index](../desktop-app.md) · Next: [Using the app: window, inputs, routes and output](using-the-app.md)
