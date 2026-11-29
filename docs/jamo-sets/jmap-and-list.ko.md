[English](jmap-and-list.md) | **한국어**

# 버전 3: JMAP, LIST와 Seoul12

상위: [조합형과 자모 세트 목차](../jamo-sets.ko.md) · 이전: [SVF JSET 버전 1, 2와 BIG](jset-format.ko.md) · 다음: [MCU 제약과 선택 기준](mcu-and-choosing.ko.md)

## 6. 버전 3: JMAP, LIST, 그리고 규칙형과 표형의 비교

### 6.1 규칙이 클래스의 함수가 아닐 때

JSET 버전 1·2는 벌이 `(leadClass, 중성, tailClass)`의 함수라고 가정한다. Mac HangulTalk 7.1.x처럼 음절마다 표로 조각을
고르는 글꼴이나, 규칙형 위에 몇 음절만 예외로 덮고 싶은 글꼴은 이 가정에 맞지 않는다. 버전 3의 **JMAP**은 벌 표 대신
음절→조각 매핑을 직접 담는다([spec/SVF.ko.md](../../spec/SVF.ko.md) "버전 3: 매핑 테이블 (JMAP)").

| 오프셋 | 크기 | 필드 |
|---|---|---|
| 0 | 4 | `"JSET"` |
| 4 | u16 | version = 3 |
| 6 | u8 | flags: 0x01 4B(항목 4바이트, 아니면 3), 0x02 SPARSE, 0x04 FALLBACK, 0x08 LIST |
| 7 | u8 | advance |
| 8 | u16 | NS 항목 수(dense = 11,172; LIST 1..255) |
| 10, 12, 14 | u16 x 3 | PI, PM, PF: plane별 조각 수(LIST는 0) |
| 16 | u16[51] | compat 조각 |
| 118 | u16[44] | SPARSE: rank 표(256비트마다 앞의 1 비트 수) |
| 206 | u8[1397] | SPARSE: U+AC00..U+D7A3 존재 비트맵 |
| 1603 | u8 | SPARSE: 채움 0 |
| E | NS x 3, 4 또는 8 | 항목. E = 1,604(SPARSE) 또는 118(dense, LIST) |
| F | 나머지 | FALLBACK: JSET 버전 1 또는 2 블록 |

| 형태 | 항목 | 크기 | 쓰임 |
|---|---|---|---|
| dense 3B | 11,172 x 3 | 33,634 | 모든 음절에 표 항목, plane별 조각 ≤ 255 |
| dense 4B | 11,172 x 4 | 44,806 | 조각이 더 많을 때(PI, PM ≤ 2,047, PF ≤ 1,023) |
| SPARSE 3B, KS 2,350자, 대체 없음 | 1,604 + 2,350 x 3 | 8,654 | Mac 7.1.x 원본 구조 |
| SPARSE 4B, 11,172자 | | 46,292 | |
| LIST | 118 + 8 x NS(≤ 255) | ≤ 2,158 (NS 36이면 406) | 예외 목록 + 대체 JSET |

크기는 모두 [spec/SVF.ko.md](../../spec/SVF.ko.md) 기준이며 영역 최대 크기는 65,534바이트다.

**조회.** dense는 `idx = s`를 쓴다. SPARSE는 비트 `s`가 1일 때 `idx = rank[s >> 8]` + 같은 32바이트 블록 앞 바이트들의
popcount + 같은 바이트 하위 비트의 popcount로 계산한다. 항목 `[i, m, f]`에서 0은 해당 plane 없음, `k`는 plane의 `k`번째
조각(초성 `i - 1`, 중성 `PI + m - 1`, 종성 `PI + PM + f - 1`)이며, 2조각인지 3조각인지는 음절의 받침이 아니라 **항목이
정한다**. LIST는 키(`cp - 0xAC00`)를 이진 탐색해 공유 pool 조각 번호를 그대로 읽는다(`0xFFFF` = 빈 칸). 키가 없거나 비트가
0이면 FALLBACK의 JSET v1/v2로 넘어가고, FALLBACK이 없으면 조합하지 않는다.

