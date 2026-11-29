[English](legacy-readers.md) | **한국어**

# 레거시 포맷 리더(Mac·HWP)

상위: [도구 목차](../tools.ko.md) · 이전: [바이너리와 ROM에서 폰트 찾기·잘라 내기](extraction.ko.md)

번호 참고 문헌(1–12)은 [참고 문헌](../tools.ko.md#11-참고-문헌)에 있다.

## 8. 레거시 포맷 리더

### `tools/macfbit3.py`

**목적.** HangulTalk 7.1.x의 자모 plane 비트맵 폰트(Seoul12, AppleGothic12, AppleMyungjo12와
24 px의 AppleGothic24 / AppleMyungjo24)를 7.1.2 설치 프로그램의 'splt' "JM" 아카이브 또는 설치된
리소스 포크에서 읽고, 그 KS X 1001 음절을 합성하며, 시트와 `bdfface.py`가 받는 BDF를 쓴다.

**상태.** 연구용 리더. 사용자가 제공한 리소스를 읽는다.

**입력.** JM 아카이브(`<Font>[splt]`의 데이터 포크), 리소스 포크, 또는 원시 'fbit' 리소스. 합성에는
7.1.2 CD의 InputBackSupport 리소스 포크(그 'HTBL' 1. 거기서는 압축되지 않음) 또는 원시 HTBL 1이 쓰인다.
포맷은 모듈 docstring에 있다. JM = 0x1e에서 시작하는 LHA -lh5-(ar002) 스트림과 바이트 합 체크섬. fbit type 3 =
`0x4E + 6 * range_count`부터 시작하는(범위 하나이면 0x54) 482개의 h x h plane(2 bank x 241). HTBL 1 = 코드마다 4바이트 항목 하나 [bank][g1][g2][g3], plane들을 OR한다.
복원할 규칙은 없다. 표 자체가 합성이며, 2,350개 KS 음절과 51개 호환 자모
(A4A1..A4D3)만 존재한다.

**출력.** `unpack`: 풀어낸 리소스 포크. `fbit`: 'fbit' 리소스. `info`: 한 줄(type, 셀, plane
개수, 합성 가능한 코드). `sheets`: 회색조 PNG 넷, `PREFIX_glyphs_x1/_x4.png`(모든 plane, 한 줄에 32개)와
`PREFIX_ks2350_x1/_x4.png`(합성된 2,350개 음절, 한 줄에 94 / 47개). `bdf`: 글리프 2,401개, h x h 셀,
`CHARSET_REGISTRY "ISO10646"`, 유니코드 `ENCODING`, `STARTCHAR KS<code>`.

**사용법.**

    python3 tools/macfbit3.py unpack SPLT.data OUT
    python3 tools/macfbit3.py fbit SRC OUT
    python3 tools/macfbit3.py info FONT [HTBLSRC]
    python3 tools/macfbit3.py sheets FONT HTBLSRC OUTPREFIX
    python3 tools/macfbit3.py bdf FONT HTBLSRC NAME OUT.bdf

**내부 모듈.** 없음. **서드파티.** 없음.
**테스트.** `tools/test_macfbit3.py`(합성 데이터. `MACFBIT3_CD712=<extracted CD tree>`를 주면 CD
파일에 대한 검사가 추가된다).

### `tools/hwpfont.py`

**목적.** DOS용 한글(HWP) 1.x와 3.0의 비트맵 폰트와 헤더 없는 KS X 1001 음절 덤프를 읽는다. 파일이 무엇인지 말하고, HWP 1.x
페이스의 음절을 HWP.EXE의 규칙으로 조합하고, 파일의 글리프를 `mkfont.py`와 `bdfface.py`가 받는 유니코드 BDF(참고 문헌 11)로 쓴다.
`jamoset.py --layout hwp1` / `844-hwp3`와 그 HWP `--eng`가 이 도구를 통해 파일을 읽는다.

**상태.** 연구용 리더. 사용자가 제공한 파일의 바이트를 읽는다(`python3 -I`로 실행한다).
HWP 1.x 조합 규칙은 `L_CLS`, `V_CLS`, `T_CLS`, `SEL`에 정의되어 있다.

**입력.** HWP 1.x `.SFT` / `.PFT`(32 바이트 "HWP Font Editor v1.0" 또는 "FE" 헤더, 크기는 정확히 32 + 글리프 수 x 글리프 바이트.
화면 폰트는 행 우선, 프린터 폰트는 열 우선): `HANGUL.SFT`(16x16, 글리프 1,193개, 조각 31/29/31개짜리 초성/중성/종성 벌이 10/4/4,
7/2/2, 6/2/2인 페이스 셋), `HANGUL1/2/3.PFT`(24x24, 980개; 7/2/3, 7/2/2, 5/2/2), `ASCII.SFT` / `ASCII.PFT`(8x16 / 14x24, 991개:
147개짜리 페이스 여섯), `HANJA.SFT`(4,888개), 기호 파일(`other`). HWP 3.0 `.FNT`(72 바이트 "FNT" 01 헤더: 형식 0 영문, 1 한글,
2 한자. 6과 8에 LE16 폭과 높이. 행 우선 글리프): `HAN*.FNT`는 KS X 1001 음절 2,350자(16 px는 360개 조각으로 이루어진 8x4x4 벌 체계 추가),
`ENG*.FNT`는 0x20부터의 코드, `HAJ16_0.FNT`는 한자. 글리프 수는 본문의 것이며, 헤더와 다르면 `info`가 알린다(HAN24는 2,710이라 적고 2,350을, ENG40은
147이라 적고 96을 담는다). 0x20-0x7E의 95자에 못 미치는 영문 FNT는 거부한다. 글리프 순서는 파일 이름이 아니라 높이를 따른다: 24행인
HWP 1.x 폰트는 열 우선이다. KS 원시: 16, 24, 32, 40, 48 px 정사각형 글리프 정확히 2,350개인 헤더 없는 파일
(75,200 / 169,200 / 300,800 / 470,000 / 676,800 바이트)로, 첫 글리프와 마지막 글리프에 잉크가 있고 서로 달라야 한다. 그 밖의 것과
16 MiB를 넘는 파일은 거부한다. `--ascii`는 `jamoset.py --eng`가 읽는 어떤 영문 폰트든 받는다.

**출력.** `info`: 한 줄(계열 `HWP 1.x font` / `HWP 3.0 FNT` / `KS X 1001 raw dump`, 종류, 글리프 수와 크기, 페이스들의 벌 수,
HWP 3.0 폰트의 이름, 8x4x4 꼬리). `bdf`: BDF 2.1(`CHARSET_REGISTRY "ISO10646"`, `PIXEL_SIZE` = 셀 높이, `ENCODING` = 코드
포인트, `STARTCHAR U+XXXX`): 한글 파일은 음절(KS X 1001 2,350자. HWP 1.x 페이스는 `--syllables all`로 11,172자 전부), 영문 파일은
U+0020..U+007E(advance = 글리프 폭), 한자 파일은 한자 4,888자. `--ascii`를 주면 그 영문 폰트의 ASCII도 넣는다(셀보다 낮으면 높이
가운데에, 자신의 advance로). ascent는 `--ascent`, 없으면 영문 페이스의 기준선(`H` 잉크 아래 행), 그것도 없으면 셀의 7/8이다.
파일에 U+0020이 없으면 빈 U+0020(셀 폭의 절반)을 쓴다. FreeType은 BDF의 첫 글리프를 `.notdef`로 보고 `mkfont.py`는 그것과 같은 글리프를 모두 버리므로, 그러지 않으면 U+AC00이 빠진다.
요약 한 줄(`wrote OUT: 2350 Hangul syllables, 95 ASCII of 14x24 from ASCII.PFT; cell 24x24, ascent 20`).

**사용법.**

    python3 -I tools/hwpfont.py info FILE
    python3 -I tools/hwpfont.py bdf FILE [--face N] [--syllables ks|all] [--ascii ENG [--ascii-face N]] [--ascent A] [--name NAME] -o OUT.bdf

`--face`는 HWP 1.x 한글 파일의 페이스(0..2) 또는 HWP 1.x ASCII 파일의 페이스(0..5)이다. 종료 코드 0, 또는 `hwpfont.py: <이유>`와
함께 1(어느 형식도 아님, 헤더와 맞지 않는 크기, 범위를 벗어난 페이스, 쓸 것이 없는 파일).

라이브러리로: `read(data)`(`Font`: `family`, `kind`, `w`, `h`, `count`, 행 정수로 된 `glyph(i)`, `jamo844`, `table`),
`Hwp1Hangul(font, face)`(`pieces(cp)`, `syllable(cp)`, 그리고 JSET 벌 함수로 쓴 규칙 `lead_class`, `init_set`, `med_set`,
`fin_set`, `init_src`, `med_src`, `fin_src`), `syllables`, `ascii_glyphs`, `hanja_glyphs`, `english(path)`, `ks_hangul()`,
`ks_hanja()`, `ks_raw_px(size)`.

**내부 모듈.** `rawcarve.py`(`bdf_text`), `jamoset.py`(`--ascii`의 `read_eng`). **서드파티.** 없음. **테스트.**
`tools/test_hwpfont.py`(합성 파일. `JOHAB_FONTS=<연구 트리>`이면 실제 HWP 1.20, HWP 3.0, 태백 파일의 해시 검사가 더해진다).

### `tools/macsfnt.py`

**목적.** Mac 형식 TrueType을 다른 도구들이 쓸 수 있게 한다. 리소스 포크(.dfont, suitcase의 포크, AppleDouble `._` 파일, MacBinary)의 'sfnt' 리소스를 나열하고 추출하며, 폰트의 cmap 서브테이블을 보고하고, Mac Korean(platform 1, script 3) 또는 Windows Wansung(3, 5) cmap만 있는
폰트에 유니코드 cmap을 추가한다.

**상태.** 범용이다. 사용자가 제공한 파일을 읽는다.

**입력.** 일반 파일로서의 리소스 포크(또는 AppleDouble / MacBinary로 감싼 것). `cmap`과 `unicode`에는 sfnt 폰트.

**출력.** `list`: 폰트 리소스당 한 줄(`TYPE<TAB>ID<TAB>NAME<TAB>BYTES`, 타입 sfnt, NFNT, FONT, FOND, fbit).
`extract`: .ttf로서의 'sfnt' 리소스. `cmap`: 서브테이블 하나당 `platform=P encoding=E format=F entries=N hangul=H`.
`unicode`: 각 두 바이트 코드를 EUC-KR(KS X 1001)로 디코딩해 만든 (3,1) format 4 서브테이블(코드 포인트가 U+FFFF를 넘으면 (3,10) format 12도)을 가진 폰트의 사본.
폰트에 이미 유니코드 서브테이블이 있으면 거부된다.

**사용법.**

    python3 tools/macsfnt.py list FILE
    python3 tools/macsfnt.py extract FILE OUT.ttf [--id N]
    python3 tools/macsfnt.py cmap FONT
    python3 tools/macsfnt.py unicode FONT OUT.ttf

종료 코드 0, 또는 메시지와 함께 1(리소스 포크가 아님, 'sfnt' 리소스 없음, 한국어 cmap 없음, 유니코드 cmap이 이미 있음).

**내부 모듈.** 없음. **서드파티.** fontTools(`cmap`, `unicode`). **테스트.** `tools/test_macsfnt.py`
(Mac Korean cmap을 가진 합성 폰트와 테스트에서 만든 리소스 포크. fontTools 자체의
리소스 리더와도 대조했다).

---

상위: [도구 목차](../tools.ko.md) · 이전: [바이너리와 ROM에서 폰트 찾기·잘라 내기](extraction.ko.md)
