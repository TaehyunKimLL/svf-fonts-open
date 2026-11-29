[English](desktop-app.md) | **한국어**

# SVF maker 데스크톱 앱

[SVF maker](glossary.ko.md#메이커-svf-maker-maker) 데스크톱 앱은 사용자가 가진 폰트를 자신의 컴퓨터에서 [SVF 페이스(face)](glossary.ko.md#페이스-svf-svf-파일-face)로 변환한다. 폰트([아웃라인 폰트](glossary.ko.md#비트맵-폰트와-아웃라인-폰트-bitmap-font-and-outline-font), 비트맵
폰트, 클래식 Mac 한글 폰트, DOS [Johab](glossary.ko.md#조합형-johab-cp1361) 폰트, 기존 SVF 파일)와 출력 폴더를 고르면, 앱은 각 파일이 어떤 종류인지 감지하고
적합한 변환 경로를 제시하며, 저장소의 폰트 도구를 실행하고, 이식 가능한 C 렌더러로 그린 모든 결과를 보여 주고,
페이스를 출력 폴더에 쓴다. 데스크톱 앱은 소스를 로컬에서 읽으며 폰트를 업로드하지 않는다.

이 문서는 앱이 무엇이고 어떻게 쓰는지를 설명한다. 앱의 빌드와 패키징(AppImage, 라이선스, 릴리스 점검)은
[maker-desktop.ko.md](maker-desktop.ko.md)에, 서버와 HTTP API는 [../maker/README.ko.md](../maker/README.ko.md)에,
설계는 [Maker 데스크톱 설계](superpowers/specs/2026-11-05-maker-desktop-design.md)에 있다.
페이스 구조와 메트릭은 [SVF 명세](../spec/SVF.ko.md), [자모 세트](jamo-sets.ko.md),
[안티앨리어싱](anti-aliasing.ko.md)을 참고한다. 출력물을 사용하려면 [C 렌더러 가이드](c-renderer-guide.ko.md),
[웹 렌더러 가이드](web-renderer-guide.ko.md), [도구 안내](tools.ko.md)를 읽는다.
다른 문서는 [프로젝트 개요](../README.ko.md)에 나열되어 있다.

상태: Linux AppImage의 Ubuntu 24.04 x86_64 빌드와 두 번째 깨끗한 Ubuntu 24.04.5
호스트의 Xvfb 실행이 기록되어 있다(13절). Windows x64 설치 프로그램과 포터블 `.exe`는 GitHub Actions(`windows-latest`)에서 빌드하고
테스트했다. 아직 누구도 Windows 데스크톱에서 써 보지 않았다(13절). macOS 패키지는 빌드하지 않았다(13절). 패키지는 서명되지 않았고 자동 업데이트가 없다.

## 목차

| 문서 | 다루는 내용 |
|---|---|
| [0·2. 빠른 시작과 앱 실행](desktop-app/quick-start.ko.md) | 빌드 준비물, Linux AppImage 빌드와 첫 변환, Windows x64, 패키징된 앱 및 개발 모드 실행 |
| [3–7. 앱 사용법](desktop-app/using-the-app.ko.md) | 첫 실행 동의, 소스 패널, 폰트 표, 일괄 설정, 상단 바, 단계 표, 지원 입력, 경로와 프리셋, 출력물, 메뉴와 확대/축소 |
| [8–13. 운영과 문제 해결](desktop-app/operations-and-troubleshooting.ko.md) | 프라이버시와 보안, 파일 위치·로그·환경 변수, 실패 처리, 메시지 안내, 복구·데스크톱 통합·제거, 한계와 미검증 항목 |

이 문서에 남은 절: [1. 앱의 구성](#1-앱의-구성) · [14. 참고 문헌](#14-참고-문헌--references) · [옮긴 절](#옮긴-절).

## 1. 앱의 구성

앱은 하나의 패키지 안에 세 계층으로 이루어져 있다.

| 계층 | 정체 | 위치 |
|---|---|---|
| 셸 | Electron 프로그램: 창 하나, 네이티브 메뉴, 네이티브 대화상자 넷. 나머지 두 계층을 시작하고 중지하며 페이지에 아주 작은 브리지를 건네 준다. | `desktop/main.js`, `desktop/preload.js`, `desktop/lib/*.js` |
| Maker 서버("사이드카") | `127.0.0.1`의 임의 포트에 바인딩되는 Python HTTP 서버. 폰트를 감지하고, 경로를 계획하고, 도구를 작업(job)으로 실행하며, 페이지를 제공한다. 패키지에서는 PyInstaller one-directory 번들 `svf-maker-sidecar`이며, 모든 도구는 같은 실행 파일을 `svf-maker-sidecar run-tool <name>`으로 호출한 것이다. | `maker/*.py`, `tools/*.py` |
| 페이지 | 사용자 인터페이스. 사이드카가 제공하는 순수 HTML과 ES 모듈이다. WebAssembly로 컴파일한 C 렌더러(`maker/static/wasm/svf.wasm`)를 페이지 안에서 직접 실행하여 페이스를 미리 본다. | `maker/static/` |

창 제목은 "SVF maker"이다. 셸은 정확히 한 페이지 `http://127.0.0.1:<port>/`만 로드한다. 사이드카가 아직 시작되는 중이면
(2초 넘게) 창에는 작은 "starting the maker..." 페이지가 표시된다.

!["starting the maker..."라고만 적힌 페이지](images/maker/starting.png)

*시작 안내 페이지(`desktop/starting.html`). 사이드카가 2초 넘게 걸릴 때만 표시된다.*

## 14. 참고 문헌 / References

- Electron security — <https://www.electronjs.org/docs/latest/tutorial/security>
- Electron sandbox — <https://www.electronjs.org/docs/latest/tutorial/sandbox>
- Ubuntu 24.04 release notes — <https://discourse.ubuntu.com/t/ubuntu-24-04-lts-noble-numbat-release-notes/39890>
- AppImage runtime — <https://github.com/AppImage/type2-runtime/releases/tag/20251108>
- Desktop Entry Specification — <https://specifications.freedesktop.org/desktop-entry/latest/>
- OpenType Hangul shaping — <https://learn.microsoft.com/en-us/typography/script-development/hangul>

## 옮긴 절

이 문서는 `docs/desktop-app/` 아래의 주제별 문서들로 나뉘었다. 예전 앵커로 오는 링크는 아래 해당 행에 닿는다.

| `docs/desktop-app.ko.md`의 예전 앵커 | 지금 위치 |
|---|---|
| <a id="0-빠른-시작"></a><a id="빠른-시작"></a>`#0-빠른-시작`, `#빠른-시작` | [0. 빠른 시작](desktop-app/quick-start.ko.md#0-빠른-시작) |
| <a id="windows-x64"></a>`#windows-x64` | [Windows (x64)](desktop-app/quick-start.ko.md#windows-x64) |
| <a id="2-앱-시작"></a>`#2-앱-시작` | [2. 앱 시작](desktop-app/quick-start.ko.md#2-앱-시작) |
| <a id="3-창-단계별-설명"></a>`#3-창-단계별-설명` | [3. 창, 단계별 설명](desktop-app/using-the-app.ko.md#3-창-단계별-설명) |
| <a id="31-첫-실행-확인-동의"></a>`#31-첫-실행-확인-동의` | [3.1 첫 실행: 확인 동의](desktop-app/using-the-app.ko.md#31-첫-실행-확인-동의) |
| <a id="32-소스-패널왼쪽"></a>`#32-소스-패널왼쪽` | [3.2 소스 패널(왼쪽)](desktop-app/using-the-app.ko.md#32-소스-패널왼쪽) |
| <a id="33-폰트-표설정-아래-전체-너비"></a>`#33-폰트-표설정-아래-전체-너비` | [3.3 폰트 표(설정 아래, 전체 너비)](desktop-app/using-the-app.ko.md#33-폰트-표설정-아래-전체-너비) |
| <a id="34-일괄-설정왼쪽-열의-오른쪽"></a>`#34-일괄-설정왼쪽-열의-오른쪽` | [3.4 일괄 설정(왼쪽 열의 오른쪽)](desktop-app/using-the-app.ko.md#34-일괄-설정왼쪽-열의-오른쪽) |
| <a id="35-상단-바의-버튼"></a>`#35-상단-바의-버튼` | [3.5 상단 바의 버튼](desktop-app/using-the-app.ko.md#35-상단-바의-버튼) |
| <a id="36-단계-표아래"></a>`#36-단계-표아래` | [3.6 단계 표(아래)](desktop-app/using-the-app.ko.md#36-단계-표아래) |
| <a id="4-앱이-이해하는-입력"></a>`#4-앱이-이해하는-입력` | [4. 앱이 이해하는 입력](desktop-app/using-the-app.ko.md#4-앱이-이해하는-입력) |
| <a id="5-경로와-프리셋"></a>`#5-경로와-프리셋` | [5. 경로와 프리셋](desktop-app/using-the-app.ko.md#5-경로와-프리셋) |
| <a id="6-실행이-쓰는-것"></a>`#6-실행이-쓰는-것` | [6. 실행이 쓰는 것](desktop-app/using-the-app.ko.md#6-실행이-쓰는-것) |
| <a id="7-메뉴-확대축소-창-상태"></a>`#7-메뉴-확대축소-창-상태` | [7. 메뉴, 확대/축소, 창 상태](desktop-app/using-the-app.ko.md#7-메뉴-확대축소-창-상태) |
| <a id="8-프라이버시와-보안"></a>`#8-프라이버시와-보안` | [8. 프라이버시와 보안](desktop-app/operations-and-troubleshooting.ko.md#8-프라이버시와-보안) |
| <a id="9-파일-위치-로그-환경-변수"></a>`#9-파일-위치-로그-환경-변수` | [9. 파일 위치, 로그, 환경 변수](desktop-app/operations-and-troubleshooting.ko.md#9-파일-위치-로그-환경-변수) |
| <a id="10-실패-처리"></a>`#10-실패-처리` | [10. 실패 처리](desktop-app/operations-and-troubleshooting.ko.md#10-실패-처리) |
| <a id="11-볼-수-있는-메시지"></a>`#11-볼-수-있는-메시지` | [11. 볼 수 있는 메시지](desktop-app/operations-and-troubleshooting.ko.md#11-볼-수-있는-메시지) |
| <a id="12-복구-데스크톱-통합-제거"></a>`#12-복구-데스크톱-통합-제거` | [12. 복구, 데스크톱 통합, 제거](desktop-app/operations-and-troubleshooting.ko.md#12-복구-데스크톱-통합-제거) |
| <a id="13-한계와-검증되지-않은-것"></a>`#13-한계와-검증되지-않은-것` | [13. 한계와 검증되지 않은 것](desktop-app/operations-and-troubleshooting.ko.md#13-한계와-검증되지-않은-것) |

---

[프로젝트 개요](../README.ko.md) · [Maker 데스크톱 내부](maker-desktop.ko.md) · [레시피](recipes.ko.md)
