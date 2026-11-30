[English](hangul-encodings.md) | **한국어**

# 한글 인코딩 입문: SBCS·DBCS에서 폰트와 플랫폼까지

[조합형과 자모 세트](jamo-sets.ko.md)를 읽거나 옛 한글 폰트를 변환하기 전에 먼저 읽는 문서다(낯선 용어는 [용어집](glossary.ko.md)에서 바로 찾을 수 있다).
오래된 한글 폰트 파일 대부분에는 현대식 유니코드 [문자표(`cmap`)](glossary.ko.md#cmap--문자-글리프-매핑-character-to-glyph-mapping)가 없다. [글리프](glossary.ko.md#글리프-glyph)는 [더블 바이트 문자 집합(DBCS)](glossary.ko.md#sbcsdbcsmbcs-sbcs-dbcs-and-mbcs)의 바이트
순서대로 나열되어 있거나, 16비트 비트 필드로 찾아 쓰는 [자모](glossary.ko.md#자모-jamo-초성중성종성) 조각 묶음으로 들어 있다. SBCS, DBCS, KS X 1001, CP949,
조합형을 이해하면 변환 도구가 왜 `--grid 0xA1,0xA1,94`, `--dense`, `--layout 844` 같은 옵션을 받는지, 그리고 한글
폰트가 왜 완성형 표와 자모 세트로 나뉘었는지 한눈에 알 수 있다.

## 목차

1. [SBCS와 DBCS](#1-sbcs와-dbcs)
2. [KS X 1001과 EUC-KR: 94 x 94 격자](#2-ks-x-1001과-euc-kr-94-x-94-격자)
3. [CP949 (UHC): 나머지 8,822자의 추가](#3-cp949-uhc-나머지-8822자의-추가)
4. [조합형 (CP1361): 격자가 아닌 16비트 비트 필드](#4-조합형-cp1361-격자가-아닌-16비트-비트-필드)
5. [옛 폰트가 글리프를 저장하는 방식](#5-옛-폰트가-글리프를-저장하는-방식)
6. [동아시아 DBCS 비교](#6-동아시아-dbcs-비교)
7. [역사: 표준 이전의 한글 (8비트 시대부터 IBM PC까지)](#7-역사-표준-이전의-한글-8비트-시대부터-ibm-pc까지)
8. [PC 밖의 한글: 클래식 Mac, X Window·유닉스, OS/2](#8-pc-밖의-한글-클래식-mac-x-window유닉스-os2)
9. [참고 문헌](#9-참고-문헌)

이어지는 문서: [아웃라인 폰트와 한글](hangul-encodings/outline-fonts.ko.md) (PostScript Type 1·OCF·CID, HWP `.HFT`, TrueType 내장 비트맵·합성 글리프, OpenType 한글 셰이핑).

---

## 1. SBCS와 DBCS

**SBCS(Single-Byte Character Set, 싱글 바이트 문자 집합)**는 문자 하나에 1바이트(0x00–0xFF, 최대 256칸)를 배정한다 [1].
ASCII는 그중 하위 7비트(0x00–0x7F: 제어 문자 33개, 인쇄 가능 문자 95개)만 쓰고, ISO 8859-1이나 DOS CP437 같은 8비트
확장은 0x80–0xFF에 악센트 붙은 라틴 문자와 선 그리기 기호를 채운다.

동아시아 문자는 256칸에 들어가지 않는다. 현대 한글 음절만 해도 초성 19 × 중성 21 × 종성 28(받침 없음 포함) =
**11,172자**이고, 한자도 수천 자를 함께 쓴다. **DBCS(Double-Byte Character Set, 더블 바이트 문자 집합)**는 ASCII를
1바이트로 유지하면서 비ASCII 문자를 **선행 바이트(lead byte)**와 **후행 바이트(trail byte)**의 2바이트 쌍으로
부호화한다 [1][2].

| 바이트 역할 | 대표 범위 | 용도 |
|---|---|---|
| 1바이트 ASCII | `0x00–0x7F` | C0 제어 문자(`0x00` NUL, `0x0A` LF), 인쇄 가능 ASCII(`0x20–0x7E`, `/`, `\`, `"` 포함) |
| DBCS 선행 바이트 | `0x81–0xFE` (EUC: `0xA1–0xFE`) | 최상위 비트가 1(`>= 0x80`)이어서 다음 바이트가 이어짐을 알린다 |
| DBCS 후행 바이트 | EUC: `0xA1–0xFE`; PC/Windows: `0x40–0x7E` 포함 가능 | 선행 바이트가 고른 행 안에서 문자를 지정한다 |

`0x00–0x7F`를 1바이트로 남겨 두는 이유는 ASCII 호환성 때문이다. C 문자열이 여전히 `0x00`에서 끝나고, 줄바꿈은 `0x0A`로
남으며, 순수 영문 파일이 그대로 유효하다 [3]. 다만 유닉스 계열 EUC와 PC/Windows DBCS 사이에는 중요한 경계가 있다.

- **EUC 계열 인코딩**은 선행·후행 바이트 *둘 다* `0xA1–0xFE`(최상위 비트 1) 안에 둔다. 후행 바이트가 `/`나 `\` 같은
  ASCII 구분자와 겹칠 일이 없다 [3][4].
- **PC/Windows DBCS 인코딩**(CP949, 조합형, Shift-JIS, Big5)은 2바이트에 더 많은 문자를 담기 위해 `0x40–0x7E`의 일부를
  후행 바이트로 재사용한다 [1][5]. 선행·후행 상태를 추적하지 않는 단순 바이트 탐색기는 후행 바이트를 ASCII 영문자,
  따옴표, 역슬래시로 오인할 수 있다.

---

## 2. KS X 1001과 EUC-KR: 94 x 94 격자

대한민국 국가 문자 집합 표준 **KS X 1001**(원래 이름 **KS C 5601-1987**, 1997년 개칭)은 ISO 2022의 **94 × 94 격자**로
구성된다. 1~94행마다 1~94열이 놓여 총 8,836칸이다 [6][7].

7비트 ISO 2022 형태(GL; ISO-2022-KR 메일 [8]과 X11 `KSC5601.1987-0` 폰트 색인에서 사용)에서는 *r*행 *c*열을
`0x21–0x7E` 범위의 `(0x20 + r, 0x20 + c)`로 적는다. **EUC-KR**은 각 바이트에 `0x80`을 더해 상위 절반(GR)인
`0xA1–0xFE × 0xA1–0xFE`의 `(0xA0 + r, 0xA0 + c)`로 옮긴다 [4][6].

Python 3.12 `euc_kr` 코덱으로 측정한 배치(89개 행에 2바이트 코드 8,225개. 1987년판은 2행의 `€`·`®` 추가와 1칸 조정 전
8,224개였다) [7][9]:

| 행 (1–94) | EUC-KR 선행 | GL 선행 | 문자 수 | 내용 |
|---|---|---|---:|---|
| 1–3 | `0xA1–0xA3` | `0x21–0x23` | 259 | 문장부호, 수학·화살표 기호, 전각 ASCII(`！`..`￣`), `€` `®`(2행) |
| 4 | `0xA4` | `0x24` | 93 | 호환 한글 자모: 현대 51자(`U+3131..U+3163`), 한글 채움 문자(`0xA4D4`, `U+3164`), 옛한글 41자 |
| 5 | `0xA5` | `0x25` | 68 | 로마 숫자, 그리스 대·소문자 |
| 6 | `0xA6` | `0x26` | 68 | 괘선(선 그리기) 문자 |
| 7 | `0xA7` | `0x27` | 79 | 단위 기호 |
| 8–9 | `0xA8–0xA9` | `0x28–0x29` | 185 | 확장 라틴 문자, 원·괄호 문자와 숫자, 분수 |
| 10 | `0xAA` | `0x2A` | 83 | 일본어 히라가나 |
| 11 | `0xAB` | `0x2B` | 86 | 일본어 가타카나 |
| 12 | `0xAC` | `0x2C` | 66 | 키릴 대·소문자 |
| 13–15 | `0xAD–0xAF` | `0x2D–0x2F` | 0 | 미배정(벤더·사용자 정의 영역으로 흔히 사용) |
| **16–40** | **`0xB0–0xC8`** | **`0x30–0x48`** | **2,350** | **완성형 한글 음절** (25행 × 94열: `가` `0xB0A1` .. `힝` `0xC8FE`) |
| 41 | `0xC9` | `0x49` | 0 | 미배정(사용자 정의 영역) |
| **42–93** | **`0xCA–0xFD`** | **`0x4A–0x7D`** | **4,888** | **한자** (52행 × 94열, 한국어 독음 `가`..`힐` 순) |
| 94 | `0xFE` | `0x7E` | 0 | 미배정(사용자 정의 영역) |

**4글자(8바이트) 채움 조합열.** 현대 한글 중 2,350자만 2바이트 격자 칸을 받았기 때문에, KS X 1001은 나머지 음절을 위해
**한글 채움 문자**(`0xA4D4`, `U+3164`) 뒤에 4행의 자모 코드 셋(초성 + 중성 + 종성, 받침 없으면 `0xA4D4`)을 이어 적는
보조 규칙을 두었다. 2바이트 코드 네 개 = **8바이트**다 [6][10]. 예컨대 Python `euc_kr` 코덱은 `쀍`(`ㅃ` + `ㅞ` + `ㄺ`)을
`a4 d4 a4 b3 a4 ce a4 aa`로 부호화한다 [10]. 이 8바이트 열을 한 음절로 조합해 그려 주는 터미널이나 폰트는 거의 없었으므로,
순수 EUC-KR 환경에서는 나머지 8,822자를 실용적으로 쓰기 어려웠다.

---

## 3. CP949 (UHC): 나머지 8,822자의 추가

Microsoft의 **CP949**(통합형 한글 코드 / **UHC**, 확장 완성형, Windows 코드 페이지 949)는 기존 EUC-KR의 2바이트 배정을
바이트 하나도 바꾸지 않고 유지한 채, 빈 선행·후행 조합에 빠진 **8,822자**의 현대 한글을 채워 넣었다 [5][11]. Python
`cp949` 코덱으로 측정한 배치:

| 영역 | 선행 바이트 | 후행 바이트 | 한글 음절 수 |
|---|---|---|---:|
| 확장 구역 A | `0x81–0xA0` (32개) | `0x41–0x5A`, `0x61–0x7A`, `0x81–0xFE` (선행당 178칸) | 5,696 |
| 확장 구역 B | `0xA1–0xC6` (`0xC652`까지) | `0x41–0x5A`, `0x61–0x7A`, `0x81–0xA0` (선행당 84칸) | 3,126 |
| 기존 EUC-KR (변경 없음) | `0xB0–0xC8` | `0xA1–0xFE` (선행당 94칸) | 2,350 |
| **합계** | | | **11,172** |

이 확장은 EUC-KR 파일과의 하위 호환성을 지켰지만 세 가지 대가를 치렀다.

1. **94 × 94 격자가 깨진다.** 한 선행 바이트당 칸 수가 178칸(`0x81–0xA0`), 84 + 94칸(`0xA1–0xC6`), 94칸(`0xC7–0xFE`)으로
   달라진다.
2. **후행 바이트가 ASCII와 겹친다.** 후행 바이트에 영문자 `A–Z`(`0x41–0x5A`)와 `a–z`(`0x61–0x7A`)가 포함되어, 다중 바이트
   시퀀스 안에 `0x80` 미만 바이트가 나타나지 않는다는 ISO 2022 원칙이 깨진다 [3][5].
3. **정렬 순서가 갈라진다.** KS 밖 음절이 `0xB0A1` 앞쪽과 `0xB0–0xC6`의 낮은 후행 바이트에 끼어 들어가므로, CP949 바이트
   순서는 `가`..`힣` 가나다 순서와 일치하지 않는다 [5].

---

## 4. 조합형 (CP1361): 격자가 아닌 16비트 비트 필드

**조합형**(KS C 5601-1992 부속서 3 표준, **Windows 코드 페이지 1361**, 삼보/KSSM 상용 조합형 기반)은 행·열 표에서 음절을
찾지 않는다 [11][12]. 음절을 이루는 세 자모를 16비트 한 워드(`1 + 5 + 5 + 5`비트)에 직접 넣는다.

```
비트 15 | 14 13 12 11 10 | 9 8 7 6 5  | 4 3 2 1 0
      1 |    초성 (5)     |   중성 (5)  |  종성 (5)
```

| 필드 | 비트 | 채움(없음) 값 | 배정된 자모 값 | 빈칸(간격) |
|---|---|---|---|---|
| 플래그 | 15 | — | `1` (2바이트 한글 표시, 선행 바이트 `0x84–0xD3`) | — |
| 초성 | 14–10 | `1` (채움/없음) | `2..20` (`ㄱ ㄲ ㄴ ㄷ ㄸ ㄹ ㅁ ㅂ ㅃ ㅅ ㅆ ㅇ ㅈ ㅉ ㅊ ㅋ ㅌ ㅍ ㅎ`) | `0`, `21..31` |
| 중성 | 9–5 | `2` (채움/없음) | `3..7` (`ㅏ ㅐ ㅑ ㅒ ㅓ`), `10..15` (`ㅔ ㅕ ㅖ ㅗ ㅘ ㅙ`), `18..23` (`ㅚ ㅛ ㅜ ㅝ ㅞ ㅟ`), `26..29` (`ㅠ ㅡ ㅢ ㅣ`) | `0, 1, 8, 9, 16, 17, 24, 25, 30, 31` |
| 종성 | 4–0 | `1` (받침 없음) | `2..17` (`ㄱ..ㅁ`), `19..29` (`ㅂ..ㅎ`) | `0, 18, 30, 31` |

중성과 종성의 빈칸은 의도적인 설계다. 후행 바이트가 C0 제어 문자(`0x00–0x1F`), 공백(`0x20`), `0x7F`, 문제가 되는 ASCII
기호를 피하도록 비워 둔 결과, 한글의 후행 바이트는 `0x31–0x7E`와 `0x81–0xFE`에 놓인다 [1][12]. 예를 들어 `한`(`ㅎ` = 20,
`ㅏ` = 3, `ㄴ` = 5)은 `1 10100 00011 00101` = `0xD065`가 된다(`가`는 `0x8861`, `힣`은 `0xD3BD`). 현대 한글 11,172자
모두가 빈틈없는 `가`..`힣` 순서로 고유 코드를 갖는다(유니코드 `U+AC00..U+D7A3`와 같은 순서이지만 필드 간격 때문에 단순
덧셈으로는 변환되지 않는다) [12].

**조합형 폰트가 자모 세트인 이유.** 조합형 코드 안에 이미 `(초성, 중성, 종성)`이 들어 있으므로, 렌더러가 2,350자나
11,172자의 완성 비트맵을 저장할 필요가 없다. 5비트 필드 셋을 꺼내 주변 자모에 맞는 모양("벌")을 고르고(예: 초성 8벌 ×
중성 4벌 × 종성 4벌 = 360조각, 16×16 1 bpp 기준 약 11.5 KB), 세 조각을 한 셀에 겹쳐 그린다. 변환 공식, 벌 체계, SVF
`JSET` 블록의 상세 내용은 [조합형과 자모 세트](jamo-sets.ko.md)를 참고한다.

---

## 5. 옛 폰트가 글리프를 저장하는 방식

옛 한글 폰트 파일은 대개 유니코드 `cmap` 표가 없다. 대신 그것을 읽던 시스템의 인코딩 구조를 그대로 반영해 두 가지 중 하나로
저장된다.

1. **격자·코드 순서의 완성형 표 (KS X 1001 / DBCS 순서).**
   단순 바이너리 파일에 고정 크기 비트맵을 94 × 94 격자 전체(`0xA1`행 `0xA1`열부터 행당 94칸) 또는 조밀한 2,350자 블록
   (`0xB0A1`..`0xC8FE`) 순서대로 늘어놓는다. 그래서 `tools/rawcarve.py bdf`가 별도 문자표 없이 `--grid 0xA1,0xA1,94`나
   `--dense`만으로 원시 비트맵에 유니코드 코드 포인트를 붙일 수 있다([추출 도구](tools/extraction.ko.md#toolsrawcarvepy)).
2. **벌별 자모 조각 표.**
   DOS 원시 폰트, ROM, 한글 드라이버는 몇백 개의 자모 조각을 정해진 벌 순서(8×4×4, 6×2×1, 기종별 ROM 규칙 등)로 저장하고
   그릴 때 조합한다. 텍스트 파일은 EUC-KR을 쓰더라도 그리기 직전에 조합형으로 바꾸어 자모 세트로 출력하는 시스템도 많았다.

| 원본 계열 | 파일 안의 글리프 배치 | 도구와 레시피 |
|---|---|---|
| OS/2 System DBCS (`$korZN16.FNT`, `$korZN24.FNT`) | 압축된 94 × 94 KS X 1001 격자 (`0xA1–0xFD`) | [`os2dbcs.py`](tools/extraction.ko.md#toolsos2dbcspy) + `rawcarve.py bdf --grid 0xA1,0xA1,94` ([OS/2 레시피](recipes/os2.ko.md)) |
| KS X 1001 원시 덤프, HWP 3.0 `HAN*.FNT`, MAME 아케이드 스프라이트 | 조밀한 2,350음절 (`0xB0A1–0xC8FE`) 또는 94 × 94 격자 | [`hwpfont.py`](tools/legacy-readers.ko.md#toolshwpfontpy) / `rawcarve.py bdf --dense` ([DOS 폰트](recipes/dos-fonts.ko.md#ks-x-1001-원시-덤프), [MAME ROM](recipes/rom-mame.ko.md)) |
| Windows 3.1 / 95 `.TBM`, `HFONT.SYS` | 비트 반전된 KS X 1001 한글·기호·한자 블록 | [`tbmfont.py`](tools/extraction.ko.md#toolstbmfontpy) + `rawcarve.py bdf --invert` ([Windows 레시피](recipes/windows.ko.md)) |
| DOS 원시 자모 폰트 (`HANGUL.FNT`), IBM HBIOS V3.0 | 8×4×4 조각 (16 px 기준 11,520 B; HBIOS 24 px는 360조각 뒤에 2,350음절) | [`jamoset.py --layout 844`](tools/jamo-builders.ko.md#toolsjamosetpy), [`johab844.py`](tools/face-builders.ko.md#toolsjohab844py) ([DOS·HBIOS 레시피](recipes/dos-fonts.ko.md)) |
| 한글 VGA BIOS ROM, MSX ROM, SPC-1500 ROM | 하드웨어 자모 조각 표 또는 포트 뱅크 방식 완성형 ROM | [`binscan.py`](tools/extraction.ko.md#toolsbinscanpy), [`rawcarve.py compose`](tools/extraction.ko.md#toolsrawcarvepy) ([86Box](recipes/rom-86box.ko.md), [MSX](recipes/rom-msx.ko.md), [MAME](recipes/rom-mame.ko.md)) |
| X11 한글 BDF/PCF (`KSC5601.1987-0`, `johab844-1`) | BDF `ENCODING`에 GL `0x2121–0x7E7E` 또는 조각 번호 `0–359` / `0–528` | [`bdfface.py`](tools/face-builders.ko.md#toolsbdffacepy), `jamoset.py --layout hanterm-*` ([X Window 레시피](recipes/x-window.ko.md)) |

---

## 6. 동아시아 DBCS 비교

한글 DBCS 인코딩은 비슷한 ASCII 호환성 절충을 택한 다른 동아시아 인코딩 셋과 나란히 놓인다 [1][13][14][15].

| 인코딩 | 문자 / 표준 | 선행 바이트 | 후행 바이트 | 94 × 94 격자? | 후행 ASCII 겹침? |
|---|---|---|---|---|---|
| **EUC-KR** | 한글 (KS X 1001) | `0xA1–0xFE` | `0xA1–0xFE` | 예 | 아니오 |
| **CP949 (UHC)** | 한글 (KS X 1001 + 8,822자) | `0x81–0xFE` | `0x41–0x5A`, `0x61–0x7A`, `0x81–0xFE` | 아니오 (확장) | 예 (`A–Z`, `a–z`) |
| **조합형 (CP1361)** | 한글 (KS C 5601-1992 부속서 3) | `0x84–0xD3` (한글), `0xD8–0xFE` (기타) | `0x31–0x7E`, `0x81–0xFE` (한글) | 아니오 (비트 필드) | 예 (`1–~`) |
| **Shift-JIS** | 일본어 (JIS X 0208) | `0x81–0x9F`, `0xE0–0xEF` | `0x40–0x7E`, `0x80–0xFC` (홀·짝 분리) | 변환된 94 × 94 | 예 (`0x5C` `\` 포함) |
| **Big5** | 중국어 번체 | `0x81–0xFE` (표준 `0xA1–0xF9`) | `0x40–0x7E`, `0xA1–0xFE` | 아니오 (행당 157칸) | 예 (`0x5C` `\` 포함) |
| **GB 2312 (EUC-CN)** | 중국어 간체 | `0xA1–0xF7` (격자 `0xA1–0xFE`) | `0xA1–0xFE` | 예 | 아니오 (상위 GBK는 예) |

---

## 7. 역사: 표준 이전의 한글 (8비트 시대부터 IBM PC까지)

KS C 5601-1987과 1992년 조합형 부속서가 PC 인코딩을 정리하기 전에는, 가정용 컴퓨터·확장 카드·워드프로세서마다 각자
한글 출력 방식을 만들었다. 이 절은 이 저장소가 변환하는 옛 폰트들이 왜 그런 형태를 띠는지 이해하기 위한 역사적 배경이다.
1차 기술 문서로 확인하지 못한 세부는 *미확인(unverified)*으로 표시한다.

### 7.1 청계천 한글과 애플 II 호환기

1980년대 초 국내에 보급된 애플 II 수입기와 국산 호환기(1981~1982년 삼보의 **트라이젬 20**, 세운상가·청계천 전자상가에서
조립한 보드 등)는 영문 전용 문자 ROM만 갖고 있었다 [16][17]. 청계천 일대의 기술자와 업체들이 만든 부가 장치를 통칭해
**청계천 한글**이라 부른다. 여기서는 두 갈래를 구별하며, 아래 그림의 폰트는 앞의 것에만 속한다. 1980년대 애플 II 한글
*소프트웨어* 폰트이지, 청계천 호환 보드의 ROM이 아니다.

- **소프트웨어 HGR 드라이버와 n바이트 입력.** 초기 애플 II 한글 유틸리티는 자모 비트맵을 RAM에 올리고 애플 II의 고해상도
  그래픽(`HGR`) 화면에 음절을 그렸으며, BASIC에서 `CALL` 진입점으로 켰다. 전환 부호로 둘러싼 가변 길이 n바이트 자모열을
  썼다 [16][18]. 그중 **CALL-3327**(마이크로소프트웨어 1986년 6월호 목록)은 더는 풍문이 아니다. 원본 디스크 이미지와 복원한
  소스가 [iolo/call3327](https://github.com/iolo/call3327)에 공개되어 있고 [35], 폰트의 조합 규칙은
  [iolo/call3327-fonts](https://github.com/iolo/call3327-fonts)에 있다 [36]. 폰트는 7×8 픽셀 조각 128개뿐이다(조각당 8바이트,
  바이트당 7픽셀, 0번 비트가 맨 왼쪽). 0x01–0x19는 확장 모음과 겹받침, 0x20–0x5D는 ASCII, 0x5E–0x70은 초성 19자,
  0x71–0x7E는 기본 모음 14자다. 음절은 이 조각들을 14×16 칸(가로 모음은 7×16)에 맞춰 조합하며, 11,172음절을 모두 만들 수
  있다. 폰트는 읽어 들인 프로그램의 `$8FF`–`$CFE`(디스크 이미지의 0x718B)에 있고, 같은 폰트가
  [iolo/a2han](https://github.com/iolo/a2han)의 디스크 `kor-luck.dsk`에도 들어 있다 [37].
- **16×16 자모 조각 폰트를 쓴 한글 프로그램.** 다른 애플 II 프로그램은 16×16 조각 184개(조각당 32바이트: 2바이트 열 × 16행,
  바이트당 8픽셀)의 6×2×1 조각 폰트를 실었다. 빈 조각 1개, 중성 2벌(받침 없음 21개, 있음 21개), 받침 유무(3배)와 모음 종류(세로·
  가로·겹)로 고르는 초성 6벌 × 19개, 종성 27개로 이루어진다. 음절은 초·중·종성 조각의 OR다. 프로그램 이름을 딴 파일(HGKEY,
  HLINK, JOONG, MR128, ROMAX, SCRN9, WCOMM, WOORI)은 iolo가 공개한 덤프에서 해독했다 [38]. iolo의 `han_*.fnt`는
  같은 조각의 바이트를 모두 비트 반전하고 유니코드 자모 순서로 재배열한 것이며, 비어 있지 않은 조각 183개가 HGKEY, HLINK,
  JOONG, MR128, ROMAX, SCRN9, WOORI에서는 모두 같고 WCOMM은 두 개가 다르다. `han_woori.fnt` 같은 파일을 카드 ROM으로 소개한
  옛 설명은 바로잡는다. 이들은 애플 II 프로그램의 폰트다.
- **하드웨어 한글 ROM 카드와 7비트 한글.** 확장 슬롯 카드에 한글 폰트 ROM 칩을 실어 출력 속도를 높이고 메인 RAM을 아꼈다
  [16][17]. 초기 8비트 소프트웨어가 최상위 비트(7번 비트)를 지우거나 예약하는 일이 잦았기 때문에, 7비트 ASCII 범위 안에서
  알파벳 대·소문자 쌍으로 한글을 부호화한 **7비트 한글 카드**(청계천 7비트 카드)도 널리 쓰였다. 값이 싸고 7비트 영문
  프로그램과 덜 충돌했지만 표현 글자 수가 제한되었고(일부 카드 약 1,300자) 영문 문자열과 겹쳐 `dBASE`가 깨진 한글로
  표시되는 문제가 유명했다 [17][18]. 정확한 ROM 핀 배열, 카드별 조각 표, 어느 호환 보드에 어떤 ROM이 실렸는지, 전체 글자 수는
  여기서 *확인 안 됨*이며, 그런 카드의 ROM 덤프는 찾지 못했다.

![CALL-3327의 7×8 픽셀 조각 128개, 14×16 칸에 조합하는 폰트, 2배](images/encodings/a2-call3327.png)

*CALL-3327(마이크로소프트웨어, 1986년 6월호): 복원한 폰트의 7×8 픽셀 조각 128개. [iolo/call3327](https://github.com/iolo/call3327) [35]. 음절은 이 조각을 14×16 칸에 조합한다.*

![애플 II 한글 프로그램 HLINK의 16×16 폰트: 6×2×1 자모 세트 조각 184개](images/encodings/a2-hlink-16x16.png)

*애플 II 한글 프로그램 HLINK의 16×16 폰트: 조각 184개의 6×2×1 자모 세트. iolo가 공개한 덤프에서 해독 [38].*

![같은 폰트의 조각 시트: 중성 2벌, 초성 19개씩 6벌, 종성 27개](images/encodings/a2-hlink-pieces.png)

*조각 시트: 중성 2벌, 초성 19개씩 6벌, 종성 27개.*

### 7.2 삼성 SPC-1000과 SPC-1500

- **삼성 SPC-1000 (1983):** 삼성의 첫 8비트 가정용 컴퓨터(Z80A 4 MHz, 샤프 MZ 계열 참고, RAM 64 KB, Hu-BASIC 32 KB
  ROM, 카세트 데크 일체형)는 모토로라 **MC6847**(호환 칩 AMI S68047) 비디오 칩과 6 KB VRAM을 썼다(32×16 텍스트, 256×192
  흑백 그래픽) [19]. MAME의 `spc1000.cpp`는 문자 생성기를 비디오 RAM에서 읽으므로(`m_p_videoram[0x1000 + (ch & 0x7f) * 16 + line]`),
  문자표는 BIOS 이미지(`spcall.rom`, sha256 `f6867816cf56ab0536687bc7922d0411ba6302cf49f4a64c4f957ee3c99a46d7`)에 있고 VRAM으로 복사된다. 표는 파일 오프셋 0x5000부터 8×12
  칸이다(ASCII 0x20은 0x524C, `A`는 0x53E8) [39]. 그 안에 **한글 그림문자**가 있다. 자모 비슷한 선 조각 몇 개, 달력·시간
  낱말 일 월 화 수 목 금 토와 년 시 분 초 개 대 인 도 원, 그리고 한자 요일 日月火水木金土다. 낱말 통째의 칸이지 한글 폰트가 아니며,
  자모 세트도 음절 표도 없다. 어느 BIOS 루틴이 VRAM으로 복사하는지, BIOS나 BASIC이 각 칸에 어떤 문자 코드를 주는지(7비트
  `ch & 0x7f`로는 0x5690 위의 그림문자에 닿을 수 없어, 확인하지 못한 뱅크나 속성이 있어야 한다), 실제 키보드 표기는
  *확인 안 됨*이다. SPC-1000용 공장 출하 한글 ROM이나 카트리지가 있었는지도 *확인 안 됨*이다 [19].
- **삼성 SPC-1500 (1987):** SPC-1000과 호환되지 않는 샤프 X1 참고 Z80A 기종(96 KB SR-BASIC ROM, 640×200 8색 그래픽)으로,
  삼성 자체 한글 표시 칩(`SSE-1500V`)과 8 KB 반전 폰트 ROM 네 개(`ss150fnt.bin` 영문 8×8·8×16, `ss151fnt.bin`–`ss153fnt.bin`
  초·중·종성 조각)를 탑재했다 [20][21]. MAME의 `spc1500.cpp`(`ROM_LOAD` 네 줄과 `crtc_update_row`)에서 직접 확인한 대로,
  CRTC 하드웨어는 삼성 조합형 코드를 `(h1, h2, h3)`로 나누고 **초성 6벌·중성 2벌·종성 2벌**(8픽셀 띠로 저장한 16×16 조각
  210개)을 골라 비트 AND로 조합한다(0비트가 잉크). 네 ROM은 차례로 32 KB 영역으로 올라가며, `ss150fnt`에는 영문 8×8(0번지)과
  8×16(0x1000번지)이 들어 있다. SHA-256은 `ss150fnt.bin` `ff02f30759e9d659f6401bf33b30cef60999b5f0ec494a9d00704c86ebc755ba`, `ss151fnt.bin` `61da3df619a733a085d6e4935fd78934b06e0efc1674433ef9c4feae88665888`, `ss152fnt.bin`
  `a4382b11315f7a5b43ac1cb234bcf19a79a5126d44534fc7dc3b069d6e709f15`, `ss153fnt.bin` `04eb63e4f6eff0ac0447b3bcda77c6d1e7e2b2fa1d199d43e3636aae9213ef5d`다정확한 추출 절차와
  명령은 [삼성 SPC-1500](recipes/rom-mame.ko.md#삼성-spc-1500-반전된-rom-네-개의-자모-세트정확)에 있다.

![SPC-1500 폰트 ROM으로 그린 한글: 삼성 SPC-1500 한글, 대한민국 가나다라마바사, 3배](images/encodings/spc1500-text.png)

*삼성 SPC-1500의 한글 샘플. 폰트 ROM 네 개의 조각(210개, 16×16)을 이 기기의 조합 규칙대로 합성한 글꼴로 그렸다. ASCII는 SPC-1500의 8×16 영문 폰트이고, 화면은 우리가 그린 것이다(실제 화면은 CRT 주사선이었고 확대하지 않았다).*

![SPC-1500 한글 ROM의 조각: 16×16 칸, ROM 오프셋과 슬롯 번호](images/encodings/spc1500-pieces.png)

*SPC-1500 한글 ROM의 조각. 초성 3개 세트, 중성 세트 0, 종성 세트 0/1의 16×16 칸과 ROM 오프셋 규칙, 슬롯 번호. 글자 하나는 초성·중성·종성 조각의 AND. 중성 슬롯이 어느 모음인지는 드라이버가 아니라 그림을 보고 읽었다(*확인 안 됨*).*

![SPC-1000 BIOS 문자표의 한글 그림문자 칸, 8×12, 3배](images/encodings/spc1000-cells.png)

*SPC-1000 문자표(BIOS `spcall.rom`, 8×12 칸) 안의 한글 그림문자. 선 조각 몇 개, 일 월 화 수 목 금 토와 년 월 일 시 분 초 개 대 인 도 원 같은 달력·시간 낱말, 그리고 한자 요일·시간 글자. 숫자는 파일 오프셋(16진).*

### 7.3 한국 MSX 기종 (대우 IQ·CPC, 금성 FC, 삼성 SPC-800)

1984~1988년 국내 가전사들은 MSX 규격을 널리 채택하면서 본체에 한글 BIOS·SUB-ROM을 내장해 별도 카트리지 없이 MSX-BASIC과
교육용 프로그램을 한글로 돌렸다 [22][23].

- **MSX1 — 대우 IQ-1000 (`DPC-100`/`180`/`200`), 금성 `FC-80U`, 삼성 `SPC-800`:** 대우 DPC 계열과 금성 `FC-80U`는
  MSX1 BIOS 문자표(`dpc-200_basic-bios1.rom`의 `0x1B49`)에 8×8 자모 셀을 두고, 별도 한글 BASIC 드라이버 ROM
  (`dpc-200_hangul.rom`, `fc-80u_hangul.rom`)이 텍스트 2줄 × 1~2칸에 걸쳐 음절을 조합한다 [22]. 삼성 **SPC-800**(1984)은
  삼성이 만든 유일한 MSX1 기종이다 [24]. 덤프 두 개는 MAME `msx1.cpp`에서 `BAD_DUMP`("검증 필요")로 표시되어 있고 [40],
  역할은 이렇게 나뉜다. `spc800han.rom`(16 KB, sha256 `a945daf925a52fee0cca2198887778d3dcb983e1a8ff4b30efd29b80248e92dd`, `hangul` 영역의 슬롯 0-2 페이지 1)은 **폰트가 아니라
  한글 BASIC 코드**다. MSX ROM 머리말 `AB`와 Z80 코드로 시작하고 "HANOFF", "version 2.0", "Copyright 1984 by Qnix" 문자열이
  있으며, 위쪽 8 KB는 0x5E 한 바이트로 채워져 있다. 반면 `spc800bios.rom`(32 KB, sha256 `cda1e25c0859d33441f2c39485e98d31d13c0e82b7761213512c554e32fcaaab`)에는 **8×8 문자표가
  들어 있다**(파일 오프셋 0x1B47부터 256칸, `A`는 0x41). 코드 0x86–0xFE(약 121칸)가 한글 조각이다. 0x86–0x9F는 자음 비슷한
  기본 모양이고, 그 뒤로 자음+모음 모양과 세 줄로 쌓은 조각이 많다. 이 조각이 음절로 어떻게 합쳐지는지(두 칸을 나란히 놓는지,
  세 줄로 쌓는지, 한글 BASIC이 직접 그리는지), `HANOFF`가 무엇을 끄는지, ASCII 밖의 실제 코드 대응은 *미해결*이다(Z80 코드를 읽어야
  한다). 그래서 글자 샘플은 그리지 않았다. 대우 것과 같은 계열인지(오프셋이 `0x1B49`와 두 바이트 다르다)는 바이트 단위로 비교하지
  않았다(*확인 안 됨*).
- **MSX2 — 대우 IQ-2000 (`CPC-300`/`300E`/`330K`)와 `CPC-400`/`400S`:** MSX2 SUB-ROM의 상위 16 KB에 16×16 **6/2/2
  자모 조각 폰트**가 들어 있어 현대 한글 11,172자를 정확히 그린다. `CPC-400`/`400S`는 여기에 더해 I/O 포트 `D8h`/`D9h`
  뒤에 256 KB 완성형 폰트 ROM(`cpc-400s_hangulfont.rom`, 한글 2,591음절과 한자)을 추가했다. SHA1 검증 ROM 목록과 변환
  레시피는 [한국 MSX 폰트 (MSX2와 MSX1)](recipes/rom-msx.ko.md#한국-msx-폰트-msx2와-msx1)에 있다.

![SPC-800 BIOS의 8×8 문자표, 코드 0x80-0xFF, 한 줄에 16칸](images/encodings/spc800-bios-8x8.png)

*SPC-800(MSX1) BIOS의 8×8 문자표(파일 오프셋 0x1B47) 코드 0x80–0xFF, 한 줄 16칸. 카드 무늬 다음에 8×8 칸 한글 표시용 조각(자모와 자음+모음 합자 모양)이 있다. 조각이 어떻게 합쳐지는지는 미해결이다.*

비교로, [MSX 레시피](recipes/rom-msx.ko.md#한국-msx-폰트-msx2와-msx1)가 대우 MSX1 BIOS로 만드는 글꼴이다. 8×8 자모 셀을 모아쓰기 규칙으로 배치한다.

![대우 MSX1 폰트: BIOS 8×8 자모 셀을 모아쓰기 규칙으로 배치, 2배](images/recipes/msx/msx1.png)

### 7.4 7비트·n바이트와 제조사별 조합형 코드

1987년 이전에는 대형기·유닉스 호스트·PC에 걸쳐 세 가지 계열의 조합 코드가 경쟁했다 [1][12][18].

- **KS C 5601-1974 / KS C 5601-1982 (7비트 n바이트 한글):** 기본 자모 51자를 7비트 코드 공간에 배치하고 ISO 2022 전환
  제어 문자 **`SO`(`0x0E`)**와 **`SI`(`0x0F`)**로 영문과 한글을 전환했다 [1][8]. 음절 하나가 2~5바이트(전환 부호 포함)로
  가변 길이여서 7비트 직렬 회선과 초기 국내 유닉스 망(SDN)에서는 통했지만, 커서 이동과 고정 폭 데이터베이스 처리가 번거로웠다.
- **2바이트·3바이트 조합 코드:** 전환 부호 없이 고정 폭 음절을 다루기 위해 PC 업계는 2바이트(16비트) 조합형으로 옮겨 갔고,
  일부 전문 도구에서는 초·중·종성에 각 1바이트씩 쓰는 3바이트 내부 표현도 사용했다 [1][18].
- **서로 호환되지 않던 제조사별 2바이트 조합형:** 1980년대 중반 **삼보**, **삼성**, **금성**과 한글도깨비 같은 서드파티
  드라이버가 16비트 워드 안의 비트 배치나 자모 번호를 각자 다르게 정했다 [12][18]. 삼성 PC에서 만든 문서를 삼보 PC에서 열면
  글자가 깨졌다. 결국 삼보의 배치(KSSM / 상용 조합형)가 PC 사실상 표준으로 굳어져 KS C 5601-1992 부속서 3으로 편입되었다
  (초기 삼성·금성 2바이트 조합형의 정확한 비트 매핑 표는 여기서 *미확인*이다).

### 7.5 IBM PC 한글 카드, 허큘리스 TSR, 완성형 대 조합형

국내 16비트 IBM PC XT/AT 시장에서는 비싼 컬러 카드 대신 흑백 **허큘리스 그래픽 카드(HGC, 720×348)**가 표준처럼 쓰였다.
HGC에는 한글 문자 생성기가 없었으므로 초기에는 하드웨어 **한글 카드**를 꽂아 썼다. 삼보의 **CHP 카드** 같은 조합형 카드와
삼성·금성·현대 및 중소업체들의 행정전산망용 완성형 카드가 함께 팔렸다 [17][25].

#### 한국 허큘리스 카드와 문자 ROM

IBM 모노크롬 디스플레이 어댑터(MDA)는 고정 문자 ROM으로 글자를 그린다. 9 × 14 픽셀 칸 80 × 25(720 × 350), 코드 페이지 437의 글리프
256개이며, 6845 CRT 컨트롤러가 18.432 kHz 수평 주파수로 구동한다 [41]. 허큘리스 그래픽 카드는 이 텍스트 모드를 그대로 두고
소프트웨어가 무엇이든 그릴 수 있는 720 × 348 그래픽 모드를 더했다 [42]. 한국의 **한글 카드**는 허큘리스급 카드에 한글(흔히 한자도)
**문자 ROM**을 더한 것으로, 완성된 글리프를 CPU가 그리는 대신 카드가 텍스트 화면에 얹었다 [43]. 개략적으로는 프로그램이 2바이트
코드를 이웃한 두 텍스트 칸에 쓰면, 카드가 첫 칸에 16 × 16 글리프의 왼쪽 절반을, 둘째 칸에 오른쪽 절반을 폰트 ROM에서 꺼내
그린다. 이것이 개별 카드와 정확히 같은지는 ROM을 읽은 카드(아래)에서만 안다.

자료가 전하는 시장 모습은 이렇다.

- **소프트웨어 그래픽 한글**(아래 NKP처럼 그래픽 모드에서 그리는 TSR과 프로그램)은 추가 하드웨어가 필요 없었지만 한 설명에 따르면
  카드의 약 15 % 속도였다 [43]. 카드가 팔린 이유다.
- **7비트 완성형 카드**는 7비트 코드로 부르는 완성형 폰트를 실어 영문 업무용 소프트웨어가 그대로 돌았다. 가장 큰 약점은 표현
  글자가 약 1,350음절뿐이라는 것이었다 [44]. 이것이 §7.1의 청계천 7비트 카드와 같은 것인지는 *확인 안 됨*이다.
- **삼보의 카드**("한글 모노 카드", "모노 한글 Enhancement 카드")는 조합형 카드로, 삼보 PC에 내장되거나
  따로 팔렸다. 한자 ROM은 3,640자 또는 4,888자였고, "삼보 트라이젬 한글" 코드는 그래픽 문자 125자를 지원했다 [44]. 조합형 카드는
  음절을 저장하지 않고, 조합형 코드의 비트 필드로 지정하는 초성+모음 칸과 종성을 OR한다.
- 행정전산망용 **KS 완성형 카드**는 KS C 5601의 2,350음절과 한자 4,888자를 담았다 [44].
- 1980년대 말에는 스무 곳이 넘는 업체가 한글 카드를 팔았고 삼보도 "엘리트보드"라는 이름으로 그중 하나였다 [43]
  (이코노미21 기사는 사이트 인증서가 만료되어 이 문서를 쓰며 다시 읽지 못했다. 수치는 [삼보 ELITE 레시피](recipes/sambo-elite.ko.md#트라이젬삼보-elite-한글-디스플레이-카드)의 요약을 따른다).
- **TSR 뒤의 폰트 카드.** 폰트 카드와 소프트웨어 BIOS를 묶은 제품도 있었다. 옴니 블랙박스 플러스(다우기술, 1992)는 모든 글리프를 카드
  ROM에 두고, 본체에 이미 꽂힌 VGA나 허큘리스 어댑터로 그리되 `BBPVGA`·`BBPHER` 드라이버가 카드에서 글리프를 읽었다. 전자신문
  칼럼은 옴니테크의 「블랙박스」를 마이한글, 한메한글, 태백한글과 함께 1990년대 초의 인기 한글 카드로 꼽는다 [45]
  ([옴니 블랙박스 레시피](recipes/omni-blackbox.ko.md) 참고. 유진, 현대, 대우, 삼성의 드라이버는 폰트 카드가 아니라 소프트웨어 한글 BIOS이며 [DOS 한글 BIOS 드라이버](recipes/hangul-drivers.ko.md#hangul-drivers-summary)에 있다).

**실제 예: 트라이젬 "ELITE" 카드.** 소유자의 보드(REV D, 납땜면에 "SSE-7")는 8비트 ISA 카드다. *보드에서 보이는 것:* UM6845 CRT
컨트롤러, 트라이젬 게이트 어레이 TA2001–TA2004, 16.257 MHz 수정 발진자, 비디오 DRAM 64 KB(64K × 4 칩 두 개), TA4001이라 적힌
40핀 마스크 ROM(4 Mbit, 부품 번호를 보통대로 읽으면 512 KB, **덤프하지 못함**), "ELITE" U18, U19, U21–U25가 적힌 EPROM 일곱 개.
*추정이며 확인하지 않은 것:* 16.257 MHz는 MDA/허큘리스의 도트 클럭이고 6845와 64 KB 비디오 메모리와 함께 한글 문자 생성기를 가진
흑백 허큘리스급 카드임을 가리킨다. "ELITE"는 2000년의 한글 카드 연혁에 나오는 "삼보컴퓨터(엘리트보드)"와 맞고, EPROM의 그래픽
글리프 125개와 한자 4,888자는 1989년의 삼보 코드 설명과 맞지만, 카드 모델명은 보드에 인쇄되어 있지 않다. *EPROM 덤프에서 읽은 것:*
U18과 U19에는 조합형 코드의 비트로 지정하는 초성+모음 칸과 종성의 조합형 폰트, 한글 모드 영문 폰트, 14행 코드 페이지 437
폰트가 있고, U21–U25에는 KS C 5601 기호와 한자 4,888자 전부가 조합형 코드 위치에 있다. *모르는 것:* TA200x ASIC이 코드 쌍을 어떻게
잡아 두는지, TA4001에 무엇이 들었는지(두 번째 한자 세트나 완성형 폰트일 수 있음), JM1 점퍼(S / W / J 표시)가 무엇을 고르는지.
ROM 지도 전체와 변환 명령은 레시피에 있다([삼보 ELITE 레시피](recipes/sambo-elite.ko.md#트라이젬삼보-elite-한글-디스플레이-카드) 참고).

1988~1989년 무렵에는 HGC 그래픽 메모리에 자모 조각을 직접 그리는 램 상주 소프트웨어 드라이버(**TSR**)가 하드웨어 카드를
빠르게 대체했다.

- **NKP (`NKP.COM`, 1989):** 삼보 조합형을 쓰는 허큘리스 한글 TSR로, 행을 잘라 압축한 초성 8·중성 2·종성 1벌 조각을
  쓴다 — [NKP: 조각을 잘라 저장한 허큘리스 한글 TSR](recipes/programs-and-drivers.ko.md#nkp-조각을-잘라-저장한-허큘리스-한글-tsr).
- **한글도깨비 (1988):** 최철용이 발표한 소프트웨어 한글 BIOS(뒤에는 ROM 카드로도 판매)로 8×4×4 원시 조각 폰트를 썼다 —
  [도깨비: 드라이버 안의 폰트](recipes/programs-and-drivers.ko.md#도깨비-드라이버-안의-폰트).
- **VGA BIOS 폰트 ROM:** 이후 한글 VGA 카드(삼보·가산·ATI)는 8×4×4 자모 표를 VGA BIOS ROM에 넣었다 —
  [한글 VGA 폰트 ROM (86Box)](recipes/rom-86box.ko.md).

제조사마다 조합형 코드가 달라 호환이 깨지는 상황에서, 행정전산망 단말기와 정보 교환을 위해 한자까지 아우르는 단일 표준이
필요하자 **KS C 5601-1987**은 2,350자 완성형 표를 국가 표준으로 확정했다 [26]. 이로써 **완성형 대 조합형 논쟁**이 본격화되었고,
아래아한글·보석글 등 워드프로세서와 사용자의 11,172자 요구가 이어지면서 1992년 부속서 3 조합형 채택, Windows 95의 CP949
확장, 그리고 유니코드 `U+AC00..U+D7A3` 11,172자 블록으로 정리되었다 [12][26]. 표준화 연표는
[왜 완성형이 남았는가](jamo-sets/character-set.ko.md#14-왜-완성형이-남았는가-배경)에 있다.

---

## 8. PC 밖의 한글: 클래식 Mac, X Window·유닉스, OS/2

### 8.1 클래식 Mac OS: HangulTalk, WorldScript, MacKorean

Apple은 클래식 매킨토시에서 **HangulTalk**(1988년 System 4.1용 HangulTalk 1.0부터)으로 한글을 지원했고, System 7.1
(1992)부터는 2바이트 문자 체계를 위한 **Script Manager**와 **WorldScript II** 구조로 통합했다 [27][28]. 영문판 등 다른
언어판 System 7 / Mac OS 8 사용자도 **Korean Language Kit(KLK)**를 추가 설치해 한글을 읽고 쓸 수 있었다 [27].

- **인코딩 (MacKorean):** 클래식 Mac 한글 인코딩(`kTextEncodingMacKorean`, Windows 코드 페이지 10003)은 EUC-KR /
  KS X 1001(`0xA1–0xFE × 0xA1–0xFE`)을 바탕으로 1바이트 `0x80–0xA0`과 추가 2바이트 영역에 Apple 확장 기호·호환 글리프를
  더한 체계이며, 유니코드 컨소시엄의 `MAPPINGS/VENDORS/APPLE/KOREAN.TXT`에 정의되어 있다 [29]. Apple은 Mac OS 8.5(1998)의
  ATSUI부터 유니코드로 옮겨 가기 시작했고 Mac OS X에서 UTF-8을 기본으로 채택했다 [28].
- **폰트(`fbit`, `NFNT`, `sfnt`)와 입력기:** 초기 HangulTalk은 한글을 자모 조각 **`fbit`** 리소스(1.0은 `fdef` 규칙,
  7.1.x는 `HTBL` 표)로 두고 영문 `FONT`/`NFNT` 비트맵과 짝지었으며, System 7.5.3–Mac OS 8.5에서는 내장 `bloc`/`bdat`
  비트맵 스트라이크를 갖춘 완성형 **`sfnt`** TrueType으로 옮겼다. 시스템과 KLK 입력기는 두벌식·세벌식 자판과 한자 변환을
  제공했다. 측정한 폰트 목록과 변환 명령은 [클래식 Mac 한글 비트맵 폰트](recipes/classic-mac.ko.md)에 있다.

### 8.2 X Window와 유닉스

유닉스·리눅스의 한글 지원은 바이트 중심의 EUC-KR·코어 X11 폰트 시대와, 유니코드·UTF-8·클라이언트 측 FreeType 렌더링
시대의 두 단계를 거쳤다 [30][31].

- **로케일과 C/GNU 라이브러리:** 유닉스 시스템은 `ko_KR.EUC-KR` 로케일을 쓰다가 `ko_KR.UTF-8`로 옮겼다. GNU/Linux에서는
  **glibc**가 로케일 정의(`LC_CTYPE`, 정렬)와 와이드 문자 함수를 제공하고, **`iconv`**가 EUC-KR·CP949·조합형·UTF-8 사이를
  변환하며, **`gettext`**가 한글 UI 메시지 카탈로그를 불러온다 [32].
- **코어 X11 국제화 (`XFontSet`과 XLFD):** X11 한글 비트맵 폰트에는 ASCII가 들어 있지 않았으므로, Xlib의 **`XFontSet`**
  (**`XmbDrawString`** / `XwcDrawString`과 함께 사용)이 로케일의 문자 집합을 XLFD `CHARSET_REGISTRY`에 따라 여러 폰트로
  자동 매핑했다. 영문 `iso8859-1` 폰트에 한글 **`ksc5601.1987-0`**(KS X 1001 GL)이나 **`ksc5601.1992-3`**(조합형) 폰트를
  묶는 방식이다 [30].
- **`hanterm`:** XIM과 UTF-8 터미널이 보편화되기 전에 **`hanterm`**이 대표적 X11 한글 터미널이었다. XIM 보급 이전부터
  자체 한글 입력기를 내장했고, KS C 5601 폰트뿐 아니라 전용 자모 세트 비트맵 폰트(`johab844-1`과 `JOHAB-1` 10-6-6)를
  조합해 그렸다. X11 한글 폰트 계열(대우·백묵·한양·KAIST·미지·hanterm)과 변환 레시피는
  [X Window와 Unix의 한글 폰트](recipes/x-window.ko.md)에 있다.
- **입력기 (XIM에서 IBus·Fcitx로):** X Input Method(**XIM**) 프로토콜이 입력 엔진을 응용 프로그램에서 분리했고, **아미(Ami)**와
  뒤이은 **나비(Nabi)**가 대표적 한글 XIM 서버였다 [33]. 현대 데스크톱은 **IBus**(`ibus-hangul`)와 **Fcitx**(`fcitx-hangul`)로
  옮겼으며, 두벌식·세벌식 음절 조합과 한자 변환의 핵심 로직을 **`libhangul`**로 공유한다 [33].
- **툴킷, Xft, `fontconfig`:** **GTK+ 1.x**는 `XFontSet`(`gdk_fontset_load`)으로 다국어 텍스트를 그렸고, **GTK 2**부터
  유니코드 레이아웃·셰이핑 엔진인 **Pango**로 전환했다 [31]. **Qt 2/3**은 `QTextCodec`과 `XFontSet`으로 기존 로케일을
  지원하다가 **Xft**와 **fontconfig**를 채택했다 [31]. 현대의 **FreeType + Xft + fontconfig** 스택에서는 응용 프로그램이
  유니코드 문자열을 넘기면 **`fontconfig`**가 주 폰트에 없는 한글·한자 코드 포인트를 언어 우선순위(`lang=ko` /
  `PANGO_LANGUAGE=ko`)에 맞는 대체 폰트로 자동 매핑한다 [34].

### 8.3 OS/2 DBCS와 한글 유닉스 워크스테이션

- **OS/2 한글판 (Warp 4):** IBM OS/2는 CP949/EUC-KR DBCS 코드 페이지를 썼고, 94 × 94 격자 순서로 압축한 KS X 1001
  System DBCS 비트맵 폰트(`$korZN16.FNT`, `$korZN24.FNT`)를 실었다 — [OS/2 한글 폰트 (완성형)](recipes/os2.ko.md).
- **한글 유닉스 워크스테이션과 단말기:** 국내 상용 유닉스 워크스테이션(Sun 한글 Solaris, HP-UX, IBM AIX)도 같은 ISO 2022
  / EUC-KR 모델 위에서 `ko_KR.eucKR` 로케일, X11 `ksc5601.1987-0` 비트맵·확장 폰트, 벤더 XIM 서버를 제공했다 [1][30].
  그보다 앞선 대학·행정전산망 대형기에 연결되던 전용 한글 직렬 단말기들은 단말 펌웨어 안에서 KS C 5601이나 7비트 `SO`/`SI`
  한글 조합을 처리했다(특정 단말기 모델의 펌웨어 폰트 배치는 여기서 *미확인*이다) [1][26].

---

## 9. 참고 문헌

[1] Ken Lunde, *CJKV Information Processing*, 2nd ed., O'Reilly Media, 2008 (SBCS/DBCS, KS C 5601-1982 n바이트, EUC-KR, 조합형, Shift-JIS, Big5, GB 2312).  
[2] [Microsoft Learn: Double-Byte Character Sets (DBCS)](https://learn.microsoft.com/en-us/windows/win32/intl/double-byte-character-sets)  
[3] [The Open Group, XBD Chapter 6: Character Set](https://pubs.opengroup.org/onlinepubs/9699919799/basedefs/V1_chap06.html)  
[4] [Wikipedia: Extended Unix Code](https://en.wikipedia.org/wiki/Extended_Unix_Code) 및 [Wikipedia: EUC-KR](https://en.wikipedia.org/wiki/EUC-KR)  
[5] [Unicode Consortium: CP949 매핑 표](https://www.unicode.org/Public/MAPPINGS/VENDORS/MICSFT/WINDOWS/CP949.TXT)  
[6] [Wikipedia: KS X 1001](https://en.wikipedia.org/wiki/KS_X_1001)  
[7] [Unicode Consortium: KS X 1001 보존 매핑 표](https://www.unicode.org/Public/MAPPINGS/OBSOLETE/EASTASIA/KSC/KSX1001.TXT)  
[8] [RFC 1557: Korean Character Encoding for Internet Messages (ISO-2022-KR)](https://www.rfc-editor.org/rfc/rfc1557.html)  
[9] [CPython 3.12: 한글 코덱 (`_codecs_kr.c`)](https://github.com/python/cpython/blob/3.12/Modules/cjkcodecs/_codecs_kr.c)  
[10] [Unicode Standard, Chapter 3.12: Conjoining Jamo Behavior](https://www.unicode.org/versions/Unicode16.0.0/core-spec/chapter-3/#G24646)  
[11] [Microsoft Learn: Code Page Identifiers (949, 1361, 10003)](https://learn.microsoft.com/en-us/windows/win32/intl/code-page-identifiers)  
[12] [위키백과: 한글 상용 조합형 인코딩](https://ko.wikipedia.org/wiki/한글_상용_조합형_인코딩)  
[13] [Wikipedia: Shift JIS](https://en.wikipedia.org/wiki/Shift_JIS)  
[14] [Wikipedia: Big5](https://en.wikipedia.org/wiki/Big5)  
[15] [Wikipedia: GB 2312](https://en.wikipedia.org/wiki/GB_2312)  
[16] [위키백과: 애플 II](https://ko.wikipedia.org/wiki/애플_II) 및 [위키백과: 트라이젬 20](https://ko.wikipedia.org/wiki/트라이젬_20)  
[17] [전자신문: 국내 PC·한글 카드 및 행정전산망 역사](https://www.etnews.com/201209110614)  
[18] [pat.im: 1980년대 한글 표현 방식 (n바이트, 7비트, 제조사별 조합형)](https://pat.im/1150)  
[19] [위키백과: 삼성 SPC-1000](https://ko.wikipedia.org/wiki/삼성_SPC-1000)  
[20] [위키백과: 삼성 SPC-1500](https://ko.wikipedia.org/wiki/삼성_SPC-1500)  
[21] [MAME 소스: `src/mame/samsung/spc1500.cpp`](https://raw.githubusercontent.com/mamedev/mame/master/src/mame/samsung/spc1500.cpp)  
[22] [MSX Wiki: 대우 CPC-300 / CPC-400S / DPC-200](https://www.msx.org/wiki/Category:Daewoo) 및 [금성 FC-80U](https://www.msx.org/wiki/Goldstar_FC-80U)  
[23] [openMSX: `src/MSXKanji.cc` (`hangul` 폰트 장치)](https://raw.githubusercontent.com/openMSX/openMSX/master/src/MSXKanji.cc)  
[24] [MSX Wiki: 삼성 SPC-800](https://www.msx.org/wiki/Samsung_SPC-800)  
[25] [위키백과: 한글 도깨비](https://ko.wikipedia.org/wiki/한글_도깨비)  
[26] [국립국어원 새국어생활 (1990): KS C 5601 완성형 코드의 배경](https://www.korean.go.kr/nkview/nklife/1990_2/21_9.html)  
[27] [Wikipedia: WorldScript](https://en.wikipedia.org/wiki/WorldScript) 및 [Apple Inside Macintosh: Text (Script Manager)](https://developer.apple.com/library/archive/documentation/mac/Text/Text-2.html)  
[28] [The Eclectic Light Company: Mac 텍스트 렌더링 역사 (WorldScript에서 ATSUI까지)](https://eclecticlight.co/)  
[29] [Unicode Consortium: Apple MacKorean 매핑 (`MAPPINGS/VENDORS/APPLE/KOREAN.TXT`)](https://www.unicode.org/Public/MAPPINGS/VENDORS/APPLE/KOREAN.TXT)  
[30] [X.Org: Xlib C Language X Interface — Internationalization (`XFontSet`, `XmbDrawString`, XIM)](https://www.x.org/releases/current/doc/libX11/libX11/libX11.html) 및 [XLFD 명세](https://www.x.org/releases/current/doc/xorg-docs/xlfd/xlfd.html)  
[31] [Pango 문서](https://docs.gtk.org/Pango/) 및 [Qt `QFont` 문서](https://doc.qt.io/)  
[32] [GNU C Library (`glibc`) 국제화 (`iconv`, `gettext`, 로케일)](https://www.gnu.org/software/libc/manual/html_node/Locales.html)  
[33] [`libhangul`](https://github.com/libhangul/libhangul) 및 [Nabi 한글 XIM](https://github.com/libhangul/nabi)  
[34] [fontconfig 사용자 안내](https://fontconfig.pages.freedesktop.org/fontconfig/fontconfig-user.html) 및 [한국어 정서법 (`ko.orth`)](https://gitlab.freedesktop.org/fontconfig/fontconfig/-/blob/main/fc-lang/ko.orth)
[35] [iolo/call3327: CALL-3327(마이크로소프트웨어 1986년 6월호), 복원한 디스크 이미지와 소스](https://github.com/iolo/call3327)  
[36] [iolo/call3327-fonts: CALL-3327 폰트의 조합 규칙과 변환기](https://github.com/iolo/call3327-fonts)  
[37] [iolo/a2han: 애플 II VGA 카드용 한글 입출력. 디스크 `kor-luck.dsk`에 CALL-3327 폰트가 들어 있다](https://github.com/iolo/a2han)  
[38] iolo가 공개한 애플 II 한글 폰트 덤프(프로그램 이름을 딴 `*_HAN.fnt`와 비트 반전한 `han_*.fnt`). 그의 저장소에서 내려받음(`iolo/fed`의 `samples/`; 정확한 경로는 확인 안 됨). README는 원본의 출처를 "MCM과 네이버 애플 II 카페"(cafe.naver.com/appleii)라고만 적었고, 폰트 데이터의 라이선스는 밝히지 않았다.  
[39] [MAME 소스: `src/mame/samsung/spc1000.cpp`](https://github.com/mamedev/mame/blob/master/src/mame/samsung/spc1000.cpp)  
[40] [MAME 소스: `src/mame/msx/msx1.cpp` (`ROM_START(spc800)`, "Samsung SPC-800 (MSX1, Korea)")](https://github.com/mamedev/mame/blob/master/src/mame/msx/msx1.cpp)  
[41] [Wikipedia: IBM Monochrome Display Adapter](https://en.wikipedia.org/wiki/IBM_Monochrome_Display_Adapter) (9 × 14 칸, 18.432 kHz, 6845)  
[42] [Wikipedia: Hercules Graphics Card](https://en.wikipedia.org/wiki/Hercules_Graphics_Card) (720 × 348 그래픽, MDA 호환 텍스트)  
[43] 이코노미21, "[IT타임머신] 컴퓨터에서 한글을 쓰자니 고생이군", 2000-08-02 (한국 한글 카드의 뿌리인 허큘리스 카드, 문자 ROM, "삼보컴퓨터(엘리트보드)", 카드의 15 % 속도인 소프트웨어 한글) [기사](http://www.economy21.co.kr/news/articleView.html?idxno=1247)  
[44] 김충회, "국어 자료 처리를 위한 개인용 컴퓨터의 시스템 설치에 대하여", 국어생활 1989 봄 (삼보 한글 모노 카드, 한자 ROM 3,640자 또는 4,888자, 그래픽 문자 125자, 약 1,350음절의 7비트 완성형 카드, KS 완성형 2,350 + 4,888) [기사](https://www.korean.go.kr/nkview/nklife/1989_1/16_2.html)  
[45] 전자신문, "[용어로 보는 컴퓨터 역사 31] 한글 바이오스", 1996-11-23 [기사](https://m.etnews.com/199611230037)  

---

다음: [아웃라인 폰트와 한글](hangul-encodings/outline-fonts.ko.md) · [조합형과 자모 세트](jamo-sets.ko.md) · [레시피 색인](recipes.ko.md) · [프로젝트 안내](../README.ko.md)
