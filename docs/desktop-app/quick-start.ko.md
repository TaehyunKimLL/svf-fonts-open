[English](quick-start.md) | **한국어**

# 빠른 시작과 앱 실행

상위: [데스크톱 앱 목차](../desktop-app.ko.md) · 다음: [앱 사용법: 창, 입력, 경로와 출력](using-the-app.ko.md)

<a id="빠른-시작"></a>

## 0. 빠른 시작

Linux(x86_64)에서는 내려받을 파일이 없다. 앱은 아래처럼 이 저장소의 git 체크아웃에서 빌드한다. Windows(x64)에서는 빌드
워크플로가 만드는 두 `.exe` 파일을 쓴다(아래 [Windows (x64)](#windows-x64)). macOS는 아직 지원하지 않는다([13절](operations-and-troubleshooting.ko.md#13-한계와-검증되지-않은-것)).

**필요한 것**

| 항목 | 비고 |
|---|---|
| git 체크아웃 | 빌드가 `git log`와 `git describe`를 읽는다. 단순한 소스 아카이브로는 동작하지 않는다. |
| pip가 있는 Python 3.12 | `python3 --version`이 3.12여야 하고 `python3 -m pip`가 동작해야 한다. 사이드카의 고정 wheel이 cp312이다(마지막으로 3.12.3). `python3-venv`는 필요 없다. |
| 시스템 `python3`용 Pillow와 fontTools | 빌드의 동결 테스트와 개발 실행(아래)은 시스템 `python3`로 maker 자신의 Python 코드를 import하며, 그 코드가 `PIL`과 `fontTools`를 import한다(`maker/detect.py`). 패키지된 앱에는 필요 없다(고정된 wheel Pillow 10.2.0, fontTools 4.66.1을 싣는다). apt로 설치한다(아래). numpy, torch, freetype-py, uharfbuzz, pathops는 선택 사항이며 시작 시 기능 감지에서 사용 가능 여부를 확인할 수 있다. |
| node 22와 npm | Node.js 22.12 이상(`desktop/package-lock.json`의 의존성이 요구함)과 npm. npm 12는 과거 빌드 환경이며 필수 버전은 아니다. |
| emsdk | 빌드가 미리 보기 모듈(WebAssembly)을 직접 컴파일한다. `$EMSDK/upstream/emscripten/emcc`에서 `emcc`를 찾으며 `$EMSDK`의 기본값은 `~/opt/emsdk`이다. 없으면 `sh c/cross/install-toolchains.sh "$HOME/opt" emsdk`(마지막으로 emcc 6.0.13). |
| `xvfb-run`과 `flock` | 마지막 빌드 단계가 새 AppImage를 가상 디스플레이에서 한 번 시작한다(스모크 검사). `xvfb-run`이 없으면 그 검사가 실패하고 스크립트는 종료 코드 1로 끝나지만 AppImage는 이미 존재한다(아래 참조). 검사만 안 된 것이다. `flock`은 util-linux에 있다. |
| 네트워크, 첫 빌드에만 | pip가 고정된 wheel(해시 확인)을, npm과 Electron이 패키지를, electron-builder가 AppImage 도구 세트를 내려받는다. 이후 빌드는 캐시를 재사용한다. |
| 디스크 | 수 GB: `desktop/node_modules`, 스크래치 디렉터리, `desktop/dist`(풀어 놓은 트리가 약 335 MB). |

Ubuntu 24.04 빌드 호스트에서는 다음 패키지를 설치한다. `flock`(util-linux), `fusermount3`(fuse3),
Python 공유 라이브러리 `libpython3.12t64`도 사용할 수 있어야 한다.

    sudo apt install git curl xz-utils python3-pip python3-pil python3-fonttools xvfb

패키지에 담는 의존성은 `desktop/build/requirements.lock`에서 별도로 고정하므로 시스템 apt 패키지와 버전이 다를 수 있다.
`curl`, `xz-utils`, `git`은 `install-toolchains.sh`가 emsdk를 가져오는 데 필요하다. Node.js 22.12 이상은 따로 설치한다.

**빌드**(각 명령 앞에 작업 디렉터리를 적었다. 명령은 이 순서대로 한 번 실행한다)

    # in the checkout root
    mkdir -p ~/work/tmp                          # the release check keeps its lock file there
    cd desktop && npm ci && node node_modules/electron/install.js && cd ..
    bash desktop/build/build-appimage.sh

- npm 설정에 따라 설치 스크립트가 차단될 수 있다. Electron 바이너리를 확실히 받기 위해
  `node node_modules/electron/install.js`를 명시적으로 실행한다.
- `build-appimage.sh`는 스스로 체크아웃 루트로 이동한다. 다른 디렉터리에서는 스크립트의 절대 경로를 쓴다. 여기의 다른 명령은 모두 체크아웃 루트에서
  시작한다. WebAssembly 모듈, 동결된 사이드카(테스트 포함), 고지 파일, AppImage를 빌드한 다음 성공한 점검에는 `CHECK <name> ok`를 출력하고,
  `--release`가 없으면 `CHECK sources skipped`를 출력한다. 점검이 하나라도 실패하면 스크립트는 종료 코드 1로 끝난다.
- 빌드는 스크래치(pip 다운로드, PyInstaller 작업 디렉터리, 추출물)를 `$SVF_DESKTOP_TMP`에 둔다. 기본값은
  `~/work/tmp/svf-desktop-build`이며, 원하면 다른 폴더로 지정한다. 빌드가 돌고 있지 않을 때 지운다.
- 빌드와 릴리스 점검 스크립트는 스모크 검사 때 `$HOME/work/tmp/svf-browser.lock`을 직접 잠근다.
  같은 파일의 `flock`으로 스크립트를 감싸면 교착되므로 그렇게 실행하지 않는다.

**AppImage가 생기는 곳**: `desktop/dist/svf-maker-0.1.0.AppImage`(버전은 `desktop/package.json`의 것)이며 약 133~134 MiB(140 MB)이다.
직접 빌드한 것의 크기를 재 보라. 수치는 도구 체인에 따라 다르다. 어디로든 복사해도 된다. 자체 완결된 파일 하나이다.

**시작**(그래픽 세션이 필요하다. 아래의 첫 변환은 앱에서 한다). 빌드 직후 체크아웃 루트에서:

    chmod +x desktop/dist/svf-maker-0.1.0.AppImage
    desktop/dist/svf-maker-0.1.0.AppImage

또는 먼저 복사한다.

    mkdir -p "$HOME/Apps"
    cp desktop/dist/svf-maker-0.1.0.AppImage "$HOME/Apps/"
    cd "$HOME/Apps" && ./svf-maker-0.1.0.AppImage

이후 절에서는 현재 디렉터리의 파일을 `./svf-maker-0.1.0.AppImage`로 적는다.

**첫 변환**

이 안내의 화면은 `desktop/test/doc-shots.js`가 합성 입력과 OFL 입력만으로 찍었다([maker-desktop.ko.md](../maker-desktop.ko.md#52-문서-화면)).
페이지의 레이블은 영어이다. 경로는 `/home/user/...`, 작업 id는 `0000000000a1`, 단계 시간은 `·.· s`로 바꿔 보여 주므로
다시 찍어도 같은 그림이 나온다.

1. "SVF maker" 창이 열린다. 소스 패널에서 **choose files**(또는 **choose folder**)를 눌러 폰트(예: `.ttf`)를 고른다.

   ![시작 직후의 SVF maker 창: 상단 바에 "no job", 소스 패널에 choose files, choose folder, choose output folder, detect 버튼이 있고 일괄 설정, 폰트, 단계는 비어 있다](../images/maker/start.png)

   *시작 직후의 창. 아직 작업이 없다. 왼쪽 열에 소스 패널과 작업 목록이 있다.*

2. **choose output folder**를 눌러 비어 있고 클라우드 클라이언트가 동기화하지 않는 폴더를 고른다.

   ![버튼 아래에 고른 소스 루트 아홉 개가 나열되고 "choose output folder" 아래에 출력 폴더가 표시된 소스 패널](../images/maker/sources-chosen.png)

   *소스 아홉 개(저장소의 OFL 폰트 폴더 넷과 합성 입력 다섯)와 출력 폴더를 고른 상태.*

3. **detect**를 누르고 "before you convert" 안내를 읽은 뒤 OK를 누른다. 폰트 표가 채워진다.

   ![어둡게 가려진 창 위의 "before you convert" 대화상자: 라이선스 책임 안내와 OK 버튼](../images/maker/acknowledge.png)

   *무엇이 만들어지기 전에 세션마다 한 번 표시되는 안내.*

4. 원하는 행의 **use** 상자를 체크한다(행은 그 폰트와 함께 라이선스 파일이 발견된 경우에만 미리 체크되며, DOS raw 폰트는 절대
   미리 체크되지 않는다). 일괄 설정을 살펴보고(처음에는 프리셋 `plain`이면 충분하다) **run**을 누른다. 단계 표는 각 단계의 상태, 시간(seconds), stderr를 보여 준다(명령 자체는 출력 폴더의 `build-<id>/BUILD.md`에 기록되며, [recipes/desktop-routes.ko.md](../recipes/desktop-routes.ko.md#데스크톱-앱과-maker-경로)가 각 경로를 그 명령줄에 대응시킨다).

   ![실행 중인 작업의 단계 표: 완성형 단계 둘은 done이고 미리보기가 그려졌으며, 하나는 running, 나머지는 pending](../images/maker/running.png)

   *실행 중: 끝난 페이스는 바로 그려진다. 상단 바에 "running"과 cancel 버튼이 보인다.*

5. 작업이 끝나면 **open folder**를 누른다. 페이스는 `<output>/svf/<dest>/`에 있다([6절](using-the-app.ko.md#6-실행이-쓰는-것)).

   ![끝난 작업의 상단 바: "done — written to /home/user/svf-shots/sample/out"과 open folder, edit and re-run, delete job 버튼. 아래 단계 표의 모든 단계가 done](../images/maker/done.png)

   *끝난 작업: 상태 줄이 출력 폴더를 알려 주고, 결과 열에 모든 페이스가 그려진다.*

**패키징 없이 체크아웃에서 실행**(개발용. AppImage도 PyInstaller도 없다. 위와 같은 Python, node, emsdk, 네트워크가 필요하지만 한 번만, 그리고 위의 apt 패키지도 필요하다. 셸이 시스템 `python3`로 maker를 시작하므로 그 `python3`이
Pillow와 fontTools를 import할 수 있어야 한다):

    # in the checkout root
    cd desktop && npm ci && node node_modules/electron/install.js
    bash ../maker/build-wasm.sh                  # still in desktop/: builds maker/static/wasm/svf.wasm
    node_modules/.bin/electron --no-sandbox .    # still in desktop/

셸은 패키지된 사이드카를 찾지 못하므로 체크아웃의 `python3 -P maker/server.py`를 시작한다(데이터 폴더
`~/.config/svf-maker/maker-dev`). `--no-sandbox`는 사용자 네임스페이스를 막는 호스트용이며, 사용 가능한 호스트에서는 생략한다.
로그는 `~/.config/svf-maker/logs/shell.log`에 쌓인다(`SVF_MAKER_SHELL_LOG=stderr`이면 화면에도 출력된다).

**제거**: AppImage와 `~/.config/svf-maker/`를 삭제한다([12절](operations-and-troubleshooting.ko.md#12-복구-데스크톱-통합-제거)).

### Windows (x64)

**받기.** 저장소의 워크플로 `windows`(`.github/workflows/windows.yml`, GitHub Actions)가 그 브랜치에 push할 때마다, 그리고 요청할
때 두 Windows 패키지를 빌드한다. 녹색(성공) 실행을 열고 아티팩트 `svf-maker-windows`(zip, 14일 보관)를 내려받는다. 안에는:

| 파일 | 무엇인가 |
|---|---|
| `svf-maker-0.1.0-setup.exe` | 설치 프로그램: 한 번 클릭, 내 사용자에게만(관리자 권한 없음), `%LOCALAPPDATA%\Programs\svf-maker`에 설치하고 시작 메뉴에 "SVF maker"를 추가한다. 제거는 설정 > 앱(또는 "프로그램 추가/제거")에서 한다. |
| `svf-maker-0.1.0-portable.exe` | 설치 없이 실행되는 파일 하나: 시작할 때마다 먼저 앱을 임시 폴더에 풀고(몇 초) 끝날 때 지운다. |
| `THIRD-PARTY.txt` | 묶인 모든 것의 고지(설치된 앱에도 같은 파일이 있다). |

Windows에서 직접 빌드하려면 [maker-desktop.ko.md](../maker-desktop.ko.md#65-windows와-macos-2026-11-27-상태)를 본다.

**서명 없음: SmartScreen.** 두 파일 모두 코드 서명이 없다. 인터넷에서 온 파일(내려받은 zip은 그 안의 파일에 표시를 남긴다)을 시작하면
Windows SmartScreen이 "Windows의 PC 보호"를 보여 준다. **추가 정보**를 누르고, 실행에서 내려받은 바로 그 파일인지 확인한 뒤
**실행**을 누른다. 브라우저도 다운로드 자체에 경고할 수 있다("일반적으로 다운로드되지 않는 파일"). 백신이 포터블 파일을 처음
검사하는 데 시간이 걸릴 수 있다. 그 밖에 권한을 묻는 것은 없다: 설치 프로그램은 권한을 올리지 않고, 앱은 네트워크 연결을 만들지
않는다(Windows 방화벽이 묻는 일이 없다).

**쓰기.** 시작 메뉴의 "SVF maker"(또는 포터블 파일)로 시작한다. 창과 단계는 Linux와 같다(위의 첫 변환, [3~7절](using-the-app.ko.md)). 경로는 Windows
경로다(`C:\Users\you\Fonts`, `\\server\share\fonts`). 드라이브 전체(`C:\`)는 출력 폴더가 될 수 없다.

**어디에 있나.** 앱의 데이터는 `%APPDATA%\svf-maker\`에 있다(`maker\`에 작업, `logs\shell.log`에 로그. [9절](operations-and-troubleshooting.ko.md#9-파일-위치-로그-환경-변수)). **제거**: 제거(설치
프로그램)하거나 포터블 파일을 지운 다음 `%APPDATA%\svf-maker\`를 지운다([12절](operations-and-troubleshooting.ko.md#12-복구-데스크톱-통합-제거)).

## 2. 앱 시작

Linux에서 패키지는 파일 하나 `svf-maker-<version>.AppImage`(약 133~134 MiB이며 빠른 시작대로 빌드한다)이다.

    chmod +x svf-maker-0.1.0.AppImage
    ./svf-maker-0.1.0.AppImage

- AppImage는 정적으로 링크된 자체 FUSE 3 코드로 스스로를 마운트한다. 머신에는 `fusermount` 또는 `fusermount3`만 있으면
  되며(Ubuntu 24.04에 있다) `libfuse.so.2`는 필요 없다.
- 기록된 빌드는 glibc 2.39를 사용했다. 더 오래된 glibc는 검증하지 않았으며 필요한 심벌 버전은 빌드 호스트에서 수집한 라이브러리에 따라 달라진다.
- `/tmp`에서 실행이 가능해야 한다. 이미지는 `/tmp/.mount_*` 아래에 마운트된다([12절](operations-and-troubleshooting.ko.md#12-복구-데스크톱-통합-제거)).
- 그래픽 세션이 필요하다. `$DISPLAY`가 없으면 앱은 Electron의 "Missing X server" 메시지와 함께 멈춘다.
- 사용자당 앱은 한 번에 하나만 실행된다. 다시 시작하면 기존 창에 포커스가 가고(두 번째 프로세스는 아무것도 띄우기 전에
  종료한다), 두 서버가 하나의 데이터 폴더를 공유할 수는 없다(`instance.lock`).
- 런처의 사용자 네임스페이스 검사에 실패하면 런처가 `--no-sandbox`를 추가하며,
  렌더러는 Chromium의 샌드박스 없이 실행된다(자동이며 아무것도 넘길 필요가 없다). Help > About에 이 사실이 표시된다. [8절](operations-and-troubleshooting.ko.md#8-프라이버시와-보안)을 참조한다.
- AppImage는 아무것도 설치하지 않는다. 메뉴 항목도, 아이콘 테마 항목도 없다. 추가하는 방법은 [12절](operations-and-troubleshooting.ko.md#12-복구-데스크톱-통합-제거)에 있다.

Windows에서 패키지는 설치 프로그램이나 포터블 `.exe`다(빠른 시작, [Windows (x64)](#windows-x64)). 같은 규칙이 적용된다: 사용자당
한 번에 앱 하나, 데이터 폴더당 서버 하나. 그곳에서는 Chromium의 렌더러 샌드박스가 켜져 있다(Help > About이 "renderer sandbox: on"이라고
한다). 사이드카는 콘솔 창 없이 실행되고, 그 도구들도 그렇다.

시작 순서: 셸이 단일 인스턴스 잠금을 얻고, 로그를 열고, 새 임의 토큰과 `127.0.0.1:0`으로 사이드카를
시작하고, `svf-maker listening on 127.0.0.1:<port>` 줄을 기다린 뒤(최대 75초이며, 기록된 정상 시작은 2초 안에 이 줄을
출력했다) 창을 열고 페이지를 로드한다. 페이지는 `/api/caps`를 한 번 요청하여 로컬 모드로 실행 중인지, 어떤 선택적
부분이 있는지를 알아낸다.

---

상위: [데스크톱 앱 목차](../desktop-app.ko.md) · 다음: [앱 사용법: 창, 입력, 경로와 출력](using-the-app.ko.md)
