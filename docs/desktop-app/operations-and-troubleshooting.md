**English** | [한국어](operations-and-troubleshooting.ko.md)

# Privacy, files, messages, recovery and limits

Up: [Desktop app index](../desktop-app.md) · Previous: [Using the app: window, inputs, routes and output](using-the-app.md)

## 8. Privacy and security

- **Local communication.** The page talks to the sidecar over loopback HTTP. The CSP restricts connections to
  the page's origin, and the shell blocks remote requests, new windows, downloads and permission requests. There
  is no telemetry, crash upload or update check. Optional interpreters and recogniser code run as subprocesses;
  these controls do not provide operating-system network isolation for those subprocesses.
- **Token.** The sidecar is started with a new random token on every launch. The shell adds it as `X-Maker-Token` to the
  page's `/api/` requests; the page itself never sees it. Every request must also carry this server's `Host`; the server
  binds to loopback only and refuses anything else.
- **Bridge.** The page gets `window.svfMaker` with four functions: `pickFiles()`, `pickFolder()`, `pickOutputDir()`,
  `openOutputFolder()` (and the read-only `platform`). The shell answers only a frame of the maker's own origin. Paths are
  absolute; a cancelled dialog returns an empty list or `null`.
- **Files.** Fonts are read in place and never modified. Output is written only under the folder you chose.
- **Sandbox.** The page runs with context isolation and no Node integration. It requests a sandboxed preload, but Chromium's process
  sandbox is **off** where the system denies user namespaces (an AppImage cannot carry the SUID helper); the renderer then
  loads only the app's own page from loopback.
- **Processes.** Each tool runs in its own session and is recorded in `tools.pids`; normal shutdown stops the tools. A crash can leave
  processes behind; the next start checks the registry and reaps identifiable leftovers. On Windows each tool runs in a Job Object of its own: when
  the sidecar ends, however it ends, Windows ends its tools with it.
- **Windows.** The rules above hold there too, with Windows' own forms (maker-desktop.md, "What differs on Windows"): a
  junction or a mount point counts as a link and is refused like a symlink; an output name Windows reserves (`CON`,
  `NUL.TXT`, `COM1`, ...) is refused; while the faces are written, the output folder and every folder written through are
  held open so that nobody can rename or remove them meanwhile. The data folder's privacy is its folder permission (ACL),
  inherited from your user profile: Windows has no `chmod 700`.
- **Third-party code.** `THIRD-PARTY.txt` lists every bundled library with its licence; a build fails on an unmapped
  or ordinary GPL library. The PyInstaller bootloader is classified separately under its GPL bootloader exception.

## 9. Where files live, logs, and environment variables

These are the default Linux `userData` paths; Electron's `--user-data-dir` option can override the base folder.

