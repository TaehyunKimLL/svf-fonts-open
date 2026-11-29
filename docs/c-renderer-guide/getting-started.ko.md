[English](getting-started.md) | **한국어**

# 시작하기: 빌드, 첫 프로그램, 페이스와 내장

상위: [C 렌더러 가이드 목차](../c-renderer-guide.ko.md) · 다음: [페이스 선택, 텍스트 그리기, 타깃과 스케일링](drawing-and-targets.ko.md)

번호 참고 문헌(1–10)은 [참고 문헌](../c-renderer-guide.ko.md#참고-문헌--references)에 있다.

## 2. 라이브러리를 빌드에 넣기

라이브러리는 소스 파일 다섯 개, 비공개 헤더 하나, 공개 헤더 하나로 구성되며 외부 의존성이 없다.

    c/include/svf.h
    c/src/svf_face.c  svf_jamo.c  svf_stream.c  svf_draw.c  svf_scale.c   (+ svf_internal.h)

빌드에 넣는 방법은 세 가지다.

1. **소스를 프로그램에 직접 컴파일한다.** 빌드에 `c/src/*.c`를 추가하고 `-I c/include`를 지정한다. 이 문서의 예제도 이 방식을 따른다.

       gcc -std=c99 -I c/include my_app.c c/src/*.c -o my_app

2. **제공된 Makefile로 정적 라이브러리를 빌드한다.** `make -C c`를 실행하면 `c/build`에 `libsvf.a`와 `svfdump` 도구가 생성된다. 출력 경로는 `O=DIR`로 바꿀 수 있다.
3. **벤더링하거나 서브모듈로 추가한다.** 라이브러리 코드는 MIT 라이선스이며, `svf/` 아래의 페이스는 OFL이다([NOTICE.ko.md](../../NOTICE.ko.md) 참고). ScummVM 같은 프로젝트는 저장소를 git 서브모듈로 추가한 뒤 자체 빌드 시스템으로 소스를 컴파일할 수 있다.

**가장 중요한 규칙이 하나 있다. `svf.h`를 include하는 모든 소스 파일과 라이브러리 소스는 반드시 같은 `-D` 스위치로 컴파일해야 한다.**
`SVF_JMAP`은 `svf_face` 구조체 크기를 바꾸므로, 스위치가 다른 오브젝트를 섞어 링크하면 메모리가 손상된다. 스위치는 프로젝트 공통 플래그 변수나 강제 include 헤더 한곳에 모아 관리한다.

데스크톱(`__unix__`, `_WIN32`, `__APPLE__`을 정의하는 컴파일러), DOS(`__DJGPP__`), WASM(`__EMSCRIPTEN__`) 빌드에서는 스위치를 따로 줄 필요가 없다. 기본적으로 모든 타깃 유형, 스트리밍, 스케일링, 모든 자모 블록 버전이 켜져 있으므로, 특정 기능을 *뺄* 때만 스위치를 지정한다. **그 밖의 타깃에는 소형 장치용 기본값이 적용된다.** MCU, 베어메탈, 또는 위 매크로를 하나도 정의하지 않는 컴파일러에서는 버전 3(JMAP, LIST) 자모 블록과 BIG 확장 한도가 꺼진다. 따라서 이 기능이 필요한 페이스는 조합 기능 없는 일반 페이스로 열린다. 필요한 기능은 `-DSVF_JMAP=1`처럼 명시적으로 켜야 하며([12절](hangul-and-memory.ko.md#12-컴파일-타임-스위치-세-가지-레시피)), 데스크톱에서도 `-DSVF_SMALL`을 주면 같은 효과가 적용된다([12절](hangul-and-memory.ko.md#12-컴파일-타임-스위치-세-가지-레시피)).

### 2.1 CMake와 Makefile에서 설정하기

CMake에서는 라이브러리 타깃의 컴파일 정의를 `PUBLIC`으로 전파해야 앱과 라이브러리의 구조체 크기가 일치한다.
`SVF_ROOT`에는 SVF 소스 디렉터리의 절대 경로를 지정한다. 아래 예제는 라이브러리만 단독으로 빌드한다.

```cmake
cmake_minimum_required(VERSION 3.16)
project(svf_embed C)
set(SVF_ROOT "" CACHE PATH "SVF source directory")
file(GLOB SVF_SOURCES CONFIGURE_DEPENDS "${SVF_ROOT}/c/src/*.c")
add_library(svf STATIC ${SVF_SOURCES})
target_include_directories(svf PUBLIC "${SVF_ROOT}/c/include")
target_compile_features(svf PUBLIC c_std_99)
target_compile_definitions(svf PUBLIC SVF_JMAP=1 SVF_JMAP_LIST=1)
```

```sh
cmake -S /path/to/project -B /tmp/svf-cmake -DSVF_ROOT="$PWD"
cmake --build /tmp/svf-cmake
make -C c O=/tmp/svf-make lib CFLAGS='-O2 -DSVF_JMAP=1 -DSVF_JMAP_LIST=1'
```

자체 Makefile에서는 앱과 다섯 개 C 소스에 동일한 `CPPFLAGS`를 적용한다. 제공된 `c/Makefile`은 `CFLAGS`로 정의를 받는다. Arduino는 포트 빌드 스크립트나 전역 extra flags에, ESP-IDF는 `${COMPONENT_LIB}`에 정의를 둔다. Pico SDK에서는 SDK 초기화와 별개로 앱 타깃의 `target_compile_definitions`를 사용하며 `CMAKE_C_FLAGS`는 덮어쓰지 않는다. 각 포트의 정확한 명령은 [13절](platforms-and-integration.ko.md#13-플랫폼)을 따른다.

## 3. 완전한 첫 번째 프로그램

아래 프로그램은 페이스 파일을 열어 한글과 라틴 문자가 섞인 한 줄을 8비트 버퍼에 그린 뒤 텍스트로 출력한다. `ex1.c`로 저장한다.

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
	if (argc < 2) { fprintf(stderr, "usage: ex1 FACE [TEXT]\n"); return 2; }
	size_t len;
	uint8_t *bytes = slurp(argv[1], &len);
	svf_face face;
	svf_err err = bytes ? svf_open_mapped(&face, bytes, len) : SVF_E_IO;
	if (err != SVF_OK) { fprintf(stderr, "open failed: %d\n", (int)err); return 1; }

	svf_face *faces[1] = { &face };
	svf_chain chain = {0};            /* zeroed: scale 1/1, default marks, no cache */
	chain.faces = faces;
	chain.count = 1;

	const char *text = argc > 2 ? argv[2] : "SVF 안녕";
	svf_extent e;
	if (svf_measure_utf8(&chain, text, strlen(text), &e) != SVF_OK) return 1;
	/* e.width is the pen's travel, not the ink: the last cell can reach past it, so leave a cell's width of room */
	int w = e.width + svf_cell_w(&face) + 2, h = e.ascent + e.descent + 2;
	if (w <= 0 || w > 32767 || h <= 0 || h > 32767) return 1;
	uint8_t *pix = calloc((size_t)w * h, 1);
	size_t need = svf_chain_scratch_bytes(&chain);
	uint8_t *scratch = malloc(need);

	if (!pix || !scratch) { free(scratch); free(pix); free(bytes); return 1; }
	svf_target t;
	if (svf_target_init(&t, SVF_T_GRAY8, pix, (size_t)w * h, (int16_t)w, (int16_t)h, (uint16_t)w) != SVF_OK) return 1;
	err = svf_draw_utf8(&chain, text, strlen(text), 1, (int16_t)(1 + e.ascent), &t, scratch, need);
	/* Check every error; streamed glyphs can also fail record validation. */

	for (int y = 0; y < h; y++) {
		for (int x = 0; x < w; x++) putchar(pix[y * w + x] > 127 ? '#' : pix[y * w + x] ? '+' : '.');
		putchar('\n');
	}
	free(scratch); free(pix); free(bytes);
	return err == SVF_OK ? 0 : 1;
}
```

저장소에 포함된 페이스로 빌드하고 실행한다.

    gcc -std=c99 -Wall -Wextra -I c/include ex1.c c/src/*.c -o ex1
    ./ex1 svf/dos/NEODG16A.SVF

실행 결과다. 16x16 자모 세트 페이스이므로 한글은 그릴 때 자모 조각을 조합해 만든다.

    ..................................................................................
    ..................................................................................
    ....................................####....##....##.........##...................
    ..#####..##...##..######...........##..##...##....##.........##...................
    .##...##.##...##.##...............##....##..##....##......#####...................
    .##......##...##.##...............##....##..#####.##.........##...................
    .##......##...##.##...............##....##..##....##......#####...................
    ..#####..##...##.######............##..##...##....##.........##...................
    ......##.##...##.##.................####....##.....#######...##...................
    ......##.##...##.##...............................................................
    ......##.##...##.##................##................########.....................
    .##...##..##.##..##................##..............###......###...................
    ..#####....###...##................##..............##........##...................
    ...................................##..............###......###...................
    ....................................##########.......########.....................
    ..................................................................................
    ..................................................................................
    ..................................................................................

코드의 핵심 동작을 단계별로 살펴본다.

- `svf_open_mapped`는 헤더·테이블·레코드 범위를 모두 검증한다. 기본 검증 설정으로 열린 페이스는 안전하게 그릴 수 있으며, 파일이 거부되면 반환값으로 이유(`SVF_E_MAGIC`, `SVF_E_VERSION` 등)를 알려 준다.
- `svf_measure_utf8`는 글리프를 읽지 않고 줄의 치수(`svf_extent`)를 계산한다. `e.width`는 실제 잉크 폭이 아니라 **펜이 이동한 총 거리**(각 글리프의 전진 폭 합)다. `e.ascent`와 `e.descent`는 잉크가 있는 행만이 아니라 셀 전체가 기준선 위아래로 차지하는 행 수다. 이 예제에서는 64 x (12 + 4)이며, `dy`가 있는 글리프는 수직 이동량도 반영한다. `e.width`는 최대 32,767에서 포화되므로 긴 줄은 나누어 처리한다.
- 버퍼 폭을 `e.width + 2`가 아니라 `e.width + svf_cell_w(&face) + 2`로 잡은 이유도 여기에 있다. 글리프 잉크가 전진 폭 너머로 나갈 수 있어(측정 기준 PAPLG16의 `f`는 3픽셀 더 나간다) 마지막 셀에 최대 셀 폭만큼 더 필요하고, 줄 맨 앞의 결합 부호는 `x`보다 왼쪽에서 시작할 수 있다. 라이브러리가 타깃 영역에 맞춰 클리핑하므로 버퍼가 작아도 메모리는 손상되지 않고 바깥쪽 잉크만 잘린다.
- `svf_draw_utf8`에 넘기는 기준선 행은 `1 + e.ascent`다. 측정된 어센트에 위쪽 여백 1픽셀을 더한 값이다.
- 타깃 버퍼에는 `rows * stride` 이상의 `buf_len`이 필요하다. `svf_target_init`는 버퍼가 부족하거나, 요청한 타깃 유형이 빌드에 빠져 있거나, stride가 너무 작으면 `SVF_E_ARG`를 반환한다.

## 4. 페이스: 매핑 방식과 스트리밍 방식

페이스를 여는 방식은 두 가지다. 일단 페이스를 열고 나면 이후의 모든 API 호출은 동일하다.

<a id="41-매핑-방식-파일-전체가-주소-지정-가능하다"></a>
### 4.1 매핑 방식: 파일 전체를 메모리에 올려 두고 읽기

    svf_err svf_open_mapped(svf_face *f, const uint8_t *data, size_t len);

페이스가 RAM, 플래시(`const` 배열), PROGMEM에 있을 때 사용한다. 라이브러리는 `data`를 복사하지 않고 **직접** 읽는다. 페이스를 사용하는 동안 그 바이트가 유효하고 변하지 않도록 유지해야 한다(그릴 때는 글리프 레코드를 다시 검증하지 않는다). AVR에서는 모든 페이스 읽기가 `pgm_read_byte`를 거치도록 `-include avr/pgmspace.h '-DSVF_RD8(p)=pgm_read_byte(p)'`를 주고 빌드한다.

데스크톱에서는 3절처럼 파일을 힙 버퍼로 `fread`하거나 `mmap`으로 매핑해 쓴다. 페이스를 쓰는 동안 버퍼를 해제하지 않는다.

<a id="42-스트리밍-방식-파일이-디스크-sd-카드-또는-네트워크에-남는다"></a>
### 4.2 스트리밍 방식: 파일을 디스크·SD 카드·네트워크에 둔 채 읽기

    size_t svf_stream_tables_size(svf_read_fn rd, void *ctx, uint32_t file_len, svf_err *err);
    svf_err svf_open_stream(svf_face *f, svf_read_fn rd, void *ctx, uint32_t file_len,
                            uint8_t *tables, size_t tables_len,
                            uint8_t *cache, size_t cache_len, uint16_t block_size);

읽기 콜백, 파일의 테이블(헤더·코드 포인트 테이블·메트릭·자모 블록·글리프 오프셋 테이블)을 담을 버퍼, 그리고 선택적으로 블록 캐시를 넘긴다. 글리프 픽셀 행은 실제로 그릴 때 읽는다. DOS 포트가 이 방식을 사용하므로 1 MiB 페이스라도 1 MiB의 RAM이 필요하지 않다.

```c
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <limits.h>
#include "svf.h"

