**English** | [한국어](closing-evidence.ko.md)

# SVF maker audit records: plans, gaps and closing evidence

Up: [Maker capability audit](../maker-audit.md) · Previous: [Inputs, controls, preview and sidecar](capability-records.md)

Historical records continuing [Section 7](capability-records.md#7-기록--records). Current behaviour is summarised in [sections 1–5](../maker-audit.md).

### 7.5. The web UI v1 plan and the open cards

Plan `docs/superpowers/plans/2026-10-21-svf-maker.md` (16 tasks). Its checkboxes are all unticked (82 `- [ ]`, 0 `- [x]`)
and it carries no "Implemented" notes; the state below comes from the files and `docs/STATUS.md:29, 120`
("대부분 done, systemd unit·문서·end-to-end 시험과 web UI v1 남음"; merged 837f525 on 10-23, LIST support 0d73568 on
10-28; neither commit is in this curated history).

| Plan task | State in this tree |
|---|---|
| 1-13 (cmap_has, fixtures, detect, scan, presets/routes, naming, settings, quality, zip, previews, archive, jobs, server) | done: modules and tests present; tests green (below) |
| 14 the page | done: `maker/static/index.html`, `maker.js` (1,327 lines), `style.css`; the ids the plan lists are present (`files`, `folder`, `upload`, `state`, `notice`, `fonts`, `settings`, `advanced`, `save`, `run`, `cancel`, `download`, `steps`, `jobs`, `position`) |
| 15 systemd unit, README, `.gitignore`, docs line | **re-scoped (t_bbceabe9, 2026-11-09)**: no server deployment, so no `maker/svf-maker.service`; `maker/README.md` exists (run, token, local mode, desktop app, tests); the `docs/tools.md` pointer landed |
| 16 end-to-end, preset acceptance, slow fit, UI smoke | **done (t_e073891a)**: `maker/test/test_e2e.py` (mixed folder in upload and local mode, facecheck, merged `mkindex --check`, draws; `dos-u-2bpp` byte-equal to GBATB17; the slow fit behind `SVF_MAKER_SLOW=1`), `maker/test/test_ui_smoke.py`; `smoke.mjs`/playwright replaced by `pagedrive.mjs --files` |

Cards: t_a1cf496b (web UI v1 goal) was re-scoped on 2026-11-09: no tailnet service; it closes on the maker run locally
(desktop app, or `maker/server.py` on loopback) converting a TTF+BDF+PCF+DOS Johab test folder into faces that pass
`facecheck.py`, T16 green, reviewed. T15 (t_bbceabe9) was re-scoped and closed; T16 (t_e073891a) is row 16 above.

### 7.6. Run state (2026-11-03, this worktree)

- `~/.local/bin/heavy python3 -m unittest discover -s maker/test -p 'test_*.py'`: **Ran 431 tests in 77.3 s, OK**
  (one ResourceWarning from tools/jamoset.py:1808, an unclosed file in a test).
- `tools/test_web_picker.py` (the WASM vs svfline oracle): 44 tests OK, 1 skipped (TestPage, no playwright-core).
- Server: `SVF_MAKER_REPO=<worktree> SVF_MAKER_DATA=<tmp> SVF_MAKER_BIND=127.0.0.1:18766 python3 -P maker/server.py`
  printed "svf-maker listening on 127.0.0.1:18766"; `GET /` 200, 4,910 bytes, title "SVF maker"; `GET /api/repo`
  200 (folders `dos`, `jamo-extra`); `POST /api/jobs` 200 `{"id": ...}`; the same POST with `Origin:
  http://evil.example` 403 "cross-origin request". No upload or conversion was run through the server.

**Closing run state (Task 15, branch maker-controls).** maker suite via heavy: 666 tests OK (10 skipped: no playwright,
freetype-py/uharfbuzz, numpy, `SVF_MAKER_REAL_*`); `tools/test_*.py` via heavy: 967 tests OK (17 skipped), `test_web_picker`
included; `make -C c check` via heavy: exit 0; `sh c/cross/test-check-features.sh`: OK; `maker/test/smoke_dom.py`: exit 0
under google-chrome; `git diff 01a943f -- c/src c/include`: empty.

### 7.7. Gap list (priority order) and the card each belongs to

1. **t_9acea7ab** - DONE (Tasks 6-8): the page draws produced faces with the WASM renderer; `GET .../face/<step>.svf`;
   `svfline` PNG is only the test oracle.
2. **t_9acea7ab** - DONE (Tasks 1, 7): the exports `svfw_metrics`, `svfw_glyph`, `svfw_pieces`, `svfw_cmap_cp`,
   `svfw_line_box`; the ascent and dy overrides are done by the page's compositor (no hook in `c/src`).
3. **t_9acea7ab** - DONE (Tasks 4, 5, 9, 10, 11): ascent keys per tool, `--fit-cell`, `--width`, `--latin`, the
   `svfdy.py` step with a dy table, the mkfont `--report` and cut counts per step, the clipping probe and panel,
   `--aa-refine`, `--binarize`, `clean`, the seven named ranges.
4. **t_9acea7ab** - DONE (Tasks 3, 12, 14): the `mask fit` route (`--mask-font`, `--pylib`) and the `vector fit` route
   (`jamovec.py master` without `--components`); the identity check runs `maker/recog_score.py` when `SVF_RECOG_DIR`
   names a recogniser (none is in this repository; only a stub ran). **Not verified:** no mask-fit job has run (no freetype-py/uharfbuzz on this host); the vector fit ran on a synthetic fixture (1.1 s) and its master on NanumGothic took 172 s under heavy. Source previews and the probe read the
   prepared font (Task 13).
5. **t_f3ef3189** - input kinds: done on branch maker-inputs (see section 1: VF instance, TTC faces, Mac TTF and containers,
   KSC/johab PCF, `johab844.py`, 12x24 `--eng`, `--from-svf` after `bdfface`, strike sizes). What remains of it: source and
   instance previews (t_9acea7ab), local-only mode and Mac `fbit` (t_cbd14d61), Electron, packaging, the jamo recogniser.
6. **t_cbd14d61** - DONE (Tasks 1-15, branch maker-local): local-only mode with path-based sources, Mac `fbit` (both
   generations) and the HWP lines only there; outputs only in the chosen folder; 127.0.0.1 proven by test. Closing
   evidence and the open items are in section 8.
7. **t_f04f1355** - Electron: port 0 + stdout handshake, per-launch token, load over http (not file://), userData as
   data root, native dialogs passing paths to the local mode, sidecar stops with the window.
8. **t_e64a56a7** - packaging: replace `[sys.executable, "-P", tool]` (routes.py:20) with a sidecar tool entry
   point; ship `tools/`, the `svf/` subset and `web/mkindex.py`; repo head as a build id; Pillow/FreeType/fontTools in
   the bundle.
9. **t_bbceabe9 / t_e073891a / t_a1cf496b** - T16 landed (t_e073891a, after t_df773bf5, which made the maker's mkfont
   faces byte-identical to the shipped faces they reproduce: the route ends with `svf2to3.py --profile default`, and
   `PresetAcceptanceTest` pins it byte for byte); T15's unit/README and the tailnet clause of t_a1cf496b should be re-scoped to the desktop direction.

### 7.8. Local mode: closing evidence, the shell contract and what was not verified (card t_cbd14d61)

**The card's closing measurement, mapped to tests** (all synthetic; no proprietary byte is in the repository):

| Closing measurement | Evidence |
|---|---|
| Synthetic Mac/HWP-like files convert through local mode | `MacEndToEndTest` (test_plan_inputs.py: 7.1 direct, derived, bdf + mkfont, wrapped, JM, gz, companion failure cascade, 1.0 end to end); `test_ascii_pft_from_another_folder` (detection) and the DOS raw job of `LocalRunTest` |
| Network off, 127.0.0.1 only | `LocalBindTest` (token, loopback-only bind, `main()` refusals); `NoNetworkTest.test_static_no_network_imports`, `test_network_off_in_process`, `test_network_off_namespace` (skips where `unshare -rn` is refused) |
| README states no proprietary font is distributed | `test_readme_and_notice_wording` (test_server.py) |
| Nothing is written outside the chosen output folder | `LocalSweepTest.test_no_write_outside_output`, `WriteTreeTest` (descriptor-relative writes, linked or swapped folders, replaced or removed output folder) |
| Inputs never copied into the data directory | `LocalJobTest.test_no_upload_copy`, `LocalSweepTest.test_final_no_upload_copy`, `LocalPrivacyTest` (no input byte or exception message in any persistent artifact) |

**What the Electron shell (card t_f04f1355) must do with this server**
- Start `python3 -P maker/server.py` with `SVF_MAKER_TOKEN` (32 lower-case hex characters, new each launch),
  `SVF_MAKER_BIND=127.0.0.1:0` (a non-loopback bind is refused, exit 2), `SVF_MAKER_DATA` under `userData`, optionally
  `SVF_MAKER_ROOTS` (a colon-separated allow-list for sources and the output folder). Read the port from the stdout
  line `svf-maker listening on 127.0.0.1:<port>`.
- Load the page from `http://127.0.0.1:<port>/` (never `file://`: the `Host`/`Origin` checks refuse it) and add
  `X-Maker-Token: <token>` to every request to `/api/` (exactly one header; `/` and `/static/*` need none but must carry
  a `Host` naming the server). The page and the token never meet: the shell adds the header, the page never sends it.
- Expose `window.svfMaker` (preload, `contextIsolation`-safe) with `pickFiles()` and `pickFolder()` (each resolves to an
  array of absolute paths, `[]`/`null` for a cancelled dialog), `pickOutputDir()` (a path string or `null`) and
  `openOutputFolder()` (called with no argument; the shell opens the job's output folder itself). With the bridge the page
  hides its typed-path fields; without it the page takes typed paths.
- Stop the server with SIGTERM (or SIGINT): the running job is cancelled, its tool processes killed, every files
  directory swept. Do not SIGKILL it if it can be avoided: a killed run leaves `.svf-maker-<id>/` until the next start
  (the start-up sweep removes it, and a pending-sweeps record keeps a failed removal).
- The page asks once per session for the acknowledgement that converting a font is the user's responsibility; the shell
  need not.

**Not verified** (no way to run it on the host that built this; each is stated where it matters in the code and tests):
the `unshare -rn` run (refused on the host; the static import scan and the in-process socket guard are the gate, and
the guard cannot see tool subprocesses nor the user's own `recog.py` named by `SVF_RECOG_DIR`); real Apple HangulTalk
7.1.2 and 1.0 files, real HWP `.PFT` files and a real 7.1.2 HTBL (the `SVF_MAKER_REAL_*` tests skip); macOS named
resource forks on a Mac; Electron, its preload, `contextIsolation`, native dialogs and `shell.showItemInFolder` (a fake
`window.svfMaker` stands in); FAT, exFAT and SMB/NAS mounts (the no-hard-link fallback and a refused `chmod` are
exercised by mocks); a real disk-full condition (mocked); a case-insensitive filesystem; an inode overlap spelled any way
but a symlinked parent; sync clients reading `.svf-maker-<id>/`; and `sessionStorage` persistence across a real
Electron relaunch.

**Bounded lifecycle (t_d1aba4b8).** This replaces the earlier "accepted trade-off (lifecycle lock)" and "known limits of
the cleanup". What is bounded now, and what is not.

- **Per section.** Every lifecycle-lock section of a request or of the idle sweeper (`ensure_files_dir`'s calls, the
  stats and the rename of `_rename_away`, the pending record a local `delete` writes, the commit check of a run) has one
  `Deadline` of `LOCKED_IO_S` (5 s) for all its calls together, not per call. A job-lock wait taken under the lifecycle
  lock and the I/O that follows it each get `LOCKED_IO_S`; a preview lock is only try-locked (`PREVIEW_TRY_S`). A second
  request on the same hung path shares the call already in flight, inside its own section's bound.
- **Exceptions.** Start-up cleanup uses `STARTUP_CLEANUP_S` (30 s) and stop uses `STOP_SWEEP_TOTAL_S` (8 s) as their one
  deadline for every wait (lifecycle lock, preview locks, stats, renames, removals, pending records); they are not capped
  at `LOCKED_IO_S`. A pass overruns its deadline by at most a few pending floors (about 2 s: the records of one pass, then the flush), inside the
  margins of `desktop/lib/budget.js`. The data root (`job.json`, `Store.list`, `log.md`) is assumed to be a local disk
  and is not bounded.
- **A failed ensure.** `ensure_files_dir` that fails after it started to make the directory clears `files_id` in
  `job.json` and records the path pending (`making`), within its own `LOCKED_IO_S`. A failing call can therefore hold the
  lifecycle lock for about 2 x `LOCKED_IO_S` (the I/O budget, then that record) plus the job-lock wait.
- **Accepted limits of the preview locks.** The preview locks of a deleted job that are held at that moment stay in
  `_PREVIEW_LOCKS` (a few small objects, never growing with use; dropped by a later call once free), so a sweep that
  comes after the delete still finds them held. `_drop_preview_locks` checks `locked()` and removes under one guard, but a
  holder may take a lock just after; every holder re-checks under the lifecycle lock that the job still exists before it
  uses the directory.
- **The fence.** A rename that is abandoned (timed out) stays registered as in flight and keeps its path fenced:
  `ensure_files_dir` refuses to make a new generation at that name, and the sweeps record it as pending, so a late
  rename can only move the generation it was issued for. Read-only calls (stat, listdir) share the one in flight.
  **Accepted limit:** a rename or mkdir that never returns (a dead hard mount) keeps that one job's files directory
  fenced until the process restarts: its previews answer 404 with "the files directory is still being moved or made on
  a slow or hung volume". Nothing else is held.
- **The pending record.** Every read and write of `pending-sweeps.json` goes through one writer thread; a caller waits
  until its deadline, but at least `PENDING_FLOOR_S` (0.5 s) when the writer is idle, and no floor while an earlier
  operation is unfinished. An operation not waited for still runs later, in order. Stop and start-up flush the writer
  before they return. `delete` of a local job saves its cleanup record before it removes the metadata; when the record
  cannot be saved the job stays and DELETE answers 409 busy.
- **A local `POST run` has three sections.** Prepare (short, under the lifecycle lock: checks, the files directory, the
  preview try-locks, the `preparing` marker), read and plan (no store lock: input stats, licence hashing, planning,
  range copies), commit (under the lifecycle lock: files directory still current, then the state and a fingerprint of the
  job re-checked inside the job lock). A hung input volume therefore no longer delays creates, activations or sweeps of
  other jobs.
- **Lock order restored.** lifecycle lock -> job lock -> preview locks -> pending lock, everywhere. `PUT settings`
  saves under the job lock and clears the changed fonts' previews afterwards, outside it; `_preview_dir` makes the
  directory before it takes the preview lock.
- **Client-visible changes (accepted).** 409 `"job X is busy; try again"` when a job lock or the cleanup record is not
  available in time (DELETE, create takeover, run activation, ensure); 409 `"a run of job X is being prepared"` (a preview adds
  "; try again"); 409 `"the job changed while the run was being prepared: run again"`; 409 `"job X is busy: a
  preview is being made; try again"`
  from `POST run` when a bake holds a preview lock longer than `LOCKED_IO_S`; DELETE may answer 409 busy when its cleanup
  record cannot be saved (the job stays; a retry works once the writer recovers); a create takeover that fails with a
  busy holder answers 409 busy and leaves the holder (swept when idle); a bake that lands between saving settings and
  clearing previews is dropped and redrawn (the W2 window, narrowed).
  The server tags each retryable 409 with `"busy": "lock" | "preparing" | "preview"` (one helper, `_busy`) and the changed
  run with `"stale": true`; the texts are unchanged. The page decides from those fields only: it repeats the one request
  that got a busy answer, after 0.5, 1 and 2 s and not past 15 s since the first send, then leaves the message with a
  "Try again" button that sends the identical request once more. "The previous run is finishing" is tagged and
  retried like the others. Never repeated: a network error (no answer, outcome unknown), an untagged 409, and a `POST
  run` answered "being prepared" (another run is being made: the page shows the button and follows the other run
  instead, reading the job once a second until it leaves `detected`, for at most 15 s). The `OutputGone` 409 ("the
  files directory is still being moved or made ...; try again later") is deliberately untagged: a hung rename or mkdir
  keeps the directory fenced until the process restarts, so a bounded retry cannot help. For the JSON calls a repeat
  never outlives the user's next action (a notice epoch cancels a sleeping retry, a late answer, and the late terminal
  error of a superseded call, which is dropped without a notice); the silent preview GETs belong to no action and run
  to their bound. A "stale" answer
  reloads the job so the changed settings show. The preview GETs (`fetchBusy`, the source `<img>` fallback) retry the
  same way, silently, and show today's failure when the bound is used up. The create path's own busy answers
  (`_job_create`: ensure or cleanup busy after a job was made) stay untagged and unretried.
  What a busy answer leaves behind: nothing is submitted twice, but some busy answers come after the request changed
  state, and a repeat sees that state: `DELETE` has moved the files directory away before the cleanup record fails (the
  job stays, the repeat finishes the delete); `POST detect` has appended the detection-error notes to `log.md` (a repeat
  appends them again: duplicate log lines, nothing else); `PUT sources` / `POST detect` / a takeover create may have
  deleted an idle competing job (allowed anyway; a repeat finds the folder free). A create whose ensure / cleanup was
  busy leaves the job it made (an orphan, accepted).
- **Not bounded.** The data root; a never-returning rename or mkdir (above); the volume's own recovery (a hung call keeps
  its daemon thread until it returns).

Evidence (tests in `maker/test/test_local_bounds.py` unless named):

| Bound | Tests |
|---|---|
| fence, shared reads, pending writer | `test_rename_bounded_abandons_a_hung_rename_and_fences_the_path`, `test_a_read_only_call_waits_for_the_one_in_flight`, `test_pending_op_returns_by_the_deadline_while_the_pending_lock_is_held`, `test_pending_op_returns_by_the_deadline_while_fsync_hangs`, `test_pending_op_with_an_expired_deadline_still_lands_on_a_healthy_disk`, `test_records_after_a_stalled_one_do_not_wait_the_floor`, `test_the_pending_writer_exits_when_idle_and_restarts` |
| stop and sweeps | `test_stop_returns_by_the_deadline_although_a_rename_hangs`, `test_an_abandoned_rename_never_moves_a_later_generation`, `test_stop_returns_by_the_deadline_while_fsync_hangs`, `test_stop_lands_its_pending_records_before_returning`, `test_an_idle_sweep_does_not_wait_beyond_its_deadline_for_the_lifecycle_lock`, `test_a_retry_starts_no_filesystem_call_after_its_deadline` |
| delete records before it forgets | `test_a_delete_whose_cleanup_record_cannot_be_saved_keeps_the_job`, `test_the_only_job_of_a_folder_leaves_a_findable_tombstone_when_deleted`, `test_a_failed_takeover_that_cannot_record_answers_409_busy_and_keeps_the_job` |
| start-up | `test_startup_returns_by_the_deadline_although_a_rename_hangs`, `test_startup_with_several_hung_tombstones_returns_by_the_single_deadline`, `test_startup_returns_by_the_deadline_although_listdir_hangs`, `test_startup_with_hung_tombstones_and_a_stalled_writer_returns_by_the_deadline`, `test_an_orphan_tombstone_is_swept_at_start_up` |
| locked I/O, lock order | `test_a_create_is_not_held_by_a_hung_output_stat_in_ensure`, `test_a_create_is_not_held_by_a_hung_mkdir`, `test_a_lifecycle_holder_does_not_wait_for_a_held_job_lock`, `test_a_preview_and_a_settings_change_of_one_font_do_not_deadlock`, `test_a_settings_put_never_waits_for_a_preview_lock_under_the_job_lock`, `test_after_a_settings_put_returns_the_old_preview_is_never_served` |
| run prepare and commit | `test_a_create_is_not_held_by_a_run_reading_a_hung_input`, `test_a_create_is_not_held_by_a_run_hashing_a_hung_licence`, `test_a_create_is_not_held_by_a_run_planning_on_a_hung_volume`, `test_run_preparation_holds_no_lifecycle_lock`, `test_a_run_whose_job_changed_while_preparing_is_refused`, `test_a_second_run_during_preparation_is_refused`, `test_a_run_waits_a_bounded_time_for_a_preview_lock` |

### 7.9. Desktop app: closing evidence (cards t_f04f1355 shell, t_e64a56a7 packaging)

| Closing measurement | Evidence |
|---|---|
| The shell opens the app on Linux, picks files and folders through the bridge, converts a sample into an output folder and quits cleanly with no orphan | `desktop/test/e2e.js` (`bridge`, `flow`, `open-folder`, guards, restart, privacy; dev and packaged passes, 30 checks) and `desktop/test/lifecycle.test.js` (close, SIGTERM, SIGKILL of the shell, second instance); the release check's `smoke` |
| A frozen sidecar converts the OFL sample set byte-identically to source mode in a clean environment without python on PATH | `maker/test/test_frozen.py` (26 tests, `FrozenByteEqualTest`, `test_frozen_jobs_match_source`, `test_frozen_notes_equal_source` under an empty PATH and `env -i`), again on the extracted AppImage with no skip (`release-check.sh` `frozen`) |
| An AppImage builds with a local script and runs | `desktop/build/build-appimage.sh`; the extracted `AppRun` smoke (no FUSE on the host) |
| THIRD-PARTY generation | `desktop/test/third-party.test.js` (12 tests) and the `licences` check over the extraction |
| Windows and macOS steps documented as UNVERIFIED | `docs/maker-desktop.md` |

Orphan and lifecycle rules (`maker/toolreg.py`, `--exit-with-parent`, `instance.lock`) are tested in `test_toolreg.py`,
`test_server_signals.py` and `test_frozen.py`. Not verified: see `docs/maker-desktop.md`.

---

Up: [Maker capability audit](../maker-audit.md) · Previous: [Inputs, controls, preview and sidecar](capability-records.md)
