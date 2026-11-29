[English](omni-blackbox.md) | **한국어**

# 레시피: OMNI BLACKBOX Plus (한글 폰트 카드와 그 BIOS 디스크)

OMNI BLACKBOX Plus BIOS 3.01 디스크(다우기술, 1992-12): 디스크에 무엇이 있는지, 한글·한자·영문 폰트가 왜 거기 없는지(BLACKBOX
Plus 폰트 카드의 ROM에 있다), 드라이버가 읽는 대로의 카드 ROM 지도와 한글 조합 규칙, 그 ROM 덤프를 페이스로 바꾸는 명령,
그리고 디스크에 실제로 든 폰트 하나(로터스 1-2-3 그래프 폰트).

**시작 전에.** 명령은 [색인](../recipes.ko.md)에서처럼 `$OUT`을 정하고 프로젝트 루트에서 실행한다. 모든 페이스는
[페이스 점검](../recipes.ko.md#페이스-점검)의 점검으로 끝난다. 디스크의 프로그램은 독점 파일이라 따로 마련하며, 바이트로만
읽고(`python3 -I`, `objdump`) 실행하지 않는다. 방법은 [프로그램과 드라이버 안의 폰트](programs-and-drivers.ko.md)의 것이고,
`$OUT/ks.txt`도 거기서 만든다.

위로: [레시피 색인](../recipes.ko.md) · 관련 문서: [프로그램과 드라이버 안의 폰트](programs-and-drivers.ko.md),
[한글 VGA 폰트 ROM (86Box)](rom-86box.ko.md), [DOS 시대 원시 폰트](dos-fonts.ko.md), [도구 설명서](../tools.ko.md).

<a id="omni-blackbox-plus-bios-301"></a>

## OMNI BLACKBOX Plus BIOS 3.01

<a id="omni-blackbox-the-product"></a>

### 제품

블랙박스는 1990년대 초의 한글 카드다. 1996년 전자신문의 한글 바이오스 칼럼은 386 시절 인기를 끈 한글 카드로 삼성전자의
마이한글, 한메소프트의 한메한글, 태백무른모의 태백한글과 함께 옴니테크의 「블랙박스」를 든다(전자신문, "[용어로 보는 컴퓨터
역사 31] 한글 바이오스", 1996-11-23, https://m.etnews.com/199611230037). "Plus"가 무엇인지는 디스크가 스스로 말한다: 폰트
카드와 소프트웨어 BIOS다. `BBPVGA.COM`은 "BLACKBOX Plus FONT_CARD cannot be found", "Your BLACKBOX FONT_CARD is old version.
Please exchange this card for BLACKBOX Plus FONT_CARD", "BLACKBOX Plus VGA HANGUL/HANJA EXTENDED BIOS Version 3.01,
Copyright (C) 1991, 1992. Daou Tech Inc."를 찍고, README(CP949, `iconv -f cp949`)는 영문 9가지와 한글 5가지 글씨체,
행정전산망·교육전산망 사양의 KS 완성형 한글·한자, KSSM 8비트 조합형과 7비트 완성형, 프린터, 팝업 메뉴를 든다. 카드에는
화면 하드웨어가 없다: 드라이버는 컴퓨터에 이미 있는 VGA(`BBPVGA`)나 허큘리스(`BBPHER`) 어댑터로 그리고, 글리프는 모두
카드에서 읽는다.

확인하지 못한 것: 옴니테크(전자신문이 든 제조사)와 다우기술(BIOS의 저작권자, 볼륨 레이블도 `DAOUTECH`)이 제품을 어떻게
나눴는지, 그리고 "OMNI"가 이코노미21 회고 기사(2000-08-02, http://www.economy21.co.kr/news/articleView.html?idxno=1247,
사이트 인증서가 만료되어 여기서는 읽지 못함)가 든 큐닉스 옴니 계열 한글 카드와 이어지는지. 다우기술의 연혁은
"1991.01 Developed Korea VGA Board"를 들 뿐 블랙박스라는 이름은 없다(https://en.wikipedia.org/wiki/Daou_Technology_Inc.).
README의 `/U` 문단은 `BBPVGA.COM`을 `IPVGA.COM`이라 적는데, 다른 제품 이름의 흔적이다.

<a id="omni-blackbox-the-disk"></a>

### 디스크

`BLACKBOX.IMG`(368,640바이트, sha256 `4ade99a8...8352b`)는 PC Tools로 포맷한 360 KB FAT12 플로피로, 볼륨 레이블
`DAOUTECH`, 파일 아홉 개, 지운 항목 없음(빈 클러스터 5개는 비어 있다):

| 파일 | 바이트 | sha256(앞 8자리) | 무엇인가 | 폰트 |
|---|---:|---|---|---|
| `BBPVGA.COM` | 59,284 | `70c75fcb` | VGA 한글/한자 BIOS TSR, 3.01(1992-12-07) | 없음: 16x16 글리프 둘(아래) |
| `BBPVGA.SYS` | 59,092 | `6f8a3681` | 같은 것의 `CONFIG.SYS` 드라이버판 | 같은 두 글리프 |
| `BBPHER.COM` | 53,988 | `5c035a93` | 허큘리스 한글/한자 BIOS TSR | 같은 두 글리프 |
| `BBPHER.SYS` | 53,812 | `17638db0` | 같은 것의 드라이버판 | 같은 두 글리프 |
| `BBPSETUP.EXE` | 57,460 | `eed1fc32` | 설정 프로그램(Borland C++ 1991), `C:\BBPSETUP.CNF`를 쓴다 | 없음 |
| `123VGA.SET` | 33,206 | `5b661d31` | 한글 드라이버가 든 로터스 1-2-3 R2 드라이버 세트(`HTEXT` "Hangul Text Display (MONO/VGA 80x25)", `HEPSON`, `HXLAT`, `HKEYCTRL`, 그래프 드라이버) | 8x9 셀의 5x7 그래프 폰트 |
| `123MONO.SET` | 32,053 | `2daa2afe` | 모노크롬용 같은 세트("Hangul Graph Display (640 x 400)") | 같은 그래프 폰트 |
| `README.TXT` | 4,651 | `bffd1427` | 3.01 판 설명(CP949) | |

<a id="omni-blackbox-where-the-fonts-are"></a>

### 폰트는 어디에: 카드

59 KB짜리 TSR에는 16x16 음절 2,350자(75,200바이트)도, 글씨체 다섯과 한자 4,888자는 더더욱 들어가지 않고, 실제로 없다:
어떤 탐색도 빈손으로 돌아온다.

    python3 -I tools/binscan.py info BBPVGA.COM --block 4096    # 0x5000까지 바이트당 1.3-5.4비트, 그 뒤 6.3-7.0
    python3 -I tools/binscan.py sets BBPVGA.COM                 # none (8x4x4 폰트 없음)
    python3 -I tools/binscan.py ascii BBPVGA.COM                 # none (--height 14, 8도)
    python3 -I tools/binscan.py runs BBPVGA.COM --glyph 16x16   # 0x2476 (253), 0x540c (43): 글리프가 아니라 표

0x5000부터 끝까지의 6-7비트는 압축 데이터가 아니라 코드다: `objdump -D -b binary -m i8086 --adjust-vma=0x100 BBPVGA.COM`이
서브루틴으로 풀어내고(잘못된 명령은 드물고 4 KB 블록마다 `call` / `ret`가 수백 개), 진입점의 `call 0x9827`도 거기에 있다.
0x5000 아래는 표다: 한자 음 목록(음절 가 각 간 ...과 KS 순서의 한자), 팝업의 KS 특수문자 표, 메뉴 문자열, 그리고 TSR이 카드에서
영문 8x16 폰트를 복사해 넣는 파일 0x26d(주소 0x36d)의 빈 4,096바이트 버퍼. `BBPHER.COM`과 `.SYS` 파일들도 배치가 같고,
`BBPSETUP.EXE`에는 글리프 데이터가 없다. 폰트는 디스크에 없는 BLACKBOX Plus 폰트 카드의 ROM에 있다: 그 ROM의 덤프 없이는
이 제품의 한글·한자·영문 페이스를 하나도 만들 수 없다.

드라이버가 실제로 가진 16x16 글리프 둘은 카드의 것 대신 그리는 수정본이다: 파일 0x126e의 KS A6D5 `┵`와 0x128e의 DCDC
`複`(`binscan.py render BBPVGA.COM --offset 0x126e --glyph 16x16 --count 2`). 0x144c의 16바이트는 카드 탐지의 서명(아래)으로,
레코드 1(ㄲ)의 아래 절반이다.

![BBPVGA.COM 안의 두 글리프와 탐지 서명: ┵(A6D5), 複(DCDC), ㄲ의 아래 절반](../images/recipes/omni-blackbox/bbpvga-glyphs.png)

<a id="omni-blackbox-the-card-rom-map"></a>

### 카드와 ROM 지도

`BBPVGA.COM`의 역어셈블에서 읽었다(주소는 메모리 주소: 파일 오프셋 = 주소 - 0x100). 같은 표가 네 드라이버 모두에 있다
(`BBPHER.COM`은 포트를 `cs:0x361` 대신 `cs:0x382`에 둔다).

- 탐지(0x8270): I/O 기준 0x256, 0x266, 0x286, 0x296마다 기준 포트에 워드 1을 쓰고, base + 0x4000, base + 0x4400, ...
  base + 0x7c00에서 읽은 16바이트를 0x154c의 서명과 비교한다. 옛 BLACKBOX 카드는 대신 포트 0x257(0x20 쓰기)과 메모리
  D000:0030의 같은 16바이트로 찾는다.
- 읽기(0xd94b): 글리프는 32바이트 레코드다. 드라이버는 레코드 번호(16비트)를 기준 포트에 쓰고 레코드의 k번째 바이트를
  포트 base + k x 0x400(k = 0..31)에서 읽는다. 곧 카드는 A9 위의 I/O 주소선을 바이트 번호로 풀며, 16비트 레코드 번호로
  2 MB까지 닿는다.
- 아래 명령이 읽는 것은 레코드 순서의 덤프다(레코드 r은 파일 오프셋 r x 32). 실제 하드웨어에서 r = 0 .. 0x3fff마다 r을
  기준 포트에 쓰고 포트 32개를 읽으면 된다(드라이버가 쓰는 가장 높은 레코드가 0x3a28쯤이라 16,384 레코드 = 524,288바이트,
  4 Mbit ROM일 가능성이 크다. 확인하지 않음).

| 레코드 | 무엇(그것을 읽는 루틴으로 판단) |
|---|---|
| t x 0x400 + 0x000 .. 0x032 | 한글 글씨체 t(0..4): 호환 자모 51자 ㄱ .. ㅣ(KS A4A1 .. A4D3), 16x16 글리프 그대로 |
| t x 0x400 + 0x05e .. 0x37b | 초성 + 중성 글리프: 0x5e + L x 42 + V x 2(받침 없음, 16행), + 1(받침 있음, 0..9행만 씀) |
| t x 0x400 + 0x37c .. 0x3e7 | 종성: 0x37c + (T - 1) x 4 + c, 9..15행(바이트 18..31)만 씀. c = 아래의 모음 갈래 |
| 0x1400 + e x 0x80 (e = 0..5), 0x1800 + (e - 6) x 0x80 (e = 6..8) | 영문 글씨체 e: 8x16 글리프 256개(4,096바이트, 레코드 하나에 두 글리프) |
| 0x1980 + (lead - 0xA1) x 94 + (trail - 0xA1) | KS 특수문자 A1, A2행 |
| 0x1c00 + (lead - 0xA3) x 94 + (trail - 0xA1) | KS 특수문자 A3 .. AC행 |
| 0x2000 + (r div 10) x 0x400 + (r mod 10) x 94 + (trail - 0xA1), r = lead - 0xCA | 한자 CA .. FD행(4,888자), 1,024 레코드 블록마다 열 행 |
| 0x3800 .. | KS X 1001 코드(행 x 94 + 열)마다 2바이트: 프린터와 변환 루틴의 코드 표 |

L, V, T는 유니코드 자모 번호다(L 0..18, V 0..20은 ㅏ .. ㅣ 순서, T 1..27). 한글 글씨체 번호 t는 드라이버 문자열의 메뉴
순서 명조체, 고딕체, 가는체, 샘물체, 명샘물체(t = 0..4)를 따랐다(문자열의 순서일 뿐 카드로 확인하지 않음). 글씨체마다
1,024 레코드(32 KB) 가운데 0x000 .. 0x3e7에 걸치며 그중 957개(51 + 798 + 108)를 읽고, 레코드 0x033 .. 0x05d는 한글 루틴이
읽지 않는다.

<a id="omni-blackbox-composition-rule"></a>

### 한글 조합 규칙

한글 루틴(0xd76b)은 조합형 코드를 받아(완성형 코드는 먼저 바꾼다) 16x16 칸 하나를 만든다:

- 받침 없음: 초성 + 중성 레코드 0x5e + L x 42 + V x 2 전체;
- 받침 있음: 레코드 0x5f + L x 42 + V x 2의 바이트 0..17(0..8행), 그 바이트 18..19(9행)를 종성 위에 OR, 그리고 종성 레코드
  0x37c + (T - 1) x 4 + c의 바이트 18..31(9..15행). c는 중성의 갈래로, ㅏ ㅑ ㅘ는 0, ㅓ ㅕ ㅚ ㅝ ㅟ ㅢ ㅣ는 1, ㅐ ㅒ ㅔ ㅖ ㅙ ㅞ는
  2, ㅗ ㅛ ㅜ ㅠ ㅡ는 3이다(0xd756, 0xd759, 0xd760, 0xd766의 표).

곧 카드는 초성 + 중성 글리프 798개(19 x 21, 받침 없음과 있음)와 종성 108개(27 x 갈래 4)를 담는다: 받침 없는 음절은 저마다
글리프 하나이고, 받침 있는 음절은 둘이다. 이것은 모음마다 "초성" 세트 하나를 두고 중성은 비운 `rawcarve.py compose`
명세이며, 다음이 글씨체 `T`의 명세를 쓴다:

    python3 - 0 > $OUT/bb0.json <<'EOF'
    import json, sys
    t = int(sys.argv[1]); B = t * 0x400 * 32
    CLS = [0, 2, 0, 2, 1, 2, 1, 2, 3, 0, 2, 1, 3, 3, 1, 2, 1, 3, 3, 1, 1]       # the final's class by V
    sets = {"none": {"offset": 0, "stride": 1, "width": 1, "height": 1, "x": 16}}  # outside the cell: draws nothing
    for v in range(21):
        sets[f"cv{v}"] = {"offset": B + (0x5e + 2 * v) * 32, "stride": 42 * 32}
        sets[f"cv{v}f"] = {"offset": B + (0x5f + 2 * v) * 32, "stride": 42 * 32, "height": 10}
    for c in range(4):
        sets[f"t{c}"] = {"offset": B + (0x37c + c) * 32 + 18, "stride": 128, "y": 9, "height": 7}
    print(json.dumps({"cell": [16, 16], "sets": sets,
        "initial": {"nofinal": [f"cv{v}" for v in range(21)], "final": [f"cv{v}f" for v in range(21)], "novowel": "cv20"},
        "medial": {"nofinal": [["none", 0]] * 21, "final": [["none", 0]] * 21},
        "final": {"by_vowel": [f"t{CLS[v]}" for v in range(21)]}}))
    EOF

<a id="omni-blackbox-converting-a-card-dump"></a>

### 카드 덤프 변환

덤프 `BLACKBOX.ROM`(위의 레코드 순서)으로 글씨체 0과 영문 글씨체 0을:

    python3 -I tools/rawcarve.py eng BLACKBOX.ROM --offset $((0x1400 * 32)) -o $OUT/bbeng0.raw
    python3 -I tools/rawcarve.py bdf BLACKBOX.ROM --offset $((0x1400 * 32)) --glyph 8x16 --chars ascii -o $OUT/bbeng0.bdf
    python3 -I tools/rawcarve.py compose BLACKBOX.ROM --spec $OUT/bb0.json -o $OUT/bb0.bdf
    python3 tools/bdfface.py --hangul $OUT/bb0.bdf --ascii $OUT/bbeng0.bdf --cell 16x16 --chars-from $OUT/ks.txt -o $OUT/BB0.SVF
    python3 tools/jamoset.py --layout spec --spec $OUT/bb0.json BLACKBOX.ROM --jset-big --eng $OUT/bbeng0.raw --check -o $OUT/BB0J.SVF

영문 글씨체 e는 레코드 0x1400 + e x 0x80(e = 0..5) 또는 0x1800 + (e - 6) x 0x80(e = 6..8)에, 한글 글씨체 t는
`python3 - t`로. `compose` 줄에 `--syllables all`을 주면 11,172 음절을 모두 쓴다. 자모 세트는 정확하지만(명세 자신의 규칙)
`--jset-big`이 필요하다: 초성 세트 42개는 보통 JSET의 32개보다 많다. KS 특수문자와 한자는 94개씩 행을 이루되 사이가 떠 있어
KS 순서의 표 하나(A1 .. FD행, 한글 행은 비움)로 모은 다음 `rawcarve.py bdf --grid`와 `mkfont.py`로 간다:

    ROM=BLACKBOX.ROM
    dd if=$ROM of=$OUT/bbks.bin bs=32 skip=$((0x1980)) count=188 status=none
    dd if=$ROM bs=32 skip=$((0x1c00)) count=940 status=none >> $OUT/bbks.bin
    dd if=/dev/zero bs=32 count=$((29 * 94)) status=none >> $OUT/bbks.bin
    for k in 0 1 2 3 4 5; do n=940; [ $k = 5 ] && n=188
        dd if=$ROM bs=32 skip=$((0x2000 + k * 0x400)) count=$n status=none >> $OUT/bbks.bin; done
    python3 -I tools/rawcarve.py bdf $OUT/bbks.bin --glyph 16x16 --chars ks-all --grid 0xA1,0xA1,94 -o $OUT/bbks.bdf
    python3 -c "import sys; open(sys.argv[2], 'w', encoding='utf-8').write(''.join(chr(int(l.split()[1])) for l in open(sys.argv[1]) if l.startswith('ENCODING') and int(l.split()[1]) != 0xAD))" $OUT/bbks.bdf $OUT/bbks.txt
    python3 tools/mkfont.py $OUT/bbks.bdf $OUT/BBKS16.SVF --size 16 --bpp 1 --unicode file:$OUT/bbks.txt --only-listed

`bbks.bin`은 279,744바이트(94 레코드 행 93개)다. U+00AD(A1A9)는 [OS/2 한글 폰트](os2.ko.md#os2-한글-폰트완성형에서-완성형-페이스와-자모-세트-만들기)에서처럼
목록에서 뺀다. 특수문자와 한자는 `BBKS16.SVF`를 `BB0.SVF` 앞이나 뒤에 이어 쓴다.

덤프가 없어서 이 명령들은 무작위 바이트로 된 524,288바이트 합성 ROM에서 돌렸다(2026-11-29). 거기서 `rawcarve.py compose
--syllables all`은 드라이버의 레코드 계산을 따로 구현한 것과 11,172 음절 모두 일치했고, `jamoset.py --layout spec
--jset-big --check`는 `all 11172 syllables identical to rawcarve.py compose`를 찍었으며(조각 907개: 798 + 108 + 빈 중성,
세트 42/2/4), 표 단계는 글리프 5,875개(특수문자 987 + 한자 4,888)를 냈다. 실제 글씨체의 크기와 잉크는 덤프가 생겨야 안다.

<a id="omni-blackbox-the-lotus-graph-font"></a>

### 디스크의 폰트: 로터스 1-2-3 그래프 폰트

`123VGA.SET`과 `123MONO.SET`은 한글 드라이버가 든 로터스 1-2-3 Release 2 드라이버 세트(1-2-3의 Install이 쓰는 파일)다.
그래프 화면 드라이버에 글리프 256개짜리 폰트가 있다. 8x9 셀(디센더 두 행)의 5x7이고, 위쪽 절반은 Lotus International
Character Set이다: `123VGA.SET`의 0x53d0, `123MONO.SET`의 0x28ba(같은 2,304바이트). `binscan.py runs --glyph 8x16`은 한 행
어긋나게 찾고(0x55bb), 0x53cf부터 9바이트씩 읽으면 디센더가 모두 다음 글리프의 첫 행으로 넘어가므로 오프셋은 0x53d0이다.
ASCII 절반을 페이스로:

    python3 -I tools/rawcarve.py bdf 123VGA.SET --offset 0x53d0 --glyph 8x9 --chars ascii --ascent 7 -o $OUT/lotus.bdf
    python3 -c "print(''.join(chr(c) for c in range(0x20, 0x7f)))" > $OUT/ascii.txt
    python3 tools/mkfont.py $OUT/lotus.bdf $OUT/LOTUS9.SVF --size 9 --width 8 --bpp 1 --unicode file:$OUT/ascii.txt --only-listed

`2,704 bytes`, 글리프 95개, `svfline.py measure "ABC 123"` `width=56 ascent=7 descent=2`, 잉크 87(`line 200 17 0 9`),
모든 글리프가 advance 안, `svf2to3.py --check` 같음. 이것은 로터스의 폰트이지 카드의 영문 글씨체 아홉 가운데 하나가 아니다.

![123VGA.SET의 로터스 1-2-3 그래프 폰트(8x9 셀), LOTUS9.SVF로 그림](../images/recipes/omni-blackbox/lotus-graph-8x9.png)

<a id="omni-blackbox-open-questions"></a>

### 남은 문제

- 한글·한자·영문 페이스는 모두 BLACKBOX Plus 폰트 카드 ROM의 덤프가 있어야 한다(그 크기, 그리고 위의 지도와 맞는지).
  지도는 드라이버의 코드에서만 읽었다.
- 글씨체 번호(명조 0 .. 명샘물 4)와 영문 글씨체 아홉의 이름은 확인하지 않았다. `BBPSETUP.EXE`에는 다섯 이름 목록이 셋
  있고 하나는 가는체 자리에 필기체가 있다. 그것이 프린터용(설정의 프린터 메뉴가 고르는 24x24) 글씨체 묶음인지는 모르며,
  디스크에서 24x24 데이터는 찾지 못했다.
- 글씨체마다의 레코드 0x033 .. 0x05d(43개)와 0x3e8 .. 0x3ff(24개), 그리고 0x3800 표는 풀지 않았다.
- 제조사 관계(옴니테크, 다우기술, 큐닉스 옴니)는 당시 자료(설명서, 광고)가 있어야 한다.

[레시피 색인](../recipes.ko.md) · [도구 설명서](../tools.ko.md)
