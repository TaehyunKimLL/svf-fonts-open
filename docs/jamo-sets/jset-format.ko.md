[English](jset-format.md) | **한국어**

# SVF의 자모 세트: JSET 버전 1, 버전 2와 BIG

상위: [조합형과 자모 세트 목차](../jamo-sets.ko.md) · 이전: [벌과 실제 시스템](sets-and-systems.ko.md) · 다음: [버전 3: JMAP, LIST와 Seoul12](jmap-and-list.ko.md)

## 4. SVF의 자모 세트: JSET 버전 1

### 4.1 생각의 틀

SVF는 각 벌 체계의 규칙을 표 세 개로 펼쳐 한 형식에 담는다([spec/SVF.ko.md](../../spec/SVF.ko.md) "자모 세트 폰트"):

1. **클래스.** 초성 19개를 lead 클래스(LC개)로, 종성 28가지(없음 포함)를 tail 클래스(TC개)로 묶는다. 8x4x4는 lead 클래스가
   {ㄱ, ㅋ}과 나머지 둘, tail 클래스가 받침 없음과 있음 둘이다.
2. **벌 표.** `(leadClass, 중성, tailClass)` 칸마다 초성·중성·종성 벌 번호를 하나씩 둔다. 칸 번호는
   `(leadClass x 21 + vowel) x TC + tailClass`이다. "중성과 받침 유무로 초성 벌을 고른다" 같은 규칙을 표로 펼쳐 둔 셈이다.
3. **조각 표.** `(벌, 자모)`마다 조각 번호를 하나씩 둔다. 조각은 코드 포인트 **U+F0000 + 조각 번호**(15번 평면, 사용자 정의
   영역)의 일반 글리프로 저장되어 보통의 조회로 읽힌다. `0xFFFF`는 빈 조각이다.