static long rd(void *ctx, uint32_t off, uint8_t *dst, uint32_t len)
{
#if LONG_MAX < UINT32_MAX
    if (off > (uint32_t)LONG_MAX) return -1;
#endif
    return fseek((FILE *)ctx, (long)off, SEEK_SET) == 0
        ? (long)fread(dst, 1, len, (FILE *)ctx) : -1;
}

int main(int argc, char **argv)
{
    FILE *fp;
    long length;
    svf_face face;
    svf_err err;
    uint8_t *tables = NULL, *scratch = NULL;
    uint8_t cache[2 * (1024 + 8)], pixels[128 * 32] = {0};
    svf_face *faces[] = {&face};
    svf_chain chain = {0};
    svf_target target;
    int rc = 1;
    if (argc != 2) { fprintf(stderr, "usage: stream FACE\n"); return 2; }
    fp = fopen(argv[1], "rb");
    if (!fp) return 1;
    if (fseek(fp, 0, SEEK_END) || (length = ftell(fp)) <= 0 ||
        (uint64_t)length > UINT32_MAX) goto done;
    size_t need = svf_stream_tables_size(rd, fp, (uint32_t)length, &err);
    if (err != SVF_OK || !need || !(tables = malloc(need))) goto done;
    err = svf_open_stream(&face, rd, fp, (uint32_t)length, tables, need,
                          cache, sizeof cache, 1024);
    if (err != SVF_OK) goto done;
    chain.faces = faces; chain.count = 1;
    size_t scratch_len = svf_chain_scratch_bytes(&chain);
    scratch = malloc(scratch_len);
    if (!scratch) goto done;
    err = svf_target_init(&target, SVF_T_GRAY8, pixels, sizeof pixels, 128, 32, 128);
    if (err != SVF_OK) goto done;
    err = svf_draw_utf8(&chain, "SVF 한글", strlen("SVF 한글"), 0, 20,
                        &target, scratch, scratch_len);
    size_t ink = 0;
    for (size_t i = 0; i < sizeof pixels; ++i) ink += pixels[i] != 0;
    printf("status=%u tables=%zu scratch=%zu reads=%lu ink=%zu draw=%d\n",
           (unsigned)svf_status(&face), need, scratch_len,
           (unsigned long)svf_stream_reads(&face), ink, (int)err);
    rc = err != SVF_OK;
done:
    free(scratch); free(tables); fclose(fp);
    return rc;
}
```

스트리밍 사용 시 알아 둘 규칙은 다음과 같다.

- `svf_stream_tables_size`는 `tables` 버퍼에 필요한 바이트 수를 반환한다. 이 크기는 페이스 구성과 빌드에 포함된 리더에 따라 달라진다. 측정값 기준으로 자모 페이스 `NEODG16A.SVF`는 8,153바이트, 완성형 `NEODG16.SVF`는 46,492바이트다.
- 블록 캐시는 선택 사항이며 `cache_len`에 0을 넘기면 사용하지 않는다. 캐시를 주면 라이브러리는 `block_size`바이트(64~4096 사이의 2의 거듭제곱) 단위로 읽고 최근 사용한 블록을 유지한다. 슬롯 하나는 `block_size + 8`바이트이며 최소 두 슬롯이 필요하다. `cache_len`에는 `sizeof cache`를 넘긴다.
- 페이스는 호출자의 `tables`, `cache`, `rd`, `ctx` 포인터를 참조하므로 사용이 끝날 때까지 해제하지 않는다. 또한 같은 스트리밍 페이스를 여러 스레드에서 동시에 그려서는 안 된다.
- 읽기에 실패하거나 요청 길이보다 적게 읽히면 실패는 그리던 글리프에만 영향을 주며, 줄을 끝까지 그린 뒤 `SVF_E_IO`가 반환된다. 잘못된 레코드를 읽으면 `SVF_E_RANGE`가 반환될 수도 있다. `svf_stream_reads(&face)`는 콜백 호출 횟수를 세므로 캐시 크기를 조정할 때 유용하다.
- 블록 캐시 **없이** 스트리밍 페이스의 음절을 조합하려면 `2 * svf_cell_bytes`의 스크래치가 필요하다(뒤쪽 절반에 읽고 있는 조각을 담는다). `svf_chain_scratch_bytes`가 이를 자동으로 반영한다.
- `-DSVF_NO_STREAM`으로 빌드하면 스트리밍 함수의 선언과 정의가 모두 빠진다. 이 상태에서 호출하면 엄격한 경고 설정에서 컴파일 오류가 나거나 링크에 실패한다.

외부 SPI 플래시도 같은 스트리밍 인터페이스로 연결한다. `ctx`에 장치 상태를 두고 `rd` 콜백이 파일 시작 기준 `off`에서 `len`바이트를 읽도록 구현한다. 성공하면 정확히 `len`을, 실패하면 음수나 `len`보다 작은 값을 반환한다. 메모리 매핑을 지원하는 플래시라면 5절의 `const` 배열처럼 `svf_open_mapped`로 읽는 편이 간단하다.

<a id="43-페이스가-알려-주는-것"></a>
### 4.3 페이스 정보와 상태 확인하기

페이스를 연 뒤에는 조회 함수로 헤더 정보를 확인할 수 있다(`svf_bpp`, `svf_cell_w`, `svf_cell_h`, `svf_ascent`, `svf_glyph_count`, `svf_flags`).
`svf_has(f, cp)`는 페이스가 해당 코드 포인트를 그릴 수 있는지(저장된 글리프, 조합 가능한 음절, 호환 자모)를 알려 준다.
`svf_metrics_of(f, cp, &m)`는 글리프의 전진 폭(advance), 베어링, 잉크 너비, 수직 오프셋을 반환한다.

놓치기 쉽지만 중요한 함수가 `svf_status(f)`다. 열기 자체가 성공하더라도 무엇이 무시되거나 바뀌었는지 알리는 **상태 비트**가 설정될 수 있다. 예를 들어 `SVF_FACE_JSET_BAD`는 자모 블록이 검증에 실패했다는 뜻이며, 이때 페이스는 조합 기능 없는 일반 페이스로 열린다. `SVF_FACE_JSET_UNREAD`는 버전 1·2 헤더는 유효하지만 이 빌드에 해당 리더가 없음을 뜻한다. 한글 음절이 나오지 않을 때 가장 먼저 확인할 값은 `svf_status(f)`가 0인지 여부다([16절](platforms-and-integration.ko.md#16-문제-해결)).

열기 반환값이 `SVF_OK`라도 아래 상태 비트가 함께 켜질 수 있다. 저장된 글리프는 그대로 그릴 수 있으므로 앱에 필요한 문자는 `svf_has`로 확인하고, 진단 로그에는 오류 코드와 상태를 함께 남긴다.

| 상태 | 의미 |
|---|---|
| `SVF_FACE_CMAP_LINEAR` | 정렬되지 않았거나 중복된 코드 포인트가 있음. 선형 조회를 사용하며 중복 시 마지막 항목을 선택. |
| `SVF_FACE_DY_IGNORED` | 잘못된 dy 범위를 무시. |
| `SVF_FACE_METRICS_DROPPED` | 메트릭 영역을 무시하고 셀 폭을 전진 폭으로 사용. |
| `SVF_FACE_JSET_BAD`, `SVF_FACE_JMAP_BAD` | 잘못된 조합 블록. 세부 폴백 규칙은 [명세](../../spec/SVF.ko.md#검증) 참고. |
| `SVF_FACE_JSET_UNREAD`, `SVF_FACE_JMAP_UNREAD` | 빌드에서 해당 리더가 꺼져 있음. 지원되는 폴백이 있으면 사용. |

## 5. 페이스 내장하기

마이크로컨트롤러에는 파일 시스템이 없거나, 파일 시스템 의존성을 피하고 싶은 경우가 많다. 페이스 하나만 쓰는 프로그램도 바이너리에 직접 내장하는 편이 간단하다. `c/bench/mkface.py`를 쓰면 페이스를 C 배열로 변환할 수 있다.

    python3 -I c/bench/mkface.py svf/dos/NEODG16G.SVF face.c --name neodg16g --profile mcu-strict

실행에는 Python 3과 `tools/jamoset.py`가 필요하다. 스크립트 위치를 기준으로 모듈 경로를 찾으므로 다른 작업 디렉터리에서도 실행할 수 있다(아래 파일 경로는 프로젝트 루트 기준). `--name`에는 유효한 C 식별자를 지정한다.

생성된 `face.c`는 `const uint8_t neodg16g[]`와 `const uint32_t neodg16g_len` 두 심벌을 공개한다. AVR에서는 배열에 `PROGMEM`이 붙으며, 메모리 정렬은 선택한 레이아웃을 따른다.

- 배열을 플래시에 배치하는 링커 설정에서는 RAM 사본 없이 직접 읽는다. AVR에서는 `PROGMEM`으로 플래시 전용 주소 공간에 배치하고, 라이브러리가 `SVF_RD8`을 통해 읽는다(4.1절). `NAME_len`은 페이스의 바이트 크기이며 두 심벌을 함께 `svf_open_mapped`에 넘긴다.
- `aligned(A)`의 `A`는 기록된 레이아웃의 `2^max(REC, TAB)`바이트다(`mcu-strict`는 4, 1이면 생략). 덕분에 파일 안의 레코드 오프셋이 곧 주소 정렬과 일치한다. 단, 정렬은 **속도에만** 영향을 준다. `svf_open_mapped`는 *파일 내부* 오프셋 정렬만 검사할 뿐 배열 시작 주소는 따지지 않으므로, 홀수 주소에 놓여도 정상적으로 열리고 그려진다.
- `--profile mcu-strict`는 페이스를 `SVF_LAYOUT_MCU_STRICT` 레이아웃(레코드·테이블 단위 4바이트, 행 단위 1바이트, 16비트로 표현 가능한 오프셋은 16비트로 축소)으로 다시 기록한다. 픽셀 출력은 원본과 같다. 배포된 117개 페이스는 모두 4/1/4바이트 레이아웃을 쓰므로 `-DSVF_LAYOUTS=SVF_LAYOUT_MCU_STRICT` 빌드에서도 원본을 그대로 열 수 있다. 이 프로파일은 오프셋만 줄여 주며, NEODG16G의 경우 10,684바이트에서 10,124바이트로 작아진다. `--profile`을 생략하면 원본 파일의 바이트가 그대로 담긴다. 반면 `dos`·`wasm` 프로파일(1/1/1바이트 레이아웃) 페이스는 `MCU_STRICT` 전용 빌드에서 `SVF_E_LAYOUT`으로 거부된다.
- **내장 페이스 생성에는 반드시 `mkface.py`를 사용한다.** 기본 `xxd -i` 출력은 `const`가 없는 `unsigned char name[]`을 만들어 링크 시 RAM 사본이 생길 수 있다. AVR용 `PROGMEM`과 레이아웃 정렬도 따로 지정해야 한다.

<a id="51-배열이-가는-곳-플랫폼별"></a>
### 5.1 플랫폼별 배열 배치 위치

| 타깃 | 페이스가 있는 곳 | 비고 |
|---|---|---|
| AVR(Arduino Uno) | `PROGMEM` 플래시 | 라이브러리를 `-include avr/pgmspace.h '-DSVF_RD8(p)=pgm_read_byte(p)'`로 빌드한다. `SVF_RD8`이 없으면 플래시 주소를 RAM으로 읽어 `svf_open_mapped`가 `SVF_E_MAGIC`을 반환한다. `svf_draw_utf8`에 넘기는 텍스트는 일반 메모리 읽기로 처리하므로 RAM에 둔다(`PROGMEM` 문자열은 `strncpy_P`로 먼저 복사). |
| 그 밖의 Arduino 코어(ARM, ESP32, RP2040) | 플래시의 `const` 배열 | 플래시가 메모리에 매핑되어 있어 `SVF_RD8` 재정의와 `PROGMEM`이 모두 필요 없다(`mkface`는 `__AVR__`에서만 `PROGMEM`을 붙인다). |
| ESP32(ESP-IDF) | 플래시 `.rodata`의 `const` 배열, **또는** `esp_partition_mmap`으로 매핑한 데이터 파티션, **또는** 스트리밍하는 SPIFFS 파일 | 데이터 파티션을 쓰면 페이스가 앱 이미지와 그 크기에서 빠진다. SPIFFS + `svf_open_stream`은 메모리 매핑 주소 공간도 차지하지 않는다([13.4절](platforms-and-integration.ko.md#134-esp32esp-idf)). |
| Raspberry Pi Pico / Pico 2 | 플래시의 `const` 배열(XIP) | XIP 캐시를 통해 읽는다. 블록에 처음 접근할 때 플래시 읽기가 발생한다([13.5절](platforms-and-integration.ko.md#135-raspberry-pi-pico와-pico-2pico-sdk)). |
| CH582 | CodeFlash의 `const` 배열 | 링커가 `.rodata`를 플래시에 배치하므로 RAM 사본이 생기지 않는다. |
| DOS, SDL, 데스크톱, WASM | 메모리에 읽어 들인 파일(`fread`, `SDL_LoadFile`, 모듈로 복사한 JavaScript `Uint8Array`), 또는 `mmap` | 4.2절처럼 파일에서 스트리밍할 수도 있다. 버퍼는 페이스를 사용하는 동안 유지해야 한다. |

<a id="52-연-뒤에-페이스를-확인하라"></a>
### 5.2 페이스를 연 뒤 상태 확인하기

`svf_open_mapped`가 성공해도 파일 구조가 유효할 뿐, 현재 빌드가 해당 페이스의 한글을 조합할 수 있다는 보장은 없다. 초기화할 때 한 번 두 가지를 모두 확인한다. 아래 `text_cb.c` 예제는 호스트와 Cortex-M0+에서 바로 컴파일되며, [13.1절](platforms-and-integration.ko.md#131-arduino-uno와-그-밖의-arduino-코어)의 Uno 플래그에서 `-DSVF_TARGETS=0x10`으로 바꾸면 AVR에서도 빌드된다(콜백 타깃을 쓰므로 `0x02`로 빌드하면 `text_init`이 -3을 반환한다).

```c
/* text_cb.c - draw UTF-8 with a face embedded by c/bench/mkface.py through your own pixel routine. */
#include <stdio.h>
#include <stdint.h>
#include <string.h>
#include "svf.h"

