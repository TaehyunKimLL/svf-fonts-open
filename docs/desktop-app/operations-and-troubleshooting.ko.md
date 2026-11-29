[English](operations-and-troubleshooting.md) | **한국어**

# 프라이버시, 파일 위치, 메시지, 복구와 한계

상위: [데스크톱 앱 목차](../desktop-app.ko.md) · 이전: [앱 사용법: 창, 입력, 경로와 출력](using-the-app.ko.md)

## 8. 프라이버시와 보안

- **로컬 통신.** 페이지는 루프백 HTTP로 사이드카와 통신한다. CSP는 연결을 페이지 자신의 origin으로 제한하고,
  셸은 원격 요청, 새 창, 다운로드, 권한 요청을 차단한다. 텔레메트리, 충돌 업로드, 업데이트 확인은 없다.
  선택적 인터프리터와 인식기 코드는 하위 프로세스로 실행되며, 이 제어가 하위 프로세스의 운영체제 수준 네트워크 격리를 제공하지는 않는다.
- **토큰.** 사이드카는 실행할 때마다 새 임의 토큰으로 시작한다. 셸이 이를 페이지의 `/api/` 요청에 `X-Maker-Token`으로
  덧붙이며, 페이지 자신은 토큰을 보지 못한다. 모든 요청은 이 서버의 `Host`도 실어야 한다. 서버는 loopback에만
  바인딩되며 그 밖의 것은 거부한다.
- **브리지.** 페이지는 네 함수가 있는 `window.svfMaker`를 받는다: `pickFiles()`, `pickFolder()`, `pickOutputDir()`,
  `openOutputFolder()`(그리고 읽기 전용 `platform`). 셸은 maker 자신의 origin의 프레임에만 응답한다. 경로는
  절대 경로이며, 취소된 대화상자는 빈 목록 또는 `null`을 반환한다.
- **파일.** 폰트는 제자리에서 읽히며 수정되지 않는다. 출력은 사용자가 고른 폴더 아래에만 쓰인다.
- **샌드박스.** 페이지는 context isolation을 사용하고 Node 통합을 끈다. 샌드박스된 preload를 요청하지만 시스템이 사용자
  네임스페이스를 거부하는 곳에서는 Chromium 자체의 프로세스 샌드박스가 **꺼진다**(AppImage는 SUID 헬퍼를 담을 수
  없다). 그 경우 렌더러는 loopback의 앱 자신의 페이지만 로드한다.
- **프로세스.** 각 도구는 자신의 세션에서 실행되고 `tools.pids`에 기록된다. 정상 종료 때 도구를 중지한다.
  충돌하면 프로세스가 남을 수 있으며, 다음 시작 때 레지스트리를 확인해 식별 가능한 잔여 프로세스를 정리한다. Windows에서는 각 도구가 자기 Job Object 안에서
  실행된다: 사이드카가 어떻게 끝나든 Windows가 그 도구들도 함께 끝낸다.
- **Windows.** 위의 규칙은 그곳에서도 Windows의 형태로 적용된다(maker-desktop.ko.md, "Windows에서 다른 것"): 정션이나 마운트 지점은
  링크로 보고 심볼릭 링크처럼 거부한다. Windows가 예약한 출력 이름(`CON`, `NUL.TXT`, `COM1`, ...)은 거부한다. 페이스를 쓰는 동안
  출력 폴더와 쓰기가 지나가는 모든 폴더를 연 채로 두어 그 사이에 누구도 이름을 바꾸거나 지울 수 없다. 데이터 폴더의 비공개는
  사용자 프로필에서 물려받은 폴더 권한(ACL)이다: Windows에는 `chmod 700`이 없다.
- **서드파티 코드.** `THIRD-PARTY.txt`는 번들된 모든 라이브러리를 그 라이선스와 함께 나열한다. 매핑되지 않았거나 일반 GPL로 분류된
  라이브러리가 있으면 빌드가 실패한다. PyInstaller 부트로더는 GPL 부트로더 예외로 별도 분류한다.

## 9. 파일 위치, 로그, 환경 변수

다음은 Linux의 기본 `userData` 경로이며 Electron의 `--user-data-dir` 옵션으로 바꿀 수 있다.