dense, SPARSE, LIST의 색인 방식:

```mermaid
flowchart LR
  subgraph DN["dense"]
    direction TB
    d1["idx = s"] --> d2["항목 = E + idx x (3 또는 4)"]
  end
  subgraph SP["SPARSE"]
    direction TB
    s1["byte = s >> 3, bit = s & 7"] --> s2["rank[s >> 8]<br/>+ popcount(bytes (s >> 8) x 32 .. byte - 1)<br/>+ popcount(byte의 아래 bit)"]
    s2 --> s3["항목 = 1,604 + idx x (3 또는 4)"]
  end
  subgraph LS["LIST"]
    direction TB
    l1["key = s 를 이진 탐색<br/>(118 + 8j, 오름차순)"] --> l2["항목 = u16 key, i, m, f"]
  end
```

대체 블록을 포함한 전체 조회 흐름:

```mermaid
flowchart TD
  S["s = cp - 0xAC00"] --> K{"flags"}
  K -->|dense| D["idx = s"]
  K -->|SPARSE| B{"bitmap 비트 s"}
  B -->|1| R["idx = rank + popcount"]
  B -->|0| FB{"FALLBACK?"}
  K -->|LIST| L{"key 이진 탐색"}
  L -->|있음| P2["i, m, f = 조각 번호<br/>(공유 pool)"]
  L -->|없음| FB
  D --> E["항목 i, m, f<br/>(plane 안 번호, 0 = 없음)"]
  R --> E
  FB -->|있음| J["JSET v1/v2 규칙<br/>(4.1절)"]
  FB -->|없음| N["조합 안 함<br/>(cmap glyph 또는 missing)"]
  E --> O["최대 coverage"]
  P2 --> O
  J --> O
```