extern const uint8_t neodg16g[];            /* face.c from mkface.py --name neodg16g */
extern const uint32_t neodg16g_len;

/* Your display driver: one pixel, on/off (or a grey level from cov). */
static unsigned ink;
void lcd_set_pixel(int16_t x, int16_t y, uint8_t on)
{
    (void)x; (void)y;
    ink += on != 0;
}

static void plot(void *ctx, int16_t x, int16_t y, uint8_t cov)
{
	(void)ctx;
	lcd_set_pixel(x, y, cov >= 128);
}

static svf_face face;                       /* must outlive every draw */
static svf_face *faces[1] = {&face};
static svf_chain chain;
static svf_target target;
static uint8_t scratch[32];                 /* >= svf_chain_scratch_bytes(&chain): 16 x 16 x 1 bpp */

int text_init(int16_t lcd_w, int16_t lcd_h)
{
	if (svf_open_mapped(&face, neodg16g, neodg16g_len) != SVF_OK)
		return -1;
	memset(&chain, 0, sizeof chain);
	chain.faces = faces;
	chain.count = 1;
	chain.missing_advance = 8;
	if (svf_chain_scratch_bytes(&chain) > sizeof scratch)
		return -2;
	if (svf_target_init(&target, SVF_T_COVERAGE_CB, NULL, 0, lcd_w, lcd_h, 0) != SVF_OK)
		return -3;
	target.plot = plot;
	return svf_is_jamo(&face) && svf_status(&face) == 0 ? 0 : -4;   /* -4: opened plain: svf_status says why */
}

