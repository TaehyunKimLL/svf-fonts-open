[English](glossary.md) | **한국어**

# 용어집: 인코딩·폰트·SVF 용어

`svf-fonts` 문서 전반에서 쓰는 문자 인코딩, 타이포그래피, 저장소 고유 용어를 쉽게 풀어 정리했다.
항목마다 한국어·영어 이름을 함께 적고 1~3문장의 설명, 짧은 예시, 이 저장소에서 해당 용어를 쓰는 문서 링크를 붙였다.
전체 맥락은 [한글 인코딩 입문](hangul-encodings.ko.md)부터 읽는다.

## 목차

1. [텍스트와 인코딩](#1-텍스트와-인코딩)
2. [폰트와 렌더링](#2-폰트와-렌더링)
3. [이 저장소의 용어](#3-이-저장소의-용어)

---

## 1. 텍스트와 인코딩

### 문자 (Character)
라틴 문자 `A`, 한글 음절 `한`, 공백처럼 글의 추상적 단위다. 특정 그림(글리프)이나 바이트 열이 아니라 문자 그 자체의
의미를 가리킨다. [한글 인코딩 입문](hangul-encodings.ko.md#1-sbcs와-dbcs) 참고.

### 문자 집합 (Character set)
특정 문자 체계나 표준을 위해 모아 둔 유한한 문자들의 모음이다. 아직 번호를 붙이기 전 단계를 뜻한다(예: 현대 한글
11,172음절). [문자 집합으로서의 조합형](jamo-sets/character-set.ko.md#11-두-방식-2350자와-11172자) 참고.

### 부호화 문자 집합 (Coded character set)
문자 집합의 모든 문자에 고유한 정수 코드 포인트를 배정한 체계다. KS X 1001과 유니코드가 이에 해당한다(예: 유니코드에서
`한` = `U+D55C`). [한글 인코딩 입문](hangul-encodings.ko.md#2-ks-x-1001과-euc-kr-94-x-94-격자) 참고.

### 코드 페이지 (Code page: CP437, CP949, CP1361)
DOS·OS/2·Windows에서 번호로 구분하던 전통 인코딩 표다. `CP437`은 초기 1바이트 IBM PC ASCII·괘선 집합이고, `CP949`는
확장 완성형 한글(11,172자), `CP1361`은 Windows 조합형이다. [한글 인코딩 입문](hangul-encodings.ko.md#3-cp949-uhc-나머지-8822자의-추가) 참고.

### 코드 포인트 (Code point)
부호화 문자 집합에서 문자 하나에 붙인 정수 번호다. 유니코드는 `U+` 뒤에 16진수로 적는다(`A` = `U+0041`, `가` = `U+AC00`).
[유니코드와 인코딩 형식](jamo-sets/character-set.ko.md#112-유니코드와-인코딩-형식) 참고.

### 코드 단위 (Code unit)
인코딩이 코드 포인트를 저장할 때 쓰는 고정 폭 단위다(UTF-8은 8비트 바이트, UTF-16은 16비트 워드, UTF-32는 32비트 워드).
`U+F0000`은 UTF-8에서 4단위(`F3 B0 80 80`), UTF-16에서 2단위(`DB80 DC00`)를 차지한다.
[유니코드와 인코딩 형식](jamo-sets/character-set.ko.md#112-유니코드와-인코딩-형식) 참고.

### 인코딩 (Encoding)
문자나 코드 포인트를 바이트 열로 바꾸고 되돌리는 규칙이다. 같은 글자 `한`도 EUC-KR·CP949에서는 `C7 D1`, 조합형에서는
`D0 65`, UTF-8에서는 `ED 95 9C`이 된다. [한글 인코딩 입문](hangul-encodings.ko.md) 참고.

### SBCS·DBCS·MBCS (SBCS, DBCS and MBCS)
싱글·더블·멀티 바이트 문자 집합이다. **SBCS**는 문자당 1바이트(최대 256칸, ASCII·CP437), **DBCS**는 1바이트 ASCII와
2바이트 동아시아 문자를 섞어 쓰고(EUC-KR·CP949), **MBCS**는 가변 바이트 길이(UTF-8의 1~4바이트 등)로 일반화한다.
[SBCS와 DBCS](hangul-encodings.ko.md#1-sbcs와-dbcs) 참고.

### 선행 바이트와 후행 바이트 (Lead byte and trail byte)
2바이트 DBCS 문자의 첫째 바이트와 둘째 바이트다. EUC-KR `한`(`C7 D1`)에서 `0xC7`이 선행 바이트, `0xD1`이 후행 바이트다.
[SBCS와 DBCS](hangul-encodings.ko.md#1-sbcs와-dbcs) 참고.

### 구와 점 / 행과 열 (Row and cell)
ISO 2022 94 × 94 격자의 두 좌표(각 1~94)다. KS X 1001에서 `가`는 16구 1점(GL `0x3021`, EUC-KR `0xB0A1`)에 놓인다.
[KS X 1001과 EUC-KR](hangul-encodings.ko.md#2-ks-x-1001과-euc-kr-94-x-94-격자) 참고.

### EUC-KR (EUC-KR)
한국어용 Extended Unix Code로, 1바이트 ASCII(`0x00–0x7F`)와 `0xA1–0xFE × 0xA1–0xFE`로 옮긴 KS X 1001을 짝지은 인코딩이다.
완성형 한글 2,350자와 기호·한자 4,888자에 2바이트 코드를 배정한다.
[KS X 1001과 EUC-KR](hangul-encodings.ko.md#2-ks-x-1001과-euc-kr-94-x-94-격자) 참고.

### UHC (통합형 한글 코드, CP949)
Unified Hangul Code. EUC-KR을 그대로 유지하면서 선행 바이트 `0x81–0xC6`과 ASCII와 겹치는 후행 바이트에 나머지 8,822자의
현대 한글을 추가한 Microsoft의 확장 코드 페이지(CP949)다. [CP949 (UHC)](hangul-encodings.ko.md#3-cp949-uhc-나머지-8822자의-추가) 참고.

### 조합형 (Johab, CP1361)
초성·중성·종성을 16비트 워드(`1 + 5 + 5 + 5`비트)에 직접 넣어 현대 한글 11,172자를 모두 표현하는 인코딩이다(KS C
5601-1992 부속서 3, CP1361; 예: `한` = `0xD065`). 자모 조각을 조합해 그리는 글꼴 기법을 가리키기도 한다.
[조합형 (CP1361)](hangul-encodings.ko.md#4-조합형-cp1361-격자가-아닌-16비트-비트-필드)과 [조합형과 자모 세트](jamo-sets.ko.md) 참고. 조합형 폰트를 ROM에 담은 한글 디스플레이 카드는 [트라이젬(삼보) ELITE](recipes/sambo-elite.ko.md#트라이젬삼보-elite-한글-디스플레이-카드)에서 읽는다.

### 유니코드 (Unicode)
ISO/IEC 10646과 공동으로 유지하는 전 세계 단일 부호화 문자 집합(`U+0000..U+10FFFF`)이다. 완성형 현대 한글 11,172자
(`U+AC00..U+D7A3`)와 결합 자모(`U+1100..U+11FF`)를 모두 정의한다.
[유니코드와 인코딩 형식](jamo-sets/character-set.ko.md#112-유니코드와-인코딩-형식) 참고.

### UTF-8 (UTF-8)
ASCII와 완벽히 호환되며 자기 동기화가 가능한 1~4바이트 가변 길이 유니코드 인코딩이다. `U+AC00..U+D7A3`의 한글 음절은 모두
3바이트(`한` = `ED 95 9C`)다. 이 저장소의 C·웹 렌더러는 UTF-8 입력을 받는다 —
[C 렌더러 가이드](c-renderer-guide/drawing-and-targets.ko.md#72-결합-부호-전진-폭-잘못된-utf-8) 참고.

### UTF-16 (UTF-16)
BMP(`U+0000..U+FFFF`)는 16비트 1단위, 보충 평면(`U+10000..U+10FFFF`, 예: SVF 평면 15 조각 ID)은 서로게이트 쌍(16비트
2단위)으로 부호화하는 유니코드 인코딩이다. [유니코드와 인코딩 형식](jamo-sets/character-set.ko.md#112-유니코드와-인코딩-형식) 참고.

### 완성형과 조합형 (Precomposed and combining)
**완성형** 코드·폰트는 음절 하나(`가`, `각`, ...)를 쪼개지 않는 단일 단위로 저장한다. **조합형** 코드·폰트는 음절을
초성·중성·종성 자모(`ㄱ` + `ㅏ`)의 결합으로 표현한다. [조합형과 자모 세트](jamo-sets.ko.md) 참고.

### 자모 (Jamo: 초성·중성·종성)
한글 음절을 이루는 개별 자음과 모음이다. 현대 한글은 **초성** 19개, **중성** 21개, 선택적 **종성** 28가지(받침 없음
포함)로 이루어진다(`ㅎ` + `ㅏ` + `ㄴ` → `한`). [문자 집합으로서의 조합형](jamo-sets/character-set.ko.md#11-두-방식-2350자와-11172자) 참고.

### 음절 블록 / 모아쓰기 (Syllable block)
초성·중성과 선택적 종성을 네모 공간 안에 2차원으로 모아 배치해 만든 한 글자 덩어리(`한`, `쀍`)다.
[벌: 자모의 모양은 놓인 자리에 따라 달라진다](jamo-sets/sets-and-systems.ko.md#22-벌-자모의-모양은-놓인-자리에-따라-달라진다) 참고.

### 채움 코드 / 채움 문자 (Fill code)
"이 자리에 자모가 없음"을 뜻하는 자리표시 값이다. 조합형 비트 필드에서는 초성 `1`, 중성 `2`, 종성 `1`(받침 없음)이고,
KS X 1001에서는 `0xA4D4`(`U+3164`)가 8바이트 조합열을 여는 한글 채움 문자다.
[조합형 (CP1361)](hangul-encodings.ko.md#4-조합형-cp1361-격자가-아닌-16비트-비트-필드) 참고.

### 호환 자모 (Compatibility jamo)
유니코드 `U+3131..U+318E`(KS X 1001 4행에서 유래)에 배정된 단독 한글 낱자다. 조합되지 않는 낱자 `ㄱ`이나 `ㅡ`를 따로
적을 때 쓴다. [KS X 1001](recipes.ko.md#ks-x-1001) 참고.

### 로케일 (Locale)
`ko_KR.EUC-KR`이나 `ko_KR.UTF-8`처럼 언어·지역·문자 인코딩을 지정하는 운영체제 설정이다. 문자 분류, 정렬, 메시지 번역,
대체 폰트 우선순위에 영향을 준다. [X Window와 유닉스](hangul-encodings.ko.md#82-x-window와-유닉스) 참고.

### 입력기 (IME / input method)
두벌식·세벌식 같은 키보드 입력을 한글 음절이나 한자로 조합해 응용 프로그램에 전달하는 소프트웨어다(`ibus-hangul`,
`fcitx-hangul`, 클래식 Mac KLK 입력기 등). [PC 밖의 한글](hangul-encodings.ko.md#8-pc-밖의-한글-클래식-mac-x-window유닉스-os2) 참고.

### XIM (XIM)
X Input Method. X11 응용 프로그램을 아미(Ami), 나비(Nabi) 같은 외부 입력기 서버에 연결하는 클라이언트-서버 프로토콜이다.
[X Window와 유닉스](hangul-encodings.ko.md#82-x-window와-유닉스) 참고.

### 트랜스코딩 / 인코딩 변환 (Transcoding)
내용 문자는 그대로 둔 채 바이트 인코딩만 다른 체계로 바꾸는 작업이다(예: `iconv`로 EUC-KR을 디코딩해 UTF-8로 재부호화).
[X Window와 유닉스](hangul-encodings.ko.md#82-x-window와-유닉스) 참고.

### 모지바케 / 문자 깨짐 (Mojibake)
EUC-KR·CP949·MacKorean 등으로 저장된 바이트를 다른 인코딩(ISO 8859-1, UTF-8 등)으로 잘못 해석할 때 나타나는 깨진
문자열이다. [클래식 Mac OS](hangul-encodings.ko.md#81-클래식-mac-os-hangultalk-worldscript-mackorean) 참고.

---

## 2. 폰트와 렌더링

### 글리프 (Glyph)
폰트 파일 안에 저장된 구체적인 모양 하나(픽셀 비트맵이나 벡터 윤곽)다. 문자 하나가 여러 글리프(위치별 변형·합자)로
매핑될 수도, 여러 문자가 같은 글리프를 공유할 수도 있다. [SVF 명세](../spec/SVF.ko.md#한영-용어집) 참고.

### 글리프 인덱스·글리프 ID (Glyph index / GID)
폰트 파일 안에서 글리프 하나를 가리키는 0부터 시작하는 슬롯 번호다(유니코드 코드 포인트와 별개). TrueType/OpenType에서
GID `0`은 `.notdef`다. [아웃라인 폰트와 한글](hangul-encodings/outline-fonts.ko.md#3-truetype-내장-비트맵과-합성-글리프) 참고.

### `cmap` / 문자-글리프 매핑 (Character-to-glyph mapping)
문자 코드(유니코드 코드 포인트, MacKorean 코드 등)를 글리프 ID로 연결하는 폰트 내부 표다. 옛 DOS 원시 폰트나 Windows
`.FNT`에는 유니코드 `cmap`이 없는 경우가 많다. [비트맵 폰트 레시피](recipes/bitmap-fonts.ko.md#windows-fnt와-fon) 참고.

### 비트맵 폰트와 아웃라인 폰트 (Bitmap font and outline font)
**비트맵 폰트**는 정해진 픽셀 크기의 점 격자를 직접 저장한다(BDF, PCF, `fbit`, SVF). **아웃라인 폰트**는 확대·축소할 수
있는 수학적 곡선(PostScript, TrueType, OpenType)을 저장해 필요할 때 래스터화한다.
[아웃라인 폰트와 한글](hangul-encodings/outline-fonts.ko.md) 참고.

### 스트라이크 (Strike)
여러 크기를 담은 비트맵 폰트나 내장 비트맵 테이블 안의 특정 픽셀 크기 한 벌이다(예: `gulim.ttc` 안의 16 ppem 비트맵).
[내장 비트맵 스트라이크](recipes/bitmap-fonts.ko.md#내장-비트맵-스트라이크) 참고.

### `ppem` (pixels per em)
글꼴의 기준 `em` 정사각형 하나를 몇 픽셀로 래스터화할지 나타내는 크기 단위다(예: `16 ppem`은 기준 높이 16픽셀).
[Windows TrueType 내장 스트라이크](recipes/windows.ko.md#windows-truetype-내장-스트라이크-95와-xp) 참고.

### `em`과 UPM (`em` and units per em)
아웃라인 폰트의 설계 좌표 정사각형을 정수 단위(**UPM**)로 나눈 크기다(보통 CFF·Type 1은 1,000, TrueType은 2,048).
렌더링 시 설계 좌표에 `ppem / UPM`을 곱해 픽셀로 옮긴다.
[아웃라인 폰트와 한글](hangul-encodings/outline-fonts.ko.md#3-truetype-내장-비트맵과-합성-글리프) 참고.

### 전진 폭 (Advance)
글리프 하나를 그린 뒤 펜 위치가 오른쪽으로 이동하는 가로 픽셀 거리다. 기울임이나 돌출 글리프에서는 잉크 폭보다 작을 수
있다 — [`fontmetrics.py`](tools/inspection-and-build.ko.md#toolsfontmetricspy) 참고.

### 베어링 (Bearing: LSB·RSB)
펜 위치와 글리프 잉크 상자 사이의 가로 간격이다. **LSB**(왼쪽 베어링, `bearing_x`)는 펜 `x`에서 왼쪽 잉크 끝까지의 거리,
**RSB**는 오른쪽 잉크 끝에서 다음 펜 `x`까지의 거리다. [SVF 명세](../spec/SVF.ko.md#글리프별-dy-헤더-바이트-17과-18-메트릭-바이트-3) 참고.

### 기준선 (Baseline)
글자가 올라앉는 가로 기준선(`svf_draw_utf8`에 넘기는 `y` 좌표)이다. 라틴 소문자 `g`, `p`의 아랫부분은 기준선 아래로
내려가고, 한글 음절도 글꼴 설계에 맞춰 기준선에 정렬한다.
[기준선, 세로 이동, 클리핑](recipes/outline-fonts.ko.md#기준선-세로-이동-클리핑) 참고.

### 어센트와 디센트 (Ascent and descent)
**어센트(ascent)**는 기준선 위쪽 셀 높이, **디센트(descent)**는 기준선 아래쪽 깊이(`cell_h = ascent + descent`, 예:
`14 + 2 = 16`)다. [그리기 전에 측정하기](c-renderer-guide/drawing-and-targets.ko.md#73-그리기-전에-측정하기) 참고.

### 셀과 경계 상자 (Cell and bounding box)
**셀**(`cell_w × cell_h`)은 SVF 페이스의 기준 격자 크기이고, **경계 상자**(잉크 상자)는 0이 아닌 픽셀만 꼭 맞게 감싼
사각형이다. SVF는 용량을 줄이기 위해 경계 상자만 잘라 저장한다. [SVF 명세](../spec/SVF.ko.md#셀-레이아웃-바이트-예약-바이트) 참고.

### 고정폭과 가변폭 (Monospace and proportional)
**고정폭** 폰트는 글리프마다 전진 폭이 일정하고(터미널·DOS 폰트에서는 흔히 영문 8 px, 한글 16 px), **가변폭** 폰트는
글자 모양에 따라 전진 폭이 다르다(`i`가 `W`보다 좁다). [렌더러 설계](../spec/renderer-design.ko.md) 참고.

### 1 bpp, 회색 단계(2 bpp·8 bpp)와 안티앨리어싱 (Bit depth and anti-aliasing)
글리프 픽셀당 저장 비트 수다. **1 bpp**는 켜짐/꺼짐 단색, **2 bpp**는 4단계 커버리지(0, 85, 170, 255), **8 bpp**는
256단계다. **안티앨리어싱**은 가장자리에 중간 단계를 두어 사선·곡선의 계단 현상을 줄인다. [안티앨리어싱](anti-aliasing.ko.md) 참고.

### 힌팅 (Hinting)
작은 크기에서도 획이 고르고 또렷하도록 윤곽을 픽셀 격자에 맞추는 지시(TrueType 바이트코드)나 추정 알고리즘(FreeType 자동
힌터, `mkfont.py --mono-hint`)이다. [작은 글자가 1 bpp에서 거칠어 보이는 이유](anti-aliasing.ko.md#12-작은-글자가-1-bpp에서-거칠어-보이는-이유) 참고.

### 래스터라이저 (Rasteriser)
FreeType처럼 벡터 윤곽선을 지정한 `ppem`의 픽셀 비트맵이나 커버리지 버퍼로 변환하는 엔진이다.
[안티앨리어싱이란](anti-aliasing.ko.md#11-coverage-픽셀이-글자에-덮인-비율) 참고.

### 합성 글리프 / 컴포넌트 (Composite glyph / component)
윤곽을 반복 저장하는 대신 두 개 이상의 하위 글리프(**컴포넌트**)를 ID와 오프셋으로 참조해 구성한 TrueType `glyf`
항목이다. 많은 한글 TTF가 자모 컴포넌트로 음절을 조립한다 —
[이미 자모를 가진 TrueType 폰트](recipes/outline-fonts.ko.md#이미-자모를-가진-truetype-폰트) 참고.

### 내장 비트맵 (`EBLC`/`EBDT`, `bloc`/`bdat`, Embedded bitmap)
작은 크기에서 윤곽 래스터화 대신 쓰도록 TrueType/OpenType 파일 안에 넣어 둔 손수 다듬은 픽셀 스트라이크다(Windows·OpenType은
`EBLC`/`EBDT`, Apple은 `bloc`/`bdat`). [TrueType, 내장 비트맵과 합성 글리프](hangul-encodings/outline-fonts.ko.md#3-truetype-내장-비트맵과-합성-글리프) 참고.

### `sfnt` (`sfnt`)
TrueType(`.ttf`), OpenType(`.otf`), 컬렉션(`.ttc`, `.otc`, `.dfont`)이 공유하는 표 기반 바이너리 컨테이너 형식이다.
헤더 디렉터리가 `cmap`, `glyf`, `CFF `, `GSUB`, `EBDT` 같은 4바이트 이름의 표를 가리킨다.
[아웃라인 폰트와 한글](hangul-encodings/outline-fonts.ko.md#3-truetype-내장-비트맵과-합성-글리프) 참고.

### TrueType (TrueType)
Apple과 Microsoft가 만든 아웃라인 폰트 형식으로, `sfnt` 파일(`.ttf`, `.ttc`) 안에 2차 B-스플라인(`glyf`)과 바이트코드
힌팅을 담는다. [아웃라인 폰트와 한글](hangul-encodings/outline-fonts.ko.md#3-truetype-내장-비트맵과-합성-글리프) 참고.

### OpenType (OpenType)
Microsoft와 Adobe가 `sfnt`를 확장해 TrueType(`glyf`) 또는 PostScript(`CFF`/`CFF2`) 윤곽과 고급 레이아웃 표(`GSUB`,
`GPOS`), 가변 폰트 축을 통합한 표준 형식이다. [아웃라인 폰트와 한글](hangul-encodings/outline-fonts.ko.md#4-opentype-한글-셰이핑과-cjk-슈퍼패밀리) 참고.

### `CFF` (Compact Font Format)
`.otf` OpenType 파일 안에 PostScript Type 1/CID 3차 베지에 윤곽을 압축 저장하는 Adobe 바이너리 표 형식이다.
[OpenType CFF (`.otf`)](recipes/outline-fonts.ko.md#opentype-cff-otf) 참고.

### Type 1 (Type 1)
Adobe의 초기 힌팅 PostScript 3차 곡선 아웃라인 형식이다. 256칸 인코딩 벡터 제한 때문에 CJK에서는 OCF(Type 0)로 감싸거나
CID 키드 폰트와 OpenType CFF로 대체되었다. [PostScript, Type 1, OCF와 CID 키드 폰트](hangul-encodings/outline-fonts.ko.md#1-postscript-type-1-ocf와-cid-키드-폰트) 참고.

### CID (문자 식별자, Character Identifier)
`Adobe-Korea1` 같은 Adobe 문자 모음이 글리프마다 붙인 정수 번호다. 외부 CMap(`KSC-EUC-H`, `UniKS-UTF16-H`)을 통해
텍스트 인코딩과 글리프 데이터를 분리한다. [PostScript, Type 1, OCF와 CID 키드 폰트](hangul-encodings/outline-fonts.ko.md#1-postscript-type-1-ocf와-cid-키드-폰트) 참고.

### BDF (BDF)
Adobe의 텍스트 기반 비트맵 폰트 형식(Bitmap Distribution Format, `.bdf`)으로, `ENCODING`·`DWIDTH`와 16진수 픽셀 행을
담는다. X11과 이 저장소의 중간 형식(`bdfface.py`, `rawcarve.py bdf`)으로 널리 쓰인다. [비트맵 폰트 레시피](recipes/bitmap-fonts.ko.md) 참고.

### PCF (PCF)
X11 비트맵 폰트의 바이너리 컴파일 형식(Portable Compiled Format, `.pcf`, `.pcf.gz`)이다. `maker/srcprep.py pcf-bdf`가
PCF를 BDF로 되돌린다. [X Window와 Unix의 한글 폰트](recipes/x-window.ko.md) 참고.

### FNT·FON (FNT / FON)
구형 Microsoft Windows 래스터 비트맵 폰트 파일이다(`.FNT`는 단일 스트라이크, `.FON`은 DLL 컨테이너). FreeType은 한글
`.FNT`/`.FON`에 유니코드 맵을 주지 않는다 — [Windows FNT와 FON](recipes/bitmap-fonts.ko.md#windows-fnt와-fon) 참고.

### `NFNT` (`NFNT`)
클래식 Mac OS의 비트맵 폰트 리소스(`FONT`의 후속)로, HangulTalk에서 한글 `fbit`과 짝지은 라틴 스트라이크를 저장했다.
[클래식 Mac 한글 비트맵 폰트](recipes/classic-mac.ko.md) 참고.

### `fbit` (`fbit`)
클래식 Mac OS HangulTalk의 한글 비트맵 리소스로 자모 조각을 담는다(HangulTalk 1.0은 653조각 + `fdef` 규칙, 7.1.x는
type-3 `fbit` + `HTBL` 표). [클래식 Mac 한글 비트맵 폰트](recipes/classic-mac.ko.md) 참고.

### XLFD (XLFD)
X Logical Font Description. 클래식 X11에서 하이픈으로 구분한 14필드 폰트 이름으로, 끝에 `CHARSET_REGISTRY`와
`CHARSET_ENCODING`이 온다(예: `-daewoo-gothic-medium-r-normal--16-120-100-100-c-160-ksc5601.1987-0`).
[X Window와 유닉스](hangul-encodings.ko.md#82-x-window와-유닉스) 참고.

### 폰트셋 (`XFontSet`, Fontset)
현재 로케일에 맞춰 한 번의 그리기 호출(`XmbDrawString`)로 ASCII(`iso8859-1`)와 한글(`ksc5601.1987-0`)을 함께 그리도록
여러 XLFD 폰트를 묶은 Xlib 객체다. [X Window와 유닉스](hangul-encodings.ko.md#82-x-window와-유닉스) 참고.

### 대체 폰트 (Fallback font)
주 폰트에 없는 문자를 만나면 자동으로 찾아 대신 그리는 보조 폰트다(현대 리눅스에서는 `fontconfig`, SVF에서는 폴백 체인이
맡는다). [폴백 체인](c-renderer-guide/drawing-and-targets.ko.md#71-폴백-체인) 참고.

### 페이스 (Face, 타이포그래피)
타이포그래피에서 패밀리 안의 특정 굵기·스타일 한 개체(예: *나눔고딕 Bold*)를 뜻한다. SVF 파일 의미는 아래
[페이스 (SVF `.SVF` 파일)](#페이스-svf-svf-파일-face) 참고.

### 패밀리 (Family)
*나눔고딕*(Regular, Bold, ExtraBold)처럼 굵기·스타일은 달라도 같은 설계를 공유하는 서체 가족이다.
[svf/의 페이스](recipes/svf-faces.ko.md#패밀리) 참고.

### 굵기 (Weight)
서체 획의 굵기 단계다(Light, Regular, Medium, Bold, Black; OpenType 수치 축 `wght` 100–900).
[가변 폰트](recipes/outline-fonts.ko.md#가변-폰트) 참고.

### 스타일 (Style)
한 패밀리 안의 기울기·모양 변형이다(정체/Regular, 이탤릭/Italic, 오블리크/Oblique).

### 합자 (Ligature)
인접한 두 글자 이상을 한 글리프로 바꾸어 그리는 형태다(라틴 `fi`나 `GSUB` 결합 등). SVF는 일반 합자 셰이핑을 수행하지
않는다 — [렌더러 설계](../spec/renderer-design.ko.md) 참고.

### 셰이핑 (Shaping)
HarfBuzz 같은 엔진이 OpenType 규칙에 따라 문자 열을 위치가 정해진 글리프 ID 열로 바꾸는 단계다(예: `ljmo`/`vjmo`/`tjmo`로
옛한글 자모 조합). [OpenType, 한글 셰이핑과 CJK 슈퍼패밀리](hangul-encodings/outline-fonts.ko.md#4-opentype-한글-셰이핑과-cjk-슈퍼패밀리) 참고.

### `GSUB` (`GSUB`)
OpenType의 글리프 치환(Glyph Substitution) 표로, 언어·문자 피처(`ccmp`, `ljmo`, `vjmo`, `tjmo`)에 따라 입력 글리프를
변형·조합 글리프로 바꾼다. [OpenType, 한글 셰이핑과 CJK 슈퍼패밀리](hangul-encodings/outline-fonts.ko.md#4-opentype-한글-셰이핑과-cjk-슈퍼패밀리) 참고.

---

## 3. 이 저장소의 용어

### SVF (SVFN)
이 저장소의 바이너리 비트맵 폰트 형식(현행 **SVFN v3**, 매직 `SVFN`)이다. 1/2/8 bpp 완성형 페이스와 자모 세트 페이스,
잘라 저장한 글리프 레코드, 글리프별 `dy`를 지원한다. [SVF 명세](../spec/SVF.ko.md) 참고.

### 페이스 (SVF `.SVF` 파일, Face)
한 크기와 비트 깊이로 구운 `.SVF` 파일 하나(예: `svf/dos/NEODG16.SVF`)다. 완성형일 수도 자모 세트일 수도 있으며, 항상
자신의 라이선스 `.TXT`와 함께 다닌다. [SVF 명세](../spec/SVF.ko.md#한영-용어집) 참고.

### 타깃 종류 (Kind)
C 렌더러가 지원하는 `svf_target_kind` 출력 픽셀 형식이다(`MONO_PAGE`, `MONO_ROW`, `GRAY8`, `GRAY` 1/2/4/8비트,
`INDEXED8`, `RGB565`, `RGB555`, `XRGB8888`, `RGB888`, `COVERAGE_CB`).
[타깃: 픽셀 출력 버퍼와 콜백](c-renderer-guide/drawing-and-targets.ko.md#8-타깃-픽셀-출력-버퍼와-콜백) 참고.

### 조각 (Piece)
자모 세트 SVF 페이스 안에 평면 15(`U+F0000+n`) 코드 포인트로 저장된 초성·중성·종성 비트맵 하나다. 세 조각을 겹쳐 한글
음절 하나를 그린다. [SVF JSET 형식](jamo-sets/jset-format.ko.md#41-생각의-틀) 참고.

### 벌 (Set)
음절 안의 이웃 자모에 따라 골라 쓰는 위치별 자모 조각 묶음이다(예: `8×4×4`는 초성 8벌, 중성 4벌, 종성 4벌).
[벌: 자모의 모양은 놓인 자리에 따라 달라진다](jamo-sets/sets-and-systems.ko.md#22-벌-자모의-모양은-놓인-자리에-따라-달라진다) 참고.

### `JSET` (`JSET`)
SVF 파일 안에서 `(초성, 중성, 종성)` 쌍을 조각 글리프 ID로 매핑하는 자모 조합 블록이다. 버전 1은 바이트 표(기본),
버전 2는 비트 압축 표, 버전 3은 `JMAP`/`LIST`를 담는다. [SVF JSET 버전 1, 2와 BIG](jamo-sets/jset-format.ko.md) 참고.

### `JMAP` (`JMAP`)
JSET 버전 3의 음절→조각 직접 조회 표(11,172자 전체 dense 또는 KS 2,350자 등 부분 `SPARSE`)다. HangulTalk 7.1 `HTBL`처럼
갈래 규칙으로 깔끔히 줄어들지 않는 폰트에 쓴다. [버전 3: JMAP, LIST와 Seoul12](jamo-sets/jmap-and-list.ko.md) 참고.

### `LIST` (`LIST`)
`JMAP` 블록 안에 얹는 소형 예외 덮어쓰기 표(최대 255항목, `jamoexc.py`로 작성)다. 기본 JSET으로 대부분을 그리면서 어긋나는
몇 음절만 별도 조각 조합이나 통째 글리프로 대체한다. [버전 3: JMAP, LIST와 Seoul12](jamo-sets/jmap-and-list.ko.md) 및 [`jamoexc.py`](tools/jamo-hybrid-and-patch.ko.md#toolsjamoexcpy) 참고.

### `BIG` (`SVF_JSET_BIG`)
표준 JSET 한도(32/24/16벌, 12×12 갈래)를 최대 128/128/64벌, 19×28 갈래로 확장한 플래그다. `jamohybrid.py --big`으로
만들고 `SVF_JSET_BIG=1`로 빌드한 C 리더가 읽는다. [BIG: 한도만 넓힌다](jamo-sets/jset-format.ko.md#52-big-한도만-넓힌다) 참고.

### 초성 갈래와 종성 갈래 (Lead class and tail class)
같은 벌 선택 규칙을 공유하는 초성 묶음(**초성 갈래**, 표준 최대 12 / BIG 19)과 종성 묶음(**종성 갈래**, 표준 최대 12 /
BIG 28)이다. 19×28 전체를 다 펼치지 않아 JSET 표 크기를 줄인다. [벌과 실제 시스템](jamo-sets/sets-and-systems.ko.md) 및 [JSET 블록 배치](jamo-sets/jset-format.ko.md#42-블록-배치) 참고.

### 자모 분리 (Split)
완성형 한글 폰트를 재사용 가능한 초성·중성·종성 조각의 자모 세트로 분해하는 과정(`jamoset.py`, `jamovec.py`,
`jamohybrid.py`)이다. [자모 분리](jamo-split.ko.md)와 [자모 분리 실습 가이드](jamo-split-guide.ko.md) 참고.

### 자모 세트 (Jamo set)
플래그 비트 1이 켜진 SVF 페이스로, 자모 조각과 `JSET` 블록을 담아 현대 한글 11,172음절을 실시간으로 조합한다(보통 2,350자
완성형 페이스의 약 1/6 크기). [조합형과 자모 세트](jamo-sets.ko.md) 참고. 자모 세트를 가진 DOS 한글 BIOS 드라이버는 [DOS 한글 BIOS 드라이버](recipes/hangul-drivers.ko.md#hangul-drivers-summary)에 있다.

### 레시피 (Recipe)
아웃라인, BDF, DOS 원시, ROM, OS/2, Windows, 클래식 Mac 등 입력 형식별로 SVF 페이스를 만드는 검증된 명령 절차와 측정
기록(`docs/recipes/`)이다. 폰트 카드의 ROM은 [옴니 블랙박스 플러스](recipes/omni-blackbox.ko.md)의 경우다. [레시피 색인](recipes.ko.md) 참고.

### 메이커 (`SVF maker`, Maker)
입력 폰트 형식을 자동 감지해 이 저장소의 변환 도구를 실행하고 WebAssembly로 결과를 미리 보는 로컬 HTTP 서버(`maker/server.py`)와
Electron 데스크톱 앱(`desktop/`)이다. [데스크톱 앱](desktop-app.ko.md)과 [Maker 데스크톱](maker-desktop.ko.md) 참고.

### Approach P (`approach P`)
2026-10에 시도한 작은 크기 자모 분리 실험으로, 228개 특징 아래 원형 조각을 ±1 px 안에서 배치했다. 자동 판정기는 점수를 높게
주었지만 눈으로 확인해 망가진 조각을 가려낸 뒤 폐기했다. [겪은 문제와 배운 점](jamo-split/limits-and-lessons.ko.md#6-겪은-문제와-배운-점) 참고.

### 정체 관문 (Identity gate)
`jamohybrid.py`가 조각 병합 시 적용하는 구조적 검사(잉크량·크기·구멍·가로획·곁획·꼭지·기울기, `ㄲ`/`ㄸ`/`ㅃ` 막대 분리)로,
자모가 다른 글자처럼 무너지는 병합을 거부한다. [정체 관문](jamo-split/learned-split.ko.md#75-정체-관문) 참고.

### 합집합 잉크·고아 잉크 (Union / orphan ink)
자모 분리와 경계 상자 계산에서 **합집합 잉크(union ink)**는 모든 음절(또는 한 셀에 겹친 조각들)의 잉크를 합친 영역을,
**고아 잉크(orphan ink)**는 어느 자모 조각에도 깔끔히 귀속되지 못한 원본 픽셀(예: 자모 경계에서 닿은 획이나 초성에 흡수되어
비어 버린 중성 `ㅡ`)을 가리킨다. [자모 세트 맞추기](jamo-split/fitting.ko.md)와 [픽셀 맞춤이 잘못 나누는 이유](jamo-split/learned-split.ko.md#72-픽셀-맞춤이-잘못-나누는-이유) 참고.

### 오라클 (Oracle)
다른 구현의 출력을 바이트 단위로 검증하는 기준 참조 구현이다. 예를 들어 `tools/svfline.py`와 `tools/vesa_lines.py`가 C 렌더러와
DOS·WASM 포트의 픽셀 오라클 역할을 한다. [`tools/vesa_lines.py`](tools/inspection-and-build.ko.md#toolsvesa_linespy)와 [`c/README.ko.md`](../c/README.ko.md) 참고.

---

[한글 인코딩 입문](hangul-encodings.ko.md) · [조합형과 자모 세트](jamo-sets.ko.md) · [프로젝트 안내](../README.ko.md)