음절은 조각들의 **최댓값 coverage**로 조합된다. 1 bpp에서는 OR이고 2 bpp·8 bpp에서도 같은 규칙을 쓴다(바이트 OR가 아니라 2비트
단계별 최댓값이다. OR는 단계 1과 2를 3으로 만든다. 실제 음절 예시는
[안티앨리어싱 3장](../anti-aliasing.ko.md#3-자모-세트-단계에서는-or가-아니라-최댓값)). 호환 자모 U+3131..U+3163(51자)은
`compatPiece`가 가리키는 조각 하나로 그린다.

```mermaid
flowchart LR
  A["음절 U+AC00..U+D7A3"] --> B["s = cp - 0xAC00<br/>L = s / 588<br/>V = (s / 28) % 21<br/>T = s % 28"]
  B --> C["lc = leadClass[L]<br/>tc = tailClass[T]"]
  C --> D["cell = (lc x 21 + V) x TC + tc"]
  D --> E["initSet[cell]<br/>medSet[cell]<br/>finSet[cell]"]
  E --> F["initPiece[set x 19 + L]<br/>medPiece[set x 21 + V]<br/>finPiece[set x 27 + T - 1]"]
  F --> G["glyph U+F0000 + n"]
  G --> H["최대 coverage<br/>(1 bpp: OR)"]
```

### 4.2 블록 배치

JSET 블록 위치는 SVFN 헤더 바이트 36(오프셋)과 40(크기)에 있고, 헤더 플래그 비트 1(`0x2`)이 존재를 알린다. 모든 값은
little-endian이다([spec/SVF.ko.md](../../spec/SVF.ko.md) "자모 세트 폰트").

SVFN 파일 전체에서 JSET의 위치(표 순서는 파일마다 다를 수 있음; 괄호 안은 SANS8J 15,740바이트의 실제 값, `jamoset.py`의
`HEADER3`로 읽음; [spec/SVF.ko.md](../../spec/SVF.ko.md) "셀, 레이아웃 바이트, 예약 바이트"):

```mermaid
flowchart TD
  H["헤더 48바이트<br/>magic SVFN, version 3, flags 3<br/>(bit 0 메트릭, bit 1 JSET)"]
  H -->|"바이트 32"| C["코드 포인트 표 (48)<br/>439 x (u32 cp, u32 glyph)<br/>U+F0000 + n 도 여기"]
  H -->|"바이트 36, 40"| J["JSET 블록 (3,560, 1,101바이트)"]
  H -->|"바이트 20"| M["메트릭 표 (4,664)<br/>439 x 4바이트"]
  H -->|"바이트 44"| O["glyph 오프셋 표 (6,420)<br/>440 항목"]
  H -->|"바이트 24, 28"| D["glyph 데이터 (8,180, 7,560바이트)<br/>레코드: x0 y0 wb h + 행"]
  O -.->|레코드 i의 시작| D
```

버전 1 블록 내부 필드 순서:

```mermaid
flowchart LR
  A["'JSET'<br/>4"] --- B["version<br/>2"] --- C["LC TC<br/>NI NM NF<br/>advance<br/>6"] --- D["leadClass<br/>19"] --- E["tailClass<br/>28"]
  E --- F["initSet<br/>medSet<br/>finSet<br/>3 x LC x 21 x TC"] --- G["initPiece<br/>NI x 19 x 2"] --- P["medPiece<br/>NM x 21 x 2"] --- Q["finPiece<br/>NF x 27 x 2"] --- R["compatPiece<br/>51 x 2"]
```

| 필드 | 크기 (바이트) | 뜻 | 한도 (표준; BIG) |
|---|---|---|---|
| `"JSET"` | 4 | magic | |
| version | 2 | 1 | |
| LC | 1 | lead 클래스 수 | 1..12; 1..19 |
| TC | 1 | tail 클래스 수 | 1..12; 1..28 |
| NI | 1 | 초성 벌 수 | 1..32; 1..128 |
| NM | 1 | 중성 벌 수 | 1..24; 1..128 |
| NF | 1 | 종성 벌 수 | 1..16; 1..64 |
| advance | 1 | 음절 advance(px), 0 = 셀 폭 | |
| leadClass[19] | 19 | 초성 ㄱ..ㅎ의 클래스 | < LC |
| tailClass[28] | 28 | 종성(0 = 없음)의 클래스 | < TC |
| initSet | LC x 21 x TC | 칸마다 초성 벌 | < NI |
| medSet | LC x 21 x TC | 칸마다 중성 벌 | < NM |
| finSet | LC x 21 x TC | 칸마다 종성 벌(받침이 있을 때만 읽음) | < NF |
| initPiece | NI x 19 x u16 | (벌, 초성)의 조각 | 0xFFFF = 빈 조각 |
| medPiece | NM x 21 x u16 | (벌, 중성)의 조각 | |
| finPiece | NF x 27 x u16 | (벌, 종성 1..27)의 조각 | |
| compatPiece | 51 x u16 | U+3131..U+3163의 조각 | 0xFFFF = 조각으로 그리지 않음 |

크기는 `12 + 19 + 28 + 3 x LC x 21 x TC + 2 x (NI x 19 + NM x 21 + NF x 27 + 51)`바이트다
([spec/SVF.ko.md](../../spec/SVF.ko.md)). 공식 계산과 실제 페이스 측정 비교:

| 체계 | LC x TC | NI / NM / NF | v1 블록 | 실제 페이스 |
|---|---|---|---:|---|
| 6x2x1 | 1 x 2 | 6 / 2 / 1 | 653 | `svf/dos/NEODG16G.SVF`의 JSET 653 |
| 8x4x4 | 2 x 2 | 8 / 4 / 4 | 1,101 | `svf/iolo/SANS8J.SVF`의 JSET 1,101 |
| SEOUL12J ([6.4절](jmap-and-list.ko.md#64-seoul12-같은-글꼴-두-구조)) | 8 x 4 | 9 / 6 / 3 | 2,933 | 측정값 2,933 |
| 8 x 8, 24/16/16 | 8 x 8 | 24 / 16 / 16 | 6,641 | `svf/jamo-extra/SGDAY16.SVF` 6,641 |
| 12 x 12, 24/16/16 | 12 x 12 | 24 / 16 / 16 | 11,681 | `svf/jamo-extra/GOTHA16.SVF` 등 11,681 |
| 표준 최대 | 12 x 12 | 32 / 24 / 16 | 12,321 | ([spec/SVF.ko.md](../../spec/SVF.ko.md)의 최대) |
| BIG 최대 | 19 x 28 | 128 / 128 / 64 | 47,373 | (같은 곳) |

실제 페이스 열은 `svf/dos`와 `svf/jamo-extra`의 모든 페이스를 `jamoset.unpack`으로 읽어 얻었다. `svf/`의 자모 페이스는 모두
버전 1이다([spec/SVF.ko.md](../../spec/SVF.ko.md) "버전 2를 쓸 때").

### 4.3 실제 페이스로 따라가기: SANS8J의 "한"

`svf/iolo/SANS8J.SVF`(15,740바이트, 16x16 1 bpp, 글리프 439개)의 1,101바이트 JSET 블록은 파일 오프셋 3,560에 있다
([tools/jamoset.py](../../tools/jamoset.py)의 `parse_svfn`과 `unpack`, `python3 -I`).

**머리 12바이트:** `4a 53 45 54 | 01 00 | 02 | 02 | 08 | 04 | 04 | 00` = "JSET", 버전 1, LC 2, TC 2, NI 8, NM 4, NF 4,
advance 0(16픽셀 셀 폭 사용).

**블록 안 오프셋:** leadClass 12, tailClass 31, initSet 59, medSet 143, finSet 227(각 2 x 21 x 2 = 84바이트),
initPiece 311(8 x 19 x 2 = 304), medPiece 615(168), finPiece 783(216), compatPiece 999(102), 끝 1,101.

**클래스 표:**

```
leadClass  ㄱ ㄲ ㄴ ㄷ ㄸ ㄹ ㅁ ㅂ ㅃ ㅅ ㅆ ㅇ ㅈ ㅉ ㅊ ㅋ ㅌ ㅍ ㅎ
            0  1  1  1  1  1  1  1  1  1  1  1  1  1  1  0  1  1  1
tailClass  없음=0, 그 밖의 27가지 = 1
```

**벌 표**(가로 = 중성 ㅏ..ㅣ; [4.1절](#41-생각의-틀) 공식으로 칸 번호 계산):

| 행 (lc, tc) | 표 | ㅏ | ㅐ | ㅑ | ㅒ | ㅓ | ㅔ | ㅕ | ㅖ | ㅗ | ㅘ | ㅙ | ㅚ | ㅛ | ㅜ | ㅝ | ㅞ | ㅟ | ㅠ | ㅡ | ㅢ | ㅣ |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| lc0 tc0 (ㄱㅋ, 받침 없음) | init | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 3 | 3 | 3 | 1 | 2 | 4 | 4 | 4 | 2 | 1 | 3 | 0 |
| | med | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| lc0 tc1 (ㄱㅋ, 받침 있음) | init | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 6 | 7 | 7 | 7 | 6 | 6 | 7 | 7 | 7 | 6 | 6 | 7 | 5 |
| | med | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 |
| | fin | 0 | 2 | 0 | 2 | 1 | 2 | 1 | 2 | 3 | 0 | 2 | 1 | 3 | 3 | 1 | 2 | 1 | 3 | 3 | 1 | 1 |
| lc1 tc0 (그 밖, 받침 없음) | init | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 3 | 3 | 3 | 1 | 2 | 4 | 4 | 4 | 2 | 1 | 3 | 0 |
| | med | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 |
| lc1 tc1 (그 밖, 받침 있음) | init | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 6 | 7 | 7 | 7 | 6 | 6 | 7 | 7 | 7 | 6 | 6 | 7 | 5 |
| | med | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 3 |
| | fin | 0 | 2 | 0 | 2 | 1 | 2 | 1 | 2 | 3 | 0 | 2 | 1 | 3 | 3 | 1 | 2 | 1 | 3 | 3 | 1 | 1 |

받침 없는 행(`tc0`)의 `fin` 값은 모두 0이며 읽히지 않으므로 생략했다. 이 표는
[2.3절](sets-and-systems.ko.md#23-8x4x4의-선택-규칙)의 8x4x4 규칙을 그대로 펼친 것이다.

**조각 표:** SANS8J에서 초성 벌 `s`, 자모 `L`은 조각 `19s + L`(0..151), 중성은 `152 + 21s + V`(152..235), 종성은
`236 + 27s + T - 1`(236..343)이다. 344칸 중 빈 조각 표시(`0xFFFF`)는 하나도 없고, 중성 ㅡ 네 조각(170, 191, 212, 233)도
모두 비어 있지 않다. `compatPiece`는 첫 벌을 가리킨다(ㄱ → 0, ㄳ → 238, ㅏ → 152).

**"한"(U+D55C) 따라가기:**

| 단계 | 계산 | 값 | 블록 오프셋 (파일 오프셋) |
|---|---|---|---|
| 1. 분해 | s = 0xD55C - 0xAC00 = 10,588 | L = 18 (ㅎ), V = 0 (ㅏ), T = 4 (ㄴ) | |
| 2. 클래스 | leadClass[18], tailClass[4] | lc = 1, tc = 1 | 30 (3,590), 35 (3,595) |
| 3. 칸 | (1 x 21 + 0) x 2 + 1 | cell = 43 | |
| 4. 벌 | initSet[43], medSet[43], finSet[43] | 5, 3, 0 | 102 (3,662), 186 (3,746), 270 (3,830) |
| 5. 조각 | initPiece[5 x 19 + 18 = 113], medPiece[3 x 21 + 0 = 63], finPiece[0 x 27 + 4 - 1 = 3] | 113, 215, 239 | 537 (4,097), 741 (4,301), 789 (4,349) |
| 6. 글리프 | U+F0000 + n | U+F0071, U+F00D7, U+F00EF | 코드 포인트 표에서 찾음 |
| 7. 조합 | 세 셀의 OR | [2.2절](sets-and-systems.ko.md#22-벌-자모의-모양은-놓인-자리에-따라-달라진다)의 16x16 그림 | |

![한의 JSET 버전 1 조회: 클래스 표, 세 벌 표에서 칸 43, 세 조각과 그 OR](../images/jamo-sets/lookup.png)

*그림 3. SANS8J에서 "한"을 조회하는 과정. 노란 칸이 읽는 자리이다.*

**"쀍"(U+C00D, KS 밖):** L = 8 (ㅃ), V = 15 (ㅞ), T = 9 (ㄺ); lc = 1, tc = 1; cell = (21 + 15) x 2 + 1 = 73; 벌 7, 3, 2;
조각 `initPiece[7 x 19 + 8 = 141]` = 141, `medPiece[3 x 21 + 15 = 78]` = 230, `finPiece[2 x 27 + 9 - 1 = 62]` = 298. 완성형에는
없는 음절이지만 "한"과 똑같은 표 읽기 여덟 번(클래스 2, 벌 3, 조각 3; 받침이 없으면 여섯 번)으로 그린다.

버전 1 조회 순서도([c/src/svf_jamo.c](../../c/src/svf_jamo.c)의 `pieces_v1`, 호환 자모 분기 포함). 버전 2 리더가 함께
컴파일된 빌드에서는 나눗셈 대신 곱셈·shift 두 번(`s x 14267 >> 23`, `tail x 2341 >> 16`)으로 L, V, T를 계산하고, 버전 1
리더만 있는 빌드는 나눗셈을 쓴다:

```mermaid
flowchart TD
  A["cp"] --> B{"U+3131..U+3163?"}
  B -->|예| C["p = compatPiece[cp - 0x3131]"]
  C --> C2{"p = 0xFFFF?"}
  C2 -->|예| Z["0 반환: piece로 그리지 않음<br/>(cmap glyph를 씀)"]
  C2 -->|아니오| C3["조각 1개"]
  B -->|아니오| D{"U+AC00..U+D7A3?"}
  D -->|아니오| Z2["0 반환"]
  D -->|예| E["s = cp - 0xAC00<br/>L = s / 588, V = (s / 28) % 21, T = s % 28"]
  E --> F["cell = (leadClass[L] x 21 + V) x TC + tailClass[T]"]
  F --> G["i = initPiece[initSet[cell] x 19 + L]<br/>m = medPiece[medSet[cell] x 21 + V]"]
  G --> H{"T > 0?"}
  H -->|아니오| R2["조각 2개: i, m"]
  H -->|예| I["f = finPiece[finSet[cell] x 27 + T - 1]"]
  I --> R3["조각 3개: i, m, f"]
```

C 렌더러에서는 `svf_jamo_pieces(&face, 0xD55C, pieces)`가 3을 돌려주고 `pieces`에 113, 215, 239를 채우며, `svf_glyph`가
조합된 셀을 돌려준다([C 렌더러 가이드 10장](../c-renderer-guide/hangul-and-memory.ko.md#10-한글-자모-페이스와-음절-조합)).

### 4.4 완성형과 같은가

SANS8J는 레거시 8x4x4 비트맵 글꼴(SANS `.fnt`)을 `jamoset.py --layout 844 --check`로 변환한 것이다. 그림 4는 다른 글꼴인
완성형 `NEODG16`과 나란히 놓은 **글꼴 간 비교 예시**다(KS 2,350자 중 274자 일치, 평균 IoU 0.9498). 이는 SANS8J 변환
충실도 측정이 아니며, SANS8J의 완성형 쌍은 배포하지 않는다. 아웃라인 글꼴을 8x4x4로 맞추면 원본과 차이가 생길 수 있다:
NanumGothic Bold 16 px를 8x4x4로 맞춘 결과는 IoU 0.795, 정확한 음절 126자였다
([벌 수 정하기](../recipes/sets.ko.md#벌-수-정하기)).

![비교 예시: 완성형 NEODG16과 8x4x4 SANS8J](../images/jamo-sets/precomposed.png)

*그림 4. 위: 비교용 완성형. 가운데: SANS8J 조합. 아래: 차이(회색 = 둘 다, 주황 = 비교용에만, 하늘색 = SANS8J에만). 원본이 다르므로 품질 수치가 아니라 그림 예시이다.*

### 4.5 검증

처음 두 위치 검사는 파일 전체 구조의 문제이므로 열기가 실패한다(`c/src/svf_face.c` 124-131행). 블록 내용 검사(나머지 행)를
어기면 열기는 성공하되 한글을 조합하지 않는 **일반 페이스**로 열리며, C 렌더러가 `SVF_FACE_JSET_BAD`를 세운다
([spec/SVF.ko.md](../../spec/SVF.ko.md) "자모 세트 폰트", "검증").

| 검사 | 어기면 |
|---|---|
| 크기가 0이 아닌 영역이 바이트 48 이상이고 파일 안 | `SVF_E_RANGE`(열기 실패) |
| 오프셋이 표 단위(2^TAB)의 배수 | `SVF_E_LAYOUT`(열기 실패) |
| 크기가 개수에서 나온 공식 값과 같음, 0이 아님 | `JSET_BAD`, 일반 페이스 |
| 개수가 빌드의 한도 안(표준 또는 BIG) | `JSET_BAD` |
| 클래스 < LC, TC; 벌 < NI, NM, NF(종성 벌은 받침 있는 클래스에서만) | `JSET_BAD` |
| 빈 조각 0xFFFF를 제외한 모든 조각 번호에 글리프 U+F0000 + n이 있음 | `JSET_BAD` |

## 5. JSET 버전 2와 BIG

### 5.1 버전 2: 같은 표를 비트로

버전 2는 버전 1과 **같은 표**를 더 적은 바이트로 저장한다. 비트맵, 글리프 레코드, 셀, 조합 규칙, 한도는 바뀌지 않는다
([spec/SVF.ko.md](../../spec/SVF.ko.md) "JSET 블록 버전 2").

| 부분 | 버전 1 | 버전 2 |
|---|---|---|
| 머리 | 12바이트 | 16바이트(NA = alias 수, 예약 u16 포함) |
| 클래스 표 | 19 + 28바이트 | 같음 |
| 벌 표 | 칸마다 1바이트 x 3 | 칸마다 W = WI + WM + WF 비트. `width(n) = ceil(log2 n)`, n = 1이면 0 |
| 조각 표 | 슬롯마다 u16 | 벌마다 한 행: u16 base + presence 비트(초성, 중성 3바이트, 종성 4바이트). 조각 번호는 base부터 차례로 셈 |
| 공유 조각 | 아무 번호나 | alias 표(NA x u16)와 행마다 alias 비트 |
| compat | 51 x u16 | 51 x 1바이트(벌 번호 + 표 전환 비트) |

8x4x4(NI 8, NM 4, NF 4) 칸은 3바이트 대신 3 + 2 + 2 = 7비트다. 크기 비교(NA = 0,
[spec/SVF.ko.md](../../spec/SVF.ko.md)):

| 체계 | v1 | v2 |
|---|---:|---:|
| 6 / 2 / 1, 1 x 2 클래스 | 653 | 181 |
| 8 / 4 / 4, 2 x 2 클래스 | 1,101 | 272 |
| 32 / 24 / 12, 8 x 8 클래스 | 7,065 | 2,818 |
| 24 / 16 / 16, 12 x 12 클래스 | 11,681 | 5,324 + alias |
| 표준 최대 | 12,321 | 5,782(NA 0), 9,246(모든 슬롯 alias) |
| BIG 최대 | 47,373 | 29,708(NA 0), 45,068(모든 슬롯 alias) |

버전 2 조각 해독 과정([c/src/svf_jamo.c](../../c/src/svf_jamo.c)의 `pieces_v2`, `cell_set`, `slot_piece`;
[spec/SVF.ko.md](../../spec/SVF.ko.md) "JSET 블록 버전 2"):

```mermaid
flowchart TD
  A["cell = (leadClass x 21 + V) x TC + tailClass<br/>(버전 1과 같음)"] --> B["비트 위치 c x W<br/>W = WI + WM + WF"]
  B --> C["필드마다 따로 읽음:<br/>초성 c x W, 중성 c x W + WI,<br/>종성 c x W + WI + WM 비트에서"]
  C --> C2["그 바이트에서 2바이트를 읽어<br/>shift (비트 & 7), mask (필드 폭)"]
  C2 --> D["벌 s의 행 = rows + s x R<br/>(R: NA = 0이면 5 / 5 / 6바이트)"]
  D --> E{"presence 비트 j?"}
  E -->|0| X["빈 조각 0xFFFF"]
  E -->|1| F{"alias 비트 j?<br/>(NA > 0일 때만)"}
  F -->|1| G["alias[abase + popcount(aliasBits & below(j))]"]
  F -->|0| H["base + popcount((presence & ~alias) & below(j))"]
```

`j`는 초성 0..18, 중성 0..20, 종성 `T - 1`이다. 한 칸은 최대 14비트(BIG 20비트)이며 바이트 중간에서 시작할 수 있으므로,
필드마다 2바이트씩 읽는다(필드는 최대 5비트, BIG 7비트라 2바이트 안에 들어간다; `cell_set`).

**왜 느린가.** 버전 1은 벌을 1바이트로, 조각을 `u16` 하나로 읽는다. 버전 2는 벌 번호마다 2바이트를 읽어 shift·mask하고,
조각마다 presence 비트의 popcount를 센다(`popcount(presenceBits & ~aliasBits & below(j))`). Pico 측정치는
[5.3절](#53-버전-2의-속도-pico)에 있다. 현재 `svf/`의 자모 페이스 67개(모두 버전 1)를 전부 버전 2로 바꾸면 JSET 바이트가
622,413에서 302,039로 줄고, 1,024바이트 이상 줄 때만 버전 2를 쓰는 `--jset-version auto`(`jamoset.choose_jset_version`)는
57개를 바꿔 309,972바이트가 된다(2026-11-26 `jamoset.unpack`과 `pack_jset`으로 메모리 측정).
[spec/SVF.ko.md](../../spec/SVF.ko.md) "버전 2를 쓸 때"의 95개 / 652,431 / 310,160 / 58개 / 337,695는 이전 95개 페이스
기준 집계다.

### 5.2 BIG: 한도만 넓힌다

`SVF_JSET_BIG`은 새 버전 번호 없이 버전 1·2의 **한도**만 넓힌다: lead 클래스 19개(초성마다 하나), tail 클래스 28개(종성마다
하나), 벌 128 / 128 / 64. 최대 블록 크기는 버전 1이 47,373바이트, 버전 2가 29,708바이트(NA 0)다. BIG 없이 빌드한 리더는
12 x 12 / 32 / 24 / 16을 넘는 블록을 `JSET_BAD`로 판정한다. 쓰기 도구는 `--jset-big`을 주지 않으면 표준 한도 초과 표를
거부하며, 표준 한도 안의 출력은 옵션 유무와 관계없이 바이트가 같다([spec/SVF.ko.md](../../spec/SVF.ko.md),
[c/include/svf.h](../../c/include/svf.h)의 `SVF_JSET_BIG` 주석).

클래스 한도는 2026-10까지 8 x 8(최대 블록 6,641바이트)이었다가 12 x 12로 올랐고, 벌 한도는 2026-10(v3)에 24 / 16 / 16에서
32 / 24 / 16으로 올랐다([spec/SVF.ko.md](../../spec/SVF.ko.md)).

### 5.3 버전 2의 속도 (Pico)

[c/bench/MEASUREMENTS.md](../../c/bench/MEASUREMENTS.md) "Before -> after JSET v1 + v2", rp2040js 125 MHz, MONO_PAGE `-Os`,
반복당 사이클이다. BASE는 변경 전 `main`의 버전 1 리더, "v1 face"는 현재 빌드의 버전 1 페이스, "v2 copy"는 같은 페이스의 버전 2
사본이다(페이스는 공개판에 없는 HGKEY6J 6x2x1). 8x4x4 SANS8J를 버전 2로 바꾸면 JSET이 1,101에서 272바이트로, 파일 전체가
15,740에서 14,911바이트로 준다([기존 SVF](../recipes/svf-and-ttf.ko.md#기존-svf)).

| 경우 | BASE | v1 face | v2 copy | v2 vs BASE | v2 vs v1 face |
|---|---:|---:|---:|---:|---:|
| `syl_ga` (가, 조각 2개) | 6,143 | 6,091 | 6,458 | +5.1 % | +6.0 % |
| `syl_bwelk` (뷁, 조각 3개) | 7,500 | 7,321 | 8,027 | +7.0 % | +9.6 % |
| `screen32` (한 화면) | 194,583 | 188,251 | 206,545 | +6.1 % | +9.7 % |

명세의 "5-7 %"는 BASE 대비 수치이며, 같은 빌드의 버전 1 페이스와 비교하면 버전 2 사본은 6-10 % 느리다(마지막 열). 이 표는
2026-10-26 측정이며, 2026-10-27에 `svf_is_jamo`가 바뀌면서 버전 1 페이스는 `syl_ga` 6,049, `syl_bwelk` 7,279 사이클로
줄었다([c/bench/MEASUREMENTS.md](../../c/bench/MEASUREMENTS.md) 125-129행). 버전 2 사본은 그때 다시 재지 않았다.

---

[조합형과 자모 세트 목차](../jamo-sets.ko.md) · 이전: [벌과 실제 시스템](sets-and-systems.ko.md) · 다음: [버전 3: JMAP, LIST와 Seoul12](jmap-and-list.ko.md)