**통째 글리프와 예외.** LIST 항목에서 `i`에 조각 번호를 두고 `m = f = 0xFFFF`로 두면 그 조각 하나가 음절 전체(완성형 셀)를
그린다. `tools/jamoexc.py`는 원래 JSET을 대체 블록으로 유지한 채 예외(통째 글리프 `"whole"` 또는 다른 조각 조합 `"pieces"`)를
최대 255개 얹은 LIST 페이스를 만든다(`tools/jamoexc.py` docstring). [벌 수 정하기](../recipes/sets.ko.md#벌-수-정하기)는
아웃라인 래스터처럼 8x4x4가 잘 맞지 않는 글꼴에서 벌 수를 늘리기보다 8x4x4 위에 LIST 예외 몇 개를 두는 편을 권한다.

`jamoexc.py build`의 동작:

```mermaid
flowchart LR
  F["FACE.SVF<br/>JSET v1 또는 v2"] --> P["parse_svfn"]
  E["EXC.json<br/>'가': whole HEX<br/>'각': pieces [3, 7, 9]<br/>'ㄱ': pieces [5]"] --> X["parse_exc<br/>키 검사, 셀 크기 검사"]
  P --> L["jmap_list"]
  X --> L
  L --> W["whole 셀마다 새 조각<br/>가장 큰 U+F0000 + n 위에 번호"]
  L --> B["LIST 블록<br/>항목 ≤ 255, key 오름차순"]
  P -->|"원래 JSET 바이트"| FB["FALLBACK<br/>(그대로, 또는 --jset-version로 다시 씀)"]
  W --> O["OUT.SVF"]
  B --> O
  FB --> O
```

호환 자모(U+3131..U+3163) 조회 경로([spec/SVF.ko.md](../../spec/SVF.ko.md) "버전 3"의 "Compat"):

```mermaid
flowchart TD
  A["cp = U+3131 + k"] --> B{"JMAP compat[k]<br/>= 0xFFFF?"}
  B -->|아니오| P["그 조각 하나"]
  B -->|예| C{"FALLBACK 있음?"}
  C -->|예| D{"대체 JSET의 compat<br/>blank?"}
  D -->|아니오| P2["대체 JSET의 조각"]
  D -->|예| G["cmap glyph U+3131 + k<br/>(없으면 missing)"]
  C -->|아니오| G
```

Mac의 여러 plane짜리 호환 자모처럼 조각 하나로 그릴 수 없는 자모는 U+3131 + k의 통째 글리프로 두고 JMAP compat을
`0xFFFF`로 비워 둔다.

### 6.2 검증과 상태 비트

해당 형태를 읽는 빌드(dense·SPARSE는 `SVF_JMAP`, LIST는 `SVF_JMAP_LIST` 포함)에서 JMAP 규칙(R1-R8; LIST는 R1', L2, L3, R4,
L5-L7)을 하나라도 어기면 블록 전체가 `SVF_FACE_JMAP_BAD`가 되고 페이스는 일반 페이스로 열린다("한 블록에 한 판정"). 읽지 않는
빌드는 검사를 줄인다: `SVF_JMAP_LIST=0`은 LIST 헤더 규칙(R1', L2, L3, R4)만 보므로 키가 정렬되지 않은 LIST도 `JMAP_UNREAD`가
되어 대체 JSET을 쓰고, `SVF_JMAP_RECOG` 빌드는 헤더 규칙(플래그, NS, 대체 블록 advance, 정확히 65,535바이트 영역;
[7.1절](mcu-and-choosing.ko.md#71-빌드마다-읽는-것))만 보고 `JMAP_UNREAD`를 세운 뒤 대체 블록을 따로(`JSET_BAD` 또는
`JSET_UNREAD`) 판정한다. `SVF_JSET_TRUSTED`는 R5-R8(LIST는 L5-L7)도 건너뛴다([spec/SVF.ko.md](../../spec/SVF.ko.md)
"리더 상태"). 상태 비트([c/include/svf.h](../../c/include/svf.h) 75-86행):

| 비트 | 값 | 뜻 |
|---|---|---|
| `SVF_FACE_JSET_BAD` | 0x0008 | JSET 부분이 잘못됨, 또는 버전 0이나 4 이상. 빌드가 버전 3을 모르면 버전 3도 여기 |
| `SVF_FACE_JSET_UNREAD` | 0x0010 | 버전 1 또는 2 머리는 바르지만 그 리더가 컴파일되지 않음 |
| `SVF_FACE_JMAP_BAD` | 0x0020 | 버전 3 블록(대체 블록 포함)이 규칙을 어김 |
| `SVF_FACE_JMAP_UNREAD` | 0x0040 | `SVF_JMAP` 없이 `SVF_JMAP_RECOG`로 알아보기만 함, 또는 `SVF_JMAP_LIST=0`에서 LIST 블록 |

### 6.3 규칙형과 표형

| 측면 | 규칙형 (JSET v1/v2) | 표형 (JMAP dense/SPARSE) | 예외형 (LIST + 대체 JSET) |
|---|---|---|---|
| 담는 것 | 클래스, 벌 표, 조각 표 | 음절마다 조각 세 개 | 예외 ≤ 255개 + 규칙 |
| 덮는 음절 | 11,172 모두 | 항목이 있는 음절(SPARSE는 일부) | 11,172(대체가 있으면) |
| 쓰지 않은 음절 | 규칙으로 저절로 그림 | 그리지 않음(대체가 없으면) | 규칙으로 그림 |
| 표 크기 | v1 예: 653 ~ 12,321(BIG 47,373); v2는 [5.1절](jset-format.ko.md#51-버전-2-같은-표를-비트로) | 8,654(SPARSE 3B, KS 2,350) ~ 46,292(SPARSE 4B, 11,172), 대체 포함 영역 ≤ 65,534 | 118 + 8 NS + 대체 |
| 조회 비용 | 표 읽기 8번(받침 없으면 6번) | dense: 1번; SPARSE: popcount | 이진 탐색 + (miss면) 규칙 |
| 리더 코드 | v1은 모든 기본 빌드(KS 전용 빌드 `SVF_JSET_V1=0`만 제외) | 데스크톱 기본; MCU 기본 꺼짐 | 데스크톱 기본; MCU 기본 꺼짐 |
| 맞는 글꼴 | DOS 글꼴, ROM, 픽셀 글꼴 | 규칙이 없는 글꼴(Mac 7.1.x) | 거의 맞는 규칙 + 몇 자의 손질 |

### 6.4 Seoul12: 같은 글꼴, 두 구조

Mac HangulTalk 7.1.x의 Seoul12(12 px)는 같은 글리프 데이터를 표형(JMAP)과 규칙형(파생 JSET) 두 구조로 비교할 수 있는 예시다.
아래 파일 크기는 [HangulTalk 7.1.x type-3 `fbit` 폰트](../recipes/classic-mac.ko.md#클래식-mac-hangultalk-71)와 같으며, 프리셋
크기는 Uno 변환 결과다.

**이름 주의.** 이 절의 "SEOUL12J"는 Uno 프리셋의 **derived** 모드(규칙형, Latin 포함, 12,624바이트) 페이스를 뜻한다.
[HangulTalk 7.1.x type-3 `fbit` 폰트](../recipes/classic-mac.ko.md#클래식-mac-hangultalk-71)의 명령 예는 같은 이름
`SEOUL12J.SVF`를 **direct** 출력(JMAP)에, `SEOUL12D.SVF`를 derived 출력에 쓴다. 아래 표는 "원본 구조"(direct)와
"SEOUL12J"(derived)로 구분해 Latin 유무별 크기를 나란히 비교한다.

| 항목 | 원본 구조 (direct, 표형) | SEOUL12J (derived, 규칙형) |
|---|---|---|
| 블록 | JMAP SPARSE 3B, NS 2,350, 대체 없음 | JSET 버전 1 |
| 클래스 | (없음) | lead 8 x tail 4 |
| 벌 | (없음) | 초성 9, 중성 6, 종성 3 |
| 조각 | 90 / 64 / 53 = 207 (Mac plane 그대로) | 219 (다시 계산) |
| JSET 바이트 | 8,654 | 2,933 |
| 파일 바이트, Latin 없이 | 15,016 | 9,716 |
| 파일 바이트, Latin(`--latin`) 포함 | 17,924 | 12,624 |
| 조합하는 음절 | KS 2,350자만 | 11,172자: KS 2,350 정확 + 4,630 regular + 4,192 추정(guessed) |
| 만드는 도구 | `tools/macfbit_svf.py build` | `tools/macfbit_svf.py build --mode derived` |

**왜 규칙형에서 Mac 조각을 그대로 쓸 수 없었나.** Mac 표는 중성과 종성(ㄱ, ㄹ, ㅇ)을 초성에 따라 잘게 나눈다. Mac 슬롯을
그대로 조각으로 쓰면, 같은 중성·받침에서 다른 중성·종성 글리프를 쓰는 초성 쌍은 같은 lead 클래스에 묶일 수 없다. 초성 쌍
171개(`tools/macfbit_svf.py`의 `slot_conflicts`) 중 Seoul12에서는 **130쌍**이 충돌한다(`macfbit_svf.py analyse`의
`slot_conflict_pairs`; 이 숫자만으로 최소 lead 클래스 수가 정해지지는 않는다). 그래서 `derived` 모드는 조각을 다시 계산한다:

- 칸의 중성 조각 = 그 칸 KS 음절들의 Mac 중성 글리프 **AND**
- 칸의 종성 조각 = 같은 방식의 **AND**
- 칸의 초성 조각 = 그 칸 음절마다 `(음절 - 중성 조각 - 종성 조각)`을 구해 **OR**한 것(잔여)

```mermaid
flowchart TD
  M["Mac 입력<br/>fbit 482 glyph + HTBL 1<br/>(KS 2,350자의 plane)"] --> C["클래스 탐색 search_classes<br/>lead ≤ 12, tail ≤ 12<br/>결과: 8 x 4"]
  C --> K["칸마다 KS 음절 모으기"]
  K --> MD["중성 조각<br/>= 칸의 Mac 중성 glyph AND"]
  K --> FN["종성 조각<br/>= 칸의 Mac 종성 glyph AND"]
  MD --> IN["초성 조각<br/>= OR(음절 - 중성 조각 - 종성 조각)"]
  FN --> IN
  IN --> V{"OR가 칸의 모든 음절 안에 있나?"}
  V -->|예| KS["KS 2,350자 정확"]
  KS --> EX{"KS 밖 8,822자:<br/>세 칸 모두 KS 음절이 있나?"}
  EX -->|예| RG["regular 4,630"]
  EX -->|아니오| GS["guessed 4,192<br/>가까운 문맥의 Mac glyph"]
  RG --> J["SEOUL12J: JSET v1, 9/6/3 벌, 219 조각"]
  GS --> J
```

결과적으로 KS 2,350자는 모두 Mac 출력과 일치한다. 나머지 8,822자 중 4,630자는 regular(세 칸 모두 KS에서 관측된 조각 사용),
4,192자는 guessed(관측 없는 칸을 가장 가까운 문맥의 Mac 글리프로 채움)이며 둘 다 외삽이다.

**BIG이면?** `SVF_JSET_BIG`은 lead 클래스 19개(초성마다 하나)를 허용하므로 초성 쌍 충돌이 사라져 Mac 슬롯을 그대로 쓰는
규칙형 블록이 가능할 수도 있다. **아직 측정하지 않았다**: 블록 크기, 조합 결과, KS 밖 음절 처리는 미검증이다.

**MCU용 축소.** Seoul12의 Uno 프리셋은 SEOUL12J를 `tools/jamomerge.py merge`로 줄여 만들었다(모두 SVFN v3 `mcu-strict`, JSET
버전 1, ASCII 포함):

```mermaid
flowchart LR
  J["SEOUL12J<br/>12,624"] -->|"merge --points 8192"| R1["rec1/SM8K<br/>= S8K0 8,136"]
  R1 -->|"merge 42번 되돌림"| S8["S8K 8,160"]
  R1 -->|"merge --start-soft<br/>--points 7168 6144 4096"| S7["S7K 7,012"]
  R1 --> S6["S6K 6,144"]
  R1 --> S5["S5K 5,548<br/>(더 줄일 수 없어 멈춘 지점)"]
```

두 번째 실행(`--start-soft --points 7168 6144 4096`)이 한 번에 S7K·S6K·S5K를 만든다. S8K0은 8,136바이트 중간 페이스이고,
S8K는 merge 42번을 되돌린 8,160바이트 변형이다.

| 프리셋 | 바이트 | Uno flash ([c/cross/SIZES.md](../../c/cross/SIZES.md) 측정값) |
|---|---:|---:|
| S8K | 8,160 | 21,730 |
| S7K | 7,012 | 20,582 |
| S6K | 6,144 | 19,714 |
| S5K | 5,548 | 19,118 |
| (입력) SEOUL12J | 12,624 | |

Apple 데이터에서 파생된 이 페이스는 배포하지 않으며, 이름·크기·sha256으로 측정 변형을 식별한다
([docs/STATUS.md](../STATUS.md) "공개판 주").

---

[조합형과 자모 세트 목차](../jamo-sets.ko.md) · 이전: [SVF JSET 버전 1, 2와 BIG](jset-format.ko.md) · 다음: [MCU 제약과 선택 기준](mcu-and-choosing.ko.md)
