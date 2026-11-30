[English](sambo-elite.md) | **한국어**

# 레시피: 트라이젬(삼보) ELITE 한글 디스플레이 카드

"ELITE" 딱지가 붙은 트라이젬(삼보) 허큘리스급 한글 디스플레이 카드의 EPROM 일곱 개: 조합형 코드의 비트로 주소를 잡는 초성+중성 칸과
종성으로 된 조합형 폰트, 조합형 코드로 주소를 잡는 KS C 5601 기호와 한자 4,888자 전부, 그리고 카드의 영문 폰트에서 완성형 페이스,
정확한 자모 세트, 기호와 한자 페이스를 만든다.

**시작 전에.** 명령은 [색인](../recipes.ko.md)에서처럼 `$OUT`을 정하고, `$ROMS`를 덤프가 든 폴더로 두고 프로젝트 루트에서 실행한다.
모든 페이스는 [페이스 점검](../recipes.ko.md#페이스-점검)의 점검으로 끝난다. EPROM은 독점 카드의 덤프라 따로 마련한다. 이 문서는
덤프를 크기와 SHA-256으로만 밝히며, 저장소에는 ROM 바이트도 변환한 폰트도 없다. `$OUT/ks.txt`는
[프로그램과 드라이버 안의 폰트](programs-and-drivers.ko.md#프롬프트)에서처럼 쓴다.

위로: [레시피 색인](../recipes.ko.md) · 관련 문서: [MAME 세트의 한글 폰트 ROM](rom-mame.ko.md),
[한글 VGA 폰트 ROM (86Box)](rom-86box.ko.md), [프로그램과 드라이버 안의 폰트](programs-and-drivers.ko.md).

<a id="트라이젬삼보-elite-한글-디스플레이-카드"></a>

## 트라이젬(삼보) ELITE 한글 디스플레이 카드

<a id="카드"></a>

### 카드

![트라이젬 ELITE 카드 REV D: 왼쪽에 EPROM U21-U25 다섯 개, 그 옆에 U18과 U19, TA4001 마스크 ROM, UM6845 CRTC, 트라이젬 TA200x ASIC, 브래킷의 DE-9 커넥터](../images/recipes/sambo-elite/sambo-elite-card.jpg)

보드에 보이는 것(소유자의 사진, 2026-11-29): 8비트 ISA 카드, "REV D", 브래킷 옆 납땜 면의 "SSE-7". UMC UM6845 CRT 컨트롤러(MDA,
허큘리스, CGA 카드의 MC6845). 트라이젬 게이트 어레이 TA2001, TA2002, TA2003, TA2004 네 개. 16.257 MHz 크리스털(소유자가 읽은 값).
DE-9 영상 커넥터. KM41C464 두 개(64K x 4 DRAM, 64 KB: 허큘리스 카드의 영상 메모리 크기). KM6264AL(8 KB SRAM) 하나와 HY6116(2 KB
SRAM) 두 개. 40핀 마스크 ROM "TA4001 534000P-D829"(품번을 보통대로 읽으면 4 Mbit, 512 KB). "ELITE U18", "U19", "U21" .. "U25"
딱지의 EPROM 일곱 개(ST 27512와 27128, 1989년 날짜 코드). 점퍼 JM1(S / W / J 표시)과 JM2.

추론: 16.257 MHz는 MDA / 허큘리스의 도트 클록이다(한 줄 882 도트 x MDA의 수평 주파수 18.432 kHz
[MDA](../recipes.ko.md#ref-hangul-cards)). 6845와 64 KB 영상 메모리와 함께 보면 이 카드는 한글 문자 발생기를 단 흑백 허큘리스급
카드이고, 트라이젬(삼보컴퓨터)이 자사 PC에 달던 종류다. "ELITE"는 2000년의 한글 카드 역사 기사가 삼보의 카드에 붙인 이름과 맞는다:
자사 브랜드 PC에 카드를 달아 보급한 업체로 "삼보컴퓨터(엘리트보드)"를 든다 [한글 카드](../recipes.ko.md#ref-hangul-cards). 1989년의
PC 설치 안내는 삼보의 "한글 모노 카드", "모노 한글 Enhancement 카드"를 삼보 PC에 기본 내장되고 따로도 파는 카드로, 그 한자 롬은
3,640자 또는 4,888자를 고를 수 있다고, "삼보 트라이젬 한글" 코드는 그래픽 문자 125자를 지원한다고 적는다
[한글 카드](../recipes.ko.md#ref-hangul-cards). 이 세트에는 그래픽 글리프가 정확히 125개(U19), 한자가 4,888자 있다. 카드에는 모델
이름이 찍혀 있지 않다. 이 카드가 그 카드들 가운데 하나라는 것은 추론이며 확인하지 않았다.

<a id="한글-허큘리스-카드가-캐릭터-롬을-쓰던-방식"></a>

### 한글 허큘리스 카드가 캐릭터 롬을 쓰던 방식

MDA와 허큘리스 그래픽 카드는 고정된 캐릭터 롬에서 글자를 그린다: 9 x 14 픽셀 칸 80 x 25개(720 x 350), 코드 페이지 437의 글리프
256개 [MDA](../recipes.ko.md#ref-hangul-cards). 허큘리스 카드는 720 x 348 그래픽 모드를 더해, 소프트웨어가 한글을 포함해 무엇이든
그릴 수 있다("그래픽 한글", `HP.COM` 같은 프로그램). 다만 한 기사에 따르면 하드웨어 카드 속도의 15% 수준이었다
[허큘리스, 한글 카드](../recipes.ko.md#ref-hangul-cards). 1980년대 후반의 한글 카드는 허큘리스 카드에 한글·한자 캐릭터 롬을 단
것이었다: "캐릭터 롬"은 미리 완성된 글자를 저장해 두는 창고이고, 카드가 그 글자를 텍스트 화면에 보여 준다
[한글 카드](../recipes.ko.md#ref-hangul-cards). 프로그램이 2바이트 코드를 이웃한 텍스트 칸 둘에 쓰면, 카드가 그 짝을 알아보고 16 x 16
글리프의 왼쪽 반을 첫 칸에, 오른쪽 반을 둘째 칸에 폰트 롬에서 그린다. 주사선이 낮은 주소 비트다. 이 카드의 ROM은 그 모델과 맞는다:
16 x 16 글리프는 모두 8 픽셀 스트립 두 개(왼쪽, 다음 오른쪽. U21-U25에서는 오른쪽 스트립이 칩의 위 절반, 주소선 A15에 있다)이고,
한글 모드용 8 x 16 영문 폰트가 한글 옆에, MDA 호환 영문 모드용 14행 코드 페이지 437 폰트가 따로 있다. 조합형 카드는 음절을 저장하지
않는다: 코드의 비트 필드로 주소를 잡은 초성+중성 칸과 종성을 OR한다. TA200x ASIC이 코드 짝을 어떻게 잡는지, JM1이 어떤 모드를
고르는지는 덤프로는 보이지 않는다.

<a id="덤프"></a>

### 덤프

| 파일 | 칩 | 바이트 | SHA-256 |
|---|---|---:|---|
| `M27128A@DIP28_ELITE_U19.BIN` | 27128 | 16,384 | `b60c00b9f8628eb7c97748c7ae564479e13c461855a3c255e5f55858acdcdac4` |
| `M27512@DIP28_ELITE_U18.BIN` | 27512 | 65,536 | `5535f49c59e3d90947867f1f91ad55774ac1544c443ac1b6980fb3bfe15aedf0` |
| `M27512@DIP28_ELITE_U21.BIN` | 27512 | 65,536 | `62ad300d466f33953fb3067ba77ed7b41093d27aff007a64f2c7b9f9ea2ed56a` |
| `M27512@DIP28_ELITE_U22.BIN` | 27512 | 65,536 | `13d54877a43728b7abfe9caaf9d3c06dd3c6d454396d95c3e6ceeaa2de9d59a2` |
| `M27512@DIP28_ELITE_U23.BIN` | 27512 | 65,536 | `1aa58446f25aa1562fcb57c3193ccf150ba81ada7c82e0cc53edbcc278e6aa14` |
| `M27512@DIP28_ELITE_U24.BIN` | 27512 | 65,536 | `62d89b844ff8a10e6f77ac9e0b817124ae00002cfde5970c6db28cd1aa57bc65` |
| `M27512@DIP28_ELITE_U25.BIN` | 27512 | 65,536 | `ff46808ab0f44301741e5fe45ca6f8b372e03f8fc33968a7d33370dbc9112b64` |

TA4001 마스크 ROM은 덤프하지 않았다([남은 질문](#남은-질문) 참고). 아래의 글리프는 모두 16행이고, 16 x 16 글리프는 16바이트짜리 8 픽셀
스트립 두 개다(`--order strips`). U18과 U19는 잉크를 0 비트로(`--invert`), U21-U25는 1 비트로 저장한다. "조합형 필드"는 조합형 코드
`1iiiiivvvvvfffff`의 비트다: 초성 i(2 = ㄱ .. 20 = ㅎ), 중성 v(3 = ㅏ .. 29 = ㅣ, 빈 번호 있음), 종성 f(1 = 없음, 2 = ㄱ .. 29 = ㅎ,
18은 쓰지 않음).

<a id="칩마다-든-것"></a>

### 칩마다 든 것

    python3 -I tools/binscan.py info $ROMS/M27512@DIP28_ELITE_U18.BIN     # entropy 1.7-4.4 bits a byte: bitmaps throughout
    python3 -I tools/binscan.py render $ROMS/M27512@DIP28_ELITE_U18.BIN --offset $((2*64*32)) --glyph 16x16 \
        --order strips --invert --count 64 --cols 32                  # the 64 cells of initial ㄱ

| 칩 | 오프셋 | 내용 |
|---|---|---|
| U19 | 0x0000 | 종성: 16 x 16 칸 32개가 f x 32에(10-14행만), 똑같은 사본 넷 |
| U19 | 0x1000 | 128칸 가운데 1-125번에 전각 그래픽 글리프 125개(코드 페이지 437의 그림 문자와 괘선, 日月火水木金土年, ☎, 그리스 문자와 수학 기호) |
| U19 | 0x2000, 0x2800 | 8 x 16 영문 폰트, 코드 0-127, 두 번(한글 모드: 16행 칸, 대문자는 4-12행, 0x5C는 ₩) |
| U19 | 0x3000 | 코드 페이지 437 폰트, 코드 0-255, 8 x 16 칸에 14행으로(괘선이 0-13행: MDA의 9 x 14 영문 모드) |
| U18 | 0x0000-0xA7FF | i = 0..20의 초성+중성 칸이 (i x 64 + v x 2 + (f != 1)) x 32에: i = 0과 1은 중성만, v = 2는 초성만, 쓰지 않는 중성 번호에는 초성만 있는 다른 꼴 |
| U18 | 0xA800-0xFFFF | i = 21..31, 조합형 음절이 없다: 잉크 있는 칸 378개, 기호와 한자가 흩어져 있고(48개는 U21-U25의 글리프와 같다) 어떤 음절도 이 주소를 쓰지 않는다 |
| U21 | | 조합형 lead D8-DF: KS C 5601 기호와 자모, 1-12행(D9-DE). D8과 DF는 비어 있다 |
| U22, U23, U24 | | lead E0-E7, E8-EF, F0-F7: 각 한자 1,504자(KS 42-89행) |
| U25 | | lead F8-F9: 한자 376자(90-93행). FA-FF는 비어 있다 |

U21-U25에서 조합형 코드 (lead, trail)의 글리프는 칩 U21 + (lead - 0xD8) / 8의 ((lead & 7) x 256 + trail) x 16에 있고, 오른쪽
스트립은 0x8000바이트 뒤에 있다. 왼쪽-오른쪽으로 잇고 칩을 차례로 이으면 다섯 칩은 (lead - 0xD8) x 256 + trail로 색인하는
327,680바이트 표가 된다.

![U18: 초성 ㄱ의 64칸, 조합형 중성 번호 0-31, 받침 없음과 있음, 2배](../images/recipes/sambo-elite/sambo-elite-u18-row.png)

![U19: 조합형 종성 번호 순 종성 32개, 2배](../images/recipes/sambo-elite/sambo-elite-u19-finals.png)

![U22: 첫 한자 64자, 조합형 E031부터, 2배](../images/recipes/sambo-elite/sambo-elite-hanja.png)

<a id="한글-초성중성-칸과-종성-정확"></a>

### 한글: 초성+중성 칸과 종성 (정확)

음절은 칸 둘의 OR다: U18의 (i x 64 + v x 2 + (f != 1)) x 32와 U19의 f x 32. 조합형 코드의 필드가 곧 주소다. U18과 U19를 차례로
이으면(U19는 0x10000) 이 규칙이 `rawcarve.py`의 내장 compose 명세 `sambo-elite`다: 모음마다 받침 없음과 있음의 초성 벌 하나씩(칸),
빈 중성, 종성 벌 하나(`slots`가 유니코드 종성 순서를 조합형 번호로 옮긴다). KS X 1001의 2,350자만이 아니라 11,172자 모두 조합된다.

    python3 -I tools/rawcarve.py region $ROMS/M27512@DIP28_ELITE_U18.BIN $ROMS/M27128A@DIP28_ELITE_U19.BIN \
        -o $OUT/elite-hangul.bin                                                         # 81,920 bytes
    python3 -I tools/rawcarve.py eng $ROMS/M27128A@DIP28_ELITE_U19.BIN --offset 0x2000 --count 128 --invert \
        -o $OUT/elite-eng.bin
    python3 -I tools/rawcarve.py compose $OUT/elite-hangul.bin --spec sambo-elite --ascent 14 -o $OUT/elite-hangul.bdf
    python3 -I tools/rawcarve.py compose $OUT/elite-hangul.bin --spec sambo-elite --syllables all --ascent 14 \
        -o $OUT/elite-hangul-all.bdf
    python3 -I tools/rawcarve.py bdf $OUT/elite-eng.bin --glyph 8x16 --chars ascii --ascent 14 -o $OUT/elite-ascii.bdf
    python3 tools/bdfface.py --hangul $OUT/elite-hangul.bdf --ascii $OUT/elite-ascii.bdf --cell 16x16 \
        --chars-from $OUT/ks.txt -o $OUT/ELITE16.SVF
    python3 -c "import sys; open(sys.argv[1], 'w', encoding='utf-8').write(''.join(map(chr, range(0xAC00, 0xD7A4))))" $OUT/all.txt
    python3 tools/bdfface.py --hangul $OUT/elite-hangul-all.bdf --ascii $OUT/elite-ascii.bdf --cell 16x16 \
        --chars-from $OUT/all.txt -o $OUT/ELITE16A.SVF
    python3 tools/jamoset.py --layout adaptive --from-svf $OUT/ELITE16A.SVF --mask-font none --check -o $OUT/ELITE16JA.SVF
    python3 tools/jamoset.py --layout spec --spec sambo-elite $OUT/elite-hangul.bin --eng $OUT/elite-eng.bin \
        --check --jset-big -o $OUT/ELITE16J.SVF
    #   ... 845 pieces of 16x16 ... by the spec's rule (43/2/1 sets, 1x2 classes)
    #   check: all 11172 syllables identical to rawcarve.py compose

모든 BDF의 `--ascent 14`는 카드 자신의 행을 그대로 둔다: 한글 칸과 한글 모드 영문 폰트는 카드가 그리듯 16행 칸을 함께 쓴다. 명세의
자모 세트는 초성 벌이 43개(모음 21 x 2와 초성만)로 표준 JSET의 32개보다 많아 `--jset-big`이 필요하다(읽는 쪽이 `SVF_JSET_BIG`을
받아야 하고, `svf2to3.py`는 거부한다). 11,172자 페이스의 adaptive 맞춤은 표준 JSET 안에 머물면서 모든 음절에서 정확하다: 칸이
초성 조각과 중성 조각으로 나뉜다(모든 모음의 칸이 0행과 1행의 중성만 칸을 품는다).

<a id="기호와-한자-조합형-코드-반쪽씩"></a>

### 기호와 한자 (조합형 코드, 반쪽씩)

U21-U25를 저마다 절반으로 자르고, 두 절반을 16바이트씩 번갈아(왼쪽 스트립, 오른쪽 스트립) 이은 뒤, 이은 표를 각 KS X 1001 코드의
조합형 코드(KS X 1001 부속서 3: 1-12행은 lead D9-DE, 한자는 E0-F9, lead 하나에 두 행)로 읽는다. 파이썬의 `johab` 코덱은 4행의 현대
자모 51자를 음절 영역으로 옮기지만, ROM은 DAA1..에 그대로 두고 `--code johab`도 거기서 읽는다.

    for u in 21 22 23 24 25; do
        python3 -I tools/rawcarve.py cut $ROMS/M27512@DIP28_ELITE_U$u.BIN --offset 0 --length 0x8000 -o $OUT/U$u.l
        python3 -I tools/rawcarve.py cut $ROMS/M27512@DIP28_ELITE_U$u.BIN --offset 0x8000 --length 0x8000 -o $OUT/U$u.r
    done
    python3 -I tools/rawcarve.py region --group $OUT/U21.l $OUT/U21.r --group $OUT/U22.l $OUT/U22.r \
        --group $OUT/U23.l $OUT/U23.r --group $OUT/U24.l $OUT/U24.r --group $OUT/U25.l $OUT/U25.r \
        --unit 16 -o $OUT/elite-kanji.bin                                                # 327,680 bytes
    python3 -I tools/rawcarve.py bdf $OUT/elite-kanji.bin --glyph 16x16 --order strips --chars ks-nonhangul \
        --grid 0xD8,0x00,256 --code johab --ascent 14 -o $OUT/elite-symhanja.bdf         # 5872 glyphs
    python3 -c "import sys; sys.path.insert(0, 'tools'); import rawcarve; open(sys.argv[1], 'w', encoding='utf-8').write(''.join(chr(c) for _, _, c in rawcarve.ks_codes('ks-nonhangul') if c != 0xAD))" $OUT/ks-nonhangul.txt
    python3 tools/mkfont.py $OUT/elite-symhanja.bdf $OUT/ELITE16H.SVF --size 16 --bpp 1 \
        --unicode file:$OUT/ks-nonhangul.txt --only-listed

BDF의 글리프는 5,872개다: 1-12행의 KS C 5601-1987 기호와 자모 전부(984)와 한자 4,888자 전부. 글리프가 없는 KS X 1001 코드 셋은
전각 공백(빈 칸)과, 이 EPROM보다 나중인 1998년에 KS X 1001에 더해진 €와 ®다. U+00AD(소프트 하이픈, A1A9)는 Pillow의 셰이퍼가
떨어뜨리므로 목록에서 뺀다([OS/2](os2.ko.md#os2-한글-폰트완성형에서-완성형-페이스와-자모-세트-만들기)에서처럼). `mkfont.py`는 BDF에
있는 ¡(U+00A1)도 빼서 페이스에는 5,870자가 든다.

<a id="영문-폰트와-그래픽-문자"></a>

### 영문 폰트와 그래픽 문자

위의 `elite-eng.bin`은 한글 모드 폰트다(U19 0x2000, 0x5C는 ₩). U19 0x3000의 영문 모드 코드 페이지 437 폰트는 같은 방법으로 14행 칸으로
잘라 낸다: `rawcarve.py eng $ROMS/M27128A@DIP28_ELITE_U19.BIN --offset 0x3000 --height 14 --invert -o $OUT/elite-cp437.bin`(16바이트
칸마다 0-13행). U19 0x1000의 그래픽 글리프 125개는 `binscan.py render ... --offset 0x1000 --glyph 16x16 --order strips --invert
--count 128`로 그린다. 카드에서 이들을 고르는 코드를 몰라 여기서는 유니코드에 대응시키지 않는다.

<a id="결과"></a>

### 결과

모든 줄이 `width=144 ascent=14 descent=2`, 잉크 467(`line 200 24 0 16 "안녕하세요 ABC 123"`).

| 페이스 | 바이트 | 글리프 | 비고 |
|---|---:|---:|---|
| `ELITE16.SVF`, 완성형, KS X 1001 음절 | `122,280` | 2,447 | 음절 2,350 + ASCII 95 |
| `ELITE16A.SVF`, 완성형, 모든 음절 | `573,080` | 11,269 | 음절 11,172 |
| `ELITE16JA.SVF`, `ELITE16A`의 adaptive 자모 세트 | `28,168` | 519 | 11/5/4벌, 12 x 12 부류, IoU 1.000, 11,172자 가운데 11,172자 정확, 9초 |
| `ELITE16J.SVF`, 명세 자모 세트(`--jset-big`) | `43,652` | 940 | 43/2/1벌, 모든 음절이 `rawcarve.py compose`와 같다 |
| `ELITE16A`의 8x4x4 맞춤(`--layout 844`) | `16,468` | 441 | IoU 0.997, 11,172자 가운데 10,848자 정확 |
| `ELITE16H.SVF`, 기호와 한자 | `295,528` | 5,870 | 한글 페이스 앞에 두는 체인용 |

`fontmetrics.py`는 한글 페이스에서 전진 폭을 넘는 글리프로 U+2026(`bdfface.py`가 더하는 줄임표, 1 px) 하나를 찾고, `ELITE16H`에서는
하나도 찾지 않는다. `svf2to3.py --check`는 `ELITE16`, `ELITE16A`, `ELITE16JA`에서 통과한다. 판에서 눈으로 확인했다: 가, 한, 글,
똠, 쀍이 카드가 그리듯 조합되고, 伽(KS CAA1)는 조합형 E031, 歌는 CAA2이며, 大韓民國과 漢字가 바르게 나온다.

![ELITE EPROM으로 만든 페이스의 네 줄: U18과 U19에서 조합한 음절(KS X 1001 밖의 음절도), 한글 모드 영문 폰트, U21-U25의 기호와 한자, 2배](../images/recipes/sambo-elite/sambo-elite-text.png)

샘플 그림은 사용자의 덤프에서 `python3 -I tools/doc_figures_sambo.py --roms $ROMS`로 그린다(`--check`는 커밋된 그림과 비교한다).

<a id="남은-질문"></a>

### 남은 질문

- TA4001 마스크 ROM(512 KB)은 덤프하지 않았다. EPROM만으로 완전한 조합형 한글 폰트, KS C 5601-1987 기호 표 전체, 한자 4,888자 전부가
  있으므로 이 페이스들에는 마스크 ROM이 필요 없다. 그 안에 무엇이 있는지(삼보 코드의 한자 3,640자 같은 다른 한자 세트, 완성형 폰트,
  코드 변환표)는 모른다.
- JM1의 S / W / J는 삼보(트라이젬) 코드, 완성형, 조합형 입력을 고르는 것일 수 있다. 확인하지 않았다. EPROM은 조합형 필드로 주소를
  잡으므로, 다른 코드는 그 앞에서(ASIC이나 마스크 ROM이) 바꿔 줘야 한다.
- U19의 종성은 네 번 저장되어 있다: 출처를 모르는 주소선 둘.
- U18의 초성 번호 21-31 칸(0xA800-0xFFFF)은 어떤 조합형 음절도 주소로 쓰지 않는다. 남은 데이터로 보이며 변환하지 않는다.
- U19의 그래픽 글리프 125개를 고르는 코드는 모른다.

[레시피 색인](../recipes.ko.md) · [도구 레퍼런스](../tools.ko.md)