/* Draws s with its top-left at (x, y_top); returns the width drawn (the pen's travel). */
int text_draw(const char *s, int16_t x, int16_t y_top)
{
	svf_extent e;
	if (svf_measure_utf8(&chain, s, strlen(s), &e) != SVF_OK)
		return -1;
	if (svf_draw_utf8(&chain, s, strlen(s), x, (int16_t)(y_top + svf_ascent(&face)), &target, scratch,
	                  sizeof scratch) != SVF_OK)
		return -1;
	return e.width;
}

int main(void)
{
    int init = text_init(128, 32);
    if (init) { printf("init=%d\n", init); return 1; }
    int width = text_draw("SVF 한글", 0, 0);
    printf("status=%u width=%d ink=%u\n", (unsigned)svf_status(&face), width, ink);
    return width < 0;
}
```

한글을 조합하는 페이스라면 `svf_is_jamo`가 1을 반환하고, 무시된 블록이 없을 때 `svf_status`가 0이다(4.3절). 조합 블록을 쓰지 못하더라도 저장된 글리프는 그릴 수 있다. `JMAP_UNREAD`가 켜져 있어도 지원되는 폴백 블록이 있으면 조합이 동작하므로, 이 비트만으로 일반 페이스라고 단정할 수는 없다. 완성형 페이스에는 자모 블록이 없으므로 대신 `svf_has(&face, 0xD55C)`로 한글 지원 여부를 확인한다.

`text_cb.c`를 `face.c`와 함께 빌드해 실행한다. 호스트 예제에서는 켜진 픽셀 수를 세는 것으로 대체했지만, 실제 장치에서는 디스플레이 출력 루틴으로 바꾸면 된다.

```sh
cc -std=c99 -Wall -Wextra -Ic/include text_cb.c face.c c/src/*.c -o text_cb
./text_cb
# status=0 width=64 ink=248
```

### 5.3 C++와 Arduino: `face.c`는 C 파일로 둔다

배열은 `.c` 파일로 생성해 C 컴파일러로 빌드한다. C++에서는 네임스페이스 범위의 `const` 배열에 외부 링키지를 명시하지 않으면 내부 링키지를 가지므로 다른 소스 파일(컴파일 단위)에서 참조할 수 없다.[9] Arduino 빌드는 스케치 폴더의 `.c` 파일을 C로 컴파일한다. C++ 코드에서는 `c/ports/arduino/arduino.ino`처럼 `extern "C"`(C 링키지)로 선언한다.

```cpp
#ifdef __AVR__
#include <avr/pgmspace.h>
#else
#define PROGMEM
#endif
#include "svf.h"                          /* svf.h는 C++에서 스스로 extern "C"로 감싸져 있다 */

