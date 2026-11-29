[English](mcu-and-choosing.md) | **한국어**

# MCU 제약과 선택 기준

상위: [조합형과 자모 세트 목차](../jamo-sets.ko.md) · 이전: [버전 3: JMAP, LIST와 Seoul12](jmap-and-list.ko.md)

## 7. MCU의 제약

### 7.1 빌드마다 읽는 것

리더는 컴파일 시점 스위치로 넣고 뺀다([c/include/svf.h](../../c/include/svf.h) "Size switches", 375-462행). 기본값:

| 스위치 | 기본값 | 끄거나 켜면 |
|---|---|---|
| `SVF_JSET_V1` | 1 | 0이면 버전 1 페이스가 `JSET_UNREAD` |
| `SVF_JSET_V2` | 1, **AVR은 0**(CH582 포트도 0으로 고정: 버전 1 페이스를 담음) | 0이면 버전 2 페이스가 `JSET_UNREAD` |
| `SVF_JSET_BIG` | 데스크톱, DOS, WASM(`__unix__ _WIN32 __APPLE__ __DJGPP__ __EMSCRIPTEN__`)에서 1, **모든 MCU에서 0**, `SVF_SMALL`이면 0 | 0이면 표준 한도를 넘는 블록이 `JSET_BAD` |
| `SVF_JMAP` | BIG과 같은 목록에서 1, **모든 MCU에서 0** | 0이면 버전 3이 `JSET_BAD`(RECOG가 없을 때) |
| `SVF_JMAP_LIST` | `SVF_JMAP`의 값 | 0이면 LIST 블록이 `JMAP_UNREAD`, 대체 JSET을 읽음 |
| `SVF_JMAP_RECOG` | BIG과 같은 목록에서 1, MCU 0 | 1이면 `SVF_JMAP` 없이도 버전 3을 알아보고 그 대체 JSET을 읽음 |
| `SVF_JSET_POP4` | 1, AVR과 `SVF_SMALL`은 0 | 버전 2의 popcount를 16칸 표로 셈 |
| `SVF_JSET_TRUSTED` | 0 | 1이면 표 내용 검증을 건너뜀. **개발자가 flash에 넣은 페이스에만 써야 한다** |

기본값 결정 규칙([c/include/svf.h](../../c/include/svf.h) 104-109행, 424-481행):

```mermaid
flowchart TD
  S{"-DSVF_X=0/1을<br/>직접 주었나?"} -->|예| E["그 값이 이김"]
  S -->|아니오| A{"__AVR__?"}
  A -->|예| AV["V1 1, V2 0, POP4 0<br/>JMAP 0, LIST 0, RECOG 0, BIG 0"]
  A -->|아니오| SM{"SVF_SMALL?"}
  SM -->|예| SS["V1 1, V2 1, POP4 0<br/>JMAP 0, LIST 0, RECOG 0, BIG 0"]
  SM -->|아니오| D{"__unix__ / _WIN32 / __APPLE__<br/>/ __DJGPP__ / __EMSCRIPTEN__?"}
  D -->|예| DT["V1 1, V2 1, POP4 1<br/>JMAP 1, LIST 1, RECOG 1, BIG 1"]
  D -->|"아니오 (MCU)"| MC["V1 1, V2 1, POP4 1<br/>JMAP 0, LIST 0, RECOG 0, BIG 0"]
```

`SVF_JMAP_LIST`의 기본값은 항상 최종 `SVF_JMAP` 값을 따르므로 MCU에서 `-DSVF_JMAP=1`만 주어도 LIST가 켜진다. `SVF_JMAP=1`
빌드는 RECOG를 컴파일하지 않는다.

`SVF_JSET_V1`, `SVF_JSET_V2`, `SVF_JMAP`을 모두 0으로 두면 `#error`가 난다. `SVF_JMAP`은 `svf_face` 크기를 바꾸는(AVR +9 B,
Cortex-M +12 B) 유일한 스위치이므로 모든 번역 단위를 같은 값으로 컴파일해야 한다.

빌드별 호환 매트릭스([c/README.ko.md](../../c/README.ko.md) "자모 세트: 각 빌드가 읽는 것"; 한도 초과 행은
[c/src/svf_jamo.c](../../c/src/svf_jamo.c)의 `jset_part`에 따라 버전별로 나누었다 — 리더가 없는 버전은 개수를 검사하기 전에
`JSET_UNREAD`가 된다):

