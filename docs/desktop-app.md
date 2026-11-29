**English** | [한국어](desktop-app.ko.md)

# SVF maker desktop app

The [SVF maker](glossary.md#maker-svf-maker) desktop app turns your own fonts into [SVF faces](glossary.md#face-svf-svf-file-페이스) on your own computer. You pick fonts ([outline fonts](glossary.md#bitmap-font-and-outline-font-비트맵-폰트와-아웃라인-폰트), bitmap
fonts, classic Mac Hangul fonts, DOS [Johab](glossary.md#johab-조합형-cp1361) fonts, existing SVF files) and an output folder; the app detects what each file
is, offers the conversion routes that fit, runs the repository's font tools, shows every result drawn by the portable C
renderer, and writes the faces into the output folder. The desktop app reads sources locally and does not upload fonts.

This page describes what the app is and how to use it. How it is built and packaged (AppImage, licences, release check) is
in [maker-desktop.md](maker-desktop.md); the server and its HTTP API are in [../maker/README.md](../maker/README.md); the
design is [Maker desktop design](superpowers/specs/2026-11-05-maker-desktop-design.md).
For face structure and metrics, see the [SVF specification](../spec/SVF.md),
[jamo sets](jamo-sets.md) and [anti-aliasing](anti-aliasing.md). To use the output, see the
[C renderer guide](c-renderer-guide.md), [web renderer guide](web-renderer-guide.md) and
[tool reference](tools.md). The [project overview](../README.md) lists the other documents.

Status: a Linux AppImage build on Ubuntu 24.04 x86_64 and an Xvfb run on a second,
clean Ubuntu 24.04.5 host are recorded (section 13). The Windows x64 installer and portable `.exe` are built and tested on GitHub
Actions (`windows-latest`); no one has used them on a Windows desktop yet (section 13). macOS packages have not been built
(section 13). The package is not signed and has no auto-update.

## Contents

| Document | Covers |
|---|---|
| [0 & 2. Quick start and launching](desktop-app/quick-start.md) | Build prerequisites, Linux AppImage build & first conversion, Windows x64, starting the packaged app and dev mode |
| [3–7. Using the app](desktop-app/using-the-app.md) | First-run notice, sources panel, fonts table, batch settings, top bar, steps table, supported inputs, routes & presets, outputs, menus and zoom |
| [8–13. Operations and troubleshooting](desktop-app/operations-and-troubleshooting.md) | Privacy and security, file locations, logs and env vars, failure handling, error messages, recovery, desktop integration, uninstall, limits |

On this page: [1. What the app is made of](#1-what-the-app-is-made-of) · [14. References](#14-참고-문헌--references) · [Moved sections](#moved-sections).

## 1. What the app is made of

The app is three layers in one package.

| Layer | What it is | Where |
|---|---|---|
| Shell | An Electron program: one window, a native menu, four native dialogs. It starts and stops the other two layers and hands the page a tiny bridge. | `desktop/main.js`, `desktop/preload.js`, `desktop/lib/*.js` |
| Maker server (the "sidecar") | A Python HTTP server bound to `127.0.0.1` on a random port. It detects fonts, plans routes, runs the tools as jobs and serves the page. In the package it is a PyInstaller one-directory bundle, `svf-maker-sidecar`; every tool is the same executable, called as `svf-maker-sidecar run-tool <name>`. | `maker/*.py`, `tools/*.py` |
| Page | The user interface, plain HTML and ES modules served by the sidecar. It previews faces by running the C renderer compiled to WebAssembly (`maker/static/wasm/svf.wasm`) in the page itself. | `maker/static/` |

The window title is "SVF maker". The shell loads exactly one page, `http://127.0.0.1:<port>/`; while the sidecar is still
starting (more than 2 seconds) the window shows a small "starting the maker..." page.

![The plain page that reads "starting the maker..."](images/maker/starting.png)

*The starting page (`desktop/starting.html`), shown only when the sidecar takes longer than 2 seconds.*

## 14. 참고 문헌 / References

- Electron security — <https://www.electronjs.org/docs/latest/tutorial/security>
- Electron sandbox — <https://www.electronjs.org/docs/latest/tutorial/sandbox>
- Ubuntu 24.04 release notes — <https://discourse.ubuntu.com/t/ubuntu-24-04-lts-noble-numbat-release-notes/39890>
- AppImage runtime — <https://github.com/AppImage/type2-runtime/releases/tag/20251108>
- Desktop Entry Specification — <https://specifications.freedesktop.org/desktop-entry/latest/>
- OpenType Hangul shaping — <https://learn.microsoft.com/en-us/typography/script-development/hangul>

## Moved sections

This guide was split into focused pages in `docs/desktop-app/`. Links to old section anchors land on the matching row below.

| Old anchor of `docs/desktop-app.md` | Now in |
|---|---|
| <a id="0-quick-start"></a><a id="quick-start"></a>`#0-quick-start`, `#quick-start` | [0. Quick start](desktop-app/quick-start.md#0-quick-start) |
| <a id="windows-x64"></a>`#windows-x64` | [Windows (x64)](desktop-app/quick-start.md#windows-x64) |
| <a id="2-starting-the-app"></a>`#2-starting-the-app` | [2. Starting the app](desktop-app/quick-start.md#2-starting-the-app) |
| <a id="3-the-window-step-by-step"></a>`#3-the-window-step-by-step` | [3. The window, step by step](desktop-app/using-the-app.md#3-the-window-step-by-step) |
| <a id="31-first-run-the-acknowledgement"></a>`#31-first-run-the-acknowledgement` | [3.1 First run: the acknowledgement](desktop-app/using-the-app.md#31-first-run-the-acknowledgement) |
| <a id="32-sources-panel-left"></a>`#32-sources-panel-left` | [3.2 Sources panel (left)](desktop-app/using-the-app.md#32-sources-panel-left) |
| <a id="33-fonts-table-full-width-below-the-settings"></a>`#33-fonts-table-full-width-below-the-settings` | [3.3 Fonts table (full width, below the settings)](desktop-app/using-the-app.md#33-fonts-table-full-width-below-the-settings) |
| <a id="34-batch-settings-right-of-the-left-column"></a>`#34-batch-settings-right-of-the-left-column` | [3.4 Batch settings (right of the left column)](desktop-app/using-the-app.md#34-batch-settings-right-of-the-left-column) |
| <a id="35-buttons-in-the-top-bar"></a>`#35-buttons-in-the-top-bar` | [3.5 Buttons in the top bar](desktop-app/using-the-app.md#35-buttons-in-the-top-bar) |
| <a id="36-steps-table-bottom"></a>`#36-steps-table-bottom` | [3.6 Steps table (bottom)](desktop-app/using-the-app.md#36-steps-table-bottom) |
| <a id="4-inputs-the-app-understands"></a>`#4-inputs-the-app-understands` | [4. Inputs the app understands](desktop-app/using-the-app.md#4-inputs-the-app-understands) |
| <a id="5-routes-and-presets"></a>`#5-routes-and-presets` | [5. Routes and presets](desktop-app/using-the-app.md#5-routes-and-presets) |
| <a id="6-what-a-run-writes"></a>`#6-what-a-run-writes` | [6. What a run writes](desktop-app/using-the-app.md#6-what-a-run-writes) |
| <a id="7-menu-zoom-and-window-state"></a>`#7-menu-zoom-and-window-state` | [7. Menu, zoom and window state](desktop-app/using-the-app.md#7-menu-zoom-and-window-state) |
| <a id="8-privacy-and-security"></a>`#8-privacy-and-security` | [8. Privacy and security](desktop-app/operations-and-troubleshooting.md#8-privacy-and-security) |
| <a id="9-where-files-live-logs-and-environment-variables"></a>`#9-where-files-live-logs-and-environment-variables` | [9. Where files live, logs, and environment variables](desktop-app/operations-and-troubleshooting.md#9-where-files-live-logs-and-environment-variables) |
| <a id="10-failure-handling"></a>`#10-failure-handling` | [10. Failure handling](desktop-app/operations-and-troubleshooting.md#10-failure-handling) |
| <a id="11-messages-you-may-see"></a>`#11-messages-you-may-see` | [11. Messages you may see](desktop-app/operations-and-troubleshooting.md#11-messages-you-may-see) |
| <a id="12-recovery-desktop-integration-and-uninstall"></a>`#12-recovery-desktop-integration-and-uninstall` | [12. Recovery, desktop integration and uninstall](desktop-app/operations-and-troubleshooting.md#12-recovery-desktop-integration-and-uninstall) |
| <a id="13-limits-and-what-has-not-been-verified"></a>`#13-limits-and-what-has-not-been-verified` | [13. Limits and what has not been verified](desktop-app/operations-and-troubleshooting.md#13-limits-and-what-has-not-been-verified) |

---

[Project overview](../README.md) · [Maker desktop internals](maker-desktop.md) · [Recipes](recipes.md)