extern "C" {
extern const uint8_t neodg16g[] PROGMEM;  /* face.c, mkface.py에서 */
extern const uint32_t neodg16g_len;
}

static svf_face face;
bool face_ok() { return svf_open_mapped(&face, neodg16g, neodg16g_len) == SVF_OK; }
int main() { return face_ok() ? 0 : 1; }
```

### 5.4 배포할 라이선스

페이스를 포함한 프로그램이나 펌웨어 이미지는 폰트 소프트웨어를 배포하는 셈이다.[10] 따라서 다음 파일을 함께 배포해야 한다.
- 페이스 자체의 라이선스 문서(NEODG16G는 `svf/dos/OFL.TXT`와 `svf/dos/NEODGM.TXT`, PAPLG16·PAPLG18은 `svf/dos/OFLPAPLG.TXT`. `svf/` 아래 전체 페이스의 라이선스 매핑은 `web/LICENCES.tsv` 참고)
- [NOTICE.ko.md](../../NOTICE.ko.md)(구성 요소별 라이선스 안내)
- [LICENSE](../../LICENSE)(라이브러리 코드의 MIT 라이선스)

포트가 내장하는 각 페이스의 출처·저작권·라이선스는 `c/ports/FACES.md`에 정리되어 있으며, Pico·ESP32·CH582 빌드는 이 파일과 라이선스 문서를 `<build>/licences/`에 자동으로 복사한다.

---

상위: [C 렌더러 가이드 목차](../c-renderer-guide.ko.md) · 다음: [페이스 선택, 텍스트 그리기, 타깃과 스케일링](drawing-and-targets.ko.md)