| What | Where |
|---|---|
| App data (jobs, work files, `instance.lock`, `tools.pids`) | `~/.config/svf-maker/maker` (the app's user-data folder plus `maker`) |
| Window state | `~/.config/svf-maker/shell-state.json` |
| Shell log | `~/.config/svf-maker/logs/shell.log` (and `shell.log.1`, the rotated one; no font names or paths beyond what the redaction rules allow; token never) |
| Development run data | `~/.config/svf-maker/maker-dev` |
| Windows | the same names under `%APPDATA%\svf-maker\` (`maker\`, `shell-state.json`, `logs\shell.log`, `maker-dev\`); the installed program is in `%LOCALAPPDATA%\Programs\svf-maker\` |

Optional environment variables (set them before starting the app):

| Variable | Effect |
|---|---|
| `JAMOSET_PYLIB` | A folder with `freetype-py` and `uharfbuzz`; enables the `mask fit` route and `binarize mono`. |
| `JAMOSET_MASK_FONT` | The font file with OpenType jamo substitution (`ljmo`, `vjmo`, `tjmo`) that `mask fit` uses to confine the pieces. Without it the tool looks for NotoSansKR beside the ScummVM tree, which a packaged app does not have, so set it when you use `mask fit`. |
| `SVF_MAKER_ROOTS` | Colon-separated absolute folders (on Windows semicolon-separated: `C:\fonts;D:\out`). Every source **and the output folder** must be inside one of them (a path outside is refused with "outside SVF_MAKER_ROOTS"). Example with separate roots: `SVF_MAKER_ROOTS=$HOME/fonts:$HOME/svf-out ./svf-maker-0.1.0.AppImage`. Unset: no restriction beyond the rules in [section 3.2](using-the-app.md#32-sources-panel-left). |
| `SVF_RECOG_PYTHON` + `SVF_RECOG_DIR` | An interpreter (absolute path, with numpy, torch, PIL, fontTools) and a folder with your own `recog.py` for the piece identity check. Scoring only; nothing is shipped. Without them the page says the check is unavailable. |
| `SVF_MAKER_DEV=1` | Development mode: run `python3 -P maker/server.py` (Windows: the `python.exe` found on `PATH`) from a checkout instead of the frozen sidecar. `SVF_MAKER_DEV_REPO` names the checkout. |
| `SVF_MAKER_DEVTOOLS=1` | Enables the developer tools and a View > Toggle DevTools item. |
| `SVF_MAKER_SHELL_LOG=stderr` | The shell log also goes to standard error. |
| `SVF_MAKER_SMOKE=1` | Start, check `/api/caps`, print one line and quit (used by the release check). |

## 10. Failure handling

- **The server fails to start** (error dialog, then the app quits): the dialog shows the last lines of the server's
  output. If another maker is still shutting down, wait a moment and start again.
- **The server stops while the app runs**: a dialog offers Restart or Quit. At most three restarts are allowed in five minutes; reaching the limit
  ends the app.
- **The window crashes**: the app reloads the same page. If it crashes again before a successful page load, a message is shown and the app quits.
- **Quitting**: the shell asks the sidecar to stop (up to 45 s), cancels the running job and kills its tool processes. A
  job that was queued or running at that moment is marked failed (`interrupted`), because its working files go with the
  process; faces already written in the output folder remain.
- **Disk full, unusual file systems, case-insensitive disks, sync clients**: not tested (see below).

## 11. Messages you may see

The page shows a message line under the top bar for anything the server refuses. A line has the form
`METHOD /api/...: HTTP <status>: <text>`. The texts below are the server's own.

![The yellow message line "PUT /api/jobs/0000000000a3/settings: HTTP 400: batch: dest my/set is not dos, jamo-extra, games/<name> or new/<name>" above the batch settings, where dest is "new..." and the new field holds my/set](../images/maker/dest-refused.png)

*A refused setting: the dest `my/set` is not one of the accepted forms ([section 3.4](using-the-app.md#34-batch-settings-right-of-the-left-column)); nothing is saved until it is fixed.*

A failed step stays in the steps table with its error and the job goes on with the other steps:

![The steps table of a job whose precomposed step failed: NEODU16.SVF "failed, exit 1" with the stderr cell "[1 line(s) not kept: the tool's output may quote input bytes]"](../images/maker/failed-step.png)

*A failed step (here `mkfont.py --fit-cell` with a cell of 6 px, which no size fits): the state cell says `failed` and
the exit status. In local mode the page does not show the tool's own output lines, because they may quote input
bytes.*

![The top bar of a job that ended with failed steps](../images/maker/failed-status.png)

*The status line of that job.*

**The server is busy (HTTP 409 with a busy kind).** Several actions can meet a job that is being changed by another
request (a second window of the same job, a preview being made, a run being prepared). These answers are not errors in
your settings:

- The page repeats the identical request by itself after 0.5, 1 and 2 seconds (at most three repeats, and not past 15
  seconds in total), with the line ` (retrying 1/3)` appended. If it still fails, the message stays and a **Try again**
  button appears; it sends the same request once more. Starting anything else clears the message and the retry.
- `job <id> is busy; try again`, `job <id>: the previous run is finishing; try again in a moment` and `job <id> is busy: a
  preview is being made; try again`: a lock is held a moment; the automatic retry usually clears it. One exception: the
  `job <id> is busy; try again` that **detect** can answer while it creates the job is not tagged as retryable, so the page
  does not retry it and shows no **Try again** button; press **detect** again.
- `a run of job <id> is being prepared`: the answer of **run** when another window of this job pressed run a moment ago.
  The page does not repeat the run (that would race the first); it shows **Try again** and also **follows** the other
  run: every second, for up to 15 seconds, it reads the job, and when the job has left the "detected" state it shows that
  job's progress and removes the message. (A preview asked for during the preparation gets the same text with
  `; try again` appended and is retried automatically.)
- `the job changed while the run was being prepared: run again`: the settings were changed (for example from another
  window) between your save and the start of the run. The page then reads the job again and shows the saved state. Check
  the settings and press **run** again.
- `job <id> is queued` (or running): the job can no longer be edited because a run has started elsewhere. The page shows
  that job's state; **your edits stay as typed** in the form (the page never throws a draft away), but they are not saved
  until you edit and re-run.

**Folders and paths.**

- `output folder is in use by job <id> (delete it, or wait until it has been idle for 30 minutes)` (at run time the
  shorter `output folder is in use by job <id>`): only one job at a
  time may hold an output folder. Delete the other job in the jobs list (faces already written stay), or pick another
  folder. A job that has only been detected and not touched for 30 minutes gives its folder up by itself.
- `the files directory is still being moved or made on a slow or hung volume; try again later`: removing or creating the
  job's `.svf-maker-<id>/` folder is still in progress (a slow disk, a network mount, a sync client). Wait and try again,
  or use a local, unsynced folder.
- `cleanup pending: the earlier files of job <id> are still being removed; try again later`: a job of an earlier session
  is still being cleaned up after a restart.
- `output folder is gone or changed`: the output folder was moved, replaced or unmounted while a job used it. Pick it again.
- A path in the "refused" list (or a notice) comes with one of these reasons: `not an absolute path`, `path too long`,
  `NUL in path`, `no such file or folder`, `the path is a symlink`, `/ cannot be chosen`, `not a regular file or folder`
  (a source), `not a folder` (the output), `the data folder cannot be chosen`, `outside SVF_MAKER_ROOTS`, `the output
  folder must not overlap an input`, `overlaps another input`. Pick the real path instead of a link, and keep the
  output folder apart from the sources.
- `confirm the DOS Johab layout`: choose the layout of a DOS raw font in its row ([section 3.3](using-the-app.md#33-fonts-table-full-width-below-the-settings)).

## 12. Recovery, desktop integration and uninstall

**The AppImage does not start.**

- *No FUSE.* The AppImage's own runtime carries its FUSE code and needs only `fusermount` or `fusermount3` (package
  `fuse3`; Ubuntu 24.04 has it). If neither exists, or mounting is not allowed (a container, a locked-down system), install
  `fuse3`, or run the image without mounting it:

      ./svf-maker-0.1.0.AppImage --appimage-extract       # writes ./squashfs-root/
      ./squashfs-root/AppRun

  `squashfs-root/AppRun` is the same launcher; you can keep that folder instead of the AppImage.
- *No display, or no X authority.* The message `Missing X server or $DISPLAY` (or Electron failing to open the display)
  means there is no graphical session in this shell. Run the app from a desktop session; over `ssh` use X forwarding, or
  check that `$DISPLAY` is set and that `$XAUTHORITY` points at your session's authority file (`xauth list`). On a
  machine with no screen, `xvfb-run -a ./svf-maker-0.1.0.AppImage` runs it on a virtual display, but then you cannot use it.
- */tmp must allow execution.* The AppImage mounts itself under `/tmp/.mount_*` and runs its programs from there. When
  `/tmp` is mounted `noexec`, the start fails (typically with a "permission denied" message; not reproduced here). Remount `/tmp`
  without `noexec`, or use `--appimage-extract` and run `squashfs-root/AppRun` from a place that allows execution.
- *No sandbox.* When unprivileged user namespaces are not available, the launcher notices (it probes `unshare -Ur true`)
  and adds `--no-sandbox` by itself; you need not do anything. Help > About then says "renderer sandbox: off".
- *Something else.* Start it from a terminal with `SVF_MAKER_SHELL_LOG=stderr ./svf-maker-0.1.0.AppImage` and read the
  messages, and `~/.config/svf-maker/logs/shell.log`.

**Desktop integration.** The AppImage puts nothing into your menus or icon folders, and it is not installed anywhere. To
get a launcher, write a file `~/.local/share/applications/svf-maker.desktop` yourself:

    [Desktop Entry]
    Type=Application
    Name=SVF maker
    Exec=/home/you/Apps/svf-maker-0.1.0.AppImage %U
    Terminal=false
    Categories=Utility;

(use the real absolute path of the AppImage; add `Icon=` with an absolute path to `desktop/build/icon.png` of the
checkout if you want one). Or use an AppImage manager such as AppImageLauncher, which reads the entry inside the image.
Inside the image, `Exec=AppRun %U` is the entry and `AppRun` adds `--no-sandbox` itself when needed.

**Windows.** If the app does not start, read `%APPDATA%\svf-maker\logs\shell.log`; to see the messages as they come,
start it from a PowerShell window with `$env:SVF_MAKER_SHELL_LOG='stderr'` set first. SmartScreen's "Windows protected
your PC" is the unsigned package (Quick start). Uninstall: Settings > Apps > SVF maker (or "Add or remove programs"),
or delete the portable file; then delete `%APPDATA%\svf-maker\` to remove the data, the log and Chromium's profile. The
faces in your output folders stay.

**Uninstall.** Delete the AppImage file. The app's data is under `~/.config/svf-maker/`: the jobs and work files
(`maker/`, `maker-dev/`), `shell-state.json`, `logs/shell.log`, and Chromium's own profile data (cache, local storage and
so on) that the Electron shell keeps in the same folder. Delete `~/.config/svf-maker/` as well to remove the app data stored there.
The faces already written in your output folders are yours and stay.

## 13. Limits and what has not been verified

- Verified on 2026-11-22: the AppImage built from commit 3d40de8 was started on a clean host (Ubuntu 24.04.5, no
  `libfuse2`) under Xvfb; the window rendered and a conversion in local mode ran through the packaged sidecar. Unverified in that run: a real desktop with a window manager and GPU, and Windows/macOS.
- Windows x64 (t_9b8f56f0): built and tested on GitHub Actions `windows-latest` (Windows Server, no user at a desktop).
  Verified there: the maker and tools test suites on Windows (1,277 and 980 tests, 0 failed; the skips are listed in maker-desktop.md), the frozen sidecar's test, the desktop unit
  tests, the desktop end-to-end test against the development server and against the packaged sidecar (stubbed dialogs),
  a silent per-user install and uninstall, and a start of the unpacked, the installed and the portable app that loads
  the page through the packaged sidecar and stops it cleanly. **Not verified**: a real Windows 10/11 desktop (a person
  using the window, native dialogs, the GPU path, high-DPI scaling), the SmartScreen and browser download warnings (the
  files are not signed), antivirus interplay, folders synced by OneDrive or on network shares, FAT/exFAT output drives,
  long paths (over 260 characters), and Windows on Arm. The server's checks hold on Windows in their Windows form
  (maker-desktop.md, "What differs on Windows"); a tool stop there is immediate (no 5 s grace). A face made on Windows
  can differ from the same face made on Linux in single glyphs (measured: U+2116 of GowunBatang-Bold at 17 px 2 bpp), so
  such a face is written as a new one there instead of being recognised as the shipped face.
- macOS: not built, not run. The plan (signing, notarisation) is written in [maker-desktop.md](../maker-desktop.md).
- TTF / BDF export: each file is read back (fontTools for a TTF) and must hold exactly the face's characters; the
  round trip (baking the TTF back with `mkfont.py` and comparing, recipes/svf-and-ttf.md) is not part of a run, it takes minutes for a
  jamo set. Whether a program draws a TTF's 2 bpp strike as levels is up to its renderer (Windows and macOS not tested).
- Known ROM sets: checked against the real files only where `SVF_MAKER_REAL_86BOX` / `SVF_MAKER_REAL_MAME` names your own
  copy (every face the size recipes/rom-86box.md and recipes/rom-mame.md record); the tests use synthetic ROMs drawn from an OFL face.
- The mask-fit command-line recipe has a recorded run (see [recipes/outline-fonts.md](../recipes/outline-fonts.md#jamo-sets-from-truetype-and-opentype-fonts), way 2); an end-to-end maker
  `mask fit` run is not established by that record. The identity check has only been tested with a stub;
  `vector fit` can take minutes per font.
- Not verified, pending manual checks on a real desktop: native dialogs with a display, the file manager integration,
  starting through a real FUSE mount with a window manager, the GPU path and a sandboxed renderer. What has been run is the
  Xvfb start above; the automated tests stub the dialogs and run with the GPU off.
- Real Mac, HWP and Johab files are tested only where an environment variable points at your own copy; the repository's
  tests use synthetic inputs.
- The AppImage is not bit-reproducible, and there is no automatic update; a new version is a new file.

---

Up: [Desktop app index](../desktop-app.md) · Previous: [Using the app: window, inputs, routes and output](using-the-app.md)
