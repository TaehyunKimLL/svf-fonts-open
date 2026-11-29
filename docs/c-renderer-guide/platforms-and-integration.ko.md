[English](platforms-and-integration.md) | **한국어**

# 플랫폼, 기존 텍스트 경로 통합, 테스트와 문제 해결

상위: [C 렌더러 가이드 목차](../c-renderer-guide.ko.md) · 이전: [한글 조합, 메모리 예산과 컴파일 스위치](hangul-and-memory.ko.md)

번호 참고 문헌(1–10)은 [참고 문헌](../c-renderer-guide.ko.md#참고-문헌--references)에 있다.

## 13. 플랫폼

각 포트의 빌드 설정과 디스플레이 드라이버를 출발점으로 삼는다. 아래 명령은 모두 저장소 루트에서 실행한다.
빌드가 성공하더라도 실제 패널에서의 출력은 따로 검증해야 한다. 메모리 사용량은 툴체인·SDK·페이스·플래그에 따라 달라지므로 최종 이미지에서 `size`와 링크 맵을 확인한다. 구성별 크기는 [빌드 크기 표](../../c/cross/SIZES.md)에 정리되어 있다.

### 13.1 Arduino Uno와 그 밖의 Arduino 코어

Arduino 빌드는 스케치 폴더 안의 `.c` 파일을 C로 컴파일한다.[1] 아래는 Uno용 `MONO_PAGE` 구성이며, `arduino-cli`와 `arduino:avr` 코어가 먼저 설치되어 있어야 한다.

```sh
mkdir -p ~/Arduino/libraries/svf
cp c/include/svf.h c/src/*.c c/src/*.h ~/Arduino/libraries/svf/
python3 -I c/bench/mkface.py svf/dos/NEODG16G.SVF c/ports/arduino/face.c --name svf_face_data --profile mcu-strict
F='-include avr/pgmspace.h "-DSVF_RD8(p)=pgm_read_byte(p)" -DSVF_NO_SCALE -DSVF_TARGETS=0x02 -DSVF_NO_STREAM -DSVF_LAYOUTS=SVF_LAYOUT_MCU_STRICT -DSVF_JSET_V2=0'
arduino-cli compile -b arduino:avr:uno c/ports/arduino \
    --build-property "compiler.c.extra_flags=$F" --build-property "compiler.cpp.extra_flags=$F"
```

생성한 `face.c`는 `.ino` 옆에 두고, C++ 쪽에서는 [5.3절](getting-started.ko.md#53-c와-arduino-facec는-c-파일로-둔다)처럼 `extern "C"`(C 링키지)로 선언한다.
`compiler.c.extra_flags`와 `compiler.cpp.extra_flags`에는 같은 플래그를 넘긴다. `build.extra_flags`는 어셈블러에도 전달되므로 `-include avr/pgmspace.h`를 넣는 용도로 쓰지 않는다. AVR에서 `PROGMEM`을 읽으려면 `SVF_RD8` 재정의가 필수다.[2] 그릴 텍스트는 RAM에 두거나 `strncpy_P` 등으로 복사한 뒤 넘긴다.

[arduino.ino](../../c/ports/arduino/arduino.ino)는 128 x 64(1,024바이트) 페이지 버퍼에 그린 뒤 `Wire`로 16바이트씩 전송한다.
Uno의 SRAM은 2 KiB뿐이므로[3] 프레임버퍼와 함께 Wire 버퍼, 전역 데이터, 스택 크기를 모두 합산해 확인한다. 위 설정에서는 스케일링과 스트리밍을 제외했다.
Mega에서도 `pgm_read_byte` 주소 범위 바깥에 놓인 페이스는 이 포트로 읽을 수 없다. 플래시가 메모리에 매핑되는 다른 Arduino 코어에는 AVR용 `SVF_RD8` 플래그를 주지 않는다. 세부 사항은 [Arduino 포트](../../c/ports/arduino/README.ko.md)를 참고한다.

### 13.2 WCH CH582(RISC-V, 베어메탈)

[CH582 포트](../../c/ports/ch582/README.ko.md)는 WCH CH583 EVT의 스타트업·주변장치 코드와 `riscv32-esp-elf-gcc`를 사용한다. SDK와 컴파일러 경로는 [Makefile](../../c/ports/ch582/Makefile)의 `CH583_SDK`, `CROSS` 변수로 바꿀 수 있다.

```sh
sh c/cross/install-toolchains.sh "$HOME/opt" esp ch583 wchisp
make -C c/ports/ch582
# BOOT held while connecting USB / USB 연결 시 BOOT 버튼 누름
make -C c/ports/ch582 flash
```

라이브러리는 `-std=c99`, 포트는 `-std=gnu99`로 빌드한다. 라이브러리 스위치는 Uno와 동일한 `SVF_NO_SCALE`, `SVF_NO_STREAM`, `SVF_LAYOUTS=SVF_LAYOUT_MCU_STRICT`, `SVF_TARGETS=0x02`, `SVF_JSET_V2=0`을 사용한다.
페이스는 플래시의 `const` 배열로 내장한다. [link.ld](../../c/ports/ch582/link.ld)는 플래시 448 KiB, RAM 32 KiB, 스택 2,048바이트를 배정한다. `.highcode` 섹션은 RAM에 복사되어 실행되므로 플래시와 RAM 예산에 모두 포함해야 한다.

128 x 64 SH1106 디스플레이는 PB20(SDA)·PB21(SCL) I2C(주소 0x3C)로 연결하며 1,024바이트 `MONO_PAGE` 버퍼를 쓴다.
`display_show(buf, y, rows)`가 타임아웃을 갖춘 `ch582_i2c_write`로 버퍼를 전송한다.
`FREQ_SYS=24000000`은 `main.c`의 `SetSysClock(CLK_SOURCE_PLL_24MHz)` 설정과 일치해야 한다.

### 13.3 DOS(DJGPP)

DJGPP는 32비트 보호 모드 실행 파일을 생성한다. 실제 DOS 환경에서 실행하려면 DPMI 호스트가 필요하며, `CWSDPMI.EXE`를 실행 파일 옆이나 `PATH` 경로에 두면 된다.[4]

```sh
DJ="$HOME/opt/djgpp/bin/i586-pc-msdosdjgpp"
"$DJ-gcc" -std=gnu99 -O2 -Ic/include c/ports/dos/svfdemo.c c/src/*.c -o SVFDEMO.EXE
"$DJ-gcc" -std=gnu99 -O2 -Ic/include -Ic/ports/dos c/ports/dos/svfvesa.c c/ports/dos/vbe_select.c \
    c/ports/dos/vesa_lines.c c/src/*.c -o SVFVESA.EXE
```

라이브러리는 `__DJGPP__` 환경의 전체 기본 기능을 그대로 사용한다. 포트 코드가 쓰는 POSIX 함수 선언을 헤더에서 열기 위해 `-std=gnu99`를 지정한다.
긴 파일 이름을 지원하지 않는 환경에서는 `NEODG16A.SVF`, `VESALINE.TXT`처럼 8.3 형식 파일 이름을 사용한다.
파일을 열 때는 stdio의 `fopen(path, "rb")` 또는 저수준 파일 API의 `O_RDONLY | O_BINARY`로 바이너리 모드를 지정한다.[4]

`svfdemo.c`는 `PAPLG16`과 `PAPLG18`을 스트리밍으로 열며, 1 KiB 블록 캐시를 각각 16슬롯·64슬롯 사용한다.
320 x 200 GRAY8 화면(64,000바이트)을 렌더링한 뒤 그레이스케일 팔레트와 함께 VGA 모드 13h로 복사한다.
`svfvesa.c`는 8·15·16·24·32 bpp VBE 타깃을 지원하며, 큰 페이스는 [4.2절](getting-started.ko.md#42-스트리밍-방식-파일을-디스크sd-카드네트워크에-둔-채-읽기)의 스트리밍으로 연결한다.
자세한 실행 방법은 [DOS 포트](../../c/ports/dos/README.ko.md)를 참고한다.

### 13.4 ESP32(ESP-IDF)

[ESP32 포트](../../c/ports/esp32/README.ko.md)는 ESP32-C3와 ESP32-S3를 지원한다. 먼저 ESP-IDF 환경을 활성화한다.
프로파일과 칩마다 빌드 디렉터리를 따로 두고, 대상 칩을 바꿀 때는 공유 `sdkconfig`도 함께 확인한다.

```sh
cd c/ports/esp32
idf.py -B build-colour -DSVF_PROFILE=colour set-target esp32c3
idf.py -B build-colour build flash monitor
```

`main/CMakeLists.txt`는 `mkface.py --profile mcu-strict`로 페이스 배열을 생성한다.
자체 컴포넌트를 만들 때는 `svf.h`, `svf_internal.h`, `svf_*.c`, 생성한 `face.c`를 넣고 모두 같은 정의로 빌드한다.
다른 컴포넌트에서도 `svf.h`를 include한다면 컴파일 정의와 include 경로를 `PUBLIC`으로 전파한다.[5]

```cmake
# main/CMakeLists.txt; svf/ contains headers and sources / 헤더와 소스는 svf/에 둔다
file(GLOB SVF_SRCS svf/*.c)
idf_component_register(SRCS main.c face.c ${SVF_SRCS} INCLUDE_DIRS svf)
target_compile_definitions(${COMPONENT_LIB} PUBLIC SVF_NO_SCALE SVF_TARGETS=0x08)
```

플래시 `const` 배열은 `svf_open_mapped`로 바로 연다. 별도 데이터 파티션을 쓸 때는 `esp_partition_find_first`로 파티션을 찾은 뒤 `esp_partition_mmap(..., ESP_PARTITION_MMAP_DATA, &ptr, &handle)`으로 매핑하고 실제 파일 길이로 연다.
페이스 사용이 끝나면 `esp_partition_munmap(handle)`로 매핑을 해제한다. SPIFFS를 쓸 때는 `esp_vfs_spiffs_register`로 마운트한 뒤 [4.2절](getting-started.ko.md#42-스트리밍-방식-파일을-디스크sd-카드네트워크에-둔-채-읽기)의 stdio 콜백으로 스트리밍한다. 자체 컴포넌트에서 이 API를 호출한다면 `esp_partition`·`spiffs` 의존성도 함께 선언한다.[5]

컬러 프로파일은 320 x 24 RGB565 밴드(15,360바이트)를 `spi_device_polling_transmit`로 ILI9341에 전송한다.
`SVF_TF_RGB16_BIGENDIAN`은 드라이버에 맞춰 설정한다(QEMU `esp_rgb` 드라이버는 플래그 0).
앱 파티션에 페이스가 들어가는지는 최종 이미지 크기와 선택한 파티션 표를 대조해 확인한다.

### 13.5 Raspberry Pi Pico와 Pico 2(pico-sdk)

`PICO_SDK_PATH`로 pico-sdk 경로를 지정하고, Pico 2의 Arm 코어를 빌드할 때는 `-DPICO_BOARD=pico2`를 추가한다.
`PICO_NO_PICOTOOL=1`을 주면 아래 프로젝트는 `pico_add_extra_outputs`를 생략하므로 `.uf2` 파일을 생성하지 않는다.[6]

```sh
cmake -S c/ports/pico -B build-pico-mono -DSVF_PROFILE=mono -DPICO_SDK_PATH="$HOME/opt/pico-sdk-2.3.1" -DPICO_NO_PICOTOOL=1 -DCMAKE_BUILD_TYPE=Release
cmake --build build-pico-mono
cmake -S c/ports/pico -B build-pico2-mono -DSVF_PROFILE=mono -DPICO_BOARD=pico2 -DPICO_SDK_PATH="$HOME/opt/pico-sdk-2.3.1" -DPICO_NO_PICOTOOL=1 -DCMAKE_BUILD_TYPE=Release
cmake --build build-pico2-mono
```

자체 타깃에는 `c/src/*.c`와 생성한 `face.c`를 추가하고 `c/include`를 include 경로로 넣는다.
`target_compile_definitions`로 앱과 라이브러리에 동일한 스위치를 주고, `pico_stdlib`과 사용하는 버스 라이브러리를 링크한다. 전체 구성 예는 [포트의 CMakeLists.txt](../../c/ports/pico/CMakeLists.txt)를 참고한다.

SSD1306은 GP4·GP5의 I2C(`i2c_write_blocking`), ST7789는 GP16..GP20의 SPI(`spi_write_blocking`)로 연결한다.
컬러 프로파일은 240 x 24 RGB565 밴드(11,520바이트)를 사용하며 `SVF_TF_RGB16_BIGENDIAN`을 켠다.
페이스는 XIP 플래시에서 직접 읽는다.[6] 에뮬레이터 실행 시간만으로는 실제 보드의 플래시·캐시·버스 시간을 단정할 수 없다.
배선과 플래시 방법은 [Pico 포트](../../c/ports/pico/README.ko.md)를 참고한다.

### 13.6 SDL2와 SDL3

[SDL 포트](../../c/ports/sdl/README.ko.md)는 `sdl_compat.h`를 통해 SDL2와 SDL3를 모두 지원한다.
아래 SDL3 예제는 페이스를 불러와 2/1 배율로 그린 뒤 `out.bmp`로 저장한다.
`SDL_PIXELFORMAT_BGRX32`는 호스트 바이트 순서와 무관하게 메모리 순서 B, G, R, X를 의미한다.[7]

  ```c
  /* sdl_min.c - SDL3: 디스크에서 매핑한 페이스 파일, XRGB8888 서피스에 그린 한 줄, BMP로 저장. */
  #include <SDL3/SDL.h>
  #include <string.h>
  #include "svf.h"

  int main(int argc, char **argv)
  {
      size_t len;
      void *bytes = SDL_LoadFile(argc > 1 ? argv[1] : "NEODG16A.SVF", &len);   /* 페이스를 쓰는 동안 보관하라 */
      static svf_face face;
      svf_face *faces[1] = {&face};
      svf_chain chain = {0};
      svf_target t;
      uint8_t scratch[2048];                               /* 16x16의 2/1: 2*32 + 32*32 = 1,088 */
      const char *s = "SDL 한글 렌더링";

      if (!bytes || svf_open_mapped(&face, bytes, len) != SVF_OK)
          return 1;
      chain.faces = faces;
      chain.count = 1;
      chain.scale_num = 2;                                   /* 2/1: 선명한 두 배 크기 */
      chain.scale_den = 1;
      if (svf_chain_scratch_bytes(&chain) > sizeof scratch)
          return 1;
      SDL_Surface *surf = SDL_CreateSurface(320, 48, SDL_PIXELFORMAT_BGRX32); /* memory bytes B G R X */
      if (!surf || !SDL_FillSurfaceRect(surf, NULL, SDL_MapSurfaceRGB(surf, 0, 0, 0x20)) || !SDL_LockSurface(surf))
          return 1;
      if (svf_target_init(&t, SVF_T_XRGB8888, surf->pixels, (size_t)surf->pitch * surf->h, (int16_t)surf->w,
                          (int16_t)surf->h, (uint16_t)surf->pitch) != SVF_OK)
          return 1;
      t.fg888 = 0x00FFC000;
      t.bg888 = 0x00000020;                                  /* 서피스를 채운 색 */
      svf_err e = svf_draw_utf8(&chain, s, strlen(s), 4, (int16_t)(4 + 2 * svf_ascent(&face)), &t, scratch, sizeof scratch);
      SDL_UnlockSurface(surf);
      bool saved = SDL_SaveBMP(surf, "out.bmp");
      SDL_DestroySurface(surf);
      SDL_free(bytes);
      return e == SVF_OK && saved ? 0 : 1;
  }
  ```
```sh
export PKG_CONFIG_PATH="$HOME/opt/sdl3/lib/pkgconfig${PKG_CONFIG_PATH:+:$PKG_CONFIG_PATH}"
cc -std=c99 -Wall -Wextra -Ic/include sdl_min.c c/src/*.c $(pkg-config --cflags --libs sdl3) \
    -Wl,-rpath,$(pkg-config --variable=libdir sdl3) -o sdl_min
SDL_VIDEODRIVER=dummy ./sdl_min svf/dos/NEODG16A.SVF
```

`stride`에는 `surf->pitch`를 넘긴다. 그리는 동안 서피스를 잠그고, 컬러 타깃의 `bg888`과 같은 색으로 미리 채워 둔다.
16비트 SDL 서피스는 호스트 바이트 순서를 따르므로 빅 엔디언 호스트에서는 `SVF_TF_RGB16_BIGENDIAN`을 켠다.
`make -C c/ports/sdl SDL=2` 또는 `SDL=3`으로 전체 예제를 빌드할 수 있으며, `sh c/ports/sdl/check.sh`는 지원하는 포맷의 서피스 바이트를 Python 출력과 비교한다.

### 13.7 웹(WebAssembly, Emscripten)

HTML·Node 예제와 메모리 해제 순서는 [웹 렌더러 사용법](../web-renderer-guide.ko.md)에 정리되어 있다.
공통 빌드 함수를 쓰면 `EMSCRIPTEN_KEEPALIVE` API, `_malloc`·`_free`, 힙 뷰, 메모리 증가 설정이 한 번에 적용된다.[8]

```sh
mkdir -p /tmp/svf-module
. c/ports/web/emcc-flags.sh
svf_web_compile "$PWD" /tmp/svf-module
```

웹 래퍼는 `GRAY8`, `MONO_PAGE`, `MONO_ROW`, `RGB565` 타깃을 노출하며 슬롯에 페이스를 최대 4개까지 열 수 있다.
`svfw_draw`는 기본적으로 65,536바이트 정적 스크래치를 사용하고, 부족할 때만 동적 할당한다. 예를 들어 `GBATB47`의 16/1 배율에는 `2*648 + (46*16)*(54*16) = 637200`바이트가 필요하다. C 코어 자체는 동적 할당을 하지 않는다.
페이스 메모리를 해제하기 전에는 반드시 `svfw_reset`을 호출하고, WASM 메모리가 늘어날 수 있는 호출 뒤에는 힙 뷰를 다시 가져온다.[8]

<a id="14-자체-텍스트-경로가-있는-애플리케이션에-통합하기"></a>

## 14. 기존 텍스트 렌더링 경로에 통합하기

대부분의 애플리케이션에는 이미 "이 문자열을 `(x, y)`에 이 색으로 그리기" 함수와 "이 문자열의 폭 구하기" 함수가 있다. SVF 렌더러는 두 기능에 그대로 대응된다.

| 애플리케이션 요구 사항 | 라이브러리 호출 |
|---|---|
| 시작할 때 폰트 열기 | `svf_open_mapped`(메모리에 올린 페이스) 또는 `svf_open_stream`(큰 페이스, 적은 RAM) |
| 문자열의 폭과 높이 구하기 | `svf_measure_utf8`(`width`는 잉크 폭이 아니라 펜 이동 총 거리. 높이는 `ascent + descent` 또는 페이스의 `cell_h`) |
| 문자열 그리기 | 타깃에 `svf_draw_utf8` 호출 |
| 애플리케이션 자체 서피스에 그리기 | `ctx`에 서피스를 넘긴 `SVF_T_COVERAGE_CB`([8.2절](drawing-and-targets.ko.md#82-콜백-타깃-만능-어댑터)), 또는 픽셀 포맷이 일치하는 타깃 유형 |
| 같은 문자열을 매 프레임 그리기 | 음절 캐시([10.2절](hangul-and-memory.ko.md#102-조합된-음절-캐시)) 활용 + 렌더링된 문자열 비트맵 자체 캐시 |
| 자체 레이아웃용 글리프별 전진 폭 | `svf_metrics_of`, 또는 한 글자에 대한 `svf_measure_utf8` |

통합할 때 자주 부딪히는 주의 사항은 다음과 같다.

1. **텍스트 인코딩.** 라이브러리는 UTF-8만 받는다. CP949/EUC-KR, UHC, 게임 고유 코드 페이지를 쓰는 앱은 호출 전에 UTF-8(또는 코드 포인트)로 변환해야 한다. 라이브러리에는 인코딩을 자동 판별하는 기능이 없다.
2. **상단이 아니라 기준선.** `y_baseline`은 셀 상단에서 어센트만큼 내려온 기준 행이다. 줄의 맨 위가 `top`에 오도록 그리려면 `top + e.ascent`(`e`는 `svf_measure_utf8` 결과)나 `top + svf_ascent(&face)`를 넘긴다.
3. **줄 높이.** `svf_measure_utf8` 결과의 `ascent + descent`는 잉크가 있는 행이 아니라, 측정된 텍스트의 셀들이 기준선 위아래로 차지하는 행 수다(셀의 어센트와 `cell_h - ascent`에 `dy`를 반영한 값). 일정한 줄 간격이 필요하면 페이스의 `cell_h`를 사용한다.
4. **여러 글자 크기.** 페이스 하나는 셀 크기 하나에 대응한다. 크기별로 페이스를 따로 두거나(`svf/dos`에 여러 크기가 있다), 한 페이스를 정수 배율로 스케일하면 픽셀이 선명하게 유지된다.
5. **페이스와 버퍼의 수명.** `svf_face` 구조체와 데이터 버퍼(매핑) 또는 `tables`/`cache`/`ctx`(스트리밍)는 모든 그리기 작업이 끝날 때까지 유효하게 유지해야 한다. 또한 `svf_face`는 메모리 주소가 이동할 수 있는 공간에 두지 않는다.
6. **멀티스레드.** 서로 독립된 페이스와 체인은 병렬로 사용할 수 있다. 반면 스트리밍 페이스나 음절 캐시처럼 내부 상태가 바뀌는 객체는 동시에 공유하지 않는다. 각 호출에는 독립된 스크래치와 타깃을 넘긴다.
7. **클리핑.** 타깃의 클리핑 영역(`clip_x0..clip_y1`)을 대화 상자 영역에 맞춘다. 라이브러리는 영역 바깥에 쓰지 않으며 완전히 바깥에 있는 셀의 글리프는 아예 읽지 않는다.
8. **외부 페이스 검증.** `svf_open_*`는 악의적인 입력 파일을 거부하도록 설계되었고 퍼즈 테스트도 거쳤다. 다만 직접 빌드해 검증한 페이스가 아니라면 절대 `-DSVF_JSET_TRUSTED=1`로 빌드하지 않는다.
9. **어디서나 같은 스위치 사용**([2절](getting-started.ko.md#2-라이브러리를-빌드에-넣기)).

실제 래퍼는 페이스·체인·스크래치·음절 캐시를 한 구조체나 객체로 묶고, 내부에서 `svf_measure_utf8`과 `svf_draw_utf8`을 호출하는 `width(str)`·`draw(str, x, y_top)` 메서드를 제공하는 형태로 만들면 깔끔하다.

## 15. 통합 테스트

- **레퍼런스 비교.** `tools/svfline.py`는 같은 줄을 Python으로 렌더링하며, C 출력과 바이트 단위로 일치해야 한다. `tools/test_c_renderer.py`는 저장소 자체의 비교 테스트이므로 양쪽 구동 방법은 이를 참고한다.
- **자동 검증(게이트).** `make -C c check`는 새니타이저를 켠 상태로 단위 테스트를 실행하고, 어느 오브젝트 파일도 `malloc`, `calloc`, `realloc`, `free`를 참조하지 않는지 검사하며, Python 출력 비교까지 수행한다.
- **직접 확인하기.** 레이아웃 문제를 가장 빨리 잡는 방법은 알려진 문자열을 `SVF_T_GRAY8` 버퍼에 그려 터미널에 출력하는 작은 테스트 프로그램이다([3절](getting-started.ko.md#3-완전한-첫-번째-프로그램)). 테스트 바이너리는 `-fsanitize=address,undefined`로 컴파일한다.
- **페이스 파일 검사.** 페이스 파일 내부를 보려면 `c/build/svfdump FACE info`(헤더 값, 레이아웃 단위, `jset_bad`·`jset_unread`·`jmap_bad`·`jmap_unread` 상태 비트)를 실행한다. `svfdump FACE has U+AC00 U+D55C`로 각 코드 포인트 지원 여부를 확인하고, `svfdump FACE syllables`로 조합된 음절 셀을 전부 덤프할 수 있다(Python 동일성 테스트의 C 쪽 도구). Python에서는 `jamoset.parse_svfn`을 쓴다. 참고로 `tools/facecheck.py`는 개별 페이스 검사기가 **아니라** 매니페스트와 폰트 맵이 가리키는 페이스를 검사하는 도구다. 페이스 제작은 [메이커 앱](../maker-desktop.ko.md), 조회와 미리보기는 [데스크톱 앱](../desktop-app.ko.md)을 참고한다.

## 16. 문제 해결

| 증상 | 주요 원인 | 해결 방법 |
|---|---|---|
| `svf_open_mapped`가 `SVF_E_MAGIC`을 반환 | SVFN 파일이 아니거나, 텍스트 모드로 읽었거나, 파일이 잘림 | 바이너리 모드로 열고 파일 길이를 비교 |
| `SVF_E_VERSION` | 버전 2 파일 | `tools/svf2to3.py`로 버전 3 변환 |
| `SVF_E_LAYOUT` | `-DSVF_LAYOUTS=...`로 제한 빌드했는데 페이스가 다른 레이아웃 사용 | 빌드가 지원하는 프로파일로 페이스를 다시 만들거나 `SVF_LAYOUTS` 범위 확장 |
| 라틴은 나오는데 한글이 전혀 안 그려짐 | 조합 기능 없는 일반 페이스로 열림(`svf_status`의 `SVF_FACE_JSET_BAD`, `JSET_UNREAD`, `JMAP_BAD`, `JMAP_UNREAD` 확인) | 페이스가 요구하는 리더를 켜고 다시 빌드([10.1절](hangul-and-memory.ko.md#101-빌드-설정에-따른-자모-블록-지원-범위))하거나 호환 형식으로 페이스 재생성 |
| 한글 자리에 빈 간격만 생김 | 체인의 어느 페이스에도 해당 코드 포인트가 없음 | `svf_has(face, cp)`로 확인하고 페이스를 추가하거나 `missing_advance` 조정 |
| `svf_draw_utf8`가 `SVF_E_NOMEM`을 반환 | 스크래치가 `svf_chain_scratch_bytes`보다 작음(배율이나 페이스 변경 후 미갱신) | `svf_chain_scratch_bytes`를 다시 계산해 스크래치 확대 |
| `svf_target_init`에서 `SVF_E_ARG` | 타깃 유형이 `SVF_TARGETS`에 없음, `buf_len < rows * stride`, stride 부족, 또는 `w`/`h`가 0 | 항목별로 확인. `GRAY`는 초기화 후 `gray_bits` 설정 |
| `svf_draw_utf8`에서 `SVF_E_ARG` | 페이스 없는 체인, 1..16 범위를 벗어난 배율 또는 `SVF_NO_SCALE`, 팔레트 구간 설정이 잘못된 `INDEXED8`, `plot`이 없는 `COVERAGE_CB` | 해당 설정을 하나씩 확인 |
| `INDEXED8` 타깃에서 글자가 안 보임 | 배경 인덱스가 잉크 팔레트 구간보다 낮지 않음(최댓값 유지 규칙) | 배경 인덱스가 잉크 구간 아래에 오도록 팔레트 재정렬 |
| 컬러 텍스트 가장자리에 테두리(halo)가 생김 | `bg565`/`bg888`이 실제 배경색과 다름 | 실제 배경색을 지정하거나 콜백 타깃으로 블렌딩 |
| 글리프가 한 행 위나 아래로 어긋남 | 기준선 대신 상단 행을 넘김 | `y_baseline = top + ascent`로 전달 |
| AVR `PROGMEM` 배열 페이스에서 `svf_open_mapped`가 `SVF_E_MAGIC`을 반환 | `-DSVF_RD8(p)=pgm_read_byte(p)` 없이 빌드해 플래시 주소를 RAM으로 읽음 | 모든 라이브러리 소스를 `-include avr/pgmspace.h '-DSVF_RD8(p)=pgm_read_byte(p)'`로 빌드([5.1절](getting-started.ko.md#51-플랫폼별-배열-배치-위치)) |
| 페이스 배열이 RAM을 차지하거나 링크 시 RAM 초과 오류 발생 | `xxd -i`로 배열을 생성함(`const`가 없어 `.data`에 배치) | `c/bench/mkface.py`로 생성([5절](getting-started.ko.md#5-페이스-내장하기))하고 `size`에서 data가 아닌 text에 잡히는지 확인 |
| `-DSVF_SMALL`을 넣은 뒤 한글이 안 그려짐 | `SVF_SMALL`이 `SVF_JMAP`, `SVF_JMAP_LIST`, `SVF_JMAP_RECOG`, `SVF_JSET_BIG` 기본값을 꺼서 버전 3·BIG 페이스가 일반 페이스로 열림(`JSET_BAD`. `JMAP_UNREAD`는 `-DSVF_JMAP_RECOG=1`일 때만) | `-DSVF_JMAP=1 -DSVF_JSET_BIG=1`을 추가하거나 빌드가 읽는 형식으로 페이스 재생성([10.1절](hangul-and-memory.ko.md#101-빌드-설정에-따른-자모-블록-지원-범위), [12절](hangul-and-memory.ko.md#12-컴파일-타임-스위치-세-가지-레시피)) |
| 일부 한글 음절만 그려지고 나머지가 누락됨 | 페이스의 JMAP이 SPARSE 또는 LIST이며 폴백 블록이 없어 등록된 음절만 조합함 | 음절별로 `svf_has(face, cp)` 확인. 폴백 블록이나 조밀한 테이블을 포함해 페이스 재생성([10절](hangul-and-memory.ko.md#10-한글-자모-페이스와-음절-조합)) |
| 텍스트 오른쪽 끝이 버퍼에서 잘림 | 버퍼 폭을 펜 이동 거리(`e.width`)만으로 잡았는데 마지막 글리프 잉크가 그 너머로 뻗음 | `e.width + svf_cell_w(face)`로 여유 확보([3절](getting-started.ko.md#3-완전한-첫-번째-프로그램)) |
| 업그레이드 후 크래시나 이상한 값 출력 | 소스 파일(컴파일 단위)마다 서로 다른 `-D` 스위치로 빌드됨(`SVF_JMAP`이 `svf_face` 크기 변경) | 동일한 플래그 집합으로 전체 다시 빌드 |
| 스트리밍 페이스에서 `SVF_E_IO` | 읽기 콜백이 요청 길이보다 적게 읽거나 음수를 반환함 | 성공 시 정확히 `len`바이트, 실패 시 음수를 반환하도록 수정하고 파일 위치 이동 로직 확인 |

---

상위: [C 렌더러 가이드 목차](../c-renderer-guide.ko.md) · 이전: [한글 조합, 메모리 예산과 컴파일 스위치](hangul-and-memory.ko.md)
