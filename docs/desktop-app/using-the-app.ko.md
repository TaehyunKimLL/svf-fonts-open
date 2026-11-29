[English](using-the-app.md) | **한국어**

# 앱 사용법: 창, 입력, 경로와 출력

상위: [데스크톱 앱 목차](../desktop-app.ko.md) · 이전: [빠른 시작과 앱 실행](quick-start.ko.md) · 다음: [프라이버시, 파일 위치, 메시지, 복구와 한계](operations-and-troubleshooting.ko.md)

## 3. 창, 단계별 설명

창은 1200 x 800으로 열린다(마지막으로 둔 크기와 위치가 기억된다). 페이지에는 상단 바가 있고 그 아래에: 소스 패널과 작업 목록이
있는 좁은 왼쪽 열, 그 옆(왼쪽 열의 오른쪽)의 일괄 설정, 그 둘 아래 전체 너비의 폰트 표, 맨 아래의 단계 표가 있다. 1000 px보다 좁은
창에서는 영역이 한 열로 쌓인다.

![끝난 작업이 열린 창 전체: 메뉴 막대 File, View, Help, 작업 상태와 버튼이 있는 상단 바, 왼쪽의 소스 패널과 작업 목록, 오른쪽의 일괄 설정, 그 아래에서 시작하는 폰트 표](../images/maker/window.png)

*1200 x 800 창과 네이티브 메뉴 막대(창 관리자 없는 Xvfb에서 찍었으므로 제목 표시줄은 없다). 폰트 표와 단계 표는 아래로
이어진다.*

### 3.1 첫 실행: 확인 동의

세션마다 처음 **detect**를 누를 때(무엇이 만들어지기 전에) 페이지에 "before you convert"가 표시된다. 선택한 폰트를 변환할 권리가 있음을 확인할
책임은 사용자에게 있고, 페이스는 선택한 출력 폴더에만 쓰이며, 공개하려면 각 폰트의 라이선스를 확인해야 한다는
내용이다. OK를 눌러 계속한다. 도구는 라이선스를 대신 확인해 주지 않는다. 라이선스를 선택하지 않으면 모든 note와
`BUILD.md`에 "licence: not checked (user's responsibility)"라고 적힌다.

### 3.2 소스 패널(왼쪽)

1. **choose files**는 네이티브 파일 대화상자(다중 선택)를 연다. **choose folder**는 네이티브 폴더 대화상자를 연다. 선택한
   항목은 각각 버튼 아래에 표시되는 소스 루트 목록에 추가되며, 여러 번 선택할 수 있다. 폰트는 **있는 그대로의 위치에서** 읽힌다.
   복사하거나 업로드하지 않으며, 아카이브는 목록에만 표시될 뿐 풀지 않는다.
2. **choose output folder**는 폴더 대화상자("create folder" 포함)를 연다. 마지막으로 쓴 폴더에서 시작한다. 고른 경로는
   버튼 옆에 표시된다.
3. **detect**는 소스를 읽어 폰트 표를 채운다.

앱에서는 페이지에 "paths, one absolute path per line" 상자도 "output folder" 텍스트 상자도 없다. 셸의 대화상자가 있으면
페이지가 이를 숨기기 때문이다. 셸 없이 페이지를 열었을 때(예: 브라우저에서 연 서버, [../maker/README.ko.md](../../maker/README.ko.md)
참조)에만 나타나며, 그때는 절대 경로를 직접 입력한다.

