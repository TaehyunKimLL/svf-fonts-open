[English](extraction.md) | **한국어**

# 바이너리와 ROM에서 폰트 찾기·잘라 내기

상위: [도구 목차](../tools.ko.md) · 이전: [검사·문서 그림·빌드·웹 도구](inspection-and-build.ko.md) · 다음: [레거시 포맷 리더(Mac·HWP)](legacy-readers.ko.md)

번호 참고 문헌(1–12)은 [참고 문헌](../tools.ko.md#11-참고-문헌)에 있다.

## 7. 파일 안의 폰트를 찾아 잘라 내기

실행 예는 [recipes/programs-and-drivers.ko.md](../recipes/programs-and-drivers.ko.md#claude와-함께-프로그램이나-데이터-파일-안의-폰트-찾기)(DOS TSR, DOS 드라이버),
[recipes/rom-86box.ko.md](../recipes/rom-86box.ko.md#한글-vga-폰트-rom-86box)(한글 VGA 폰트 ROM), [recipes/hangul-drivers.ko.md](../recipes/hangul-drivers.ko.md#hangul-drivers-summary)(DOS 한글 BIOS 드라이버)와 [recipes/os2.ko.md](../recipes/os2.ko.md#os2-한글-폰트완성형에서-완성형-페이스와-자모-세트-만들기)(OS/2)에 있다. 이 도구들은 바이트만 읽고
파일의 코드를 실행하지 않는다. 내려받은 파일에는 `python3 -I`로 실행하라.

### `tools/binscan.py`

**목적.** 어떤 파일(`.COM`/`.EXE`, TSR, ROM 덤프) 안에서 비트맵 폰트가 어디 있는지 찾고 오프셋에 있는 것을 그려, 사람이나
어시스턴트가 폰트가 어디서 시작하고 어떻게 저장되었는지 볼 수 있게 한다.

**상태.** 범용이다.

**입력.** 아무 파일. 글리프 기하: `--glyph WxH`, `--stride B`(기본은 글리프의 바이트 수), `--order rows`(행 우선, 한 행이 ceil(W/8)
바이트), `strips`(H 바이트짜리 8 픽셀 너비 스트립이 차례로: 한글 VGA 폰트 ROM과 6x2x1 폰트, jamoset의 `g_bytecols`), `cols`(열 우선, MSB가
위: Dokkaebi 프린터 배치), `bytecols`(W 바이트짜리 8행 띠, 바이트 하나가 한 열, 비트 7이 띠의 맨 위 행), `--lsb`(비트 0 = 왼쪽 픽셀,
`cols` / `bytecols`에서는 맨 위), `--invert`(잉크가 0 비트: 삼성 SPC-1500처럼 바탕으로 저장한 ROM). 여러 비트 타일(아케이드
스프라이트와 타일 ROM): `--gfx LAYOUT`, 프리셋 `WxHxN_packed_lsb` / `WxHxN_packed_msb`(픽셀당 N비트, 행 다음 행. `_lsb`는 바이트의 첫
픽셀이 낮은 비트: MAME의 `gfx_16x16x4_packed_lsb`) 또는 드라이버의 MAME `gfx_layout`(참고 문헌 9)을 `planes=..;x=..;y=..;inc=N`으로(타일 시작에서의
비트 오프셋, 비트 0은 첫 바이트의 MSB, `planes`는 펜의 높은 비트부터. MAME의 `STEP2` .. `STEP1024(start,step)`과 그 `_INV` 꼴(같은 오프셋을 거꾸로. MAME에는 `STEP2_INV`와 `STEP4_INV`가 있고, 더 큰 것도 받는다),
`RGN_FRAC(a,b)` = 파일의 a/b(비트), `+ - * /`, 앞에 0이 없는 10진수와 0x 16진. 목록은 중괄호와 C 주석을 빼고 옮긴다. 목록당 오프셋 1,024개,
중첩 32단계, 오프셋 2^36까지). 이때 파일은 ROM 영역이다(`rawcarve.py region`). 펜이 `--bg PEN`(0)이 아니면 잉크이고, `--fg PEN[,PEN...]`이
있으면 그 펜일 때만 잉크다(외곽선이 있는 글리프의 몸통. `--bg`와 `--fg`는 서로 다른 규칙이라 하나만, 그리고 `--gfx`와 함께만 준다). `--invert`는 잉크와 바탕을 바꾼다. `--glyph`의 기본은 타일 크기,
`--stride`의 기본은 `inc`다. `render`는 그리는 바이트만 읽고(`--count` 1..4096, `--cols` 1..64, `--scale` 1..32), `info`는
블록씩 읽는다.

**출력.** stdout의 텍스트. `render --png`는 회색조 PNG를 쓴다(zlib, Pillow 없음).

**사용법.**

    python3 tools/binscan.py info FILE [--block B]
    python3 tools/binscan.py runs FILE (--glyph WxH | --gfx LAYOUT [--bg PEN | --fg PENS]) [--invert] [--min N] [--max-change C] [--start O] [--length N]
    python3 tools/binscan.py sets FILE [--sets NI,NM,NF] [--slots SI,SM,SF] [--glyph WxH] [--invert] [--min-inked F] [--start O] [--length N]
    python3 tools/binscan.py ascii FILE [--height H] [--invert] [--start O] [--length N]
    python3 tools/binscan.py render FILE --offset O (--glyph WxH | --gfx LAYOUT [--bg PEN | --fg PENS]) [--invert] [--count N] [--cols C] [--png OUT --scale S]

기본값: `info --block 4096`, `runs --max-change 2.5`, `sets --sets 8,4,4 --slots 20,22,28`,
`ascii --height 16`. `sets`와 `ascii`의 `--limit N`은 출력 후보 묶음 수를 제한한다(20).
`render`의 기본값은 오프셋 0, 최대 64개 글리프, 너비 12 px 초과이면 8열(그 외 16열), 배율 3이다.

| 명령 | 출력하는 것 |
|---|---|
| `info` | 크기, 종류(적재 이미지와 LZEXE / PKLITE 표시가 있는 DOS MZ, `.COM`, ARJ, ZIP, 옵션 ROM `55 AA`), 파일과 바이트 크기가 맞는 배치, 블록별 엔트로피 지도(바이트당 8비트에 가까우면 압축됨) |
| `runs` | 글리프처럼 보이는 창(잉크 2-60 %, 행끼리 거의 변하지 않음)이 `--min`(32)개 이상 이어지는 구간 |
| `sets` | 원시 자모 조각 폰트의 모든 벌 슬롯 0이 빈 칸이고 다른 슬롯의 `--min-inked`(0.8) 이상에 잉크가 있는 오프셋. 가까이 붙어 통과하는 읽기 묶음 가운데 행이 바이트 이음매(x = 7 / 8)를 가로질러 붙어 있는 것을 고르고, 한 행씩 떨어져 같은 점수를 얻는 읽기들은 순위 없이 함께 나열한다(드라이버 코드나 따로 된 사본으로 정한다) |
| `ascii` | 8xH 영문 폰트의 오프셋: 공백은 빈 칸, `_`는 아래 3분의 1, `-`는 가운데, 0x21-0x7E는 잉크 있음. 묶음 가운데 첫 행이나 마지막 행에 잉크가 있는 글리프가 가장 적은 정렬 |
| `render` | 오프셋부터의 글리프를 번호와 파일 오프셋을 붙인 `#`/`.` 텍스트로, 또는 PNG로 |

`sets`와 `ascii`는 검색 창의 모든 바이트 오프셋을 시도한다. `runs`는 `--step` 간격의 위상을 검사한다. 기본값은 `rows`에서 `ceil(W/8)`, 다른 1 bpp 순서에서 `ceil(H/8)`, `--gfx`에서 타일 스트라이드이다. 모든 바이트 오프셋을 검사하려면 `--step 1`을 준다. `--start O` / `--length N`이 창을 정하고(출력하는 오프셋은 파일
오프셋 그대로), 16 MiB를 넘는 창은 거부한다(큰 파일은 겹치는 창으로 나눠 훑어라). `runs --gfx`는 파일 전체를 읽고(전체 파일도 16 MiB로 제한한다) 창만 훑는다. `runs`와 `render`(기본 `--count`)는 범위 전체가 파일 안에 있는 타일만 쓰며, `sets`는 `--gfx`, `--bg`,
`--fg`를 거부한다(먼저 `rawcarve.py ink`로 잉크 지도를 써라). 한글 VGA 폰트 ROM에는
`--order strips`를 쓴다. 종료 코드 0. argparse 오류(해석되지 않거나 네 키 가운데 하나가 없거나 `inc`가 바이트 단위가 아닌 `--gfx`
배치, 평면 밖의 바탕 펜이나 잉크 펜, 타일과 다른 `--glyph`, `--gfx` 없는 `--fg`, 0이나 음수인 `--block`, `--step`, `--stride`, `--glyph`,
`--count` ...)는 2. **내부 모듈.** 없음. **서드파티.** 없음. **테스트.** `tools/test_extract.py`. `tools/test_tiles.py`(`--invert`,
손으로 만든 타일에 대한 `--gfx` 프리셋과 드라이버의 배치 문자열, `--bg`, `--fg`, 거부).

### `tools/msx1_harvest.py`

**목적.** 한국 MSX1 한글 ROM(모아쓰기 모드)의 음절 배치를 openMSX에서 실행 중인 기계로부터 읽는다: 에뮬레이터가 모든 음절을 찍는 BASIC
프로그램을 치고, 화면마다 이름 표를 덤프한다(recipes/rom-msx.ko.md, 한국 MSX 폰트, MSX1).

**상태.** 특수 목적(대우 / 금성 MSX1 계열). 다른 기종용 틀이 된다.

**입력.** openMSX 기종 이름과 저장소 밖의 출력 접두어. 에뮬레이터는 `--emu DIR`(`DIR/root`에 푼 openMSX, 시스템 ROM은
`DIR/userdata/share/systemroms`) 또는 `--openmsx BIN`. `--first`, `--count`가 음절을 고른다(기본은 11,172자 전부).

**출력.** `PREFIX.tcl`(openMSX 스크립트), `PREFIX.index`(한 줄에 16진 코드 하나), `PREFIX.names`(77자 화면마다 768바이트. 마지막
화면은 그 마지막 음절로 채운다), `PREFIX.patterns`(2,048바이트), `PREFIX.png`(마지막 화면의 날 스크린샷). `msxfont.py msx1-verify`용.

**사용법.** `python3 tools/msx1_harvest.py MACHINE PREFIX (--emu DIR | --openmsx BIN) [--first N] [--count N] [--timeout 600]
[--script-only]`. `timeout T xvfb-run -a openmsx -machine MACHINE -script PREFIX.tcl`을 실행한다. ROM 코드는 에뮬레이터 안에서만
돈다. 저장소 안이거나 공백이나 Tcl 특수 문자가 든 접두어, 에뮬레이터 없음, 덜 된 수집(에뮬레이터의 마지막 줄과 함께)에는 메시지와
함께 종료 코드 1.

**내부 모듈.** 없음. **서드파티.** openMSX와 `xvfb-run`(실행할 때만). **테스트.** `tools/test_msx1_harvest.py`(저장 바이트, 화면과
채움, 치는 프로그램과 Tcl 스크립트, 거부. 에뮬레이터 없이).

### `tools/msxfont.py`

**목적.** 평범한 글리프 표가 아닌 한국 MSX 폰트: 대우 CPC-400 / 400S 완성형 폰트 ROM의 코드-슬롯 대응, 그리고 BIOS의 8x8 셀로
한글 ROM의 배치 규칙대로 만든 한국 MSX1 음절(recipes/rom-msx.ko.md, 한국 MSX 폰트).

**상태.** 특수 목적(한 기종 계열).

**입력.** `kfn-map`: 64 KB `CPC-400S.U44` 이미지(또는 그 마지막 16 KB, "Kanji control ROM"). `msx1`: 한국 MSX1 BIOS(`--offset`의
문자 표, 기본 0x1B49). `msx1-verify`: 에뮬레이터 수집 결과 `PREFIX.index`, `PREFIX.names`, `PREFIX.patterns`(셀 검사에는 `--bios`).

**출력.** `kfn-map`: `rawcarve.py bdf --chars map`이 읽는 `SLOT U+XXXX` 줄(드라이버의 목록 A와 B가 닿는 음절). `msx1`: 11,172 음절
(8x16 또는 16x16, 진행 폭 = 너비)과 ASCII 0x20-0x7E(8x8 셀을 `--ascii-top`행 아래에, 기본 8. `--ascent` 16)의 유니코드 BDF.
`msx1-verify`: 기계가 규칙대로 셀을 그린 음절 수와 BIOS와 같은 패턴 표 셀 수.

**사용법.** `python3 tools/msxfont.py kfn-map U44 -o MAP.txt`, `python3 tools/msxfont.py msx1 BIOS [--offset O] [--ascii-top N]
-o OUT.bdf`, `python3 tools/msxfont.py msx1-verify PREFIX [--bios BIOS]`. 크기가 맞지 않는 파일(읽기 전에 거부), 정렬된 목록이 아닌 시작 오프셋,
0..8 밖의 `--ascii-top`이나 0..16 밖의 `--ascent`, 비었거나 음절이 아닌 코드가 든 수집 색인, 모자란 이름 표, 2,048바이트가 아닌 패턴 표,
다른 음절, (`--bios`가 있으면) 커서 0xFF가 아닌 다른 셀에는 메시지와 함께 종료 코드 1.

**내부 모듈.** `binscan.py`, `rawcarve.py`. **서드파티.** 없음. **테스트.** `tools/test_msxfont.py`(합성 제어 ROM, 셀 표, 수집
결과. 배치의 경우들. `rawcarve.py bdf --chars map`).

### `tools/nkpspec.py`

**목적.** NKP 한글 TSR(1989년 허큘리스 한글 드라이버 NKP.COM V3.00, NKP3.COM)의 `rawcarve.py compose` 명세를 드라이버 자신의 표에서
쓴다: 조각 벌 레코드, 자모 표, 한글 루틴의 초성 벌 표와 중성 선택 표(recipes/programs-and-drivers.ko.md, NKP).

**상태.** 특수 목적(한 드라이버 계열). 다른 드라이버용 "드라이버 표에서 명세로" 스크립트의 모양을 보여 준다.

**입력.** 드라이버의 .COM 이미지. 표 주소는 그것을 쓰는 명령어 바이트로 찾거나(`find`) 메모리 주소로 준다(`--desc`, `--cho`,
`--jung`, `--jong`, `--iset`, `--med`. 파일 오프셋 = 주소 - 0x100).

**출력.** `find`: 표마다 한 줄(메모리 주소, 파일 오프셋. 영문 폰트도). `spec`: JSON 명세(오프셋과 규칙뿐): 플래그 비트 0이 켜진
레코드는 (끝 - 첫) / 2 행의 16 픽셀 조각, 꺼진 레코드는 한 바이트짜리 (끝 - 첫 + 1) / 2 행의 오른쪽(또는 왼쪽) 절반 조각. 초성 벌
표와 중성 표는 레코드를 바이트 오프셋으로 가리킨다(레코드 = 값 / 6). 종성 벌은 레코드 96.

**사용법.** `python3 tools/nkpspec.py find FILE`, `python3 tools/nkpspec.py spec FILE [--desc A ...] -o SPEC.json`. 표가 없거나
파일 밖이거나 NKP 모양이 아니면(자모 표가 유니코드 순서가 아님, 레코드 오프셋이 6의 배수가 아님, 0x100보다 작은 조각 주소, 행이 없는 16 픽셀 레코드) 메시지와 함께 종료 코드 1.

**내부 모듈.** 없음. **서드파티.** 없음. **테스트.** `tools/test_extract.py`(명령어 패턴과 표를 가진 합성 .COM. 명세의
기하와 조합한 음절).

### `tools/hangulbios.py`

**목적.** DOS 한글 BIOS 드라이버 세 가지의 `rawcarve.py compose` 명세와 `rawcarve.py bdf --chars map` 글리프 맵을 드라이버
자신의 표에서 쓴다([recipes/hangul-drivers.ko.md](../recipes/hangul-drivers.ko.md#hangul-drivers-summary)): 유진 "Graphic Hangul BIOS for VGA" 3.10a(`HANGUL.COM`, 8x2x4 자모 세트와
`HANJA.FNT`), 대우 HECON 4.00(`HECON.EXE`의 16 px 폰트 생성기 모듈, 행 잘림 10x4x4; `EH24.SYS`의 24도트 12x2x4 세트;
`HJ24.SYS`).

**상태.** 특수 목적(드라이버 계열 둘). `nkpspec.py`와 같은 종류다.

**입력.** `eugene`: .COM 이미지. 표 주소는 두 한글 루틴의 명령어 바이트에서 얻는다. `hecon16`: `HECON.EXE`. 모듈은 배너
"HanGeul font generator module for DAEWOO HECON"으로 찾는다(세그먼트는 그 0x10 바이트 앞에서 시작한다). `hecon24`:
`HECON.EXE`. 21 바이트 중성 표 둘이 벌 기준값 `00 1B 36 51 00 13 26 39 4C 5F` 뒤에 있다. `EH24.SYS`도 받으며, 배치대로
51,240 바이트여야 한다. `eugene-hanja`: `HANJA.FNT`(196,608 바이트, 빠진 글자 상자가 든 슬롯은 뺀다). `hj24`: `HJ24.SYS`
(416,232 바이트, 크기만 읽는다). `ksrows`는 파일을 받지 않는다. 서명 하나만 믿지 않는다: `eugene`은 표의 값을 모두 8x2x4
규칙과 맞춰 보고 316 글리프 폰트가 파일 안에 있는지 본다. `hecon16`은 모듈 헤더(파일 안에 드는 u16 크기, u16 0x10, 진입점
0x98, A4행 표), 선택 표가 초성 5 / 종성 4 벌을 쓰는지, 조각 벌 18개의 행이 16행 셀 안에 들고 서로 이어지며 레코드 표에서
정확히 끝나는지 본다. `hecon24`는 `hecon16` 검사를 모두 통과하는 MZ 프로그램과, 로드 이미지 안이면서 생성기 모듈 밖에 한 번만 나오는 벌 기준값을 요구한다.

**출력.** JSON 명세(오프셋과 규칙뿐, 글리프 없음) 또는 맵("GLYPH U+XXXX" 줄). `eugene-hanja`: 96 슬롯짜리 행 64개, CA..FD행
다음 A1..AC행, 슬롯 s = 둘째 바이트 A0 + s. `hj24`: 글리프 1부터 A4행을 뺀 A1..AC행의 KS C 5601-1987 기호(A2는 A2E5까지),
다음 한자 4,888자. `ksrows --rows A4[,A6]`: 글리프 0, 1, ...이 그 행들의 정의된 코드를 차례로(KS X 1001을 CP949로 풀므로
A4D4는 U+3164).

**사용법.** `python3 tools/hangulbios.py eugene|hecon16 FILE -o SPEC.json`, `python3 tools/hangulbios.py hecon24
HECON.EXE EH24.SYS -o SPEC.json`, `python3 tools/hangulbios.py eugene-hanja HANJA.FNT -o MAP`, `python3
tools/hangulbios.py hj24 HJ24.SYS -o MAP`, `python3 tools/hangulbios.py ksrows --rows A4 -o MAP`. 루틴, 배너, 헤더, 표가
없거나 기대한 모양이 아니거나, 오프셋이 파일 밖이거나, 파일이 배치의 크기가 아니면 출력 파일 없이 메시지와 함께 종료 코드 1.

**내부 모듈.** 없음. **서드파티.** 없음. **테스트.** `tools/test_hangulbios.py`(명령어 패턴, 모듈 헤더, 배너와 표를 가진 합성
이미지; `rawcarve.py compose`로 조합한 음절; 맵; 거부: 모듈 없는 배너, 잘린 모듈, 깨진 헤더·레코드·선택 표, 범위 밖이거나
틈이 있는 벌, 서명만 있는 조각, 두 번 나오는 서명, 틀린 파일 크기, 무작위 바이트).

### `tools/rawcarve.py`

**목적.** `binscan.py`로 찾은 폰트를 파일에서 잘라 다른 도구가 읽는 것으로 만든다: 날 바이트, 원시 8x16 영문 폰트, ASCII나 KS X 1001
음절의 유니코드 BDF, 또는 JSON 명세로 적은 규칙대로 조합한 자모 조각 폰트의 음절.

**상태.** 범용이다.

**입력.** 아무 파일. `region`에는 MAME 영역의 ROM 파일들, `compose`에는 명세(아래). 기하 옵션은 `binscan.py`와 같다(`--invert`,
`--gfx`, `--bg`, `--fg` 포함).

**출력.** `cut`: 그 바이트. `eng`: 4,096 바이트(8x16 글리프 256개. 8xH 폰트는 16행으로 채우고 위에 `--top`행), `--width 16`이면 8,192
바이트(16x16 글리프 256개, 한 행 2바이트). `--first C`는 오프셋에 있는 글리프의 코드, `--count N`은 읽을 글리프 수(나머지 코드는 빈 칸), `--invert`는 0 비트를 잉크로 읽는다. `region`: 각
묶음(`A,B[,C,D]`)의 파일을 `--unit` 1, 2, 4바이트씩 번갈아 엮고(MAME의 `ROM_LOAD16_BYTE` / `ROM_LOAD32_BYTE` = 1, `ROM_LOAD32_WORD` /
`ROM_LOAD64_WORD` = 2. 8, 16, 32는 글리프의 반쪽: 트라이젬 ELITE 카드는 글리프의 왼쪽 스트립을 칩의 아래 절반에, 오른쪽 스트립을 위
절반에 두므로 `cut`으로 나눈 뒤 `--unit 16`으로 잇는다) 묶음을 차례로 잇는다. `--swap`은 워드마다 두 바이트를 바꾼다(`ROM_LOAD16_WORD_SWAP`). 한 묶음의 파일은 크기가
같고 단위의 배수여야 하며, 최대 64 MiB(읽기 전에 파일 크기로 확인한다. 빈 묶음은 거부한다). `ink`: `--offset`부터의 글리프(`--count`, 기본은 들어가는 만큼
전부. 들어가는 것보다 많으면 거부한다)를 한 글리프에 ceil(W/8) x H
바이트인 평범한 1 bpp 행 우선 글리프로 차례로: 반전되었거나 스트립 순서이거나 여러 비트인 폰트를 `binscan.py sets`, `rawcarve.py cut` /
`eng` / `bdf`, `jamoset.py --layout 844`가 읽는 바이트로 만든다. `bdf`, `compose`:
`CHARSET_REGISTRY "ISO10646"`, `CHARSET_ENCODING "1"`, `PIXEL_SIZE` = 글리프 높이, `FONT_ASCENT` = `--ascent`(기본은 높이의 7/8,
올림)인 BDF. 모든 글리프가 셀 전체이며, 빈 KS 글리프는 뺀다.

**사용법.**

    python3 tools/rawcarve.py cut FILE --offset O --length N -o OUT
    python3 tools/rawcarve.py eng FILE --offset O [--height H] [--top T] [--first C] [--count N] [--width 8|16] [--invert] -o OUT
    python3 tools/rawcarve.py region FILE[,FILE...] [FILE[,FILE...] ...] [--unit 1|2|4|8|16|32] [--swap] -o OUT
    python3 tools/rawcarve.py ink FILE (--glyph WxH [--order O] | --gfx LAYOUT [--bg PEN | --fg PENS]) [--invert] \
        [--offset O] [--count N] -o OUT
    python3 tools/rawcarve.py bdf FILE [--offset O] (--glyph WxH | --gfx LAYOUT) [--invert] \
        --chars ascii|ks-hangul|ks-nonhanja|ks-nonhangul|ks-all [--first C] [--count N] \
        [--dense | --grid L0,T0,PITCH [--code euc|johab]] [--ascent A] -o OUT.bdf
    python3 tools/rawcarve.py bdf FILE [--offset O] --glyph WxH --chars map --map MAP.txt [--ascent A] -o OUT.bdf
    python3 tools/rawcarve.py compose FILE --spec SPEC.json|spc1500|sambo-elite [--invert] [--syllables ks|all] \
        [--eng FILE2 --eng-offset O --eng-height H --eng-top T] [--ascent A] -o OUT.bdf

`bdf --chars ks-*`는 각 KS X 1001 코드를 `--dense`(글리프 i = 그 집합의 i번째 코드: 2,350 음절 덤프) 또는 `--grid L0,T0,PITCH`(글리프 =
(lead - L0) x PITCH + (trail - T0): 전체 표는 `0xA1,0xA1,94`, 한글 VGA ROM은 `0x80,0x80,128`)로 놓는다(lead가 L0보다 작거나 trail이 T0 .. T0 + PITCH - 1 밖인 코드는 거부한다).
`ks-nonhangul`은 음절 행을 뺀 기호, 자모, 한자다. `--code johab`(`--grid`와 함께)은 기호와 한자를 EUC-KR 바이트 대신 조합형 코드(KS X
1001 부속서 3: 1-12행은 lead D9-DE, 한자는 E0-F9, lead 하나에 두 행, 앞 행은 trail 31-7E와 91-A0, 뒤 행은 A1-FE. 4행 자모는 표 자리
DAA1..를 그대로 쓴다)로 색인한다: 그 코드로 주소를 잡는 ROM은 `--grid 0xD8,0x00,256`. 음절 코드는 그런 코드가 없어 거부한다. `--chars map`은 `--map`의 `GLYPH U+XXXX` 줄마다
글리프 GLYPH를 U+XXXX에 놓는다(기계 자신의 순서인 폰트. `msxfont.py kfn-map`이 하나를 쓴다. UTF-8, `#` 주석. 잘못된 줄이나
파일 끝을 넘는 글리프는 파일과 줄을 밝혀 거부한다). 음수 오프셋,
1보다 작은 `--length` / `--stride` / `--count`, 음수 `--first`, 16행을 넘는 `--top` + `--height`는 거부한다. `cut`, `eng`, `bdf`는
쓰는 바이트만 읽고(글리프보다 짧은 `--stride`여도 마지막 글리프의 전체 범위까지), `compose`는 파일 전체(64 MiB까지)를 읽는다. 1..256 밖의 셀, 음수 조각, 없는 벌, 셀을 넘는 `--eng-top` +
`--eng-height`인 compose 명세는 메시지와 함께 거부한다. compose 명세는 조각 벌(`offset`,
`stride`, 저장된 조각이 셀의 어디로 가는지: `x`, `y`, `width`, `height`, `order`, 그리고 선택으로 `lsb`, `invert`, `bg` / `fg`가 있는
`gfx`, 폰트의 번호가 저장된 칸을 건너뛸 때 벌의 조각 번호를 다시 매기는 목록 `slots`. 최상위의 `"invert": true`나 `--invert`는 `"invert": false`라고 적지 않은 모든 벌과 `--eng` 폰트를 반전한다), 종성 없을 때와 있을 때 모음별 초성 벌, 모음별 중성
(벌, 조각)(ㄱ / ㅋ용 다른 표를 둘 수 있다: 8x4x4 규칙), 모음별 종성 벌 또는 벌 하나, 그리고 폰트 자신의 모음 순서를 적는다.
자모 번호는 유니코드의 번호다(형식은 모듈 docstring). `--spec spc1500`(이 이름은 언제나 내장 명세이며, 그 이름의 JSON 파일은 `./spc1500`)은 삼성 SPC-1500 한글 ROM의 내장
명세(`spc1500_spec`, MAME `spc1500.cpp`에서; 참고 문헌 10)이며, `ss150fnt.bin` .. `ss153fnt.bin`을 차례로 이은 32 KB 영역에 쓴다.
`--spec sambo-elite`(`sambo_elite_spec`)는 트라이젬(삼보) ELITE 한글 카드의 명세다: U18의 초성+중성 칸(조합형 필드로
`(i * 64 + v * 2 + 받침 유무) * 32`), U19의 종성(`f * 32`), `region U18 U19`가 쓰는 80 KB 영역에 쓴다([recipes/sambo-elite.ko.md](../recipes/sambo-elite.ko.md)).
`tools/specs/msx2-daewoo.json`은 대우 MSX2 자모 벌 폰트(CPC-300 / 400S ext ROM에서 잘라 낸 9,280바이트 블록, 레시피 참고)의 명세다.
`jamoset.py --layout spec`도 같은 명세를 읽는다. 잘못된 오프셋, 명세, 빈 결과에는 메시지와 함께 종료 코드 1.

`region --group FILE...`은 반복 가능한 묶음 입력이다. `bdf --name`의 기본값은 `carved`,
`compose --name`은 `composed`이다. `bdf`와 `ink`는 `--stride`, `--order`, `--lsb`도 받는다
(기본: 글리프 바이트 수, `rows`, 꺼짐). 쓰기 명령의 `-o`는 `--output`으로도 지정할 수 있다.

**내부 모듈.** `binscan.py`. **서드파티.** 없음. **테스트.** `tools/test_extract.py`(잘라 낸 8x4x4 폰트가 `jamoset.py`로
빌드된다. KS 격자 ROM. 8x4x4 규칙의 compose 명세가 jamoset의 조합과 같다. `tools/specs/msx2-daewoo.json`이 합성 블록에서 따로 적은
대우 규칙과 같다. `slots`). `tools/test_tiles.py`(`eng`, `ink`, `bdf`, `compose`를 거친
반전 폰트. `region`의 엮기, 묶음, 바꾸기. 묶음(packed)과 평면(planar) 타일의 `ink`와 `bdf`. 내장 `spc1500` 명세. `MAME_ROMS`가 있으면
실제 SPC-1500, Date Quiz Go Go, X Se Dae Quiz ROM을 해시로).

### `tools/os2dbcs.py`

**목적.** OS/2 "System DBCS" 폰트(`$korZN16.FNT`, `$korZN24.FNT`. 일본어와 중국어 것도 같은 형식)를 글리프 표로 푼다.

**상태.** 범용이다. 디코딩 형식은 모듈 docstring에 설명되어 있다.

**입력.** System DBCS 파일(헤더 "System DBCS NN"): 0x1A00부터 512 바이트 블록의 레코드. 각 레코드는 허프만 부호의 니블 열이며,
위 두 행의 문맥 표를 거쳐 되돌린다. 레코드는 블록을 넘지 않고 블록의 나머지는 0xFF 채움(글리프 번호 0xFFFF)이다. 헤더는 처음 0x1A00
바이트로 먼저 확인하고 나머지를 읽는다(16 MiB를 넘는 파일은 거부). 메시지와 함께 거부: 표보다 짧은 파일, 1..64 밖의 셀이나
ceil(w / 8) x h가 아닌 글리프당 바이트, 블록이나 파일을 넘는 레코드, 순서가 틀린 글리프 번호, 레코드 페이로드를 넘거나 마지막 바이트
전에 끝나는 부호(데이터와 맞지 않는 레코드 길이), 블록의 채움 표시 뒤의 0xFF 아닌
바이트나 블록 끝에서 잘린 레코드 헤더. 어떤 유효한 부호 열과 우연히 맞는 손상된 길이는 진짜와 가려낼 수 없다.

**출력.** `info`: 헤더(셀, 글리프당 바이트, 리드 바이트, 글리프 번호 범위, 레코드, 있는 음절). `table`: 글리프 번호 256..8997 전부를 차례로
(슬롯 8,742개, 없는 것은 빈 칸), 행 우선: A1A1부터의 KS X 1001 94 x 94 표로, `rawcarve.py bdf --grid 0xA1,0xA1,94`용.

**사용법.** `python3 tools/os2dbcs.py info FILE`, `python3 tools/os2dbcs.py table FILE -o OUT.bin`. 헤더가 없는 파일에는
메시지와 함께 종료 코드 1.

**내부 모듈.** 없음. **서드파티.** 없음. **테스트.** `tools/test_extract.py`(자체 부호표를 가진 합성 폰트: 이스케이프 부호 니블, 항등이 아닌 문맥 표, 여러 블록에 걸친 드문 글리프 번호, 잘못된 파일의 거부.
`JOHAB_FONTS`가 연구 트리를 가리키면 풀어 낸 진짜 `$korZN16.FNT`와 가, 각, 힝의 해시, 그리고 그 노트의 렌더와 가 / 힝 비교).

### `tools/tbmfont.py`

**목적.** 한글 Windows 3.1 / Windows 95의 `.TBM` 비트맵 폰트(`BT16.TBM`, `BT20.TBM`, `GULIM16.TBM`, `GULIM12.TBM`)의 헤더를 읽어
글리프 블록이 시작하는 곳을 `rawcarve.py bdf`용으로 출력하고, 기호와 한자 블록의 KS X 1001 슬롯 맵을 쓴다. 실행 예:
[recipes/windows.ko.md](../recipes/windows.ko.md).

**상태.** 특수 목적(한 폰트 형식). 파일 배치는 모듈 docstring에 설명되어 있다.

**입력.** TBM 파일(서명 "TTBITMAP VARIABLE-PITCH HANGEUL", 16 MiB를 넘는 파일은 거부): 셀 크기, 범위 레코드, 7 바이트 글리프 표.
메시지와 함께 거부: 서명이 없는 파일, 두 크기 필드가 다르거나 파일을 넘거나 앞 범위에 이어지지 않는 범위, 온전한 항목으로 나뉘지
않는 글리프 표, 범위에 들어가지 않거나 앞 글리프에 이어지지 않는 글리프.

**출력.** `info`: 크기, 셀, 범위, 글리프, 데이터의 범위와 그 뒤의 바이트, 크기별로 묶은 글리프, 그리고 128 + 8,366 배치이면 ASCII,
기호, 음절, 한자 블록의 오프셋. `map`: 지정한 블록(`--blocks symbols,hangul,hanja`, 기본값)에 대한 `rawcarve.py bdf --chars map`용
"GLYPH U+XXXX" 줄(코드 포인트로 풀리지 않는 슬롯은 뺀다).

**사용법.** `python3 -I tools/tbmfont.py info FILE`, `python3 -I tools/tbmfont.py map [--blocks B,...] -o MAP.txt`. 거부하는
파일에는 메시지와 함께 종료 코드 1.

**내부 모듈.** 없음. **서드파티.** 없음. **테스트.** `tools/test_tbmfont.py`(합성 12, 16, 20 px TBM 파일: 배치, 거부, 슬롯 맵,
페이스까지 가는 레시피의 명령, `doc_figures_windows.py --check`).

### `tools/doc_figures_windows.py`

**목적.** [recipes/windows.ko.md](../recipes/windows.ko.md)의 샘플 그림을 그린다. 레시피가 만드는 페이스마다 하나: Windows 3.1 TBM
폰트 BT16과 BT20, Windows 95 TBM 폰트 GULIM16과 GULIM12, Windows 95 `gulim.ttc`의 굴림 16, 12 px 스트라이크, Windows XP 폰트의
굴림 12 px와 바탕 16 px 스트라이크.

**상태.** 특수 목적(문서).

**입력.** 폰트 파일을 인수로 받는다(`--bt16`, `--bt20`, `--gulim16`, `--gulim12`, `--win95-gulim`, `--xp-gulim`, `--xp-batang`).
스크립트에는 폰트 경로가 없고, 준 폰트만 그린다. 페이스마다 임시 폴더에서 레시피의 명령(`tbmfont.py`, `rawcarve.py bdf --invert`,
`bdfface.py`, `mkfont.py`)을 `python3 -I`로 실행해 만든다.

**출력.** `docs/images/recipes/windows/`의 PNG 파일(8비트 회색, 흰 바탕에 검은 글자, 픽셀마다 2배, 메타데이터 없음): 페이스마다
네 줄(한국어 팬그램 두 줄, 영문 한 줄, ASCII 기호와 KS X 1001 기호 16자), 그리고 그림마다 크기와 페이스에 없는 샘플 글자를 알리는
한 줄.

**사용법.**

    python3 -I tools/doc_figures_windows.py [--bt16 F] [--bt20 F] [--gulim16 F] [--gulim12 F] [--win95-gulim F] [--xp-gulim F] [--xp-batang F] [--out DIR] [--check]

`--check`는 메모리에서 그려 `DIR`의 파일과 바이트 단위로 비교한다(다르거나 파일이 없으면 종료 코드 1). TTC 그림은 Pillow와 그
FreeType에 따라 달라진다(출력한다). 저장소의 그림은 Pillow 10.2.0과 FreeType 2.13.2로 만들었다.

**내부 모듈.** `tbmfont.py`, `svfline.py`, `binscan.py`(그리고 실행하는 도구들). **서드파티.** Pillow(`mkfont.py`를 거쳐).
**테스트.** `tools/test_tbmfont.py`(합성 BT16), `--check`.

### `tools/doc_figures_sambo.py`

**목적.** [recipes/sambo-elite.ko.md](../recipes/sambo-elite.ko.md)의 샘플 그림을 그린다: 트라이젬(삼보) ELITE 한글 카드의 EPROM에서
레시피가 만드는 페이스로 쓴 네 줄과 글리프 판 셋(U18의 초성 ㄱ 칸, U19의 종성, U22의 첫 한자).

**상태.** 특수 목적(문서). `tools/doc_figures_windows.py`의 짝으로, 그 `draw`와 `write_or_check`를 쓴다(2배, 흰 바탕에 검은 글자).

**입력.** `--roms DIR`: 덤프 일곱 개가 레시피의 이름(`M27512@DIP28_ELITE_U18.BIN`, `M27128A@DIP28_ELITE_U19.BIN`,
`M27512@DIP28_ELITE_U21.BIN` .. `U25.BIN`)으로 든 폴더. 스크립트에는 경로가 없다. 페이스는 임시 폴더에서 레시피의 명령(`rawcarve.py
region`, `eng`, `compose --spec sambo-elite`, `cut`, `region --unit 16`, `bdf --code johab`, `bdfface.py`, `mkfont.py
--only-listed`)을 `python3 -I`로 실행해 만든다.

**출력.** `docs/images/recipes/sambo-elite/`의 `sambo-elite-text.png`, `sambo-elite-u18-row.png`, `sambo-elite-u19-finals.png`,
`sambo-elite-hanja.png`(8비트 회색, 메타데이터 없음)와 그림마다 한 줄.

**사용법.**

    python3 -I tools/doc_figures_sambo.py --roms DIR [--out DIR] [--check]

`--check`는 메모리에서 그려 `--out`의 파일과 바이트 단위로 비교한다(다르거나 파일이 없으면 종료 코드 1).

**내부 모듈.** `doc_figures_windows.py`(그리고 그것을 거쳐 `svfline.py`, `binscan.py`). **서드파티.** Pillow(`mkfont.py`를 거쳐).
**테스트.** `tools/test_recipes.py`(`SamboElite`, 합성 칩), `--check`.

### `tools/doc_figures_hbios.py`

**목적.** [recipes/dos-fonts.ko.md](../recipes/dos-fonts.ko.md#ibm-pc-dos-한글-hbios-v30)의 "IBM PC DOS 한글 (HBIOS V3.0)" 절의 샘플
그림을 그린다: 한국IBM HBIOS V3.0 디스크의 고딕 16 px, 명조 16 px, 명조 24 px 자모 세트와 같은 24 px 파일의 완성형 음절 2,350자.

**상태.** 특수 목적(문서). `tools/doc_figures_windows.py`의 짝으로, 같은 네 줄, 그리기, `--check`(그 `draw`와 `write_or_check`)를 쓴다.

**입력.** `--disk DIR`: 디스크의 폰트 파일이 제 이름으로 든 폴더(`$KGOZN16.FNT`, `$KMYZN16.FNT`, `$KMYZN24.FNT`, `$KSAHN16.FNT`,
`$KROHN16.FNT`, `$KROHN24.FNT`, `$KSPHJ16.FNT`, `$KSPHJ24.FNT`). 스크립트에는 경로가 없고, 파일이 없는 그림은 건너뛴다. 페이스마다
임시 폴더에서 레시피의 명령(`jamoset.py --layout 844` / `844-hbios24 --eng ... --symbols`, `rawcarve.py bdf`, `bdfface.py`, 기호는
`tbmfont.py map` + `rawcarve.py bdf --chars map` + `mkfont.py --only-listed`)을 `python3 -I`로 실행해 만든다. `HBIOS.EXE`와
드라이버는 읽지 않는다.

**출력.** `docs/images/recipes/dos/`의 `hbios-gothic16.png`, `hbios-myeongjo16.png`, `hbios-myeongjo24.png`,
`hbios-myeongjo24-precomposed.png`(8비트 회색, 흰 바탕에 검은 글자, 2배, 메타데이터 없음)와 그림마다 한 줄.

**사용법.**

    python3 -I tools/doc_figures_hbios.py --disk DIR [--out DIR] [--check]

`--check`는 메모리에서 그려 `--out`의 파일과 바이트 단위로 비교한다(다르거나 파일이 없으면 종료 코드 1).

**내부 모듈.** `doc_figures_windows.py`(그리고 그것을 거쳐 `tbmfont.py`, `svfline.py`, `binscan.py`). **서드파티.** Pillow
(`mkfont.py`를 거쳐). **테스트.** `tools/test_tbmfont.py`(합성 HBIOS 디스크), `--check`.

---

상위: [도구 목차](../tools.ko.md) · 이전: [검사·문서 그림·빌드·웹 도구](inspection-and-build.ko.md) · 다음: [레거시 포맷 리더(Mac·HWP)](legacy-readers.ko.md)
