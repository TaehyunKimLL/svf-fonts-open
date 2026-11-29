[English](drawing-and-targets.md) | **한국어**

# 페이스 선택, 텍스트 그리기, 타깃과 스케일링

상위: [C 렌더러 가이드 목차](../c-renderer-guide.ko.md) · 이전: [시작하기: 빌드, 첫 프로그램, 페이스와 내장](getting-started.ko.md) · 다음: [한글 조합, 메모리 예산과 컴파일 스위치](hangul-and-memory.ko.md)

번호 참고 문헌(1–10)은 [참고 문헌](../c-renderer-guide.ko.md#참고-문헌--references)에 있다.

## 6. 타깃에 맞는 페이스 고르기

페이스가 장치에 들어갈지는 픽셀 크기가 아니라 파일 크기가 결정한다. 사용할 페이스의 크기를 직접 확인한다.

    python3 -I c/bench/mkface.py svf/dos/NEODG16A.SVF x.c --name x --profile mcu-strict && tail -2 x.c

마지막 줄의 `const uint32_t x_len = 15528u;`가 아래 표의 숫자, 즉 실제 링크되는 바이트 크기다. 아래 표의 배열 바이트는 `mcu-strict` 출력 기준이며, 스트리밍 테이블은 원본 파일과 기본 호스트 빌드 기준 측정값이다.

| 페이스 | 셀, 비트 | 한글 | 배열 바이트 | 셀 바이트 | 스트리밍 테이블 | Uno | CH582 | Pico | ESP32 |
|---|---|---|---:|---:|---:|---|---|---|---|
| `PAPLG16` | 18x18, 2 | 없음(ASCII, 글리프 149개) | 7,460 | 90 | 2,396 | 예 | 예 | 예 | 예 |
| `NEODG16G` | 16x16, 1 | 자모(11,172자 전부 조합) | 10,124 | 32 | 5,129 | 예 | 예 | 예 | 예 |
| `NEODG16A` | 16x16, 1 | 자모 | 15,528 | 32 | 8,153 | 예 | 예 | 예 | 예 |
| `NEODG16C` | 16x16, 1 | 자모 | 19,088 | 32 | 9,721 | 아니오 | 예 | 예 | 예 |
| `NDGPR16`(`svf/jamo-extra`) | 16x16, 1 | 자모 | 25,532 | 32 | 15,519 | 아니오 | 예 | 예 | 예 |
| `NEODG32` | 36x36, 1 | 자모 | 30,616 | 180 | 8,153 | 아니오 | 예 | 예 | 예 |
| `SGDAY16`(`svf/jamo-extra`) | 16x16, 1 | 자모 | 38,204 | 32 | 23,117 | 아니오 | 예 | 예 | 예 |
| `NSQRR16`(`svf/jamo-extra`) | 16x16, 1 | 자모 | 53,204 | 32 | 30,365 | 아니오 | 예 | 예 | 예 |
| `PAPLG18` | 18x18, 2 | 자모 | 67,200 | 90 | 29,341 | 아니오 | 예 | 예 | 예 |
| `NEODG16` | 16x16, 1 | 완성형(글리프 2,905개) | 127,908 | 32 | 46,492 | 아니오 | 예 | 예 | 예 |
| `NGOTB15` | 16x16, 2 | 완성형(글리프 2,446개) | 178,352 | 64 | 39,148 | 아니오 | 예 | 예 | 예 |
| `GBATB47` | 46x54, 2 | 완성형(글리프 2,446개) | 1,162,764 | 648 | 39,148 | 아니오 | 아니오 | 예 | 더 큰 파티션 필요 |

- **한글.** 표의 자모 세트 페이스는 조각을 조합해 글자를 만들며, 지원 음절 범위는 조합 블록 구성에 따라 달라진다([10절](hangul-and-memory.ko.md#10-한글-자모-페이스와-음절-조합)). 반면 완성형 페이스는 지원하는 음절마다 글리프를 따로 저장한다. 배열 크기 기준으로 `NEODG16`은 `NEODG16A`의 약 8.24배다. 소형 장치에는 필요한 음절을 지원하는 자모 페이스가 유리하다.
- **Uno.** ATmega328P의 SRAM은 2 KiB다.[3] 표의 가능 여부는 플래시에 내장하는 구성을 전제로 한다. 최종 코드, 페이스, 전역 데이터, 스택 크기를 함께 확인하며, AVR 플래시 읽기와 빌드 스위치는 [13.1절](platforms-and-integration.ko.md#131-arduino-uno와-그-밖의-arduino-코어)을 따른다.
- **CH582.** 포트의 `link.ld`는 플래시 448 KiB와 RAM 32 KiB를 배정한다. 페이스뿐 아니라 코드와 플래시에서 RAM으로 복사되는 데이터도 함께 계산해야 한다.
- **Pico.** Pico 보드는 플래시 2 MiB, Pico 2는 4 MiB를 제공한다.[6] 표의 페이스는 모두 용량 안에 들어가지만 최종 바이너리 전체 크기를 확인해야 한다.
- **ESP32.** 앱에 내장할 수 있는 크기는 선택한 파티션 표에 달려 있다. 위 표는 1 MiB 앱 파티션 기준이며 `GBATB47`은 페이스만으로 이를 넘는다. 더 큰 앱 파티션이나 별도 데이터 파티션을 사용한다([13.4절](platforms-and-integration.ko.md#134-esp32esp-idf)).[5]
- **스트리밍**(SD, SPIFFS, 디스크 파일)에는 테이블용 RAM(위 표의 원본 파일 기준)과 선택적 블록 캐시가 필요하다. Uno에서는 스트리밍을 쓸 수 없다(`NEODG16G`만 해도 테이블이 5,129바이트이고, Uno 빌드에는 리더가 빠진다).
- 그리기에 필요한 **RAM**은 적다. 스케일링하지 않는 매핑 페이스는 셀 하나 크기(`셀 바이트`, [11절](hangul-and-memory.ko.md#11-메모리-예산))의 스크래치와 프레임버퍼만 있으면 된다. 스케일링하거나 블록 캐시 없이 스트리밍하면 스크래치가 더 필요하다(9절, [11절](hangul-and-memory.ko.md#11-메모리-예산)).

## 7. 텍스트 한 줄: 체인, 메트릭, 측정

### 7.1 폴백 체인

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
    if (argc < 2 || argc > 3) return 2;
    size_t len;
    uint8_t *bytes = slurp(argv[1], &len);
    svf_face face, latin_face, hangul_face;
    if (!bytes || svf_open_mapped(&face, bytes, len) != SVF_OK) return 1;
    hangul_face = face;
    size_t latin_len;
    uint8_t *latin_bytes = slurp(argc == 3 ? argv[2] : argv[1], &latin_len);
    if (!latin_bytes || svf_open_mapped(&latin_face, latin_bytes, latin_len) != SVF_OK) {
        free(latin_bytes); free(bytes); return 1;
    }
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

svf_face *faces[2] = { &latin_face, &hangul_face };
svf_chain chain = {0};
chain.faces = faces;
chain.count = 2;
chain.missing_advance = 8;      /* pixels to advance for a code point no face has (nothing is drawn) */
svf_target target;
svf_extent extent;
const char *text = "SVF 한글";
if (svf_target_init(&target, SVF_T_GRAY8, pix, sizeof pix, 64, 24, 64) != SVF_OK ||
    svf_measure_utf8(&chain, text, strlen(text), &extent) != SVF_OK ||
    svf_draw_utf8(&chain, text, strlen(text), 0, 20, &target, scratch, scratch_len) != SVF_OK)
    return 1;
printf("faces=%u width=%d scratch=%zu\n", (unsigned)chain.count, extent.width,
       svf_chain_scratch_bytes(&chain));
    free(latin_bytes); free(bytes);
    return 0;
}
```

각 코드 포인트는 `svf_has`가 참인 첫 번째 페이스가 그린다. 따라서 체인 순서가 중요하다. 숫자나 구두점처럼 여러 페이스에 공통으로 들어 있는 문자에 원하는 스타일을 쓰려면 그 페이스를 앞쪽에 배치한다. `chain.faces`가 `NULL`이거나 `count`가 0이거나 항목 중 하나라도 `NULL`이면 체인은 "페이스 없음" 상태가 된다. 이 체인으로 호출하면 아무것도 그리지 않고 `SVF_E_ARG`를 반환한다.

완전한 체인 예제는 `./chain svf/dos/NEODG16A.SVF svf/dos/PAPLG16.SVF`로 실행한다. 두 번째 인자를 생략하면 같은 파일을 두 번 열어 호출 흐름만 확인한다.

### 7.2 결합 부호, 전진 폭, 잘못된 UTF-8

- 전진 폭(advance)은 페이스의 메트릭 테이블에서 가져온다(가변 폭). 메트릭 테이블이 없는 페이스는 셀 폭만큼 전진한다. 조합된 한글 음절은 자모 블록의 음절 전진 폭(없으면 셀 폭)만큼 전진한다.
- 지원하는 결합 부호는 펜을 전진시키지 않는다. 현재 펜 위치에 그리되, 페이스 플래그 비트 2가 켜져 있고 `bearing_x < 0`이면 `min(-bearing_x, cell_w)`만큼 왼쪽으로 옮긴다. 기본 결합 부호 범위는 U+0300..U+036F이며, 다른 범위를 쓰려면 `chain.is_mark` 콜백을 지정한다. 어떤 페이스에도 없는 코드 포인트는 결합 부호라도 `missing_advance`만큼 전진한다.
- 잘못된 UTF-8 입력이 들어와도 크래시하지 않으며 `len` 바깥을 읽지 않는다. 잘못된 바이트 구간마다 체인의 어떤 페이스에 U+FFFD가 있으면 그 글리프를 그리고, 없으면 전진 없이 건너뛴다. NUL 문자도 일반 코드 포인트로 취급한다(C 문자열 끝으로 보지 않고 정확히 `len`바이트를 처리한다).

### 7.3 그리기 전에 측정하기

`svf_measure_utf8(&chain, s, len, &e)`는 실제 그리기와 똑같은 레이아웃 규칙으로 `e.width`, `e.ascent`, `e.descent`를 계산한다. 글리프 픽셀을 읽지 않으므로 비용이 적고 스트리밍 페이스에서도 I/O가 발생하지 않는다. 가운데·오른쪽 정렬, 단어 줄바꿈, 출력 버퍼 크기 산정에 활용한다.

주의할 점은 `e.width`가 잉크의 끝이 아니라 **펜이 이동한 총 거리**라는 것이다. 마지막 셀이 그 너머로 최대 셀 폭만큼 더 뻗을 수 있으므로 버퍼 크기를 잡을 때는 `svf_cell_w(face)`를 더한다([3절](getting-started.ko.md#3-완전한-첫-번째-프로그램)). 단어 분리와 줄바꿈은 호출자의 몫이다. 라이브러리는 한 번에 한 줄만 그리며 줄바꿈을 처리하지 않는다.

<a id="8-타깃-픽셀이-가는-곳"></a>

## 8. 타깃: 픽셀 출력 버퍼와 콜백

타깃은 각 픽셀의 커버리지를 원하는 출력 포맷으로 변환해 기록한다. 타깃 유형은 `svf_target_init`로 지정한다.

    svf_err svf_target_init(svf_target *t, svf_target_kind kind, uint8_t *buf, size_t buf_len,
                            int16_t w, int16_t h, uint16_t stride);

| 출력 대상 | 타깃 유형 | 비고 |
|---|---|---|
| 32비트 프레임버퍼 또는 SDL 서피스(메모리 순서 B, G, R, X. 리틀 엔디언에서는 32비트 값 `0x00RRGGBB`) | `SVF_T_XRGB8888` | `t.fg888`, `t.bg888`을 `0x00RRGGBB`로 설정 |
| 24비트 | `SVF_T_RGB888` | 같은 필드 사용 |
| 16비트 컬러 LCD | `SVF_T_RGB565` / `SVF_T_RGB555` | `t.fg565`, `t.bg565`. 상위 바이트 우선이면 `t.flags`에 `SVF_TF_RGB16_BIGENDIAN` 설정(옛 이름 `SVF_TF_565_BIGENDIAN`과 같은 비트) |
| 팔레트 모드(VGA 모드 13h, VBE 8 bpp, SDL CLUT8) | `SVF_T_INDEXED8` | `t.index_base`, `t.index_levels`로 사용할 팔레트 구간 지정 |
| SSD1306 페이지 | `SVF_T_MONO_PAGE` | `buf[(y >> 3) * stride + x]`의 비트 `y & 7` |
| 1 bpp 비트맵 행 | `SVF_T_MONO_ROW` | MSB 우선 |
| 1/2/4/8비트 그레이스케일 | `SVF_T_GRAY` | `t.gray_bits`. MSB 우선, 또는 `SVF_TF_GRAY_LSB_FIRST` |
| 픽셀당 커버리지 1바이트 | `SVF_T_GRAY8` | 직접 합성할 때 쓰는 마스크 |
| **그 밖의 모든 포맷** | `SVF_T_COVERAGE_CB` | 콜백이 `(x, y, coverage)`를 받음 |

타깃 유형별 기존 픽셀 처리 규칙은 `svf.h`의 `svf_target` 주석에 정확히 정의되어 있다. 핵심을 요약하면 다음과 같다.

- 컬러 타깃(`RGB565`, `RGB555`, `XRGB8888`, `RGB888`)은 **기존 픽셀을 읽지 않는다.** `bg`와 `fg`를 커버리지 비율로 섞어 덮어쓰므로 `bg`에는 실제 배경색을 넣어야 한다. 단색 배경 위에서만 컬러 타깃을 쓰고, 기존 화면 내용 위에 블렌딩해야 하면 콜백 타깃을 사용한다.
- `GRAY8`, `INDEXED8`, `GRAY`는 기존 값과 새 값 중 최댓값을 유지한다. `INDEXED8`에서는 기존 인덱스가 잉크 인덱스보다 낮아야 글자가 보이므로, 배경 인덱스를 잉크용 팔레트 구간(`index_base + 1 .. index_base + index_levels`)보다 작은 값으로 둔다.
- `MONO_*`는 커버리지가 `t.mono_threshold`(기본값 128) 이상일 때 비트를 1로 켜며, 기존 비트를 0으로 지우지 않는다.
- 클리핑 영역(`t.clip_x0..clip_y1`, 끝점 미포함 `[x0, x1)`, 기본값은 타깃 전체) 안쪽 픽셀만 기록한다. 이웃 픽셀의 바이트(같은 바이트를 공유하는 픽셀의 비트 포함)나 행 패딩은 건드리지 않는다.

2 bpp 단계가 타깃 유형마다 어떤 색으로 변환되는지(블렌딩 식, 반올림, 단계별 단색 임계값)와 디스플레이별 bpp 선택 기준은 그림과 함께 [안티앨리어싱](../anti-aliasing.ko.md#23-단계가-색이-되는-과정)에 정리되어 있다.

<a id="81-32비트-서피스-위의-컬러-텍스트"></a>
### 8.1 32비트 서피스에 컬러 텍스트 그리기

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

svf_target t;
if (svf_target_init(&t, SVF_T_XRGB8888, surface_pixels, (size_t)pitch * height,
                    (int16_t)width, (int16_t)height, (uint16_t)pitch) != SVF_OK) return 1;
t.fg888 = 0x00FFC000;      /* amber text */
t.bg888 = 0x00000020;      /* the background colour the caller knows */
for (size_t i = 0; i < sizeof pix; i += 4) {
    pix[i] = 0x20; pix[i + 1] = 0; pix[i + 2] = 0; pix[i + 3] = 0;
}
if (svf_draw_utf8(&chain, "SVF 한글", strlen("SVF 한글"), 0, 20,
                  &t, scratch, scratch_len) != SVF_OK) return 1;
printf("status=%u scratch=%zu\n", (unsigned)svf_status(&face), svf_chain_scratch_bytes(&chain));
    free(bytes);
    return 0;
}
```

`stride`는 바이트 단위 `uint16_t`이므로 32비트 타깃의 최대 폭은 16,383픽셀이다. 픽셀의 **메모리 바이트 순서는 모든 호스트에서 B, G, R, X**다.
네이티브 32비트 정수로 읽었을 때 `0x00RRGGBB`가 되는 것은 리틀 엔디언 호스트에서뿐이며, 코어는 빅 엔디언 호스트에서도 동일한 네 바이트 순서로 기록한다.

### 8.2 콜백 타깃: 만능 어댑터

픽셀 포맷이 기본 지원 목록에 없거나, 기존 화면 내용 위에 알파 블렌딩하고 싶거나, 다른 라이브러리의 서피스에 직접 그려야 할 때 콜백 타깃을 사용한다.
라이브러리는 별도 버퍼 없이, 클리핑 영역 안에서 커버리지가 0보다 큰 픽셀마다 셀별·행 단위로 `plot(ctx, x, y, coverage)`를 한 번씩 호출한다. 아래 예제는 32비트 서피스의 기존 픽셀 위에 흰색 텍스트를 블렌딩한다(B, G, R, X 메모리 순서로 바이트 단위로 읽고 쓴다).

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

typedef struct { uint8_t *pix; int pitch; uint32_t fg; } Surf;      /* your surface */

static void plot(void *ctx, int16_t x, int16_t y, uint8_t cov)
{
	Surf *s = ctx;
	uint8_t *px = s->pix + (size_t)y * s->pitch + 4 * (size_t)x;
	for (int c = 0; c < 3; ++c) {                              /* B, G, R */
		uint32_t b = px[c], f = (s->fg >> (8 * c)) & 255;
		px[c] = (uint8_t)((b * (255 - cov) + f * cov + 127) / 255);
	}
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

Surf s = { pix, 64 * 4, 0x00FFFFFF };
svf_target t;
if (svf_target_init(&t, SVF_T_COVERAGE_CB, NULL, 0, 64, 24, 0) != SVF_OK) return 1;
t.plot = plot;
t.ctx = &s;
if (svf_draw_utf8(&chain, "가A", strlen("가A"), 2, 16, &t, scratch, scratch_len) != SVF_OK) return 1;
printf("status=%u scratch=%zu\n", (unsigned)svf_status(&face), svf_chain_scratch_bytes(&chain));
    free(bytes);
    return 0;
}
```

`plot`은 그리기 전에 반드시 설정해야 하며, 비어 있으면 `SVF_E_ARG`를 반환한다. 결합 부호가 기본 글자 위에 얹혀 두 셀이 같은 픽셀에서 겹치면 콜백이 셀마다 한 번씩 호출되므로 블렌딩 콜백은 둘을 모두 합성하며, 이것이 의도된 동작이다.

## 9. 스케일링

배율은 `chain.scale_num`과 `chain.scale_den`으로 지정한다(각각 1..16, 둘 다 0이면 1/1). 정수 배율(`2/1`, `3/1`)은 원본 픽셀 하나를 N x N 블록으로 확대하므로 비트맵 가장자리가 선명하게 유지된다. 그 밖의 비율은 영역 평균으로 8비트 커버리지를 계산하므로, 1 bpp 페이스를 `3/2`로 확대하면 가장자리에 회색 픽셀이 생긴다(이때는 컬러나 그레이스케일 타깃을 쓴다. 단색 타깃에서는 임계값이 결정한다). 길이는 대칭 반올림(0.5 올림)으로 스케일되므로 `svf_measure_utf8`의 측정 결과와 실제 그려진 크기가 일치한다. `x`, `y_baseline`, 클리핑 영역은 항상 출력 픽셀 단위다.

스케일링을 켜면 스크래치 크기가 커진다. 체인에서 가장 큰 페이스를 기준으로 **저장된 셀 크기의 두 배에 스케일된 셀 크기를 더한 만큼**이 필요하다.

    scratch = 2 * svf_cell_bytes(face) + ceil(cell_w * num / den) * ceil(cell_h * num / den)

스케일된 셀은 8비트 커버리지(픽셀당 1바이트)로 저장한다. 이 공식은 매핑 페이스와 스트리밍 페이스, 그리고 블록 캐시 유무와 관계없이 동일하다(1/1에서는 셀 하나, 캐시 없는 스트리밍 페이스는 셀 둘). `svf_chain_scratch_bytes`가 이 값을 계산하므로 배율을 바꾼 뒤에는 반드시 다시 호출한다. 16x16 1 bpp `NEODG16A`(셀 32바이트)의 측정값은 `3/2`가 `2 x 32 + 24 x 24 = 640`바이트, `2/1`이 `2 x 32 + 32 x 32 = 1,088`바이트, `1/2`이 `2 x 32 + 8 x 8 = 128`바이트다.

소형 MCU 빌드에서는 `-DSVF_NO_SCALE`로 스케일링 코드를 완전히 제거할 수 있다(이때 `n/n` 이외의 비율은 `SVF_E_ARG`를 반환한다). 기본 빠른 스케일러의 스택 프레임은 약 610~680바이트이므로 2 KB RAM 칩에서 쓰기 전에 `svf.h`의 "Scaling" 주석을 확인한다.

---

상위: [C 렌더러 가이드 목차](../c-renderer-guide.ko.md) · 이전: [시작하기: 빌드, 첫 프로그램, 페이스와 내장](getting-started.ko.md) · 다음: [한글 조합, 메모리 예산과 컴파일 스위치](hangul-and-memory.ko.md)