모든 경로는 검사된다. 절대 경로여야 하고, 심볼릭 링크가 아니어야 하며, 앱 자신의 데이터 폴더가 아니어야 하고, 출력
폴더나 다른 소스와 겹치지 않아야 하며, `SVF_MAKER_ROOTS`가 설정되어 있으면 그 폴더들 중 하나 안에 있어야 한다
(출력 폴더도 마찬가지다. `SVF_MAKER_ROOTS=$HOME/fonts:$HOME/svf-out`이면 `~/fonts` 아래의 소스와 `~/svf-out` 아래의 출력 폴더를
허용한다. 어떤 루트에도 속하지 않는 출력 폴더는 `output folder: outside SVF_MAKER_ROOTS`로 거부된다). 거부된 경로는 이유와 함께
나열된다([11절](operations-and-troubleshooting.ko.md#11-볼-수-있는-메시지)).

작업이 살아 있는 동안 앱은 중간 파일을 출력 폴더 안의 `.svf-maker-<id>/`(권한 0700. Windows에서는 나와 SYSTEM에만 권한을 주는
ACL)에 두고, 작업이 끝나거나 삭제되거나 앱이 종료될 때 지운다. 클라우드 클라이언트가 **동기화하지 않는** 출력 폴더를 고른다.

패널 아래의 **jobs**는 이 세션의 작업을 나열하므로 작업 사이를 전환할 수 있다.

![jobs 제목 아래 항목 하나 "0000000000a1 done (24)"](../images/maker/jobs-list.png)

*작업 목록: 작업 id, 상태, 감지된 항목 수.*

### 3.3 폰트 표(설정 아래, 전체 너비)

감지 후에는 모든 폰트(또는 컬렉션의 모든 페이스)가 한 행이 된다: 그 파일, 패밀리와 스타일, 종류(4절 참조), 폰트가
비트맵이면 제공하는 픽셀 크기, 행별 포함 체크 상자, 그리고 WASM 렌더러가 그린 한글 음절 미리보기이다. 경로가 없는
행은 비활성화되고 체크 해제된 채로 남으며 이유가 표시된다(예: 짝이 되는 표가 없는 한글 폰트). 페이지는 거부된 파일
(폰트가 아님, 읽을 수 없음, 규칙 밖)도 숨기지 않고 "refused" 목록에 나열한다.

열은 id, use, preview, label, family/style, sizes, coverage, jamo, licence, layout, override이다.

![샘플 세트를 감지한 뒤의 폰트 표: 한글 미리보기가 그려지고 use가 미리 체크된 TTF 행, 비활성인 licence text 행, 첫 Mac 행](../images/maker/detected.png)

***detect** 후의 폰트 표: OFL TTF마다 미리보기가 그려지며, 라이선스 파일을 함께 골랐으므로 미리 체크되어 있다. 라이선스
파일 자체는 비활성 행으로 나열된다.*

![같은 표의 다음 행: HangulTalk 7.1 fbit(HTBL 1 필요), Mac suitcase, HangulTalk 1.0 fbit, HWP Latin 짝, layout 칸이 "confirm"인 probable DOS Johab 폰트, 읽지 않는 알 수 없는 배치의 .PFT](../images/maker/fonts-mac-hwp.png)

*합성 Mac·HWP 입력: HTBL 표와 suitcase는 독립 폰트가 아니라 짝이다. HWP 3.0 `HAN24.FNT`는 "probable DOS Johab (844)"로
감지되어 배치 확인을 기다리고, `HANGUL24.PFT`는 읽지 않는 이유와 함께 나열된다.*

![다른 종류의 행: SVF v3 자모 세트, SVF v3 완성형 페이스, layout 칸이 "confirm"인 DOS raw 폰트, 알려진 Trigem 한글 VGA ROM, "read with tg_ksc5601.rom"으로 표시된 BIOS, "unknown"으로 표시된 파일](../images/maker/detected-kinds.png)

*한 작업의 다른 종류들: SVF 파일 둘, 영문 폰트를 곁들인 합성 DOS raw 폰트, 합성 86Box Trigem ROM 쌍(ROM이 "known: ..." 한
행이 되고 BIOS는 함께 읽힌다), 알아보지 못한 파일("unknown", 경로 없음).*

![layout 목록을 연 DOS raw 폰트 행: confirm, 844, 844-ihnm](../images/maker/dos-layout-confirm.png)

*DOS raw 폰트의 **layout** 칸: 실행 전에 후보 배치 하나를 고른다.*

- **use**는 그 행을 실행에 포함한다. 행은 그 폰트와 함께 라이선스 파일이 발견된 경우에만 미리 체크된다. DOS raw 폰트는 배치를 먼저
  확인해야 하므로 절대 미리 체크되지 않는다.
- **layout**은 DOS raw 폰트 전용 컨트롤이다. 감지기가 그 파일 크기에 대해 찾은 후보 배치(`844` 같은 배치 이름) 중 하나를 고를 때까지
  "confirm"으로 표시된다. 하나를 고르기 전에는 "confirm the DOS Johab layout"으로 실행이 거부되고, 원본 페이스도 그려지지 않는다. 다른
  종류의 폰트에서는 이 칸에 줄표가 표시된다.
- **override**는 행 아래에 폰트별 패널을 연다. 이 폰트 하나에 대해 일괄 컨트롤(dest, kinds, layout, sizes, bpp, range, preset. 빈 값은
  "(batch)"를 뜻한다)을 반복하고 다음을 더한다: **jamo route**(5절의 경로 중 이 폰트의 jamo 페이스를 만드는 것. "(default)"는 첫
  번째 기본(native) 경로이며 `vector fit`에는 "minutes per font"라고 표시된다); **precomposed route**(SVF 소스에만:
  `copy` 또는 SVF의 TTF / BDF만 쓰는 `svf2ttf`); **also write**(이 폰트만의 TTF / BDF 선택: "(batch)" 또는 on / off); **experimental**(experimental로 표시된 경로를
  허용한다. 꺼 두면 그것이 필요한 경로는 나열되지만 "needs experimental"이라는 이유로 거부된다); **latin companion**(Latin 글자를
  더해 줄 일괄 안의 BDF 또는 HBF. Mac 7.1 `fbit`에는 그 크기의 strike가 있는 suitcase); **HTBL table**(Mac 7.1 `fbit`의 조합
  표); **instance**(가변 폰트의 이름 붙은 인스턴스); **licence name**과 **note name**; **advanced options**(3.4절의 고급 패널,
  이 폰트에만); 글리프별 수직 이동 편집기와 출력 이름.

![neodgm.ttf 행 아래에 열린 override 패널: dest, kinds, layout, sizes, bpp, range, preset, jamo route, also write, experimental, latin companion, licence name, note name, advanced options, dy, clipping과 출력 이름](../images/maker/font-override.png)

***override** 체크로 연 폰트별 패널. "(batch)"는 일괄 값을 따른다는 뜻이다. 아래쪽 출력 이름은 종류·크기·bpp별로 제안된
파일 이름이다.*

![johab.bdf의 override 패널: jamo route 목록에 "(default)"와 "hanterm"이 보이고, also write는 TTF on, composites on이며 둘 다 빨간 테두리로 표시됨](../images/maker/font-override-jamo-route.png)

*자모 세트의 경로 선택(테두리): Johab BDF는 `hanterm` 경로를 제시한다. 이 폰트만의 **also write**로 TTF를 켜고 합성 글리프로
쓰게 했다.*

![SVF 파일 NEODG16.SVF의 override 패널에서 precomposed route 목록을 연 모습: (default), copy, svf2ttf (TTF / BDF only)](../images/maker/font-override-svf2ttf.png)

*SVF 소스의 **precomposed route**: `copy` 또는 SVF의 TTF / BDF만 쓰는 `svf2ttf`.*

![neodgm.ttf 행의 licence 칸을 목록으로 연 모습: none, 저작권 줄이 붙은 LICENSE.txt, 저장소 svf 트리의 라이선스 파일들](../images/maker/licence-picker.png)

*행의 **licence** 선택: 폰트와 함께 고른 라이선스 파일이 먼저, 그다음 저장소의 라이선스 본문이 온다. "paste..."(그림에는
없음)는 붙여 넣은 본문을 받는다.*

### 3.4 일괄 설정(왼쪽 열의 오른쪽)

하나의 설정 묶음이 일괄 전체에 적용되며, 행은 제외를 선택할 수 있다.

![일괄 설정: dest dos, kinds precomposed, layout 844, sizes 16, bpp 1과 2, range 2350, preset plain, 그리고 TTF, BDF, TTF as composites를 체크한 "also write"가 빨간 테두리로 표시됨](../images/maker/batch-settings.png)

***also write**의 TTF, BDF, TTF as composites를 체크한 일괄 설정(테두리).*

![advanced panel을 연 일괄 설정: cell, ascent, width, space advance, mono hint, clip cell, fit cell, Latin top, embolden, symbols, JSET version, header ascent, fit baseline, AA refine, clean noise, binarize, Latin ascent, Hangul ascent](../images/maker/batch-advanced.png)

***advanced panel**을 연 모습.*

| 컨트롤 | 의미 |
|---|---|
| dest | 페이스가 들어갈, 출력의 `svf/` 트리 아래 하위 폴더. 다음 형식만 받아들인다: `dos`, `jamo-extra`, `games/<name>`, `new/<name>`. `<name>`은 소문자, 숫자, `-`이다(예: `new/my-set`). 목록에서 고르거나 "new..."를 골라 `new/<name>`을 입력한다. `my/set` 같은 이름은 거부된다. |
| kinds | **precomposed**: 포함된 문자마다 글리프를 저장한다(SVF v3. advance는 고정 또는 가변일 수 있다). **jamo**: 자모 조각을 담고 그릴 때 음절을 조합하는 페이스(JSET 블록). 하나 또는 둘 다 체크한다. |
| layout | jamo용: 조각 배치(예: `844`, `adaptive`, `621`, 또는 소스가 필요로 할 때 Mac 또는 Hanterm 배치). |
| sizes | 생성할 픽셀 크기, 예: `16, 20`. 비트맵 폰트는 자신이 담고 있는 크기만 제공한다. |
| bpp | 픽셀당 1비트 또는 2비트. 하나 또는 둘 다 체크한다. |
| range | 포함할 문자 집합. |
| preset | 이름 붙은 레시피(5절). "plain"은 도구의 기본값을 쓴다. |
| also write TTF / BDF | 실행이 만드는 모든 페이스를 SVF 옆에 `<NAME>.ttf`(페이스의 픽셀을 아웃라인으로, 비트맵 strike를 내장한 TrueType 폰트)와/또는 `<NAME>.bdf`로도 쓴다. `tools/svf2ttf.py`가 만든다([recipes/svf-and-ttf.ko.md](../recipes/svf-and-ttf.ko.md#svf-페이스를-다시-ttf-비트맵-폰트로)의 "SVF 페이스를 TTF 비트맵 폰트로"). 기본은 꺼짐이며, 폰트의 override에서 그 폰트만 켜거나 끌 수 있다. **TTF as composites**(기본 꺼짐)는 자모 세트의 TTF를 `--composite`로 쓴다: 조각을 한 번씩 글리프로 두고 모든 음절을 그 조각의 합성 글리프로 만든다(레시피가 설명하듯 더 작다). 완성형 페이스의 TTF는 그대로이다. |
| advanced panel | 세부 컨트롤: cell, ascent, width, space advance, mono hint, clip cell, fit cell, Latin top, embolden, symbols, JSET version, header ascent, fit baseline, AA refine, clean noise, binarize(threshold, ridge, mono), Latin ascent, Hangul ascent. 여기의 값이 프리셋의 값보다 우선한다. 경로가 쓸 수 없는 컨트롤은 숨겨지거나 비활성화된다. |

### 3.5 상단 바의 버튼

| 버튼 | 동작 |
|---|---|
| save settings | 현재 설정을 작업에 저장한다(확인을 위해 다시 읽어 오기도 한다). |
| run | (설정을 바꿨다면) 먼저 현재 설정을 저장한 다음 작업을 대기열에 넣는다. 상태 줄에 작업의 상태가 표시되며, 서버가 바쁘면 순번도 표시된다. |
| cancel | 실행 중인 작업을 중지하고 그 도구 프로세스를 종료한다. |
| edit and re-run | 실행 후 같은 소스로 설정 화면으로 돌아간다. |
| open folder | 출력 폴더를 시스템 파일 관리자에 표시한다(이 앱에서 직접 고른 폴더에 한함). |
| download zip | 일반 웹 페이지의 업로드 모드에서 쓰인다. 데스크톱 앱은 대신 출력 폴더에 쓰며 zip이 없다. |
| delete job | 작업을 잊고 그 출력 폴더를 해제한다. 이미 쓰인 페이스는 남는다. |

### 3.6 단계 표(아래)

각 작업은 단계(detect, convert, check, preview...)의 목록이다. 열은 id, font, kind, size, bpp, name, state, seconds,
quality, stderr, result이므로 어떤 폰트에 어떤 단계가 실행되었고 무엇을 출력했는지 볼 수 있다. 페이스의 TTF / BDF는 페이스 바로
뒤의 별도 단계(kind `export`)이다. 그 result 칸은 파일이 담은 글리프 수(다시 읽어 페이스의 문자와 대조한 것)와 쓰인 위치를 보여 주며,
페이스 단계가 실패하면 그 export는 "face step failed"로 실패한다. 명령 자체는 이 표에 없다. 출력 폴더의
`build-<id>/BUILD.md`가 무엇을 어떤 명령으로 실행했는지 나열한다([경로 표](../recipes/desktop-routes.ko.md#데스크톱-앱과-maker-경로)). 모든 결과 페이스는 렌더러가 캔버스에 그리므로 무엇이 만들어졌는지
볼 수 있다. (캔버스에 잉크가 있다는 것은 저장소의 테스트가 단언하는 것이지 앱이 검사하는 것이 아니다.)

페이스의 result 칸에는 자체 컨트롤이 있다: 표본 문장, 배율(1/1~4/1), 렌더 대상(GRAY8, MONO, RGB565), MONO 문턱값,
**guides**, **glyphs**(글리프 격자), 그리고 종류에 따라 폰트에 적용하기 전에 시험해 보는 **dy** 또는 **ascent**.

![완성형 1 bpp 단계: NEODU16.SVF done, "nudged 0", 1비트 픽셀로 그린 표본 줄](../images/maker/preview-precomposed-1bpp.png)

*완성형 1 bpp 페이스(NeoDunggeunmo, 16 px).*

![완성형 2 bpp 단계: NANUM17A.SVF done, "nudged 1,685", 회색 단계로 그린 표본 줄](../images/maker/preview-precomposed-2bpp.png)

*완성형 2 bpp 페이스(NanumGothic Bold, 17 px): 회색 단계는 페이스의 2 bpp 픽셀을 GRAY8로 그린 것이다.*

![자모 1 bpp 단계: 합성 Johab BDF에서 만든 JOHA16J.SVF, 식별 검사 줄과 "composed 11172 syllables from 368 glyphs" 검사 줄](../images/maker/preview-jamo-1bpp.png)

*합성 Johab BDF로 만든 자모 세트. 조각이 합성 막대이므로 음절도 막대로 그려진다. 검사 줄은 조합한 음절 수를 알려 준다.*

![자모 2 bpp 단계: SVF 자모 세트에서 복사한 GOTHA16A.SVF를 회색 단계로 그린 모습](../images/maker/preview-jamo-2bpp.png)

*2 bpp 자모 세트(저장소의 OFL SVF, 경로 `copy`)를 조각 조합으로 그린 모습.*

![글리프 격자를 연 NanumGothic 단계: 1/10쪽, ASCII 글리프와 첫 한글 음절들](../images/maker/glyph-grid.png)

***glyphs** 버튼은 페이스의 글리프 격자를 쪽 단위로 연다.*

![export 단계: "TTF: 11,223 glyphs ... written svf/jamo-extra/JOHA16J.ttf"인 JOHA16J.ttf, 2,446 글리프의 KSC16.ttf와 KSC16.bdf](../images/maker/export-ttf-bdf.png)

*TTF / BDF 내보내기는 kind `export` 단계이다. result 줄은 다시 읽은 글리프 수, 크기, 쓴 위치를 보여 준다.*

![svf2ttf 경로로 고른 SVF의 단계: "read for its TTF / BDF only"인 NEODG16.SVF, 이어서 각각 2,905 글리프인 NEODG16.ttf와 NEODG16.bdf](../images/maker/export-svf2ttf.png)

*경로 `svf2ttf`: SVF는 읽기만 하고, 작업은 그 TTF와 BDF를 쓴다.*

![알려진 ROM 세트의 단계: 합성 Trigem ROM 쌍에서 그린 TGVGA16.SVF와 2,447 글리프의 TTF 내보내기](../images/maker/preview-known-rom.png)

*알려진 ROM 세트(NEODG16.SVF로 그린 합성 86Box Trigem 쌍): 16 px 완성형 페이스와 그 TTF.*

![두 번째 작업의 단계 표: SVF에서 복사한 2 bpp 자모 세트, svf2ttf 내보내기, DOS raw 자모 세트, 알려진 ROM 페이스](../images/maker/done-kinds.png)

*두 번째 작업 전체.*

## 4. 앱이 이해하는 입력

| 입력 | 비고 |
|---|---|
| TrueType, OpenType, 컬렉션(`.ttf`, `.otf`, `.ttc`), 가변 폰트 | 아웃라인 폰트. 가변 폰트는 사용자가 고른 인스턴스로 변환된다. |
| BDF, PCF 비트맵 폰트 | ISO 10646(비트맵 페이스, `mkfont`로 변환), KS C 5601과 Johab BDF(한글 페이스). |
| HBF 폰트와 ISO 8859 BDF | 그 자체로는 변환되지 않는다. 자신만의 경로가 없다. KS C 5601 BDF 한글 폰트(`bdfface` 경로)의 **Latin 짝(companion)**으로만 제시된다. |
| DOS raw 한글 폰트 | Johab 8x4x4 / 6x2x1 방식의 raw 폰트(및 24 px HBIOS), 그리고 헤더 없는 KS X 1001 음절 덤프(태백 `GHAN24.PFT`). 12x24 영문 폰트(`GASCII24.PFT`)는 24 px 페이스의 짝(companion)으로 쓰인다. |
| HWP 폰트(로컬 모드) | HWP 1.x `HANGUL.SFT` / `HANGULn.PFT`(파일마다 페이스 세 개, HWP 자체 규칙의 자모 세트 또는 완성형 페이스)와 `ASCII.SFT` / `ASCII.PFT`; HWP 3.0 `HAN*.FNT`와 `ENG*.FNT`. `.HFT` 윤곽선 폰트는 읽지 않는다. |
| 클래식 Mac HangulTalk 7.1 type-3 `fbit` | 리소스 포크, AppleDouble `._Name`, MacBinary `.bin`, JM 아카이브, 또는 raw `fbit` 리소스에서 읽는다. HTBL 1 표(`InputBackSupport` 또는 `<Name>.htbl1`, 다른 소스로 함께 선택)가 필요하며 Latin suitcase(FOND + NFNT)를 쓸 수도 있다. |
| 클래식 Mac HangulTalk 1.0 폰트 | `fdef`가 있는 포크. `fdef` 없는 raw 1.0 `fbit`는 무엇이 빠졌는지와 함께 목록에 표시된다. |
| Hanterm Johab 폰트 | 배치 `hanterm-johab`(Johab BDF). |
| SVF 파일(`.svf`, v2/v3, 1·2 bpp) | 복사되거나(경로가 허용할 때) jamo fit의 소스로 쓰인다. v3는 JSET 버전을 바꾸지 않으면 블록을 유지하며, v2는 v3로 변환한다. `svf2ttf` 경로는 SVF를 TTF와/또는 BDF로만 바꾼다("also write TTF" 또는 "BDF"를 체크한다). |
| 알려진 ROM 세트(로컬 모드) | `maker/recipes/`의 내장 레시피에서 크기와 SHA-256으로 알아보는 글꼴 ROM: 86Box의 한글 VGA 카드 셋, 각각 512 KB KS C 5601 글꼴 ROM과 32 KB VGA BIOS(Trigem `tg_ksc5601.rom` + `tgkorvga.bin`, Kasan `kasan_ksc5601.rom` + `et4000_kasan16.bin`, ATI `ati_ksc5601.rom` + `atikorvga.bin`). 두 파일이 든 폴더를 고른다. 글꼴 ROM이 "known: <카드>" 한 행이 되고 BIOS는 그것과 함께 읽힌다고 표시된다. 한 파일만 있으면 행은 "part of <카드>: also needs <파일>; pick the folder"라고 하며 아무것도 제시하지 않는다. 이름과 크기는 맞지만 해시가 다른 파일은 "looks like <카드>, another revision"이며 변환하지 않는다. 페이스는 16 px 완성형 페이스(한글은 ROM에서, 영문은 BIOS의 8x16 글꼴에서)와 experimental인 8x4x4 자모 fit이다([recipes/rom-86box.ko.md](../recipes/rom-86box.ko.md#한글-vga-폰트-rom-86box)의 "한글 VGA 폰트 ROM (86Box)"). MAME 세트 넷도 같은 방식이다(풀어 둔 세트의 폴더를 고른다. zip은 읽지 않는다): 삼성 SPC-1500(`ss150fnt.bin` .. `ss153fnt.bin`: 완성형 페이스와 정확한 자모 세트, 경로 `spec`), Date Quiz Go Go(`uor1` .. `uor4`), X Se Dae Quiz(`obj-1.u0811`, `obj-2.u082`: 자모 세트, 경로 `dos raw`), Quiz King of Fighters(한국판)(`vic-080-c1.c1` .. `c4.c4`)([recipes/rom-mame.ko.md](../recipes/rom-mame.ko.md#mame-세트의-한글-폰트-rom)의 "MAME 세트의 한글 폰트 ROM"). 업로드 작업은 표시만 한다. |

독점 폰트, 비트맵, 표는 앱과 함께 배포되지 않는다. 테스트는 합성 입력을 쓴다.

폰트 옆의 라이선스 파일은 그것도 함께 선택된 경우(또는 폴더 전체가 선택된 경우)에만 쓰인다. 앱은 사용자가 선택한
라이선스를 페이스의 note에 기록할 수 있지만, 어떤 폰트를 변환해도 자유롭다고 스스로 판단하는 일은 없다.

## 5. 경로와 프리셋

각 폰트에 대해 maker는 그 종류에 맞는 경로를 제시한다. 경로는 저장소 도구의 고정된 순서열이다. (experimental)로 표시된 경로는 폰트의
**experimental** 상자를 체크했을 때만 쓸 수 있고, 나머지는 기본(native) 경로이다. native 분류는 원본 전체를 무손실로 보존한다는 뜻은 아니다.

| 종류 | 경로 |
|---|---|
| precomposed | `mkfont`(아웃라인 또는 ISO 10646 비트맵에서 SVF로); `johab844`(DOS raw, 16 px); `bdfface`(KS C 5601 BDF와 라틴 동반 폰트, 또는 알려진 ROM 세트에서 잘라 낸 한글과 영문); `mac fbit 7.1 bdf + mkfont`; `hwp bdf + mkfont`(HWP/KS 원시); `copy`(v3 복사 또는 v2를 v3로 변환); `svf2ttf`(SVF를 TTF / BDF로만) |
| jamo | `spec`(알려진 세트의 정확한 자모 세트: SPC-1500); `composite`(합성 글리프 아웃라인 폰트); `experimental fit`(아웃라인 폰트, 1 또는 2 bpp, 느림, 품질 제약, experimental); `mask fit`(1 bpp, experimental, `freetype-py`, `uharfbuzz`, OpenType 자모 치환이 있는 마스크 폰트 필요, [9절](operations-and-troubleshooting.ko.md#9-파일-위치-로그-환경-변수) 참조); `vector fit`(experimental, 폰트당 수 분 소요); `dos raw`; `hanterm`; `hwp1`; `hwp3 844`(16 px); `hwp bdf + from-svf fit`(experimental); `mac fbit 1.0`; `mac fbit 7.1 direct`(native)와 `derived`(experimental); `bdfface + from-svf fit`과 `from-svf fit`(experimental); `copy`(이미 자모 조각이 있는 SVF); `svf2ttf`(자모 SVF를 TTF / BDF로만) |

프리셋은 이름 붙은 출발점이다. 고급 패널이 프리셋을 덮어쓴다.

| 프리셋 | 레시피 | 재현 대상 |
|---|---|---|
| `plain` | 도구의 기본값 | |
| `dos-l-1bpp` | cell 16, 1 bpp, ASCII + 한자 제외 KS X 1001 + 추가 7자 | `svf/dos/NEODG16.SVF`(배포 파일보다 글리프 하나 적음) |
| `dos-u-2bpp` | cell 16, 2 bpp, clip cell, ascent size-2 | `svf/dos/GBATB17.SVF`(크기 17에서 바이트 단위로 동일), `NGOTB16.SVF`(글리프 하나 적음) |
| `latin-18cell-2bpp` | cell 18, width 18, 2 bpp, 나열한 문자만 | `svf/dos/PAPLG16.SVF` |
| `jamo-844`, `jamo-844-symbols`, `jamo-844-hbios24`, `jamo-621` | DOS 원시 폰트의 자모 레이아웃 | `maker/presets.py`에 이름이 붙은 배치 |

## 6. 실행이 쓰는 것

변환 결과는 다음과 같이 출력 폴더 아래에 쓴다. 작업 메타데이터, 셸 상태, 로그는 앱 데이터 폴더에 따로 저장한다([9절](operations-and-troubleshooting.ko.md#9-파일-위치-로그-환경-변수)).

    <output>/
      svf/<dest>/<NAME>.SVF          페이스
      svf/<dest>/<NAME>.ttf, .bdf    "also write"로 선택한 TTF / BDF(svf2ttf 경로는 이것만)
      svf/<dest>/<NOTE>.TXT          생성 방법과 선택한 라이선스 또는 "not checked"를 적은 노트
      svf/<dest>/<licence file>      선택한 라이선스 본문
      build-<id>/
        BUILD.md                     변환 대상과 실행한 명령
        LICENCES.tsv.lines           web/LICENCES.tsv에 추가할 행
        FAMILIES.tsv.lines           페이스 계열 표에 추가할 행
        FACES.TSV.lines              페이스 표에 추가할 행

- 작업이 직접 쓰지 않은 이름은 절대 대체되지 않는다. 파일이 이미 있으면 실행은 건너뛰거나 거부하며, 사용자의 파일을
  덮어쓰지 않는다. `.ttf` / `.bdf`에도 같은 규칙이 적용된다.
- TTF / BDF는 작업이 그 폰트에 대해 아는 라이선스(사용자가 고른 라이선스 파일과, 그 파일이 이름을 든 `.TXT` 중 사용자가 함께
  고른 것. CP949 라이선스는 CP949로 읽고, 그 밖의 UTF-8이 아닌 라이선스는 읽을 수 없는 바이트를 바꾸어 담는다. 고르지 않은 파일이나 고른 폴더 밖으로 가는 링크는 읽지 않는다. `svf2ttf`로 바꾸는 SVF에 라이선스를 고르지 않았으면 고른 파일 중
  그 옆의 노트를 쓴다. 고른 파일만 보므로 저장소의 `svf/` 트리에서 고른 페이스라도 `svf2ttf.py`를 직접 실행할 때처럼 `web/LICENCES.tsv`가
  지정하는 파일을 받지 않는다. 그 행에서 라이선스 파일을 고른다)를 이름 표나 `COMMENT` 줄에 담는다. 라이선스가
  없으면 원본 폰트의 라이선스가 적용된다고 적는다. `BUILD.md`에는 나열되지만(`svf2ttf.py` 명령과 "written" 줄) `.lines` 파일의
  행은 없고 페이스의 노트에도 이름이 오르지 않는다. 그것들은 SVF 페이스를 설명한다. 데스크톱 모드의 TTF 타임스탬프는 현재 시각이다. 셸은 `SOURCE_DATE_EPOCH`를 전달하지 않는다.
  서버나 `svf2ttf.py`를 직접 실행하면 이 변수를 사용할 수 있다.
- `.lines` 파일은 사용자가 저장소의 표에 손으로 병합하는 조각이다(저장소의 `web/mkindex.py --check`가 병합된 결과를
  받아들인다).
- 페이지는 쓰인 모든 페이스를 렌더러로 그려 보여 준다. 저장소 자체의 페이스 검사(`facecheck.py`는 매니페스트와 맵 검사기이다. `web/mkindex.py --check`)는 별개이다. 저장소에
  추가하는 페이스에는 직접 실행하라(앱의 일부가 아니다).

## 7. 메뉴, 확대/축소, 창 상태

- **File**: Open output folder; Quit.
- **View**: Reload; Actual size; Zoom in과 Zoom out(Ctrl과 `+` 또는 `-`, 50%에서 300%까지).
- **Help**: About은 앱 버전, 빌드 id, Electron, Chromium, Node 버전, 사이드카의 버전과 Python, 렌더러 샌드박스 상태,
  그리고 서드파티 라이선스(`THIRD-PARTY.txt`) 버튼을 보여 준다.

![메뉴 막대에서 연 View 메뉴: Reload (Ctrl+R), Actual size, Zoom in (Ctrl++), Zoom out (Ctrl+-)](../images/maker/menu-view.png)

***View** 메뉴.*

![About 대화상자: SVF maker 0.1.0, build unknown, Electron 45.2.3, Chromium, Node, "renderer sandbox: off (--no-sandbox; user namespaces unavailable)", Ok와 Third-party licences 버튼](../images/maker/about.png)

*개발 실행(그래서 "build unknown"이고 사이드카 버전 줄이 없다)에서 사용자 네임스페이스를 쓸 수 없는 호스트의 Help > About:
렌더러 샌드박스가 꺼져 있다([8절](operations-and-troubleshooting.ko.md#8-프라이버시와-보안)).*

앱에는 트레이 아이콘이 없다(도구 세트의 indicator 라이브러리를 제거한다.
[maker-desktop.ko.md](../maker-desktop.ko.md#4-라이선스와-대응-소스) 참조).

셸은 `shell-state.json`에 네 가지를 기억한다: 창의 위치와 크기, 확대 배율, 마지막 출력 폴더, 그리고 내준 출력
폴더들(마지막 32개, 실제 경로로 저장하며 이것들만 "Open output folder"로 열 수 있다). 토큰과 입력 경로는 저장하지
않는다.

---

상위: [데스크톱 앱 목차](../desktop-app.ko.md) · 이전: [빠른 시작과 앱 실행](quick-start.ko.md) · 다음: [프라이버시, 파일 위치, 메시지, 복구와 한계](operations-and-troubleshooting.ko.md)
