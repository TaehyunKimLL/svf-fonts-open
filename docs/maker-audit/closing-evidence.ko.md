[English](closing-evidence.md) | **한국어**

# SVF maker 점검 기록: 계획, 격차와 마감 근거

상위: [SVF maker 기능 점검](../maker-audit.ko.md) · 이전: [입력, 제어, 미리보기와 사이드카](capability-records.ko.md)

[7절](capability-records.ko.md#7-기록--records)에서 이어지는 시점별 기록이다. 현재 동작은 [1–5절](../maker-audit.ko.md)에 정리되어 있다.

### 7.5. 웹 UI v1 계획과 열린 카드

계획 `docs/superpowers/plans/2026-10-21-svf-maker.md`(16개 작업). 체크박스는 모두 비어 있고(`- [ ]` 82개, `- [x]` 0개)
"Implemented" 노트도 없다; 아래 상태는 파일과 `docs/STATUS.md:29, 120`에서 얻었다
("대부분 done, systemd unit·문서·end-to-end 시험과 web UI v1 남음"; 10-23에 837f525로 병합, LIST 지원은 10-28에 0d73568; 두 커밋 모두 이 선별된 이력에는 없다).

| 계획 작업 | 이 트리에서의 상태 |
|---|---|
| 1-13 (cmap_has, 픽스처, detect, scan, presets/routes, naming, settings, quality, zip, previews, archive, jobs, server) | 완료: 모듈과 테스트가 있다; 테스트 통과(아래) |
| 14 페이지 | 완료: `maker/static/index.html`, `maker.js`(1,327줄), `style.css`; 계획이 나열한 id가 모두 있다(`files`, `folder`, `upload`, `state`, `notice`, `fonts`, `settings`, `advanced`, `save`, `run`, `cancel`, `download`, `steps`, `jobs`, `position`) |
| 15 systemd unit, README, `.gitignore`, docs 줄 | **재조정됨(t_bbceabe9, 2026-11-09)**: 서버 배포가 없으므로 `maker/svf-maker.service`는 없다; `maker/README.md`가 있다(실행, 토큰, 로컬 모드, 데스크톱 앱, 테스트); `docs/tools.md` 포인터가 반영되었다 |
| 16 end-to-end, 프리셋 인수, 느린 fit, UI smoke | **완료(t_e073891a)**: `maker/test/test_e2e.py`(upload와 로컬 모드의 혼합 폴더, facecheck, 병합된 `mkindex --check`, 그리기; `dos-u-2bpp`가 GBATB17과 바이트 동일; 느린 fit은 `SVF_MAKER_SLOW=1` 뒤에), `maker/test/test_ui_smoke.py`; `smoke.mjs`/playwright는 `pagedrive.mjs --files`로 대체되었다 |

카드: t_a1cf496b(web UI v1 목표)는 2026-11-09에 재조정되었다: tailnet 서비스 없음; maker를 로컬(데스크톱 앱, 또는 loopback의 `maker/server.py`)에서 실행해
TTF+BDF+PCF+DOS Johab 테스트 폴더를 `facecheck.py`를 통과하는 페이스로 변환하고, T16이 통과하며, 리뷰를 마치면 닫힌다. T15(t_bbceabe9)는 재조정되어 닫혔다; T16(t_e073891a)은 위 16행이다.

### 7.6. 실행 상태 (2026-11-03, 이 worktree)

- `~/.local/bin/heavy python3 -m unittest discover -s maker/test -p 'test_*.py'`: **Ran 431 tests in 77.3 s, OK**
  (tools/jamoset.py:1808에서 ResourceWarning 하나, 테스트에서 닫히지 않은 파일).
- `tools/test_web_picker.py`(WASM 대 svfline 오라클): 44개 테스트 OK, 1개 건너뜀(TestPage, playwright-core 없음).
- 서버: `SVF_MAKER_REPO=<worktree> SVF_MAKER_DATA=<tmp> SVF_MAKER_BIND=127.0.0.1:18766 python3 -P maker/server.py`가
  "svf-maker listening on 127.0.0.1:18766"을 출력했다; `GET /` 200, 4,910바이트, 제목 "SVF maker"; `GET /api/repo`
  200(폴더 `dos`, `jamo-extra`); `POST /api/jobs` 200 `{"id": ...}`; `Origin:
  http://evil.example`를 붙인 같은 POST는 403 "cross-origin request". 서버를 통한 업로드나 변환은 실행하지 않았다.

**마감 실행 상태(Task 15, maker-controls 브랜치).** heavy를 통한 maker 스위트: 666개 테스트 OK(10개 건너뜀: playwright, freetype-py/uharfbuzz, numpy, `SVF_MAKER_REAL_*` 없음); heavy를 통한 `tools/test_*.py`: 967개 테스트 OK(17개 건너뜀), `test_web_picker` 포함;
heavy를 통한 `make -C c check`: exit 0; `sh c/cross/test-check-features.sh`: OK; google-chrome에서 `maker/test/smoke_dom.py`: exit 0;
`git diff 01a943f -- c/src c/include`: 비어 있음.

### 7.7. 격차 목록(우선순위 순)과 각각이 속한 카드

1. **t_9acea7ab** - 완료(Tasks 6-8): 페이지가 생성된 페이스를 WASM 렌더러로 그린다; `GET .../face/<step>.svf`;
   `svfline` PNG는 테스트 오라클일 뿐이다.
2. **t_9acea7ab** - 완료(Tasks 1, 7): export `svfw_metrics`, `svfw_glyph`, `svfw_pieces`, `svfw_cmap_cp`,
   `svfw_line_box`; ascent와 dy 재정의는 페이지의 컴포지터가 처리한다(`c/src`에 훅 없음).
3. **t_9acea7ab** - 완료(Tasks 4, 5, 9, 10, 11): 도구별 ascent 키, `--fit-cell`, `--width`, `--latin`,
   dy 표를 가진 `svfdy.py` 단계, mkfont `--report`와 단계별 잘림 횟수, 클리핑 프로브와 패널,
   `--aa-refine`, `--binarize`, `clean`, 일곱 개의 이름 있는 범위.
4. **t_9acea7ab** - 완료(Tasks 3, 12, 14): `mask fit` 경로(`--mask-font`, `--pylib`)와 `vector fit` 경로
   (`--components` 없는 `jamovec.py master`); 정체성 검사는 `SVF_RECOG_DIR`가 인식기를 가리킬 때
   `maker/recog_score.py`를 실행한다(이 저장소에는 없다; 스텁만 실행되었다). **Not verified:** mask-fit 작업은 실행된 적이 없다(이 호스트에 freetype-py/uharfbuzz 없음); vector fit은 합성 픽스처에서 실행되었고(1.1 s) NanumGothic의 master는 heavy에서 172 s가 걸렸다. 원본 미리보기와 프로브는
   준비된 폰트를 읽는다(Task 13).
5. **t_f3ef3189** - 입력 종류: maker-inputs 브랜치에서 완료(1절 참조: VF 인스턴스, TTC 페이스, Mac TTF와 컨테이너,
   KSC/johab PCF, `johab844.py`, 12x24 `--eng`, `bdfface` 뒤의 `--from-svf`, 스트라이크 크기). 남은 것: 원본 및
   인스턴스 미리보기(t_9acea7ab), local 전용 모드와 Mac `fbit`(t_cbd14d61), Electron, 패키징, 자모 인식기.
6. **t_cbd14d61** - 완료(Tasks 1-15, maker-local 브랜치): 경로 기반 원본을 쓰는 local 전용 모드, Mac `fbit`(두 세대 모두)와 HWP 줄은 그곳에만;
   출력은 선택한 폴더에만; 127.0.0.1은 테스트로 증명됨. 마감 근거와 열린 항목은 8절에 있다.
7. **t_f04f1355** - Electron: 포트 0 + stdout 핸드셰이크, 실행마다 토큰, http로 로드(file:// 아님), userData를
   데이터 루트로, 경로를 로컬 모드에 넘기는 네이티브 대화상자, 창과 함께 멈추는 사이드카.
8. **t_e64a56a7** - 패키징: `[sys.executable, "-P", tool]`(routes.py:20)을 사이드카 도구 진입점으로 대체;
   `tools/`, `svf/` 부분집합, `web/mkindex.py`를 싣는다; repo head를 빌드 id로; Pillow/FreeType/fontTools를
   번들에 포함.
9. **t_bbceabe9 / t_e073891a / t_a1cf496b** - T16 반영됨(t_e073891a, t_df773bf5 이후: maker의 mkfont
   페이스를 그것이 재현하는 배포 페이스와 바이트 단위로 동일하게 만들었다: 경로가 `svf2to3.py --profile default`로 끝나며
   `PresetAcceptanceTest`가 바이트 단위로 고정한다); T15의 unit/README와 t_a1cf496b의 tailnet 조항은 데스크톱 방향으로 재조정해야 한다.

### 7.8. 로컬 모드: 마감 근거, 셸 계약, 검증하지 못한 것(카드 t_cbd14d61)

**카드의 마감 측정과 테스트의 대응**(모두 합성; 저장소에 독점 바이트는 없다):

| 마감 측정 | 근거 |
|---|---|
| 합성 Mac/HWP 유사 파일이 로컬 모드로 변환된다 | `MacEndToEndTest`(test_plan_inputs.py: 7.1 direct, derived, bdf + mkfont, wrapped, JM, gz, 동반 파일 실패 연쇄, 1.0 end to end); `test_ascii_pft_from_another_folder`(감지)와 `LocalRunTest`의 DOS raw 작업 |
| 네트워크 꺼짐, 127.0.0.1만 | `LocalBindTest`(토큰, loopback 전용 bind, `main()` 거부); `NoNetworkTest.test_static_no_network_imports`, `test_network_off_in_process`, `test_network_off_namespace`(`unshare -rn`이 거부되는 곳에서는 건너뜀) |
| README가 독점 폰트를 배포하지 않음을 밝힌다 | `test_readme_and_notice_wording` (test_server.py) |
| 선택한 출력 폴더 밖에는 아무것도 쓰이지 않는다 | `LocalSweepTest.test_no_write_outside_output`, `WriteTreeTest`(디스크립터 상대 쓰기, 링크되거나 바뀐 폴더, 교체되거나 제거된 출력 폴더) |
| 입력이 데이터 디렉터리로 복사되지 않는다 | `LocalJobTest.test_no_upload_copy`, `LocalSweepTest.test_final_no_upload_copy`, `LocalPrivacyTest`(어떤 영속 산출물에도 입력 바이트나 예외 메시지가 없다) |

**Electron 셸(카드 t_f04f1355)이 이 서버에 대해 해야 할 일**
- `SVF_MAKER_TOKEN`(소문자 16진수 32자, 실행마다 새로 만듦), `SVF_MAKER_BIND=127.0.0.1:0`(loopback이 아닌 bind는 거부되며 exit 2), `userData` 아래의 `SVF_MAKER_DATA`, 선택적으로
  `SVF_MAKER_ROOTS`(원본과 출력 폴더를 위한 콜론으로 구분된 허용 목록)를 주고 `python3 -P maker/server.py`를 시작한다. 포트는 stdout
  줄 `svf-maker listening on 127.0.0.1:<port>`에서 읽는다.
- 페이지는 `http://127.0.0.1:<port>/`에서 로드하고(`file://`은 절대 안 됨: `Host`/`Origin` 검사가 거부한다) `/api/`로 가는 모든 요청에
  `X-Maker-Token: <token>`을 추가한다(헤더는 정확히 하나; `/`와 `/static/*`에는 필요 없지만 서버를 가리키는
  `Host`를 실어야 한다). 페이지와 토큰은 만나지 않는다: 헤더는 셸이 붙이고 페이지는 보내지 않는다.
- `window.svfMaker`를 노출한다(preload, `contextIsolation`에 안전하게): `pickFiles()`와 `pickFolder()`(각각 절대 경로 배열로 resolve되며, 취소된 대화상자는 `[]`/`null`),
  `pickOutputDir()`(경로 문자열 또는 `null`), `openOutputFolder()`(인자 없이 호출; 셸이 작업의 출력 폴더를 직접 연다). 브리지가 있으면 페이지는
  경로 직접 입력 필드를 숨기고, 없으면 직접 입력한 경로를 받는다.
- 서버는 SIGTERM(또는 SIGINT)으로 멈춘다: 실행 중인 작업은 취소되고, 도구 프로세스는 종료되며, 모든 files
  디렉터리가 정리된다. 가능하면 SIGKILL을 쓰지 않는다: 강제 종료된 실행은 다음 시작 때까지 `.svf-maker-<id>/`를 남긴다
  (시작 시 정리가 이를 제거하며, 보류 정리 기록이 실패한 제거를 보존한다).
- 페이지는 세션마다 한 번, 폰트 변환은 사용자의 책임이라는 확인을 요청한다; 셸은 그럴 필요가 없다.

**Not verified**(이것을 빌드한 호스트에서는 실행할 수 없었다; 각각 코드와 테스트의 해당 위치에 명시되어 있다):
`unshare -rn` 실행(호스트에서 거부됨; 정적 import 검사와 프로세스 내 소켓 가드가 관문이며,
가드는 도구 서브프로세스도, `SVF_RECOG_DIR`가 가리키는 사용자 자신의 `recog.py`도 볼 수 없다); 실제 Apple HangulTalk
7.1.2 및 1.0 파일, 실제 HWP `.PFT` 파일, 실제 7.1.2 HTBL(`SVF_MAKER_REAL_*` 테스트는 건너뜀); Mac의 macOS 이름 있는
resource fork; Electron, 그 preload, `contextIsolation`, 네이티브 대화상자, `shell.showItemInFolder`(가짜
`window.svfMaker`가 대신한다); FAT, exFAT, SMB/NAS 마운트(하드 링크 없음 대체와 거부된 `chmod`는
목으로 테스트한다); 실제 디스크 가득 참 상황(목); 대소문자를 구분하지 않는 파일 시스템; 심볼릭 링크된 부모 외의 방식으로 표기된
inode 겹침; `.svf-maker-<id>/`를 읽는 동기화 클라이언트; 실제
Electron 재실행에 걸친 `sessionStorage` 유지.

**제한된 수명 주기(t_d1aba4b8).** 이는 앞선 "accepted trade-off (lifecycle lock)"와 "known limits of
the cleanup"을 대체한다. 이제 무엇이 제한되고 무엇이 제한되지 않는지를 적는다.

- **구간별.** 요청 또는 유휴 스위퍼의 모든 lifecycle-lock 구간(`ensure_files_dir`의 호출들,
  `_rename_away`의 stat과 rename, local `delete`가 쓰는 보류 기록, 실행의 commit 검사)은 모든 호출을 합쳐
  `LOCKED_IO_S`(5 s)의 `Deadline` 하나를 가진다(호출마다가 아니다). lifecycle lock 아래에서 취한 작업 락 대기와 그 뒤의 I/O는 각각 `LOCKED_IO_S`를 받는다; 미리보기 락은
  try-lock만 한다(`PREVIEW_TRY_S`). 같은 멈춘 경로에 대한 두 번째 요청은 이미 진행 중인 호출을 공유하며, 자기 구간의 한도 안에서 그렇게 한다.
- **예외.** 시작 시 정리는 `STARTUP_CLEANUP_S`(30 s)를, 정지는 `STOP_SWEEP_TOTAL_S`(8 s)를 모든 대기(lifecycle lock, 미리보기 락, stat, rename, 제거, 보류 기록)의 하나뿐인 데드라인으로 쓴다; 이들은 `LOCKED_IO_S`로 제한되지 않는다. 한 번의 패스는 데드라인을 기껏 보류 하한 몇 개
  (약 2 s: 한 패스의 기록들, 그다음 flush)만큼 넘기며, 이는 `desktop/lib/budget.js`의 여유 안에 있다. 데이터 루트(`job.json`, `Store.list`, `log.md`)는
  로컬 디스크로 가정하며 제한되지 않는다.
- **실패한 ensure.** 디렉터리를 만들기 시작한 뒤 실패한 `ensure_files_dir`은 `job.json`의 `files_id`를 지우고 경로를
  보류(`making`)로 기록하며, 이는 자신의 `LOCKED_IO_S` 안에서 이루어진다. 따라서 실패하는 호출은 lifecycle lock을 약 2 x `LOCKED_IO_S`(I/O 예산, 그다음 그 기록)에
  작업 락 대기를 더한 시간 동안 쥘 수 있다.
- **미리보기 락의 허용된 한계.** 삭제된 작업의 미리보기 락 중 그 순간 잡혀 있는 것은
  `_PREVIEW_LOCKS`에 남는다(작은 객체 몇 개이며, 사용에 따라 늘지 않고, 풀린 뒤 이후 호출이 버린다). 따라서 삭제 뒤에 오는 스윕도
  여전히 잡힌 상태로 찾는다. `_drop_preview_locks`는 `locked()`를 확인하고 하나의 가드 아래에서 제거하지만, 보유자가 그 직후 락을 잡을 수 있다;
  모든 보유자는 디렉터리를 쓰기 전에 lifecycle lock 아래에서 작업이 아직 존재하는지 다시 확인한다.
- **펜스.** 포기된(시간 초과된) rename은 진행 중으로 등록된 채 남아 그 경로를 펜스로 막는다:
  `ensure_files_dir`은 그 이름의 새 세대를 만들기를 거부하고, 스윕은 그것을 보류로 기록하므로, 늦은
  rename은 자신이 발행된 세대만 옮길 수 있다. 읽기 전용 호출(stat, listdir)은 진행 중인 하나를 공유한다.
  **허용된 한계:** 돌아오지 않는 rename 또는 mkdir(죽은 hard mount)은 프로세스가 재시작할 때까지 그 작업 하나의 files 디렉터리를
  펜스로 막아 둔다: 그 미리보기는 "the files directory is still being moved or made on
  a slow or hung volume"와 함께 404로 답한다. 다른 것은 막히지 않는다.
- **보류 기록.** `pending-sweeps.json`의 모든 읽기와 쓰기는 하나의 쓰기 스레드를 거친다; 호출자는
  데드라인까지 기다리되, 쓰기 스레드가 유휴일 때는 최소 `PENDING_FLOOR_S`(0.5 s)를 기다리고, 앞선
  작업이 끝나지 않았으면 하한이 없다. 기다리지 않은 작업도 나중에 순서대로 실행된다. 정지와 시작 시 정리는 돌아가기 전에 쓰기 스레드를
  flush한다. local 작업의 `delete`는 메타데이터를 제거하기 전에 정리 기록을 저장한다; 기록을
  저장할 수 없으면 작업은 남고 DELETE는 409 busy로 답한다.
- **local `POST run`은 세 구간이다.** 준비(짧음, lifecycle lock 아래: 검사, files 디렉터리, 미리보기 try-lock, `preparing` 표시), 읽기와 계획(저장소 락 없음: 입력 stat, 라이선스 해싱, 계획,
  범위 복사), commit(lifecycle lock 아래: files 디렉터리가 여전히 현재인지 확인한 뒤, 상태와 작업의 지문을
  작업 락 안에서 다시 확인). 따라서 멈춘 입력 볼륨이 더 이상 다른 작업의 생성, 활성화, 스윕을 지연시키지 않는다.
- **락 순서 복원.** lifecycle lock -> job lock -> preview locks -> pending lock, 어디서나. `PUT settings`는
  작업 락 아래에서 저장하고 바뀐 폰트의 미리보기를 그 바깥에서 나중에 지운다; `_preview_dir`은
  미리보기 락을 잡기 전에 디렉터리를 만든다.
- **클라이언트에 보이는 변경(허용됨).** 작업 락 또는 정리 기록을 제때 얻지 못하면(DELETE, create takeover, run activation, ensure) 409 `"job X is busy; try again"`; 409 `"a run of job X is being prepared"`(미리보기는
  "; try again"을 덧붙인다); 409 `"the job changed while the run was being prepared: run again"`; bake가 `LOCKED_IO_S`보다 오래 미리보기 락을 쥐고 있을 때 `POST run`에서 409 `"job X is busy: a
  preview is being made; try again"`;
  정리 기록을 저장할 수 없으면 DELETE는 409 busy로 답할 수 있다(작업은 남고, 쓰기 스레드가 회복되면 재시도가 통한다); 바쁜 보유자 때문에 실패한 create takeover는
  409 busy로 답하고 보유자를 남긴다(유휴가 되면 스윕된다); 설정 저장과 미리보기 지우기 사이에 도착한 bake는 버려지고 다시 그려진다(W2 창, 좁아짐).
  서버는 재시도 가능한 409마다 `"busy": "lock" | "preparing" | "preview"`(도우미 하나, `_busy`)를, 바뀐
  실행에는 `"stale": true`를 붙인다; 문구는 바뀌지 않았다. 페이지는 그 필드만으로 결정한다: busy 답을 받은 그 요청 하나를
  0.5, 1, 2 s 뒤에, 첫 전송 이후 15 s를 넘기지 않는 범위에서 반복하고, 그다음 메시지를
  동일한 요청을 한 번 더 보내는 "Try again" 버튼과 함께 남긴다. "The previous run is finishing"도 태그되어
  다른 것들처럼 재시도된다. 절대 반복하지 않는 것: 네트워크 오류(응답 없음, 결과 불명), 태그 없는 409, 그리고 "being prepared"로 답한 `POST
  run`(다른 실행이 만들어지는 중이다: 페이지는 버튼을 보여 주고 대신 그 다른 실행을 따라가며, 작업이 `detected`를 벗어날 때까지 초당 한 번 작업을 읽되 최대 15 s). `OutputGone` 409("the
  files directory is still being moved or made ...; try again later")는 의도적으로 태그가 없다: 멈춘 rename 또는 mkdir은
  프로세스가 재시작할 때까지 디렉터리를 펜스로 막으므로 제한된 재시도는 도움이 되지 않는다. JSON 호출의 경우 반복은
  사용자의 다음 동작보다 오래 살지 않는다(알림 epoch가 잠든 재시도, 늦은 응답, 그리고 대체된 호출의 늦은 종결 오류를 취소하며, 마지막은 알림 없이 버려진다); 조용한 미리보기 GET은 어떤 동작에도 속하지 않으며
  자신의 한도까지 실행된다. "stale" 응답은
  작업을 다시 불러와 바뀐 설정이 보이게 한다. 미리보기 GET(`fetchBusy`, 원본 `<img>` 대체)도
  같은 방식으로 조용히 재시도하며, 한도를 다 쓰면 오늘의 실패를 보여 준다. create 경로 자체의 busy 답(`_job_create`: 작업이 만들어진 뒤의 ensure 또는 cleanup busy)은
  태그가 없고 재시도되지 않는다.
  busy 답이 남기는 것: 어떤 것도 두 번 제출되지 않지만, 일부 busy 답은 요청이 상태를 바꾼 뒤에 오며 반복은 그 상태를 본다: `DELETE`는 정리 기록이 실패하기 전에 files 디렉터리를 치워 두었다(작업은 남고, 반복이 삭제를 끝낸다);
  `POST detect`는 감지 오류 노트를 `log.md`에 덧붙였다(반복하면 다시 덧붙인다: 중복된 로그 줄, 그 외에는 없음);
  `PUT sources` / `POST detect` / create takeover는 유휴 상태의 경쟁 작업을 삭제했을 수 있다(어쨌든 허용됨; 반복하면 폴더가 비어 있다). ensure / cleanup이
  busy였던 create는 만들어 둔 작업을 남긴다(고아, 허용됨).
- **제한되지 않는 것.** 데이터 루트; 돌아오지 않는 rename 또는 mkdir(위); 볼륨 자체의 회복(멈춘 호출은
  돌아올 때까지 데몬 스레드를 유지한다).

근거(별도 언급이 없으면 `maker/test/test_local_bounds.py`의 테스트):

| 한도 | 테스트 |
|---|---|
| 펜스, 공유 읽기, 보류 쓰기 스레드 | `test_rename_bounded_abandons_a_hung_rename_and_fences_the_path`, `test_a_read_only_call_waits_for_the_one_in_flight`, `test_pending_op_returns_by_the_deadline_while_the_pending_lock_is_held`, `test_pending_op_returns_by_the_deadline_while_fsync_hangs`, `test_pending_op_with_an_expired_deadline_still_lands_on_a_healthy_disk`, `test_records_after_a_stalled_one_do_not_wait_the_floor`, `test_the_pending_writer_exits_when_idle_and_restarts` |
| 정지와 스윕 | `test_stop_returns_by_the_deadline_although_a_rename_hangs`, `test_an_abandoned_rename_never_moves_a_later_generation`, `test_stop_returns_by_the_deadline_while_fsync_hangs`, `test_stop_lands_its_pending_records_before_returning`, `test_an_idle_sweep_does_not_wait_beyond_its_deadline_for_the_lifecycle_lock`, `test_a_retry_starts_no_filesystem_call_after_its_deadline` |
| 잊기 전에 기록하는 delete | `test_a_delete_whose_cleanup_record_cannot_be_saved_keeps_the_job`, `test_the_only_job_of_a_folder_leaves_a_findable_tombstone_when_deleted`, `test_a_failed_takeover_that_cannot_record_answers_409_busy_and_keeps_the_job` |
| 시작 | `test_startup_returns_by_the_deadline_although_a_rename_hangs`, `test_startup_with_several_hung_tombstones_returns_by_the_single_deadline`, `test_startup_returns_by_the_deadline_although_listdir_hangs`, `test_startup_with_hung_tombstones_and_a_stalled_writer_returns_by_the_deadline`, `test_an_orphan_tombstone_is_swept_at_start_up` |
| 락 걸린 I/O, 락 순서 | `test_a_create_is_not_held_by_a_hung_output_stat_in_ensure`, `test_a_create_is_not_held_by_a_hung_mkdir`, `test_a_lifecycle_holder_does_not_wait_for_a_held_job_lock`, `test_a_preview_and_a_settings_change_of_one_font_do_not_deadlock`, `test_a_settings_put_never_waits_for_a_preview_lock_under_the_job_lock`, `test_after_a_settings_put_returns_the_old_preview_is_never_served` |
| 실행 준비와 commit | `test_a_create_is_not_held_by_a_run_reading_a_hung_input`, `test_a_create_is_not_held_by_a_run_hashing_a_hung_licence`, `test_a_create_is_not_held_by_a_run_planning_on_a_hung_volume`, `test_run_preparation_holds_no_lifecycle_lock`, `test_a_run_whose_job_changed_while_preparing_is_refused`, `test_a_second_run_during_preparation_is_refused`, `test_a_run_waits_a_bounded_time_for_a_preview_lock` |

### 7.9. 데스크톱 앱: 마감 근거(카드 t_f04f1355 셸, t_e64a56a7 패키징)

| 마감 측정 | 근거 |
|---|---|
| 셸이 Linux에서 앱을 열고, 브리지를 통해 파일과 폴더를 고르고, 샘플을 출력 폴더로 변환하고, 고아 프로세스 없이 깔끔하게 종료한다 | `desktop/test/e2e.js`(`bridge`, `flow`, `open-folder`, 가드, 재시작, privacy; dev와 패키지 패스, 30개 검사)와 `desktop/test/lifecycle.test.js`(close, SIGTERM, 셸의 SIGKILL, 두 번째 인스턴스); 릴리스 검사의 `smoke` |
| 동결된 사이드카가 python이 PATH에 없는 깨끗한 환경에서 OFL 샘플 세트를 source 모드와 바이트 단위로 동일하게 변환한다 | `maker/test/test_frozen.py`(26개 테스트, `FrozenByteEqualTest`, 빈 PATH와 `env -i` 아래의 `test_frozen_jobs_match_source`, `test_frozen_notes_equal_source`), 추출된 AppImage에서 건너뜀 없이 다시(`release-check.sh` `frozen`) |
| AppImage가 로컬 스크립트로 빌드되고 실행된다 | `desktop/build/build-appimage.sh`; 추출된 `AppRun` smoke(호스트에 FUSE 없음) |
| THIRD-PARTY 생성 | `desktop/test/third-party.test.js`(12개 테스트)와 추출본에 대한 `licences` 검사 |
| Windows와 macOS 단계는 UNVERIFIED로 문서화됨 | `docs/maker-desktop.md` |

고아 프로세스와 수명 주기 규칙(`maker/toolreg.py`, `--exit-with-parent`, `instance.lock`)은 `test_toolreg.py`,
`test_server_signals.py`, `test_frozen.py`에서 테스트한다. Not verified: `docs/maker-desktop.md`를 참조한다.

---

상위: [SVF maker 기능 점검](../maker-audit.ko.md) · 이전: [입력, 제어, 미리보기와 사이드카](capability-records.ko.md)