| 페이스가 담은 것 | 기본 host / DOS / WASM / SDL | AVR 기본 | 그 밖의 MCU 기본 |
|---|---|---|---|
| v1, 표준 한도 | 조합 | 조합 | 조합 |
| v2, 표준 한도 | 조합 | 일반, `JSET_UNREAD` | 조합 |
| v1, 표준 한도 초과 | 조합(BIG) | 일반, `JSET_BAD` | 일반, `JSET_BAD` |
| v2, 표준 한도 초과 | 조합(BIG) | 일반, `JSET_UNREAD`(v2 리더가 없어 개수를 보지 않음) | 일반, `JSET_BAD` |
| v3 JMAP dense 또는 SPARSE | 조합 | 일반, `JSET_BAD`(모르는 버전) | 일반, `JSET_BAD` |
| v3 JMAP LIST | 조합 | 일반, `JSET_BAD` | 일반, `JSET_BAD` |

```mermaid
flowchart TD
  O["svf_open_*: 헤더 플래그 비트 1"] --> V{"JSET 버전"}
  V -->|1| A{"SVF_JSET_V1?"}
  A -->|예| A2{"개수가 빌드 한도 안?<br/>(BIG 여부)"}
  A2 -->|예| A3{"표 내용 검증 통과?"}
  A3 -->|예| OK["자모 페이스: 조합"]
  A3 -->|아니오| BAD
  A2 -->|아니오| BAD["일반: JSET_BAD"]
  A -->|아니오| UN["일반: JSET_UNREAD"]
  V -->|2| B{"SVF_JSET_V2?"}
  B -->|예| A2
  B -->|아니오| UN
  V -->|3| C{"SVF_JMAP?"}
  C -->|예| C2{"LIST이고 SVF_JMAP_LIST=0?"}
  C2 -->|아니오| C3{"R1-R8 또는<br/>R1', L2, L3, R4, L5-L7 통과?"}
  C3 -->|예| OK2["JMAP으로 조합<br/>(miss는 대체 JSET)"]
  C3 -->|아니오| JB["일반: JMAP_BAD"]
  C2 -->|예| H{"머리 규칙 통과?"}
  C -->|아니오| D{"SVF_JMAP_RECOG?"}
  D -->|예| H
  D -->|아니오| BAD
  H -->|예| UNR["JMAP_UNREAD:<br/>대체 JSET이 있으면 그것을<br/>위의 버전 1/2 경로로 판정"]
  H -->|아니오| JB
  V -->|0 또는 4 이상| BAD
```

