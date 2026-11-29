[English](hangul-and-memory.md) | **한국어**

# 한글 조합, 메모리 예산과 컴파일 스위치

상위: [C 렌더러 가이드 목차](../c-renderer-guide.ko.md) · 이전: [페이스 선택, 텍스트 그리기, 타깃과 스케일링](drawing-and-targets.ko.md) · 다음: [플랫폼, 기존 텍스트 경로 통합, 테스트와 문제 해결](platforms-and-integration.ko.md)

번호 참고 문헌(1–10)은 [참고 문헌](../c-renderer-guide.ko.md#참고-문헌--references)에 있다.

## 10. 한글: 자모 페이스와 음절 조합

**완성형** 페이스는 지원하는 음절마다 글리프를 하나씩 저장한다. 반면 **자모 세트(jamo-set)** 페이스(헤더 플래그 비트 1, `svf_is_jamo(f)`)는 수백 개의 작은 자모 조각과, 각 음절에 어떤 조각을 조합할지 기록한 테이블을 저장한다. `svf_draw_utf8`는 이 조각들로 완성형 음절 `U+AC00..U+D7A3`과 호환 자모 `U+3131..U+3163`을 즉석에서 조합한다. 음절은 두세 조각의 픽셀별 커버리지 최댓값을 취해 합치고, 호환 자모는 지정된 한 조각을 그대로 쓴다. 호출자가 따로 처리할 일은 없으며, 일반 UTF-8 문자열처럼 한글을 넘겨 그리면 된다.

단, 음절 테이블이 전체 11,172자가 아니라 일부만 담을 수 있다는 점에 유의한다. SPARSE(비트맵 + 항목 목록) 또는 LIST(최대 255개 예외의 정렬 목록) 형식의 버전 3 JMAP 블록에 **폴백 블록이 없으면** 목록에 들어 있는 음절만 조합한다. 목록에 없는 음절은 `svf_has`가 0을 반환하며 잉크 없이 `missing_advance`만큼만 전진한다. 유효하고 빌드에서 지원하는 폴백 블록이 함께 있으면 목록에 없는 음절은 폴백으로 처리한다. 조밀한(dense) JMAP과 버전 1·2 블록은 한글 11,172자 전체를 지원한다.

```c
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "svf.h"

static uint8_t *slurp(const char *path, size_t *len)
{
    FILE *fp = fopen(path, "rb");
    long n;
    uint8_t *p;
    if (!fp) return NULL;
    if (fseek(fp, 0, SEEK_END) || (n = ftell(fp)) <= 0 ||
        (unsigned long)n > SIZE_MAX || fseek(fp, 0, SEEK_SET)) {
        fclose(fp); return NULL;
    }
    p = malloc((size_t)n);
    if (p && fread(p, 1, (size_t)n, fp) != (size_t)n) { free(p); p = NULL; }
    fclose(fp);
    *len = (size_t)n;
    return p;
}

int main(int argc, char **argv)
{
    if (argc != 2) return 2;
    size_t len;
    uint8_t *bytes = slurp(argv[1], &len);
    svf_face face, latin_face, hangul_face;
    if (!bytes || svf_open_mapped(&face, bytes, len) != SVF_OK) return 1;
    latin_face = face; hangul_face = face;
    (void)latin_face; (void)hangul_face;
    svf_face *base_faces[] = {&face};
    svf_chain base_chain = {0};
    base_chain.faces = base_faces; base_chain.count = 1;
    (void)base_chain;
    uint8_t scratch[4096], pix[64 * 24 * 4] = {0};
    uint8_t *surface_pixels = pix;
    int pitch = 64 * 4, width = 64, height = 24;
    size_t scratch_len = sizeof scratch;
    (void)surface_pixels; (void)pitch; (void)width; (void)height;
    (void)scratch; (void)scratch_len;
    svf_chain chain = base_chain;
    (void)chain;

if (svf_is_jamo(&face)) {
	uint16_t pieces[3];
	int n = svf_jamo_pieces(&face, 0xD55C /* 한 */, pieces);   /* 3: initial, medial, final */
	for (int i = 0; i < n; i++)
		printf("piece %u\n", (unsigned)pieces[i]);               /* glyph U+F0000 + number in the face */
}
size_t cell_len = svf_chain_scratch_bytes(&chain);
uint8_t *cell = malloc(cell_len);
if (!cell || svf_glyph(&face, 0xD55C, cell, cell_len) != SVF_OK) {
    free(cell); free(bytes); return 1;
}
free(cell);
printf("status=%u scratch=%zu\n", (unsigned)svf_status(&face), svf_chain_scratch_bytes(&chain));
    free(bytes);
    return 0;
}
```

`svf_glyph`와 `svf_compose`는 타깃 없이 코드 포인트 하나의 셀 비트맵만 반환한다. 애플리케이션 자체의 글리프 아틀라스에 캐시할 때 유용하다.

<a id="101-사용자의-빌드가-읽는-것"></a>
### 10.1 빌드 설정에 따른 자모 블록 지원 범위

자모 블록에는 버전 1, 2, 3(LIST 형식 포함 JMAP)이 있다. 기본 데스크톱·DOS·WASM·SDL 빌드는 세 버전을 모두 읽는다(단, `-DSVF_SMALL`에서는 제외, 12절). 소형 MCU 빌드는 지원 범위가 더 좁다([c/README.ko.md](../../c/README.ko.md)의 "자모 세트: 각 빌드가 읽는 것" 표 참고). 조합 블록을 읽지 못하면 해당 상태 비트가 켜지며, 지원하는 JSET 폴백이 있으면 폴백으로 조합하고 없으면 **일반** 페이스로 열린다. 페이스를 연 직후 `svf_status`, `svf_is_jamo`, 그리고 필요한 코드 포인트에 대한 `svf_has`를 함께 확인한다.

### 10.2 조합된 음절 캐시

한글 음절을 조합할 때마다 테이블 조회와 조각 병합이 일어난다. UI나 매 프레임 다시 그리는 대화 상자처럼 같은 텍스트가 반복된다면 체인에 음절 캐시를 붙여 비용을 줄인다.

```c
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "svf.h"

static uint8_t *slurp(const char *path, size_t *len)
{
    FILE *fp = fopen(path, "rb");
    long n;
    uint8_t *p;
    if (!fp) return NULL;
    if (fseek(fp, 0, SEEK_END) || (n = ftell(fp)) <= 0 ||
        (unsigned long)n > SIZE_MAX || fseek(fp, 0, SEEK_SET)) {
        fclose(fp); return NULL;
    }
    p = malloc((size_t)n);
    if (p && fread(p, 1, (size_t)n, fp) != (size_t)n) { free(p); p = NULL; }
    fclose(fp);
    *len = (size_t)n;
    return p;
}

int main(int argc, char **argv)
{
    if (argc != 2) return 2;
    size_t len;
    uint8_t *bytes = slurp(argv[1], &len);
    svf_face face, latin_face, hangul_face;
    if (!bytes || svf_open_mapped(&face, bytes, len) != SVF_OK) return 1;
    latin_face = face; hangul_face = face;
    (void)latin_face; (void)hangul_face;
    svf_face *base_faces[] = {&face};
    svf_chain base_chain = {0};
    base_chain.faces = base_faces; base_chain.count = 1;
    (void)base_chain;
    uint8_t scratch[4096], pix[64 * 24 * 4] = {0};
    uint8_t *surface_pixels = pix;
    int pitch = 64 * 4, width = 64, height = 24;
    size_t scratch_len = sizeof scratch;
    (void)surface_pixels; (void)pitch; (void)width; (void)height;
    (void)scratch; (void)scratch_len;
    svf_chain chain = base_chain;
    (void)chain;

static uint8_t syl[4096];                       /* slots of (8 + the largest cell bytes of the chain's faces) */
svf_chain_cache(&chain, syl, sizeof syl);
chain.scale_num = 3; chain.scale_den = 2;
size_t need = svf_chain_scratch_bytes(&chain);
if (need > sizeof scratch) return 1;
const svf_target_kind kinds[] = {SVF_T_GRAY8, SVF_T_MONO_ROW, SVF_T_RGB565};
const uint16_t strides[] = {64, 8, 128};
for (unsigned k = 0; k < 3; ++k) {
    svf_target t;
    memset(pix, 0, sizeof pix);
    if (svf_target_init(&t, kinds[k], pix, sizeof pix, 64, 24, strides[k]) != SVF_OK) return 1;
    t.fg565 = 0xffff; t.bg565 = 0;
    t.clip_x0 = 2; t.clip_x1 = 62;
    if (svf_draw_utf8(&chain, "한글", strlen("한글"), 0, 20, &t, scratch, need) != SVF_OK) return 1;
    unsigned nonzero = 0;
    for (size_t j = 0; j < sizeof pix; ++j) nonzero += pix[j] != 0;
    printf("kind=%d scratch=%zu nonzero=%u\n", (int)kinds[k], need, nonzero);
}

    free(bytes);
    return 0;
}
```

캐시를 쓰든 안 쓰든 출력 픽셀은 완전히 같다. 특히 스트리밍 페이스에서 효과가 크다. 캐시된 음절을 다시 그릴 때는 파일 읽기가 전혀 일어나지 않기 때문이다. 다만 라틴 글리프처럼 조합하지 않는 셀은 이 캐시에 들어가지 않으므로 같은 줄을 다시 그려도 읽기가 발생할 수 있다. 음절 캐시는 선형 조회를 쓰는 라운드 로빈 방식이므로, 소형 타깃에는 수십 개 슬롯이 적당하고 수천 개로 늘리는 것은 적합하지 않다. `chain.faces`를 바꾸거나 페이스를 다시 열었다면 `svf_chain_cache`를 다시 호출해야 한다.

## 11. 메모리 예산

모든 메모리는 호출자가 직접 관리한다. 필요한 총량은 아래 항목을 모두 합산해 계산한다.

| 항목 | 크기 |
|---|---|
| `svf_face` | `sizeof(svf_face)`: `SVF_JMAP`이 켜진 64비트 호스트에서 96바이트(끄면 80바이트, MCU에서는 더 작음. 실제 크기는 ABI별로 `sizeof`로 확인) |
| `svf_chain`, `svf_target` | 각각 수십 바이트 |
| 스크래치 | `svf_chain_scratch_bytes(&chain)`: 셀 하나(`svf_cell_bytes`), 블록 캐시 없는 스트리밍 페이스는 두 배. 스케일링 시에는 **셀의 두 배 + 스케일된 셀**([9절](drawing-and-targets.ko.md#9-스케일링)) |
| 스트리밍 페이스 | 테이블용 `svf_stream_tables_size(...)`, 선택적 블록 캐시용 `slots * (block_size + 8)` |
| 음절 캐시 | `slots * (8 + 가장 큰 셀 바이트 수)` |
| 타깃 버퍼 | `rows * stride`(콜백 타깃은 0) |
| 매핑된 페이스 | 파일 자체, RAM 또는 플래시(플래시에 배치한 `const` 배열이나 PROGMEM 페이스는 RAM 사본 없음, [5절](getting-started.ko.md#5-페이스-내장하기)) |
| 스택 | 스케일러 자체 프레임: 기본 빠른 스케일러 기준 AVR 약 610바이트, Cortex-M0+ 약 680바이트 |

참고로 16x16 1 bpp 셀은 32바이트, 24x24 2 bpp 셀은 144바이트다.

## 12. 컴파일 타임 스위치: 세 가지 레시피

스위치는 **모든** 소스 파일에 동일하게 주는 `-D` 플래그다([2절](getting-started.ko.md#2-라이브러리를-빌드에-넣기)). 데스크톱 환경에서는 거의 지정할 일이 없다. 대표적인 구성 레시피 세 가지는 다음과 같다.

- **데스크톱, DOS, WASM, SDL, ScummVM급 애플리케이션: 스위치 없음.** 모든 기능이 기본으로 켜져 있다.
- **디스플레이 하나인 소형 MCU:** `-DSVF_NO_SCALE -DSVF_NO_STREAM -DSVF_TARGETS=<타깃 비트 하나> -DSVF_JSET_V2=0 -DSVF_LAYOUTS=SVF_LAYOUT_MCU_STRICT`를 지정하고, 이에 맞는 프로파일로 페이스를 준비한다(`tools/jamoset.py`의 `mcu-strict`. 배포된 페이스는 이미 이 레이아웃을 쓰며 `c/bench/mkface.py --profile mcu-strict`로 오프셋을 줄일 수 있다, [5절](getting-started.ko.md#5-페이스-내장하기)). Arduino Uno 포트가 바로 이 구성을 사용한다([c/ports/arduino/README.ko.md](../../c/ports/arduino/README.ko.md) 참고).
- **모든 CPU에서 최소 코드 크기:** `-DSVF_SMALL`을 정의하면 속도 최적화 경로(워드 병합, GRAY8 룩업 테이블, 빠른 스케일러, 니블 popcount 테이블)가 꺼진다. 픽셀 출력은 같고 실행 속도만 느려진다. **단, 지원하는 자모 블록 범위도 함께 바뀐다.** `SVF_JMAP`, `SVF_JMAP_LIST`, `SVF_JMAP_RECOG`, `SVF_JSET_BIG`의 *기본값*이 0으로 바뀌기 때문이다(기본 데스크톱·DOS·WASM 빌드에서는 1). 따라서 데스크톱·DOS·WASM에서도 `SVF_SMALL`로 빌드하면 버전 3(JMAP, LIST) 자모 블록과 BIG 확장 한도를 읽지 못한다. 이 기능이 필요한 페이스는 `SVF_FACE_JSET_BAD`가 켜진(`SVF_FACE_JMAP_UNREAD`는 `-DSVF_JMAP_RECOG=1`일 때만) **일반 페이스**로 열려 한글을 그리지 않는다. 필요하다면 `-DSVF_JMAP=1 -DSVF_JSET_BIG=1`을 함께 지정한다(`SVF_JMAP_LIST`는 `SVF_JMAP`을 따른다).

툴체인별 기본값이 정리된 전체 스위치 표는 [c/README.ko.md](../../c/README.ko.md)의 "컴파일 시점 스위치"에, 구성별 바이너리 크기는 `c/cross/SIZES.md`에 있다.

| 매크로 | 기본값과 효과 |
|---|---|
| `SVF_SMALL` | 기본 미정의. 정의하면 빠른 경로를 줄이고 JMAP·BIG 기본값을 비활성화한다. `=0`도 정의된 것으로 처리한다. |
| `SVF_JMAP` | 데스크톱·DOS·WASM에서 1, AVR·MCU·SMALL에서 0. 버전 3 매핑 리더 활성화 여부이며 `svf_face` 크기에 영향을 준다. |
| `SVF_JMAP_LIST` | `SVF_JMAP`을 따름. LIST 리더. `SVF_JMAP` 없이 1로 지정하면 컴파일 오류가 난다. |
| `SVF_JMAP_RECOG` | 데스크톱·DOS·WASM에서 1, MCU·SMALL에서 0. JMAP 리더가 없어도 JMAP을 인식하고 폴백 블록을 사용한다. |
| `SVF_JSET_BIG` | 데스크톱·DOS·WASM에서 1, MCU·SMALL에서 0. 클래스·벌(세트) 한도를 확장한다. |
| `SVF_JSET_V1`, `SVF_JSET_V2` | V1은 1, V2는 AVR에서 0이고 그 외 1. V1·V2·JMAP 중 하나 이상은 켜야 한다. CH582 포트는 V2를 명시적으로 끈다. |
| `SVF_JSET_TRUSTED` | 0. 1은 직접 검증해 내장한 페이스에만 사용하며, 테이블 내용 검증을 생략한다. |
| `SVF_JSET_POP4` | 보통 1, AVR·SMALL에서 0. V2 popcount 구현 방식을 선택한다. |
| `SVF_NO_STREAM`, `SVF_NO_SCALE` | 기본 미정의. 정의하면 해당 기능을 완전히 제거한다. |
| `SVF_LAYOUTS` | 기본은 모든 유효 레이아웃 허용. 예: `SVF_LAYOUT_MCU_STRICT`로 제한. |
| `SVF_TARGETS` | `0x3ff`. 타깃 비트의 OR 조합: GRAY8 `0x001`, MONO_PAGE `0x002`, MONO_ROW `0x004`, RGB565 `0x008`, CB `0x010`, INDEXED8 `0x020`, RGB555 `0x040`, XRGB8888 `0x080`, RGB888 `0x100`, GRAY `0x200`. |
| `SVF_RD8(p)` | 기본 일반 메모리 읽기. AVR PROGMEM에서는 `pgm_read_byte(p)`로 재정의한다. |
| `SVF_MERGE_WORDS`, `SVF_GRAY8_LUT1`, `SVF_SCALE_FAST`, `SVF_WORD_STORE` | CPU·SMALL 설정에 따른 최적화 스위치. 정확한 기본 조건은 [svf.h](../../c/include/svf.h) 참고. 픽셀 출력 의미는 동일하다. |

---

상위: [C 렌더러 가이드 목차](../c-renderer-guide.ko.md) · 이전: [페이스 선택, 텍스트 그리기, 타깃과 스케일링](drawing-and-targets.ko.md) · 다음: [플랫폼, 기존 텍스트 경로 통합, 테스트와 문제 해결](platforms-and-integration.ko.md)
