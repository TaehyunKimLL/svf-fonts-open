[English](hangul-drivers.md) | **한국어**

# 레시피: DOS 한글 BIOS 드라이버

1989-1996년의 DOS 한글 드라이버 넷을 폰트를 찾아 읽는다: 유진 "Graphic Hangul BIOS for VGA"(프로그램 안의 8x2x4 자모 세트와 한자 파일), 현대 Super-PC 드라이버(폰트 없음: 화면 하드웨어에 있다), 대우 HECON 4.00(프로그램 안의 행을 잘라 낸 16 px 자모 세트, 24도트 자모·기호·한자 파일), 삼성 SVB-6120A VGA 드라이버(폰트 없음: 카드의 폰트 ROM에 있고, 여기서는 86Box ROM 묶음에서 읽는다).

**시작 전에.** 명령은 [색인](../recipes.ko.md)에서처럼 `$OUT`을 정하고 프로젝트 루트에서 실행한다. 모든 페이스는 [페이스 점검](../recipes.ko.md#페이스-점검)의 점검으로 끝난다. 방법, 도구, 프롬프트는 [프로그램과 드라이버 안의 폰트](programs-and-drivers.ko.md)와 같고, `$OUT/ks.txt`(KS X 1001 음절 2,350자)도 거기서 만든다. `$OUT/ksall.txt`는 같은 한 줄 명령에 `NAMED_RANGES['ksx1001']`(기호, 자모, 음절, 한자)을 쓴 것이다. 프로그램과 폰트 파일은 독점물이라 따로 마련한다. 이 문서는 이름, 크기, SHA-256으로만 가리킨다. 파일은 바이트로만 읽었고(`python3 -I`, `objdump -D -b binary -m i8086`) 실행하지 않았다.

위로: [레시피 색인](../recipes.ko.md) · 관련 문서: [프로그램과 드라이버 안의 폰트](programs-and-drivers.ko.md), [한글 VGA 폰트 ROM (86Box)](rom-86box.ko.md), [DOS 시대 원시 폰트](dos-fonts.ko.md), [도구 설명서](../tools.ko.md).

<a id="hangul-drivers-summary"></a>

## 요약

소유자가 2026-11-29에 올린 입력:

| 항목 | 파일 | 바이트 | SHA-256 |
|---|---|---:|---|
| 1. 유진 Graphic Hangul BIOS 3.10a (`hangul.rar`, 128,409 B) | `HANGUL.COM` | 52,502 | `acf24afa07919f5a54a27cddf162fd65353ed407281d5f3a935991a9e8797e58` |
| | `HANJA.FNT` | 196,608 | `064030a3d544dd45bfd01d324107e4f5215350c52ead91ac0cf936f6e5fd7ce1` |
| 2. 현대 Super-PC 한글 디바이스 드라이버 2.00 | `HECON.SYS` | 39,763 | `37528444d8a3772dda99dfee237beec19bbca789f3a05ff1dc4ccac7dbfa2d61` |
| 3. 대우 HECON 4.00 (`hecon4.rar`, 247,705 B) | `HECON.EXE` | 83,040 | `85854f286b251c809ac4244b56054a6ff42ab1d502298f592bdf6a2a08adec56` |
| | `EH24.SYS` | 51,240 | `131b0c50cad125c5b0c57cedf8fd4e1b11cc56f0e9d85ef374d367cc98fe3de1` |
| | `HJ24.SYS` | 416,232 | `41cb731f72e81c836ff33932ce5aa7856b918b5fbad93379fa1a9b80d6d23d3f` |
| 4. 삼성 SVB-6120A VGA (`SVB-6120A.7z`, 22,483 B) | `KVGACON.COM` | 50,356 | `41b34764ca254fefc737b1ef41c10b0618fa58b59a044acc0e9abe354483bc0f` |
| | `KVGACON.SYS` | 50,448 | `172968f666460404152ed10b062bbfac813e94ffcd32a1a62af4fa2c73cae5a8` |

각 항목에 든 것과 만든 것(크기는 SVF 파일; "정확"은 자모 세트가 음절 11,172자 모두를 드라이버 자신의 규칙으로 한
`rawcarve.py compose`와 똑같이 조합한다는 뜻):

| 항목 | 찾은 폰트 | 만든 페이스 |
|---|---|---|
| 1 | `HANGUL.COM` 안: 8x16 영문, 16 px 8x2x4 자모 세트(글리프 316개, 10,112 B); `HANJA.FNT`: 16x16 한자, 기호, 자모(슬롯 6,144개) | `EUGENE16J` 13,824 B 정확; `EUGENE16` 122,652 B; 한자 포함 `EUGENE16H` 419,496 B |
| 2 | 없음(화면 어댑터의 문자 발생기에 있다) | 없음 |
| 3 | `HECON.EXE` 안: 16 px 10x4x4 행 잘림 자모 세트(조각 382개), A4행과 A6행; `EH24.SYS`: 12x24 영문, 24도트 12x2x4 자모 세트, A4행과 A6행; `HJ24.SYS`: 24x24 기호와 한자(글리프 5,781개) | `HECON16J` 16,868 B 정확; `HECON24J` 23,172 B 정확; `HECON16` 122,968 B; `HECON24H` 740,440 B |
| 4 | 드라이버에는 없음; 카드의 512 KB 폰트 ROM(`svb6120a_font.rom`, 86Box ROM 묶음) | `SVB16` 124,772 B; `SVB16H` 421,724 B; 맞춘 `SVB16J` 18,480 B |

자모 세트 규칙은 드라이버 코드에서 `tools/hangulbios.py`로 얻는다. 이 도구가 표를 읽어 `rawcarve.py compose` 스펙(오프셋과
규칙뿐, 글리프는 없음)과 한자 파일의 글리프 맵을 쓴다.

<a id="eugene-graphic-hangul-bios"></a>

## 1. 유진 Graphic Hangul BIOS for VGA 3.10a (HANGUL.COM)

**정체.** `HANGUL.COM`(1995-05-05)은 "Graphic Hangul BIOS for VGA. Version 3.10a, Copyright (C) Eugene Electronics
Corp. 1995"와 "HANGUL BIOS already installed"를 찍는다. 옵션은 /K1-/K3(한글·한자 키), /M0 완성형, /M1 조합형, /C,
/U다. VGA용 그래픽 모드 한글 TSR이다. Eugene Electronics(유진전자?)나 이 프로그램을 다룬 웹 자료는 찾지 못했다. 만든 곳과
번들은 확인되지 않았다. 삼성 `KVGACON.COM`(항목 4)과 긴 코드 구간을 공유한다. `HANGUL.COM` 0x838 / `KVGACON.COM`
0xba4에서 4,802 바이트가 같고 KS-조합형 변환표도 같으므로, 한 코드 기반이 둘을 만들었다(추정).

**여는 파일.** `HANGUL.CFG`(10 바이트), 다음 `HANGUL.FNT`: (CFG의 바이트 4) x 10,112로 찾아가 10,112 바이트를 내장
한글 폰트 위에 읽는다. `ENGLISH.FNT`: (바이트 3) x 1,536, 8x16 폰트의 글리프 0x20-0x7F 위에 읽는다. 그다음
`HANJA.FNT`를 할당한 메모리로 읽는다("HANJA.FNT file was not loaded."). `HANGUL.FNT`, `ENGLISH.FNT`, `HANGUL.CFG`는
올린 파일에 없다. 한글에는 손실이 없다: 이들은 같은 배치의 다른 글꼴을 모은 선택 파일이고, `HANGUL.COM`이 완전한 기본
글꼴을 스스로 싣는다.

**안에 든 폰트.**

    python3 -I tools/binscan.py ascii HANGUL.COM                  # offset 0x83bf, edge 5: 8x16, 256 glyphs
    python3 -I tools/binscan.py sets HANGUL.COM --sets 8,2,4      # 0x93bd, 0x93bf tie (a row apart)

폰트는 슬롯 20개짜리 초성 벌 8개, 22개짜리 중성 벌 2개, 28개짜리 종성 벌 4개이고, 글리프마다 32 바이트, 벌마다 슬롯 0이
비어 있다: 글리프 316개, 10,112 바이트가 파일 0x93bf에, 영문 폰트 바로 뒤(0x83bf + 4,096)에 있다. 동점은 코드가 가른다:
두 한글 루틴이 조각 오프셋에 0x94bf(주소 = 파일 + 0x100)를 더하고, 로더도 `HANGUL.FNT`를 0x94bf로 읽는다. 루틴(메모리
주소 0x6d9c와 0x6dcc; 아래 표 주소도 메모리 주소다)은 조합형 코드를 5비트 필드로 나누고 각각을 32워드 표에서 찾는다:
중성별 초성 벌(받침 없음 0x6c1a, 있음 0x6c5a), 초성 조각(0x6cda), 중성 조각(0x6d1a; 중성 벌 0은 받침 없을 때 0xa8bf,
벌 1은 있을 때 0xab7f), 중성별 종성 벌(0x6c9a), 종성 조각(0x6d5a; 종성은 0xae3f부터). 규칙(유니코드 중성 순서
ㅏㅐㅑㅒㅓㅔㅕㅖㅗㅘㅙㅚㅛㅜㅝㅞㅟㅠㅡㅢㅣ):

| | ㅏ..ㅖ, ㅣ | ㅗ ㅛ ㅡ | ㅜ ㅠ | ㅘ ㅙ ㅚ ㅢ | ㅝ ㅞ ㅟ |
|---|---|---|---|---|---|
| 초성 벌, 받침 없음 | 0 | 1 | 2 | 3 | 4 |
| 초성 벌, 받침 있음 | 5 | 6 | 6 | 7 | 7 |

중성 벌은 받침이 없으면 0, 있으면 1이다(ㄱ/ㅋ 변형 없음). 종성 벌은 ㅏㅑㅘ 뒤 0, ㅓㅕㅚㅝㅟㅢㅣ 뒤 1, ㅐㅒㅔㅖㅙㅞ 뒤 2,
ㅗㅛㅜㅠㅡ 뒤 3이다. ㄱ/ㅋ 중성 벌을 뺀 8x4x4 규칙이다. HECON의 16 px 폰트(항목 3)도 받침 없는 경우와 종성 벌 표가 같다.

![HANGUL.COM의 조각 벌 14개, 한 줄에 하나](../images/recipes/hangul-drivers/eugene-pieces.png)

`HANJA.FNT`는 16x16 글리프 6,144개다(32 B, 한 행 2 바이트). 96 슬롯짜리 행 64개로, CA..FD행(한자 4,888자) 다음
A1..AC행(기호와 A4행 자모)이다. 슬롯 s는 둘째 바이트 A0 + s이고, 슬롯 0과 95(그리고 폰트에 없는 코드 A2E6 €, A2E7 ®)에는
빠진 글자 상자가 있다. 코드가 아니라 내용에서 읽었다(글리프 0이 상자, 글리프 1이 伽 CAA1, 빈 글리프는 A1A1과 A4D4).

**변환.**

    python3 -I tools/hangulbios.py eugene HANGUL.COM -o $OUT/eugene.json
    python3 -I tools/rawcarve.py compose HANGUL.COM --spec $OUT/eugene.json --eng HANGUL.COM --eng-offset 0x83bf -o $OUT/eugene-ks.bdf
    python3 -I tools/rawcarve.py eng HANGUL.COM --offset 0x83bf -o $OUT/eugene-eng.raw
    python3 tools/bdfface.py --hangul $OUT/eugene-ks.bdf --ascii $OUT/eugene-ks.bdf --cell 16x16 --chars-from $OUT/ks.txt -o $OUT/EUGENE16.SVF
    python3 tools/jamoset.py --layout spec --spec $OUT/eugene.json HANGUL.COM --eng $OUT/eugene-eng.raw --check -o $OUT/EUGENE16J.SVF
    python3 -I tools/hangulbios.py eugene-hanja HANJA.FNT -o $OUT/eugene-hanja.map
    python3 -I tools/rawcarve.py bdf HANJA.FNT --offset 0 --glyph 16x16 --chars map --map $OUT/eugene-hanja.map -o $OUT/eugene-hanja.bdf
    python3 tools/bdfface.py --hangul $OUT/eugene-ks.bdf $OUT/eugene-hanja.bdf --ascii $OUT/eugene-ks.bdf --cell 16x16 \
        --chars-from $OUT/ksall.txt --symbols -o $OUT/EUGENE16H.SVF
    python3 tools/jamoset.py --layout spec --spec $OUT/eugene.json HANGUL.COM --eng $OUT/eugene-eng.raw \
        --base $OUT/EUGENE16H.SVF --check -o $OUT/EUGENE16JH.SVF

| 페이스 | 바이트 | 글리프 | 비고 |
|---|---:|---:|---|
| `EUGENE16J`(자모 세트, 드라이버 규칙) | 13,824 | 397 | 조각 302개(8/2/4 벌), ASCII 95개; 음절 11,172자 모두 정확; 잉크 572 |
| `EUGENE16`(완성형) | 122,652 | 2,447 | 음절 2,350자; `width=144 ascent=14 descent=2`, 잉크 572 |
| `EUGENE16`의 8x4x4 맞춤(`--layout 844 --from-svf`) | 16,476 | 441 | IoU 1.000, 2,350자 모두 정확(8x2x4는 8x4x4 안에 든다) |
| `EUGENE16H`(완성형 + `HANJA.FNT`) | 419,496 | 8,317 | + 한자 4,888자, 기호 891자, 자모 93자(`map` 글리프 5,874개 중 잉크 있는 것 5,872개) |
| `EUGENE16JH`(자모 세트 + `HANJA.FNT`) | 310,744 | 6,269 | 음절 11,172자 모두 정확 |

![EUGENE16JH: 가 한 글 뷁 똠방각하 ABC 123 / 大韓民國 漢字 ①②③ ㉠㉡ ←→](../images/recipes/hangul-drivers/eugene16-line.png)

<a id="hyundai-super-pc-hecon-sys"></a>

## 2. 현대 Super-PC 한글 디바이스 드라이버 2.00 (HECON.SYS)

**정체.** DOS 디바이스 드라이버(헤더 `CON`): "HYUNDAI SUPER-PC HANGUL DEVICE DRIVER 2.00", "Copyright: Hyundai
Electronics Industries Co.,Ltd. 1989"("현대전자 SUPER-PC 한글 DEVICE DRIVER 2.00"), "Programmed by Han, Yong Hee".
`UDCCON.SYS`(사용자 정의 문자)를 읽고, 모노 모드에서 컬러 소프트웨어를 돌리기 전에 "MODE CO80"을 실행하라고 경고한다.
현대 Super-16 계열은 1988년부터 나온 국산 XT/AT 호환기다([Super-16TE, tietokonemuseo](https://www.tietokonemuseo.net/?p=8489)).
1994년 기사는 현대를 포함한 PC 업체 열 곳이 1989년에 한글 BIOS 표준에 합의했다고 전한다([전자신문](https://m.etnews.com/199408260005)).
이 드라이버나 Super-PC의 한글 화면 하드웨어를 다룬 자료는 찾지 못했다: 확인되지 않음.

**안에 폰트가 없다.** `binscan.py sets`(8x4x4, 8x2x1, 8x2x4, 10x2x4, 6x2x1), `ascii`(높이 16, 14, 8), `runs`(16x16,
8x16)가 아무것도 찾지 못하고, 파일 전체를 띠로 그려도 코드와 표뿐이다(엔트로피는 내내 5.8-7.2). 코드는 하드웨어로
그린다: MDA/Hercules 포트 0x3B8(모드), 0x3BA(상태)와 포트 0x3BD를 쓰고, 세그먼트 A000에서 글리프를 읽고 쓰는 루틴이
둘 있다. 0x53c8은 글리프를 한 행씩 읽고(`out 0x3bd`마다 행을 고르고 A000:코드에서 한 바이트를 읽는다), 0x5470은
`UDCCON.SYS`의 사용자 정의 코드(첫 바이트 C9와 FE)에 32 바이트를 쓴다. 그러니 한글 폰트는 이 파일이 아니라 화면 어댑터의
문자 발생기(ROM, 사용자 정의 문자용 RAM)에 있다. 포트 0x3E0-0x3EE는 실시간 시계다("Invalid RTC date").

**없는 것.** 현대 Super-PC 한글 화면 어댑터의 폰트 ROM과 `UDCCON.SYS`. 86Box ROM 묶음에는 한글 폰트가 없는 현대
Super-16T 기계 BIOS만 있다([한글 VGA 폰트 ROM](rom-86box.ko.md#한글-vga-폰트-rom-86box)). 변환할 것이 없다.

<a id="daewoo-hecon-4"></a>

## 3. 대우 HECON 4.00 (HECON.EXE, EH24.SYS, HJ24.SYS)

**정체.** `HECON.EXE`(MZ, 83,040 바이트, 내부 이름 "DaewooHbios"): "Hangeul/Hanja BIOS v4.00.17, Copyright (C) 1991
DAEWOO TELECOM", 버전 "DAEWOO 4.00.17", "KS C 5842-1993". `EXTCON.SYS`, `UDCCON.SYS`, `HMYUNGJO.SYS`, `HGOTHIC.SYS`,
`EH24.SYS`, `HJ24.SYS`를 연다. 대우통신은 대우 PC를 만들었고 1994년 확장 한글 BIOS 표준에 서명했다([전자신문](https://m.etnews.com/199408260005)).
HECON 자체를 설명한 자료는 없다: 문자열 밖으로는 확인되지 않음.

**프로그램.** MZ 헤더는 512 바이트다(파일 오프셋 = 이미지 오프셋 + 0x200). 설치 코드가 비디오 모듈 7개의 사슬(이미지
0x10470-0x13dd0; 포트 0x258 / 0x658로 대우 폰트 ROM을 읽고, 이 파일의 폰트는 읽지 않는다)과 파일 0xe0d0의 "HanGeul font
generator module for DAEWOO HECON v1.00, (C) 1991 DAEWOO TELECOM"(0x2592 바이트: `u16 size, u16 0x10`, 버전 01 00 00,
진입점 0x98, A4행 표 0x19d2)을 잇는다. 생성기는 초성 0..18, 중성 0..20, 종성 0..27을 받아 비운 16x16 셀에 행 잘림
조각을 OR한다:

- 4 바이트 레코드(`u8` y 바이트 오프셋 = 한 행 2, `u8` 행 수, `u16` 모듈 오프셋)가 모듈 0x198a(초성 벌 10개), 0x19b2(중성
  4개), 0x19c2(종성 4개)에 있다;
- 초성 벌 = 모듈 0x6e 표를 중성으로 찾은 값(받침 있으면 +5): 받침 없을 때는 항목 1의 분류, 있을 때는 같은 다섯 분류(항목
  1은 셋으로 합친다); 중성 벌 = ㄱ/ㅋ인지, 받침이 있는지; 종성 벌 = 0x83 표를 중성으로(항목 1과 같다);
- 벌(파일 오프셋 / 행 수 / 시작 행): I0 0xe248 10/2, I1 0xe3c4 8/2, I2 0xe4f4 7/1, I3 0xe5fe 8/2, I4 0xe72e 8/1,
  I5 0xe85e 8/2, I6 0xe98e 7/1, I7 0xea98 7/1, I8 0xeba2 6/1, I9 0xec86 6/1; M0 0xed6a, M1 0xefb6 14/1; M2 0xf202, M3
  0xf3a6 10/1; F0-F3 0xf54a, 0xf68e, 0xf7d2, 0xf916 6/9. 조각 382개; 벌 크기가 레코드 사이 공간을 정확히 채운다.

그 밖에: A4행(16x16 글리프 94개, A4D4는 빈칸)이 파일 0xfaa2에, 빠진 글자 상자가 0x9ac0에, A6행(괘선 68개)이 0x9ae0에
있다. 영문 폰트는 없다: HECON은 VGA BIOS의 8x16 폰트를 쓰고(INT 10h AX=1130h BH=6), 자기 글리프 29개(파일 0x77b8의
464 바이트)를 텍스트 코드 0x00-0x1C에 올린다. 0xaddf와 0xadfa의 16x16 "runs"는 표다.

![HECON.EXE의 행 잘림 조각 벌 18개, 각자의 행에 그림](../images/recipes/hangul-drivers/hecon-pieces.png)

`EH24.SYS`(헤더 없음): 0x3000까지 16x24 영문 글리프 256개(48 B, 잉크는 왼쪽 12열, 0x5C에 ₩가 있는 CP437), 다음 24x24
글리프 541개(72 B): 21개짜리 중성 벌 2개(0, 21), 27개짜리 종성 벌 4개(42 + 27k), 19개짜리 초성 벌 12개(150 + 19k),
A4행(378-471, A4D4는 빈칸), 상자(472), A6행(473-540). 규칙은 `HECON.EXE`의 24도트 루틴(이미지 0x9404)이다: 중성 벌 =
받침 여부; 종성 벌과 초성 벌은 벌 기준값 `00 1B 36 51 00 13 26 39 4C 5F`(파일 0x96d8) 뒤의 21 바이트 표 둘에서 중성으로
찾는다; 받침이 있으면 초성 +6. `HJ24.SYS`(헤더 없음): 24x24 글리프 5,781개: 글리프 0은 상자, 1-892는 A4행을 뺀
A1-AC행의 KS C 5601-1987 기호(코드 순, A2행은 A2E5까지), 893-5780은 한자 4,888자 CAA1-FDFE(大 D3DE는 글리프 1800).

![EH24.SYS의 24도트 조각](../images/recipes/hangul-drivers/eh24-pieces.png)

**없는 것.** `HMYUNGJO.SYS`와 `HGOTHIC.SYS`: 로더는 16 바이트를 읽어 워드 0 = 파일 길이(64 KB 미만)를 요구하고 헤더
바이트 4-6을 버전 글자에 복사한다. 내장 생성기 모듈의 헤더와 같으므로, 명조와 고딕 생성기 모듈(코드와 조각)을 바꿔
끼우는 파일이다(추정). `UDCCON.SYS`는 7,568이나 21,104 바이트여야 하고 오프셋 0x610부터 읽는다: 16x16 사용자 정의 문자
188자, 큰 파일은 24x24도(추정). `EXTCON.SYS`는 오프셋 0x10부터 읽고 배치는 모른다. 프로그램 속 "KS C 5842-1993"이
무엇을 가리키는지는 풀지 못했다.

**변환.** HECON이 쓰는 "VGA BIOS 폰트" 자리에는 `atikorvga.bin`(86Box 묶음의 ATI 한글 VGA BIOS, 영문은 0x4d59)을 쓴다.

    python3 -I tools/hangulbios.py hecon16 HECON.EXE -o $OUT/hecon16.json
    python3 -I tools/rawcarve.py compose HECON.EXE --spec $OUT/hecon16.json -o $OUT/hecon16-ks.bdf
    python3 -I tools/rawcarve.py bdf atikorvga.bin --offset 0x4d59 --glyph 8x16 --chars ascii -o $OUT/vga-ascii.bdf
    python3 -I tools/rawcarve.py eng atikorvga.bin --offset 0x4d59 -o $OUT/vga-eng.raw
    python3 -I tools/hangulbios.py ksrows --rows A4 -o $OUT/a4.map
    python3 -I tools/hangulbios.py ksrows --rows A6 -o $OUT/a6.map
    python3 -I tools/rawcarve.py bdf HECON.EXE --offset 0xfaa2 --glyph 16x16 --chars map --map $OUT/a4.map -o $OUT/hecon16-a4.bdf
    python3 -I tools/rawcarve.py bdf HECON.EXE --offset 0x9ae0 --glyph 16x16 --chars map --map $OUT/a6.map -o $OUT/hecon16-a6.bdf
    python3 tools/bdfface.py --hangul $OUT/hecon16-ks.bdf --ascii $OUT/vga-ascii.bdf --cell 16x16 --chars-from $OUT/ks.txt -o $OUT/HECON16.SVF
    python3 tools/bdfface.py --hangul $OUT/hecon16-ks.bdf $OUT/hecon16-a4.bdf $OUT/hecon16-a6.bdf --ascii $OUT/vga-ascii.bdf \
        --cell 16x16 --chars-from $OUT/ksall.txt --symbols -o $OUT/HECON16S.SVF
    python3 tools/jamoset.py --layout spec --spec $OUT/hecon16.json HECON.EXE --eng $OUT/vga-eng.raw --check -o $OUT/HECON16J.SVF
    python3 tools/jamoset.py --layout spec --spec $OUT/hecon16.json HECON.EXE --eng $OUT/vga-eng.raw \
        --base $OUT/HECON16S.SVF --check -o $OUT/HECON16JS.SVF

    python3 -I tools/hangulbios.py hecon24 HECON.EXE EH24.SYS -o $OUT/eh24.json
    python3 -I tools/rawcarve.py compose EH24.SYS --spec $OUT/eh24.json -o $OUT/eh24-ks.bdf
    python3 -I tools/rawcarve.py bdf EH24.SYS --offset 0 --glyph 12x24 --stride 48 --chars ascii -o $OUT/eh24-ascii.bdf
    python3 -I tools/rawcarve.py cut EH24.SYS --offset 0 --length 12288 -o $OUT/eh24-eng.raw
    python3 -I tools/rawcarve.py bdf EH24.SYS --offset $((0x3000 + 378 * 72)) --glyph 24x24 --chars map --map $OUT/a4.map -o $OUT/eh24-a4.bdf
    python3 -I tools/hangulbios.py hj24 HJ24.SYS -o $OUT/hj24.map
    python3 -I tools/rawcarve.py bdf HJ24.SYS --offset 0 --glyph 24x24 --chars map --map $OUT/hj24.map -o $OUT/hj24.bdf
    python3 tools/bdfface.py --hangul $OUT/eh24-ks.bdf --ascii $OUT/eh24-ascii.bdf --cell 24x24 --chars-from $OUT/ks.txt -o $OUT/HECON24.SVF
    python3 tools/bdfface.py --hangul $OUT/eh24-ks.bdf $OUT/eh24-a4.bdf $OUT/hj24.bdf --ascii $OUT/eh24-ascii.bdf \
        --cell 24x24 --chars-from $OUT/ksall.txt --symbols -o $OUT/HECON24H.SVF
    python3 tools/jamoset.py --layout spec --spec $OUT/eh24.json EH24.SYS --eng $OUT/eh24-eng.raw --check -o $OUT/HECON24J.SVF
    python3 tools/jamoset.py --layout spec --spec $OUT/eh24.json EH24.SYS --eng $OUT/eh24-eng.raw \
        --base $OUT/HECON24H.SVF --check -o $OUT/HECON24JH.SVF

| 페이스 | 바이트 | 글리프 | 비고 |
|---|---:|---:|---|
| `HECON16J`(자모 세트, 드라이버 규칙) | 16,868 | 477 | 조각 382개(10/4/4 벌, 2x2 분류); 11,172자 모두 정확; 잉크 515 |
| `HECON16`(완성형) | 122,968 | 2,447 | `width=144 ascent=14 descent=2`, 잉크 515 |
| `HECON16S` / `HECON16JS`(+ A4행, A6행) | 129,620 / 23,596 | 2,608 / 640 | 자모 93자, 괘선 68자; 자모 세트는 11,172자 모두 정확 |
| `HECON16`의 8x4x4 맞춤 | 16,592 | 441 | IoU 0.991 (p5 0.966), 2,350자 중 2,198자 정확 |
| `HECON16`의 적응형 맞춤 | 35,780 | 742 | 15/12/4 벌, IoU 1.000, 2,350자 모두 정확 |
| `HECON24J`(24도트 자모 세트) | 23,172 | 473 | 조각 378개(12/2/4 벌); 11,172자 모두 정확; `width=216 ascent=21 descent=3`, 잉크 859 |
| `HECON24`(24도트 완성형) | 218,648 | 2,447 | 잉크 859 |
| `HECON24H` / `HECON24JH`(+ `HJ24.SYS`, A4행) | 740,440 / 545,064 | 8,317 / 6,345 | 한자 4,888자, 기호 891자(€와 ® 없음), 자모 93자 |

![HECON16JS: 가 한 글 뷁 똠방각하 ABC 123 / ㄱㄴㄷ ㆆㅿㆁ ─┼┐](../images/recipes/hangul-drivers/hecon16-line.png)

![HECON24JH: 가 한 글 뷁 똠방각하 ABC 123 / 大韓民國 漢字 ①②③ ㉠㉡ ←→](../images/recipes/hangul-drivers/hecon24-line.png)

<a id="samsung-svb-6120a"></a>

## 4. 삼성 SVB-6120A VGA (KVGACON.COM, KVGACON.SYS)

**정체.** `KVGACON.COM`과 `KVGACON.SYS`(1996-04-08; 같은 코드의 TSR판과 디바이스 드라이버판): "KS 완성형 한글/한자
VGA(SVB-6120A) BIOS Rev 2.00 Aug. 06, 1993, (C)Copyright SAMSUNG Electronics Co.,Ltd.". SVB-6120A는 삼성 SPC-4620P와
SPC-6033P PC의 한글 ATI 28800 VGA다: 86Box가 둘 다 "ATI Korean VGA On-Board"로 에뮬레이트하며 카드의 폰트 ROM
`svb6120a_font.rom`을 읽는다([86Box `vid_ati28800.c`](https://raw.githubusercontent.com/86Box/86Box/master/src/video/vid_ati28800.c)).
86Box ROM 묶음에는 두 기계용 그 ROM(같은 블롭)과 SPC-4620P BIOS가 있고, BIOS 앞 32 KB가 온보드 VGA BIOS다:
"SVB-6120A ROM BIOS VER 1.02, (C) 1988-91, SAMSUNG Electronics"(드라이버가 적은 2.00보다 이른 판).

**안에 폰트가 없다.** `binscan.py sets`, `ascii`, `runs`가 아무것도 찾지 못한다(0x66c4의 16x16 run은 표다). 드라이버는
ATI 확장 레지스터(포트 0x1CE)를 설정하고 카드에서 글리프를 읽는다: 0x585c에서 코드를 포트 0x3DD로 쓰고 포트 0x3DE에서
2 x 16 바이트를 읽는다. ROM 배치의 8 픽셀 스트립 두 개다. 사용자 정의 문자는 `UDCCON.SYS`(올라오지 않음)에서 읽는다.

**폰트 ROM.** 다른 한글 VGA ROM처럼 86Box ROM 묶음(커밋 1ac40f2)에서 내려받았다:

| 파일 | 바이트 | SHA-256 |
|---|---:|---|
| `machines/spc4620p/svb6120a_font.rom`(`machines/spc6033p/`에도) | 524,288 | `d2e431f2da919c9d58e631af194bbf43238733e2c2a104ee36d701c536166137` |
| `machines/spc4620p/31005h.u8` | 65,536 | `c44e04537c6455870bde00920cecb33073d91bc9ff02ad59f353099d82d648d6` |
| `machines/spc4620p/31005h.u10` | 65,536 | `0c1857698a07229c092554a765a79648c9c7aeff53ce5d8c08f50722a8007fb4` |

ATI 28800 ROM과 같은 128 x 128 격자, 8 픽셀 스트립 두 개 배치다([한글 VGA 폰트 ROM](rom-86box.ko.md#한글-vga-폰트-rom-86box)).
그러나 디자인이 다르다: 음절 슬롯 2,350개와 한자 슬롯 4,888개 가운데 `ati_ksc5601.rom`과 같은 것이 하나도 없다.

    python3 -I tools/rawcarve.py region 31005h.u8,31005h.u10 -o $OUT/spc4620p.bin      # even/odd bytes; VGA BIOS in the first 32 KB
    python3 -I tools/binscan.py ascii $OUT/spc4620p.bin                                  # offset 0x4c6f, edge 0
    python3 -I tools/rawcarve.py bdf $OUT/spc4620p.bin --offset 0x4c6f --glyph 8x16 --chars ascii --ascent 12 -o $OUT/svb-ascii.bdf
    python3 -I tools/rawcarve.py bdf svb6120a_font.rom --glyph 16x16 --order strips --chars ks-hangul --grid 0x80,0x80,128 --ascent 12 -o $OUT/svb-hangul.bdf
    python3 -I tools/rawcarve.py bdf svb6120a_font.rom --glyph 16x16 --order strips --chars ks-all --grid 0x80,0x80,128 --ascent 12 -o $OUT/svb-all.bdf
    python3 tools/bdfface.py --hangul $OUT/svb-hangul.bdf --ascii $OUT/svb-ascii.bdf --cell 16x16 --chars-from $OUT/ks.txt -o $OUT/SVB16.SVF
    python3 tools/bdfface.py --hangul $OUT/svb-all.bdf --ascii $OUT/svb-ascii.bdf --cell 16x16 --chars-from $OUT/ksall.txt --symbols -o $OUT/SVB16H.SVF
    python3 tools/jamoset.py --layout 844 --from-svf $OUT/SVB16.SVF --mask-font none --check -o $OUT/SVB16J.SVF
    python3 tools/jamoset.py --layout adaptive --from-svf $OUT/SVB16.SVF --mask-font none --check -o $OUT/SVB16JA.SVF

| 페이스 | 바이트 | 글리프 | 비고 |
|---|---:|---:|---|
| `SVB16`(완성형) | 124,772 | 2,447 | `width=144 ascent=12 descent=4`, 잉크 503 |
| `SVB16H`(+ 기호, 자모, 한자) | 421,724 | 8,319 | 한자 4,888자, 기호와 자모 986자 |
| `SVB16J`(8x4x4 맞춤) | 18,480 | 441 | IoU 0.884 (p5 0.679), 2,350자 중 279자 정확; 잉크 495 |
| `SVB16JA`(적응형 맞춤) | 62,296 | 1,407 | 32/18/12 벌, IoU 0.979, 1,541자 정확; 잉크 499 |

완성형 ROM은 자모 세트에 대강만 맞는다(다른 한글 VGA ROM도 그렇다): `SVB16` / `SVB16H`를 쓴다.

![SVB16H: 가 한 글 방각하 ABC 123 / 大韓民國 漢字 ①②③ ㉠㉡ ←→ (똠은 KS X 1001에 없다)](../images/recipes/hangul-drivers/svb16-line.png)

<a id="hangul-drivers-checks"></a>

## 점검과 남은 질문

위 페이스는 모두 `svf2to3.py --check`를 통과한다(같은 바이트가 돌아온다). `fontmetrics.py`는 기호가 없는 페이스에서 직접
그린 U+2026만 짚는다(advance를 한 픽셀 넘는다; `bdfface.py` 페이스는 다 그렇다). 드라이버에 폰트가 없는 두 항목은 화면
하드웨어의 폰트가 필요하다: 현대 Super-PC 어댑터 ROM은 덤프된 곳을 모르고, SVB-6120A ROM은 86Box 것이다. 남은 질문: 유진
드라이버를 만든 곳과 함께 배포된 `HANGUL.FNT` 묶음; HECON의 `HMYUNGJO.SYS`, `HGOTHIC.SYS`, `EXTCON.SYS`의 내용; HECON
하드웨어 모듈이 읽는 대우 폰트 ROM.

[레시피 색인](../recipes.ko.md) · [도구 설명서](../tools.ko.md)