RECOG 빌드의 "머리 규칙"은 플래그와 NS(R1 또는 R1', R3 또는 L3), 대체 블록의 advance 비교, 정확히 65,535바이트 영역 검사뿐이고
([spec/SVF.ko.md](../../spec/SVF.ko.md)), `SVF_JMAP_LIST=0` 빌드는 R1', L2, L3, R4를 검사한다.

지원하지 않는 블록 버전은 열기 오류가 아니다. 저장된 글리프(저장된 한글 음절 포함)는 계속 쓸 수 있고, 읽지 못하는 JMAP도 읽을 수
있는 대체 블록이 있으면 그것을 쓰며, 그렇지 않으면 한글 조합이 비활성화된다. 열 때 `svf_status`를 확인하라
([C 렌더러 가이드 10.1절](../c-renderer-guide/hangul-and-memory.ko.md#101-빌드-설정에-따른-자모-블록-지원-범위)). `SVF_SMALL`은 데스크톱에서도 `SVF_JMAP`, `SVF_JMAP_LIST`,
`SVF_JMAP_RECOG`, `SVF_JSET_BIG`의 **기본값**을 0으로 바꾸므로 JMAP·BIG 페이스를 일반 페이스로 연다([12장](../c-renderer-guide/hangul-and-memory.ko.md#12-컴파일-타임-스위치-세-가지-레시피)).

### 7.2 코드 크기

리더별 코드 크기(text 바이트, `-Os`; [c/cross/SIZES.md](../../c/cross/SIZES.md) "JSET v1 + v2 readers", "Size switches", 기능
게이트 절 및 [c/include/svf.h](../../c/include/svf.h) 주석):

| 구성 | Cortex-M0+ (P1) | AVR (P1) | 출처 |
|---|---:|---:|---|
| 버전 1 리더만 (`SVF_JSET_V2=0`, AVR 기본) | 6,146 (BASE 대비 -48) | 12,910 (-4) | SIZES.md "JSET v1 + v2 readers" |
| 버전 2 리더만 | 6,729 (+535) | 13,404 (+490) | 같은 곳 |
| 둘 다 (M0+ 기본, POP4 켬) | 7,441 (+1,247) | 15,332 (+2,418) | 같은 곳 |
| 둘 다, `SVF_JSET_TRUSTED=1` | 6,764 (+570) | 12,354 (-560, v1만) | 같은 곳 |
| `SVF_JSET_POP4` 표 | +28 | (AVR은 0) | `svf.h` |
| BIG | v1: -4, v1+v2: -12 | v1: +26, v1+v2: +72 | SIZES.md Task 17, `svf.h` |
| `SVF_JMAP_RECOG` (`minimal+RECOG`) | 6,358 (+196) | 13,238 (+308) | `docs/STATUS.md`, SIZES.md 기능 게이트 (`svf.h` 주석의 추정 +164 / +280은 이전 값) |
| `minimal` (Uno flag) → `minimal+JMAP` (LIST 포함) | 6,162 → 7,646 | 12,930 → 15,370 | `docs/STATUS.md` 크기 표 |
| `ksonly` (JMAP만, v1/v2 없음) | 6,822 | 13,460 | 같은 곳 |

`SIZES.md`가 여러 시점에 표를 다시 쟀기 때문에 행마다 기준값이 조금씩 다르다(예: 버전 1 리더만이 6,146과 6,162). 위 표는 각
출처의 수치를 그대로 적었다. Arduino Uno 예제 README는 버전 2 리더를 더하면 플래시가 "about 2.4 KB" 늘어난다고 적고
(`c/ports/arduino/README.md`), 모든 리더를 켠 빌드(`SVF_TARGETS=0x1FF -DSVF_JSET_V2=1 -DSVF_JMAP=1 -DSVF_JSET_BIG=1`)는
ATmega328P(32 KB)를 넘어 ATmega2560(Mega)에서 40,508바이트로 링크된다(`c/ports/arduino/README.md` "Mega 2560").

### 7.3 표 크기와 로드 한도

| 블록 | 크기 공식 또는 값 | 최대 |
|---|---|---:|
| JSET v1 | `59 + 63 x LC x TC + 2 x (19 NI + 21 NM + 27 NF + 51)` | 12,321 (BIG 47,373) |
| JSET v2 | `63 + S + NI x RI + NM x RM + NF x RF + 2 NA + 51` | NA 0: 5,782 (BIG 29,708); 모든 슬롯 alias: 9,246 (BIG 45,068) |
| JMAP SPARSE 3B, KS 2,350자 | 8,654 | |
| JMAP dense 3B / 4B | 33,634 / 44,806 | |
| JMAP LIST | 118 + 8 NS | 2,158 + 대체 블록 |
| JMAP 영역 | | 65,534 |

스트리밍에서는 빌드의 적재 한도를 넘는 영역을 16바이트 헤더까지만 읽고 조합에 쓰지 않는다(열기 자체는 실패하지 않음).
`SVF__JSET_LOAD_MAX`는 `SVF_JMAP`이면 65,534, `SVF_JSET_V1` + BIG이면 47,373, `SVF_JSET_V1`이면 12,321, 버전 1 없는 버전 2
전용 빌드이면 9,246(BIG 45,068)이다(`c/src/svf_internal.h` 33, 50-51, 58-66행). 따라서 스트리밍 페이스는 자기 영역 이상을
적재하지 않는다.

### 7.4 스트리밍과 음절 캐시

매핑 페이스(`svf_open_mapped`)는 파일을 제자리에서 읽는다. 플래시나 AVR `PROGMEM`에 둔 글꼴 바이트는 RAM 복사가 필요 없다
(단, AVR에서 `const` 선언만으로 플래시 전용 배치가 보장되지는 않는다; [C 렌더러 가이드 11장](../c-renderer-guide/hangul-and-memory.ko.md#11-메모리-예산)).
스트리밍 페이스(`svf_open_stream`)는 열 때 호출자 버퍼(`svf_stream_tables_size`)에 코드 포인트 표, 메트릭 표, **읽을 수 있는
JSET 영역 전체**, 글리프 오프셋 표를 한 번에 올린다([c/include/svf.h](../../c/include/svf.h) 229-230행). 따라서 JSET 블록
크기가 곧 RAM 비용이 되며, 8x4x4 v1(1,101 B)과 v2(272 B), 12 x 12 v1(11,681 B)과 v2(5,324 + alias)의 차이가 그대로 RAM
차이로 나타난다.

조합은 조각 2–3개를 읽는다. 블록 캐시가 없는 스트리밍 페이스는 셀 두 개 크기의 scratch(조합 중인 셀과 읽는 조각; `svf.h`의
`svf_compose`)가 필요하다. 반복되는 글자에는 체인에 **음절 캐시**를 붙인다(슬롯 크기 `8 + 가장 큰 셀 바이트`):

```c
static uint8_t syl[4096];
svf_chain_cache(&chain, syl, sizeof syl);
```

`svf_draw_utf8`이 음절 하나를 그리는 경로(`c/src/svf_draw.c` 1275-1336행, [c/src/svf_jamo.c](../../c/src/svf_jamo.c)의
`svf_compose`):

```mermaid
flowchart TD
  A["UTF-8 해독, 체인에서 face 고르기"] --> B{"셀이 클립 밖?"}
  B -->|예| N["읽지 않고 건너뜀"]
  B -->|아니오| C{"체인 캐시 있음<br/>+ 조합되는 cp?"}
  C -->|예| D{"cache_find(face, cp)"}
  D -->|hit| M["캐시 셀을 scratch로 복사"]
  D -->|miss| G
  C -->|아니오| G["svf_glyph → svf_compose<br/>svf_jamo_pieces로 조각 2-3개"]
  G --> P["조각마다 svf__expand:<br/>mapped면 메모리에서,<br/>streamed면 블록 캐시 또는 rd()"]
  P --> R{"읽기 실패?"}
  R -->|예| IO["이 글자만 건너뜀<br/>끝에 SVF_E_IO"]
  R -->|아니오| PUT["캐시가 있으면 cache_put"]
  PUT --> SC
  M --> SC{"배율 1/1?"}
  SC -->|아니오| SL["svf__scale_cell"]
  SC -->|예| BL["blit → 타깃"]
  SL --> BL
```

블록 캐시 없는 스트리밍 페이스가 음절 하나를 조합할 때의 호출 순서([c/include/svf.h](../../c/include/svf.h)의 `svf_open_stream`
주석: 레코드가 셀에 맞으면 글리프당 읽기 1회, 아니면 헤더와 행으로 2회):

```mermaid
sequenceDiagram
  participant App as 응용
  participant D as svf_draw_utf8
  participant J as svf_compose
  participant T as tables 버퍼 (RAM)
  participant Rd as rd() (SD, 플래시, 네트워크)
  App->>D: "한"
  D->>J: svf_glyph(U+D55C)
  J->>T: JSET 표 읽기 (열 때 이미 적재)
  T-->>J: 조각 113, 215, 239
  loop 조각마다
    J->>T: 코드 포인트 표, 오프셋 표에서 레코드 위치
    J->>Rd: 레코드 읽기 (호출자 셀 버퍼의 둘째 절반으로)
    Rd-->>J: 바이트
    J->>J: 첫째 셀에 최대 coverage로 합침
  end
  J-->>D: 조합된 셀
  D->>App: 타깃에 blit
```

블록 캐시가 적중하면 `rd()` 호출이 사라지고, 음절 캐시가 적중하면 `svf_compose` 전체를 건너뛴다.

출력 픽셀은 캐시 유무와 관계없이 같다. 스트리밍 16x16 페이스에서 `"한글 ab"`를 3/2 배율로 처음 그릴 때 `rd()` 호출 10회가
발생했고, 캐시 후 다시 그릴 때는 0회였다. 라운드 로빈·선형 탐색 구조이므로 작은 대상에는 수십 칸 규모가 알맞다
([C 렌더러 가이드 10.2절](../c-renderer-guide/hangul-and-memory.ko.md#102-조합된-음절-캐시)).

### 7.5 조합 속도

Pico(RP2040, rp2040js 125 MHz) MONO_PAGE `-Os`에서 버전 1 페이스는 가(2조각) 6,049 사이클(48.39 µs), 뷁(3조각) 7,279
사이클(58.23 µs)이 걸린다(2026-10-27 재측정, [c/bench/MEASUREMENTS.md](../../c/bench/MEASUREMENTS.md) 125-129행).
[docs/STATUS.md](../STATUS.md) 기준으로 앞은 50 µs 예산을 충족하고, 뒤는 `-Os`에서는 넘지만 `-O2`(47.18 µs)에서 충족한다.
버전 2 사본은 앞선 2026-10-26 측정에서 같은 빌드의 버전 1 페이스보다 6-10 % 느렸다([5.3절](jset-format.ko.md#53-버전-2의-속도-pico)의
6,091 / 7,321 사이클). 측정 대상은 공개판에 없는 HGKEY6J(6x2x1)이며 NEODG16G로 다시 재지 않았다([docs/STATUS.md](../STATUS.md)).
에뮬레이터 측정치이며 실제 하드웨어 XIP 캐시는 모델링하지 않았다([C 렌더러 가이드 13.5절](../c-renderer-guide/platforms-and-integration.ko.md#135-raspberry-pi-pico와-pico-2pico-sdk)).

### 7.6 Seoul12: 페이스 크기와 펌웨어 크기

[6.4절](jmap-and-list.ko.md#64-seoul12-같은-글꼴-두-구조)의 직접 변환과 파생 변환 파일은 Latin이 없을 때(`15,016 - 9,716`)와
있을 때(`17,924 - 12,624`) 모두 5,300바이트 차이 난다. 이는 **페이스 파일**만의 차이다. 전체 펌웨어 크기는 컴파일된 리더,
레이아웃 프로파일, 링커, 응용 코드에 따라 달라지므로 실제 빌드로 측정해야 한다. 직접 변환 JMAP은 MCU에서 `SVF_JMAP=1`이
필요하고 KS 2,350자만 지원하는 반면, 파생 JSET은 나머지 8,822자도 외삽한다.

### 7.7 MCU 빌드에서 리더를 켜는 법

- **CMake(Pico SDK, ESP-IDF):** Pico 예제(`c/ports/pico/CMakeLists.txt` 75행; [C 렌더러 가이드 13.5절](../c-renderer-guide/platforms-and-integration.ko.md#135-raspberry-pi-pico와-pico-2pico-sdk))처럼 대상에 `target_compile_definitions`로 지정한다:

  ```cmake
  target_compile_definitions(app PRIVATE SVF_NO_SCALE SVF_TARGETS=0x02 SVF_JMAP=1)
  ```

  `CMAKE_C_FLAGS`는 SDK 컴파일까지 넓게 영향을 주므로 응용과 렌더러 소스를 빌드하는 대상에 한정해 지정한다.
- **모든 번역 단위에 같은 값:** 라이브러리 소스와 `svf.h`를 include하는 모든 파일에 같은 스위치를 넘긴다
  ([C 렌더러 가이드 2장](../c-renderer-guide/getting-started.ko.md#2-라이브러리를-빌드에-넣기), [12장](../c-renderer-guide/hangul-and-memory.ko.md#12-컴파일-타임-스위치-세-가지-레시피)). 특히 `SVF_JMAP`은 `svf_face` 구조체 배치를 바꾼다.
- **Arduino(`arduino-cli`):** 어셈블러 소스까지 건드리는 `build.extra_flags` 대신 `compiler.c.extra_flags`와
  `compiler.cpp.extra_flags`를 쓴다(`c/ports/arduino/README.md`).
- **확인:** 연 뒤 `svf_status`에서 `SVF_FACE_JSET_BAD`, `JSET_UNREAD`, `JMAP_BAD`, `JMAP_UNREAD`를 확인하고, 툴체인 기본값은
  `gcc -dM -E`로 확인한다([C 렌더러 가이드 12장](../c-renderer-guide/hangul-and-memory.ko.md#12-컴파일-타임-스위치-세-가지-레시피)).

## 8. 고르는 법: 메모리 예산별 권장

| 예산 (페이스에 줄 flash) | 권장 형태 | 리더 | 예 |
|---|---|---|---|
| 약 6-11 KB, RAM 2 KB (Uno급) | 작은 벌의 JSET v1(6x2x1, 또는 축소한 8x4x4) | v1만(AVR 기본) | `NEODG16G` 6x2x1: 파일 10,684, `mcu-strict` 10,124, Uno 이미지 23,676 text (`c/ports/arduino/README.md`); Seoul S5K-S8K 5,548-8,160 |
| 약 16-20 KB | 8x4x4 JSET v1 | v1 | `SANS8J` 15,740. DOS 원시 글꼴, ROM, OS/2에서 만든 16 px 8x4x4는 15,556-18,576 ([dos-fonts](../recipes/dos-fonts.ko.md#그-밖의-dos-시대-한글-폰트), [rom-86box](../recipes/rom-86box.ko.md), [rom-mame](../recipes/rom-mame.ko.md), [os2](../recipes/os2.ko.md)) |
| 표가 큰 페이스(12 x 12 클래스)를 flash/RAM에 | 같은 페이스의 JSET v2 | v2 (+535 B M0+) | 11,681 → 5,324 + alias; 조합 6-10 % 느림([5.3절](jset-format.ko.md#53-버전-2의-속도-pico)) |
| 스트리밍(SD 등), RAM이 빠듯함 | v2 + 음절 캐시 | v2 | JSET 영역이 tables 버퍼에 들어감 |
| 큰 MCU(수백 KB flash) | 적응형(adaptive) JSET v1, 필요하면 BIG | v1 (+BIG) | `svf/jamo-extra/GOTHA16.SVF` 60,992 |
| 규칙이 없는 글꼴(Mac 7.1.x), KS만 필요 | JMAP SPARSE | `SVF_JMAP=1` 명시 | Seoul12 원본 구조 15,016(Latin 없이); 파생 JSET보다 페이스 파일 +5,300 B ([7.6절](#76-seoul12-페이스-크기와-펌웨어-크기)) |
| 거의 맞는 규칙 + 몇 자 손질 | 8x4x4 + LIST 예외 | `SVF_JMAP=1` (LIST 포함) | LIST 118 + 8 NS |
| 품질이 먼저, 메모리 여유 | 완성형 | (자모 리더 불필요) | `NEODG16` 133,720 |

결정 나무:

```mermaid
flowchart TD
  A{"완성형이<br/>flash에 들어가나?<br/>(NEODG16: 133,720바이트)"} -->|"예, 품질 우선"| PC["완성형<br/>(필요하면 글자 subset)"]
  A -->|아니오| B{"원본이 조각 글꼴인가?<br/>(DOS, ROM, 픽셀)"}
  B -->|예| C{"그 체계가<br/>12 x 12 / 32 / 24 / 16 안?"}
  C -->|예| V1["JSET v1, 원래 체계"]
  C -->|아니오| BG["JSET v1 + BIG<br/>(MCU는 -DSVF_JSET_BIG=1)"]
  B -->|"아니오: 규칙이 없음 (Mac 7.1.x)"| JM["JMAP SPARSE<br/>(-DSVF_JMAP=1)<br/>또는 derived JSET v1"]
  B -->|"아니오: 완성형에서 맞춤"| D{"8x4x4 IoU ≥ 약 0.98?"}
  D -->|예| V1b["8x4x4 JSET v1"]
  D -->|아니오| E["adaptive 또는<br/>8x4x4 + LIST 예외<br/>(-DSVF_JMAP=1)"]
  V1 --> F{"RAM이나 flash가 빠듯하고<br/>표가 큼?"}
  V1b --> F
  E --> F
  F -->|예| V2["같은 표를 JSET v2로<br/>(+535 B 리더, 6-10 % 느림)"]
  F -->|아니오| K["그대로"]
  K --> G{"예산을 넘나?"}
  V2 --> G
  G -->|예| MG["jamomerge.py merge --points"]
  G -->|아니오| OK["끝: 열고 svf_status 확인"]
  MG --> OK
```

판단 순서:

1. **원본이 조각 글꼴(DOS, ROM, 픽셀 글꼴):** **원래 체계 그대로** JSET v1로 옮긴다. 정확하고 표가 작다(SPC-1500
   10,652바이트, 11,172자 전부 정확).
2. **완성형에서 맞춤:** 먼저 8x4x4로 맞춰 IoU를 본다. 약 0.98 이상이면 8x4x4를 쓰고, 그보다 낮으면 `adaptive:12,8,6`을
   시도한다. 아웃라인 래스터는 완성형이나 LIST 예외가 대개 바이트 효율이 좋다
   ([벌 수 정하기](../recipes/sets.ko.md#벌-수-정하기)). 맞춤 동작과 약점은 [자모 분리](../jamo-split.ko.md)에 있다.
3. **고정 예산:** 넉넉하게 맞춘 뒤 `tools/jamomerge.py merge --points`로 예산에 맞춘다(Seoul 프리셋 제작 방식).
4. **타깃 호환 확인:** [7.1절](#71-빌드마다-읽는-것) 매트릭스로 대상 빌드가 그 형태를 읽는지 확인한다. MCU에서 JMAP·LIST·BIG은
   **기본 꺼짐**이다.
5. **실행 시 확인:** 페이스를 열고 `svf_status`를 점검한다. 일반 페이스는 음절을 조합하지 못하지만 저장된 한글 글리프는 그릴 수
   있다.

---

[조합형과 자모 세트 목차](../jamo-sets.ko.md) · 이전: [버전 3: JMAP, LIST와 Seoul12](jmap-and-list.ko.md)