| 항목 | 위치 |
|---|---|
| 앱 데이터(작업, 작업 파일, `instance.lock`, `tools.pids`) | `~/.config/svf-maker/maker`(앱의 user-data 폴더에 `maker`를 더한 것) |
| 창 상태 | `~/.config/svf-maker/shell-state.json` |
| 셸 로그 | `~/.config/svf-maker/logs/shell.log`(그리고 순환된 `shell.log.1`. redaction 규칙이 허용하는 것 이상의 폰트 이름이나 경로는 없으며, 토큰은 절대 없다) |
| 개발 실행 데이터 | `~/.config/svf-maker/maker-dev` |
| Windows | 같은 이름으로 `%APPDATA%\svf-maker\` 아래(`maker\`, `shell-state.json`, `logs\shell.log`, `maker-dev\`). 설치된 프로그램은 `%LOCALAPPDATA%\Programs\svf-maker\`에 있다 |

선택적 환경 변수(앱을 시작하기 전에 설정한다):

| 변수 | 효과 |
|---|---|
| `JAMOSET_PYLIB` | `freetype-py`와 `uharfbuzz`가 있는 폴더. `mask fit` 경로와 `binarize mono`를 활성화한다. |
| `JAMOSET_MASK_FONT` | `mask fit`이 조각을 한정하는 데 쓰는, OpenType 자모 치환(`ljmo`, `vjmo`, `tjmo`)이 있는 폰트 파일. 없으면 도구는 ScummVM 트리 옆의 NotoSansKR을 찾는데 패키지된 앱에는 그것이 없으므로, `mask fit`을 쓸 때는 지정한다. |
| `SVF_MAKER_ROOTS` | 콜론으로 구분한 절대 경로 폴더들(Windows에서는 세미콜론으로 구분: `C:\fonts;D:\out`). 모든 소스와 **출력 폴더**가 이 중 하나 안에 있어야 한다(밖의 경로는 "outside SVF_MAKER_ROOTS"로 거부된다). 루트를 나눈 예: `SVF_MAKER_ROOTS=$HOME/fonts:$HOME/svf-out ./svf-maker-0.1.0.AppImage`. 설정하지 않으면 [3.2절](using-the-app.ko.md#32-소스-패널왼쪽)의 규칙 외에 제한이 없다. |
| `SVF_RECOG_PYTHON` + `SVF_RECOG_DIR` | 인터프리터(절대 경로, numpy, torch, PIL, fontTools 포함)와, 조각 정체성 검사를 위한 사용자 자신의 `recog.py`가 있는 폴더. 점수 계산 전용이며 아무것도 함께 배포되지 않는다. 이것이 없으면 페이지는 검사를 쓸 수 없다고 표시한다. |
| `SVF_MAKER_DEV=1` | 개발 모드: 동결 사이드카 대신 체크아웃에서 `python3 -P maker/server.py`(Windows: `PATH`에서 찾은 `python.exe`)를 실행한다. `SVF_MAKER_DEV_REPO`가 체크아웃을 지정한다. |
| `SVF_MAKER_DEVTOOLS=1` | 개발자 도구와 View > Toggle DevTools 항목을 활성화한다. |
| `SVF_MAKER_SHELL_LOG=stderr` | 셸 로그가 표준 오류에도 출력된다. |
| `SVF_MAKER_SMOKE=1` | 시작하고, `/api/caps`를 확인하고, 한 줄을 출력한 뒤 종료한다(릴리스 점검에서 사용). |

## 10. 실패 처리

- **서버가 시작하지 못함**(오류 대화상자 후 앱 종료): 대화상자에 서버 출력의 마지막 줄들이 표시된다. 다른 maker가 아직
  종료 중이면 잠시 기다렸다가 다시 시작한다.
- **앱이 실행 중일 때 서버가 멈춤**: 대화상자가 Restart 또는 Quit를 제안한다. 재시작은 5분 동안 최대 3회이며, 한도에
  도달하면 앱이 종료된다.
- **창이 충돌함**: 앱은 같은 페이지를 다시 로드한다. 페이지 로드에 성공하기 전에 다시 충돌하면 메시지를 보여 주고 종료한다.
- **종료**: 셸은 사이드카에 중지를 요청하고(최대 45초) 실행 중인 작업을 취소하며 그 도구 프로세스를 종료한다. 그 시점에
  대기 중이거나 실행 중이던 작업은 작업 파일이 프로세스와 함께 사라지므로 실패(`interrupted`)로 표시된다. 출력 폴더에
  이미 쓰인 페이스는 남는다.
- **디스크 가득 참, 특이한 파일 시스템, 대소문자를 구분하지 않는 디스크, 동기화 클라이언트**: 테스트하지 않았다(아래
  참조).

## 11. 볼 수 있는 메시지

![batch settings 위의 노란 메시지 줄 "PUT /api/jobs/0000000000a3/settings: HTTP 400: batch: dest my/set is not dos, jamo-extra, games/<name> or new/<name>". dest는 "new...", new 칸에는 my/set](../images/maker/dest-refused.png)

*거부된 설정: dest `my/set`은 받아들이는 형식([3.4절](using-the-app.ko.md#34-일괄-설정왼쪽-열의-오른쪽))이 아니다. 고칠 때까지 아무것도 저장되지 않는다.*

실패한 단계는 오류와 함께 단계 표에 남고, 작업은 다른 단계를 계속한다.

![완성형 단계가 실패한 작업의 단계 표: NEODU16.SVF "failed, exit 1", stderr 칸 "[1 line(s) not kept: the tool's output may quote input bytes]"](../images/maker/failed-step.png)

*실패한 단계(여기서는 어떤 크기도 맞지 않는 6 px 셀의 `mkfont.py --fit-cell`): state 칸에 `failed`와 종료 코드가 보인다.
로컬 모드에서는 입력 바이트를 인용할 수 있으므로 페이지가 도구 자체의 출력 줄을 보여 주지 않는다.*

![실패한 단계가 있는 작업의 상단 바](../images/maker/failed-status.png)

*그 작업의 상태 줄.*

페이지는 서버가 거부하는 모든 것에 대해 상단 바 아래에 메시지 줄을 보여 준다. 줄의 형식은
`METHOD /api/...: HTTP <status>: <text>`이다. 아래 문장은 서버 자신의 문장이다.

**서버가 바쁨(바쁨 종류가 붙은 HTTP 409).** 여러 동작이, 다른 요청(같은 작업의 두 번째 창, 만들어지는 중인 미리 보기, 준비되는 중인
실행)이 바꾸고 있는 작업과 마주칠 수 있다. 이 응답은 설정 오류가 아니다.

- 페이지는 같은 요청을 0.5초, 1초, 2초 뒤에 스스로 반복한다(최대 세 번, 전체로 15초를 넘기지 않음). 이때 줄 끝에 ` (retrying 1/3)`이
  붙는다. 그래도 실패하면 메시지가 남고 **Try again** 버튼이 나타나며, 이 버튼은 같은 요청을 한 번 더 보낸다. 다른 것을 시작하면
  메시지와 재시도가 지워진다.
- `job <id> is busy; try again`, `job <id>: the previous run is finishing; try again in a moment`,
  `job <id> is busy: a preview is being made; try again`: 잠금이 잠깐 잡혀 있다. 자동 재시도가 보통 해소한다. 예외
  하나: 작업을 만드는 동안 **detect**가 답할 수 있는 `job <id> is busy; try again`은 재시도 가능으로 태그되지 않으므로 페이지가 재시도하지 않고
  **Try again** 버튼도 없다. **detect**를 다시 누른다.
- `a run of job <id> is being prepared`: 이 작업의 다른 창이 방금 run을 눌렀을 때 **run**이 받는 답이다. 페이지는 실행을 반복하지 않고(첫
  번째와 경합하게 되므로) **Try again**을 보여 주면서 다른 실행을 **따라간다**. 15초까지 1초마다 작업을 읽어서, 작업이 "detected" 상태를
  벗어나면 그 작업의 진행 상황을 보여 주고 메시지를 지운다. (준비 중에 요청한 미리 보기는 같은 문장에 `; try again`이 붙은 답을 받고
  자동으로 재시도된다.)
- `the job changed while the run was being prepared: run again`: 저장과 실행 시작 사이에 설정이 바뀌었다(예: 다른 창에서). 페이지는
  작업을 다시 읽어 저장된 상태를 보여 준다. 설정을 확인하고 **run**을 다시 누른다.
- `job <id> is queued`(또는 running): 다른 곳에서 실행이 시작되어 작업을 더는 편집할 수 없다. 페이지는 그 작업의 상태를 보여 준다.
  **편집한 내용은 입력한 그대로 폼에 남는다**(페이지는 초안을 버리지 않는다). 다만 편집하고 다시 실행하기 전까지는 저장되지 않는다.

**폴더와 경로.**

- `output folder is in use by job <id> (delete it, or wait until it has been idle for 30 minutes)`(실행 시에는 더 짧은
  `output folder is in use by job <id>`): 출력 폴더는 한 번에 한 작업만
  쥘 수 있다. 작업 목록에서 다른 작업을 삭제하거나(이미 쓰인 페이스는 남는다) 다른 폴더를 고른다. 감지만 되고 30분 동안 손대지 않은
  작업은 스스로 폴더를 내놓는다.
- `the files directory is still being moved or made on a slow or hung volume; try again later`: 작업의 `.svf-maker-<id>/` 폴더를
  지우거나 만드는 일이 아직 진행 중이다(느린 디스크, 네트워크 마운트, 동기화 클라이언트). 기다렸다가 다시 시도하거나, 로컬의
  동기화하지 않는 폴더를 쓴다.
- `cleanup pending: the earlier files of job <id> are still being removed; try again later`: 이전 세션의 작업이 재시작 후에도 아직 정리되는
  중이다.
- `output folder is gone or changed`: 작업이 쓰는 동안 출력 폴더가 옮겨지거나, 교체되거나, 마운트 해제되었다. 다시 고른다.
- "refused" 목록(또는 안내)의 경로에는 다음 이유 중 하나가 붙는다: `not an absolute path`, `path too long`, `NUL in path`,
  `no such file or folder`, `the path is a symlink`, `/ cannot be chosen`, `not a regular file or folder`(소스), `not a folder`(출력),
  `the data folder cannot be chosen`, `outside SVF_MAKER_ROOTS`, `the output folder must not overlap an input`,
  `overlaps another input`. 링크 대신 실제 경로를 고르고, 출력 폴더를 소스와 떨어뜨려 둔다.
- `confirm the DOS Johab layout`: 행에서 DOS raw 폰트의 배치를 고른다([3.3절](using-the-app.ko.md#33-폰트-표설정-아래-전체-너비)).

## 12. 복구, 데스크톱 통합, 제거

**AppImage가 시작되지 않는다.**

- *FUSE 없음.* AppImage 자신의 runtime이 FUSE 코드를 담고 있으며 `fusermount` 또는 `fusermount3`(패키지 `fuse3`, Ubuntu 24.04에는
  있음)만 필요하다. 둘 다 없거나 마운트가 허용되지 않으면(컨테이너, 잠긴 시스템) `fuse3`를 설치하거나, 이미지를 마운트하지 않고 실행한다.

      ./svf-maker-0.1.0.AppImage --appimage-extract       # writes ./squashfs-root/
      ./squashfs-root/AppRun

  `squashfs-root/AppRun`은 같은 런처이며, AppImage 대신 그 폴더를 보관해도 된다.
- *디스플레이 없음, 또는 X 권한(authority) 없음.* 메시지 `Missing X server or $DISPLAY`(또는 Electron이 디스플레이를 열지 못함)는 이 셸에
  그래픽 세션이 없다는 뜻이다. 데스크톱 세션에서 앱을 실행한다. `ssh`로는 X 포워딩을 쓰거나, `$DISPLAY`가 설정되어 있고 `$XAUTHORITY`가
  세션의 권한 파일을 가리키는지 확인한다(`xauth list`). 화면 없는 머신에서는 `xvfb-run -a ./svf-maker-0.1.0.AppImage`로 가상
  디스플레이에서 실행할 수 있지만 그러면 쓸 수 없다.
- */tmp에서 실행이 가능해야 한다.* AppImage는 `/tmp/.mount_*` 아래에 스스로를 마운트하고 거기서 프로그램을 실행한다. `/tmp`가 `noexec`로
  마운트되어 있으면 시작이 실패한다(보통 "permission denied" 메시지. 여기서 재현하지는 않았다). `/tmp`를 `noexec` 없이 다시
  마운트하거나, `--appimage-extract`를 쓰고 실행이 허용되는 곳에서 `squashfs-root/AppRun`을 실행한다.
- *샌드박스 없음.* 권한 없는 사용자 네임스페이스를 쓸 수 없으면 런처가 이를 알아차리고(`unshare -Ur true`를 테스트한다) 스스로 `--no-sandbox`를
  붙인다. 사용자가 할 일은 없다. 그러면 Help > About에 "renderer sandbox: off"가 표시된다.
- *그 밖의 경우.* 터미널에서 `SVF_MAKER_SHELL_LOG=stderr ./svf-maker-0.1.0.AppImage`로 시작해 메시지를 읽고,
  `~/.config/svf-maker/logs/shell.log`도 본다.

**데스크톱 통합.** AppImage는 메뉴나 아이콘 폴더에 아무것도 넣지 않으며 어디에도 설치되지 않는다. 런처를 만들려면
`~/.local/share/applications/svf-maker.desktop` 파일을 직접 쓴다.

    [Desktop Entry]
    Type=Application
    Name=SVF maker
    Exec=/home/you/Apps/svf-maker-0.1.0.AppImage %U
    Terminal=false
    Categories=Utility;

(AppImage의 실제 절대 경로를 쓴다. 아이콘을 원하면 체크아웃의 `desktop/build/icon.png`에 대한 절대 경로로 `Icon=`을 추가한다.) 또는
이미지 안의 항목을 읽는 AppImageLauncher 같은 AppImage 관리자를 쓴다. 이미지 안에서는 `Exec=AppRun %U`가 항목이며 `AppRun`이 필요할 때
스스로 `--no-sandbox`를 붙인다.

**Windows.** 앱이 시작하지 않으면 `%APPDATA%\svf-maker\logs\shell.log`를 읽는다. 메시지를 바로 보려면 PowerShell 창에서
먼저 `$env:SVF_MAKER_SHELL_LOG='stderr'`를 설정하고 시작한다. SmartScreen의 "Windows의 PC 보호"는 서명 없는 패키지 때문이다(빠른
시작). 제거: 설정 > 앱 > SVF maker(또는 "프로그램 추가/제거"), 또는 포터블 파일을 지운다. 그다음 `%APPDATA%\svf-maker\`를 지우면
데이터, 로그, Chromium 프로필이 지워진다. 출력 폴더의 페이스는 남는다.

**제거.** AppImage 파일을 삭제한다. 앱의 데이터는 `~/.config/svf-maker/` 아래에 있다: 작업과 작업 파일(`maker/`, `maker-dev/`),
`shell-state.json`, `logs/shell.log`, 그리고 Electron 셸이 같은 폴더에 두는 Chromium 자신의 프로필 데이터(캐시, 로컬 저장소 등). 그곳의 앱 데이터를
지우려면 `~/.config/svf-maker/`도 삭제한다. 출력 폴더에 이미 쓰인 페이스는 사용자의 것이며 그대로 남는다.

## 13. 한계와 검증되지 않은 것

- 2026-11-22에 검증함: 커밋 3d40de8로 빌드한 AppImage가 깨끗한 호스트(Ubuntu 24.04.5, `libfuse2` 없음)에서 Xvfb 아래에서 시작되었고,
  창이 그려졌으며 로컬 모드 변환이 패키지된 사이드카를 통해 실행되었다. 당시 미검증 범위는 창 관리자와 GPU가 있는 실제 데스크톱 및 Windows·macOS였다.
- Windows x64(t_9b8f56f0): GitHub Actions `windows-latest`(Windows Server, 데스크톱 앞의 사용자 없음)에서 빌드하고 테스트했다.
  그곳에서 검증한 것: Windows에서의 maker와 tools 테스트 스위트(1,277개와 980개, 실패 0. 건너뛴 것은 maker-desktop.ko.md에 있다), frozen 사이드카의 테스트, 데스크톱 단위 테스트,
  개발 서버와 패키지된 사이드카에 대한 데스크톱 end-to-end 테스트(대화상자는 스텁), 사용자별 무인 설치와 제거, 그리고 풀어 둔 앱,
  설치된 앱, 포터블 앱이 패키지된 사이드카로 페이지를 로드하고 깨끗하게 멈추는 시작. **검증하지 않은 것**: 실제 Windows 10/11
  데스크톱(창을 쓰는 사람, 네이티브 대화상자, GPU 경로, 고DPI 배율), SmartScreen과 브라우저 다운로드 경고(파일에 서명이 없다),
  백신과의 상호작용, OneDrive가 동기화하는 폴더나 네트워크 공유, FAT/exFAT 출력 드라이브, 긴 경로(260자 초과), Arm용 Windows.
  서버의 검사는 Windows에서 그 Windows 형태로 지켜진다(maker-desktop.ko.md, "Windows에서 다른 것"). 그곳에서 도구 정지는 즉시다(5초
  유예 없음). Windows에서 만든 페이스는 Linux에서 만든 같은 페이스와 글리프 몇 개가 다를 수 있다(측정: GowunBatang-Bold 17 px 2 bpp의
  U+2116). 그래서 그곳에서는 그런 페이스가 수록된 페이스로 인식되지 않고 새 페이스로 쓰인다.
- macOS: 빌드하지도 실행하지도 않았다. 계획(서명, notarisation)은 [maker-desktop.ko.md](../maker-desktop.ko.md)에 적혀 있다.
- TTF / BDF 내보내기: 각 파일을 다시 읽어(TTF는 fontTools로) 페이스의 문자를 정확히 담았는지 확인한다. 왕복 검사(TTF를
  `mkfont.py`로 다시 구워 비교하는 것, recipes/svf-and-ttf.ko.md)는 실행에 포함되지 않는다. 자모 세트에서는 수 분이 걸린다. 프로그램이 TTF의 2 bpp
  strike를 단계로 그리는지는 그 렌더러에 달렸다(Windows와 macOS는 테스트하지 않음).
- 알려진 ROM 세트: 실제 파일과의 대조는 `SVF_MAKER_REAL_86BOX` / `SVF_MAKER_REAL_MAME`이 사용자 자신의 사본을 가리킬 때만 한다(모든 페이스가
  recipes/rom-86box.ko.md와 recipes/rom-mame.ko.md에 기록된 크기). 테스트는 OFL 페이스로 그린 합성 ROM을 쓴다.
- 마스크 맞춤 명령줄 레시피의 실행 기록은 [recipes/outline-fonts.ko.md](../recipes/outline-fonts.ko.md#truetype와-opentype-폰트에서-만드는-자모-세트)(방법 2)에 있다. 이 기록만으로 maker의
  `mask fit` 전체 실행이 검증되는 것은 아니다. 정체성 검사는 스텁으로만 테스트했으며 `vector fit`은 폰트당 수 분이 걸릴 수 있다.
- 검증하지 않았으며 실제 데스크톱에서 수동으로 점검해야 한다: 디스플레이가 있는 네이티브 대화상자, 파일 관리자 연동,
  창 관리자와 함께 하는 실제 FUSE 마운트 시작, GPU 경로, 샌드박스된 렌더러. 실행한 것은 위의 Xvfb 시작이며, 자동화된
  테스트는 대화상자를 스텁으로 대체하고 GPU를 끈 채 실행한다.
- 실제 Mac, HWP, Johab 파일은 환경 변수가 사용자 자신의 사본을 가리키는 곳에서만 테스트한다. 저장소의 테스트는 합성
  입력을 쓴다.
- AppImage는 비트 단위로 재현되지 않으며 자동 업데이트도 없다. 새 버전은 새 파일이다.

---

상위: [데스크톱 앱 목차](../desktop-app.ko.md) · 이전: [앱 사용법: 창, 입력, 경로와 출력](using-the-app.ko.md)
