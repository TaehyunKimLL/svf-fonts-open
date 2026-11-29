[English](c-renderer-guide.md) | **한국어**

# SVF C 렌더러: 통합 가이드

이 가이드는 [SVF](glossary.ko.md#svf-svfn) C 렌더러(`c/`)를 프로그램에 통합하는 방법을 설명한다. 소스 추가, [페이스](glossary.ko.md#페이스-svf-svf-파일-face) 열기, 펌웨어 내장, 장치 용량에 맞는 페이스 선택, [자모 세트](glossary.ko.md#자모-세트-jamo-set)를 이용한 한글 음절 조합과 [UTF-8](glossary.ko.md#utf-8-utf-8) 텍스트 렌더링, [타깃](glossary.ko.md#타깃-종류-kind) 선택, 메모리 예산 계산, 플랫폼별 빌드, 문제 해결까지 순서대로 다룬다.

이 문서는 통합 튜토리얼이다. 레퍼런스는 [c/README.ko.md](../c/README.ko.md)(API 표·컴파일 타임 스위치·포트 목록)이며, 무엇보다 각 함수의 정확한 규약은 [c/include/svf.h](../c/include/svf.h) 주석이 기준이다. 파일 포맷은 [spec/SVF.ko.md](../spec/SVF.ko.md)에, 내부 설계는 [spec/renderer-design.ko.md](../spec/renderer-design.ko.md)에 정리되어 있다.

3–12절의 이식 가능한 C 예제는 각각 별도 파일로 저장한 뒤 `cc -std=c99 -Wall -Wextra -Ic/include EXAMPLE.c c/src/*.c -o EXAMPLE`로 빌드한다.
내장 예제는 생성한 `face.c`를 함께 링크한다. SDL 예제는 13.6절의 플래그를 사용하고, C++ 예제는 C 소스를 먼저 `cc`로 컴파일한 뒤 `c++`로 링크한다.
파일을 여는 예제에는 `svf/dos/NEODG16A.SVF`를 인자로 넘긴다. 폰트 바이트를 앱 소스에 직접 적을 필요는 없다.
브라우저 통합은 [웹 렌더러 사용법](web-renderer-guide.ko.md)을 참고한다.

## 목차

| 문서 | 다루는 내용 |
|---|---|
| [2–5. 시작하기](c-renderer-guide/getting-started.ko.md) | CMake/Makefile 빌드 추가, 첫 번째 완전한 프로그램, 매핑·스트리밍 페이스, 펌웨어 내장(`mkface.py`), AVR `PROGMEM`, C++·Arduino, 라이선스 |
| [6–9. 그리기와 타깃](c-renderer-guide/drawing-and-targets.ko.md) | 타깃별 페이스 선택, 폴백 체인, 결합 부호와 UTF-8, 측정, 9개 버퍼 타깃·32비트 컬러·콜백 어댑터, 스케일링 |
| [10–12. 한글과 메모리](c-renderer-guide/hangul-and-memory.ko.md) | 자모 페이스와 음절 조합, 빌드별 지원 범위, 조합 음절 캐시, RAM·플래시 메모리 예산, 컴파일 스위치 세 가지 레시피 |
| [13–16. 플랫폼과 통합](c-renderer-guide/platforms-and-integration.ko.md) | Arduino, CH582, DOS(DJGPP), ESP32, Pico/Pico 2, SDL2/SDL3, 웹(WASM), 기존 텍스트 경로 통합, 통합 테스트, 문제 해결 |

이 문서에 남은 절: [1. 다섯 단어로 보는 모델](#1-다섯-단어로-보는-모델) · [17. 관련 문서](#17-관련-문서) · [참고 문헌](#참고-문헌--references) · [옮긴 절](#옮긴-절).

## 1. 다섯 단어로 보는 모델

**페이스, 체인, 타깃, 스크래치, 줄.**

- **페이스(폰트)**(`svf_face`): 열린 `.SVF` 파일 하나를 뜻한다. 셀 크기, 비트 깊이(1·2·8 bpp), 글리프 테이블, 그리고 선택적으로 한글 음절(11,172자 전체 또는 테이블에 등록된 음절)을 조합하는 자모 세트를 담는다. 구조체는 호출자가 직접 할당하며, 라이브러리는 메모리를 할당하지 않는다.
- **체인**(`svf_chain`): 페이스를 우선순위 순으로 묶은 목록이다. 각 코드 포인트는 해당 문자를 지원하는 첫 번째 페이스가 그린다. 예를 들어 `{ ascii_face, hangul_face }`처럼 구성하면 두 페이스로 영문과 한글이 섞인 줄을 그릴 수 있다.
- **타깃(출력 버퍼)**(`svf_target`): 렌더링한 픽셀이 기록되는 목적지다. 아홉 가지 메모리 버퍼 포맷 중 하나를 쓰거나, 픽셀마다 `(x, y, coverage)`를 받는 콜백을 지정한다.
- **스크래치**: 글리프 디코딩·조합·스케일링에 쓰는 임시 바이트 버퍼로, 호출자가 제공한다. 필요한 크기는 `svf_chain_scratch_bytes()`로 구한다.
- **줄**: `svf_draw_utf8()` 한 번의 호출이다. UTF-8 바이트열을 받아 기준선을 따라 픽셀을 그린다.

라이브러리 전체는 C99로 작성했으며 `<stdint.h>`, `<stddef.h>`, `<string.h>`만 사용한다. `malloc`을 호출하지 않으며 Python 레퍼런스(`tools/jamoset.py`, `tools/svfline.py`)와 바이트 단위로 동일한 픽셀을 출력한다.

### 이 문서의 용어

이 문서에서 추가로 쓰는 용어는 다음과 같다(전체 정의는 [SVF 한영 용어집](../spec/SVF.ko.md#glossary) 참고).

| 용어 | 뜻 |
|---|---|
| **셀** (cell) | 글리프 하나를 복원한 비트맵 상자(`cell_w x cell_h` 픽셀). |
| **커버리지** (coverage) | 픽셀이 잉크로 덮인 정도(0..255). 1 bpp 잉크 픽셀은 255, 2 bpp 레벨 `k`는 `k * 85`, 8 bpp 픽셀은 해당 바이트 값 그대로다. |
| **기준선 / 어센트** (baseline / ascent) | 여러 페이스를 수직으로 정렬하는 기준 행. 어센트는 셀 상단에서 기준선까지의 행 수이며, 셀의 맨 위 행은 `y_baseline - ascent + dy`다. |
| **전진 폭** (advance) | 글리프를 그린 뒤 다음 글리프를 위해 펜(커서)이 이동하는 거리. 실제 잉크 폭과 다를 수 있다. |

## 17. 관련 문서

[프로젝트 안내](../README.ko.md)에서 시작해 [SVF 용어집](../spec/SVF.ko.md#glossary),
[렌더러 설계](../spec/renderer-design.ko.md), [자모 세트](jamo-sets.ko.md)로 이어 읽으면 데이터 구조와 조합 규칙을 파악할 수 있다.
페이스 제작·변환은 [레시피](recipes.ko.md)와 [도구 사용법](tools.ko.md)을,
커버리지·색상·출력 비트 깊이 선택은 [안티앨리어싱](anti-aliasing.ko.md)을 참고한다.
앱별 통합 흐름은 [웹 가이드](web-renderer-guide.ko.md), [데스크톱 앱](desktop-app.ko.md), [메이커 앱](maker-desktop.ko.md)에서 다룬다.

## 참고 문헌 / References

1. Arduino, Sketch build process: https://docs.arduino.cc/arduino-cli/sketch-build-process/
2. AVR-LibC, Program Space Utilities: https://avrdudes.github.io/avr-libc/avr-libc-user-manual/group__avr__pgmspace.html
3. Arduino UNO R3 datasheet (ATmega328P SRAM): https://docs.arduino.cc/resources/datasheets/A000066-datasheet.pdf
4. DJGPP FAQ mirror (DPMI, binary files): https://djgpp.mirror.garr.it/v2faq/faq6_2.html ; https://djgpp.mirror.garr.it/v2faq/faq9_4.html
5. ESP-IDF v5.5, build system, partitions and SPIFFS; CMake compile definitions: https://docs.espressif.com/projects/esp-idf/en/v5.5/esp32/api-guides/build-system.html ; https://docs.espressif.com/projects/esp-idf/en/v5.5/esp32/api-reference/storage/partition.html ; https://docs.espressif.com/projects/esp-idf/en/v5.5/esp32/api-guides/partition-tables.html ; https://docs.espressif.com/projects/esp-idf/en/v5.5/esp32/api-reference/storage/spiffs.html ; https://cmake.org/cmake/help/latest/command/target_compile_definitions.html
6. Raspberry Pi, Pico C/C++ SDK and Pico/Pico 2 datasheets: https://datasheets.raspberrypi.com/pico/raspberry-pi-pico-c-sdk.pdf ; https://datasheets.raspberrypi.com/pico/pico-datasheet.pdf ; https://datasheets.raspberrypi.com/pico/pico-2-datasheet.pdf
7. SDL3, pixel formats and surfaces: https://wiki.libsdl.org/SDL3/SDL_PixelFormat ; https://wiki.libsdl.org/SDL3/SDL_LockSurface ; https://wiki.libsdl.org/SDL3/SDL_SaveBMP
8. Emscripten, module options and memory access: https://emscripten.org/docs/api_reference/module.html ; https://emscripten.org/docs/porting/connecting_cpp_and_javascript/Interacting-with-code.html
9. C++ linkage: https://en.cppreference.com/cpp/language/storage_duration#Internal_linkage
10. SIL Open Font License 1.1: https://openfontlicense.org/open-font-license-official-text/

## 옮긴 절

이 문서는 `docs/c-renderer-guide/` 아래의 주제별 문서들로 나뉘었다. 예전 앵커로 오는 링크는 아래 해당 행에 닿는다.

| `docs/c-renderer-guide.ko.md`의 예전 앵커 | 지금 위치 |
|---|---|
| <a id="2-라이브러리를-빌드에-넣기"></a>`#2-라이브러리를-빌드에-넣기` | [2. 라이브러리를 빌드에 넣기](c-renderer-guide/getting-started.ko.md#2-라이브러리를-빌드에-넣기) |
| <a id="21-cmake와-makefile에서-설정하기"></a>`#21-cmake와-makefile에서-설정하기` | [2.1 CMake와 Makefile에서 설정하기](c-renderer-guide/getting-started.ko.md#21-cmake와-makefile에서-설정하기) |
| <a id="3-완전한-첫-번째-프로그램"></a>`#3-완전한-첫-번째-프로그램` | [3. 완전한 첫 번째 프로그램](c-renderer-guide/getting-started.ko.md#3-완전한-첫-번째-프로그램) |
| <a id="4-페이스-매핑-방식과-스트리밍-방식"></a>`#4-페이스-매핑-방식과-스트리밍-방식` | [4. 페이스: 매핑 방식과 스트리밍 방식](c-renderer-guide/getting-started.ko.md#4-페이스-매핑-방식과-스트리밍-방식) |
| <a id="41-매핑-방식-파일-전체를-메모리에-올려-두고-읽기"></a><a id="41-매핑-방식-파일-전체가-주소-지정-가능하다"></a>`#41-매핑-방식-파일-전체를-메모리에-올려-두고-읽기`, `#41-매핑-방식-파일-전체가-주소-지정-가능하다` | [4.1 매핑 방식: 파일 전체를 메모리에 올려 두고 읽기](c-renderer-guide/getting-started.ko.md#41-매핑-방식-파일-전체를-메모리에-올려-두고-읽기) |
| <a id="42-스트리밍-방식-파일을-디스크sd-카드네트워크에-둔-채-읽기"></a><a id="42-스트리밍-방식-파일이-디스크-sd-카드-또는-네트워크에-남는다"></a>`#42-스트리밍-방식-파일을-디스크sd-카드네트워크에-둔-채-읽기`, `#42-스트리밍-방식-파일이-디스크-sd-카드-또는-네트워크에-남는다` | [4.2 스트리밍 방식: 파일을 디스크·SD 카드·네트워크에 둔 채 읽기](c-renderer-guide/getting-started.ko.md#42-스트리밍-방식-파일을-디스크sd-카드네트워크에-둔-채-읽기) |
| <a id="43-페이스-정보와-상태-확인하기"></a><a id="43-페이스가-알려-주는-것"></a>`#43-페이스-정보와-상태-확인하기`, `#43-페이스가-알려-주는-것` | [4.3 페이스 정보와 상태 확인하기](c-renderer-guide/getting-started.ko.md#43-페이스-정보와-상태-확인하기) |
| <a id="5-페이스-내장하기"></a>`#5-페이스-내장하기` | [5. 페이스 내장하기](c-renderer-guide/getting-started.ko.md#5-페이스-내장하기) |
| <a id="51-플랫폼별-배열-배치-위치"></a><a id="51-배열이-가는-곳-플랫폼별"></a>`#51-플랫폼별-배열-배치-위치`, `#51-배열이-가는-곳-플랫폼별` | [5.1 플랫폼별 배열 배치 위치](c-renderer-guide/getting-started.ko.md#51-플랫폼별-배열-배치-위치) |
| <a id="52-페이스를-연-뒤-상태-확인하기"></a><a id="52-연-뒤에-페이스를-확인하라"></a>`#52-페이스를-연-뒤-상태-확인하기`, `#52-연-뒤에-페이스를-확인하라` | [5.2 페이스를 연 뒤 상태 확인하기](c-renderer-guide/getting-started.ko.md#52-페이스를-연-뒤-상태-확인하기) |
| <a id="53-c와-arduino-facec는-c-파일로-둔다"></a>`#53-c와-arduino-facec는-c-파일로-둔다` | [5.3 C++와 Arduino: `face.c`는 C 파일로 둔다](c-renderer-guide/getting-started.ko.md#53-c와-arduino-facec는-c-파일로-둔다) |
| <a id="54-배포할-라이선스"></a>`#54-배포할-라이선스` | [5.4 배포할 라이선스](c-renderer-guide/getting-started.ko.md#54-배포할-라이선스) |
| <a id="6-타깃에-맞는-페이스-고르기"></a>`#6-타깃에-맞는-페이스-고르기` | [6. 타깃에 맞는 페이스 고르기](c-renderer-guide/drawing-and-targets.ko.md#6-타깃에-맞는-페이스-고르기) |
| <a id="7-텍스트-한-줄-체인-메트릭-측정"></a>`#7-텍스트-한-줄-체인-메트릭-측정` | [7. 텍스트 한 줄: 체인, 메트릭, 측정](c-renderer-guide/drawing-and-targets.ko.md#7-텍스트-한-줄-체인-메트릭-측정) |
| <a id="71-폴백-체인"></a>`#71-폴백-체인` | [7.1 폴백 체인](c-renderer-guide/drawing-and-targets.ko.md#71-폴백-체인) |
| <a id="72-결합-부호-전진-폭-잘못된-utf-8"></a>`#72-결합-부호-전진-폭-잘못된-utf-8` | [7.2 결합 부호, 전진 폭, 잘못된 UTF-8](c-renderer-guide/drawing-and-targets.ko.md#72-결합-부호-전진-폭-잘못된-utf-8) |
| <a id="73-그리기-전에-측정하기"></a>`#73-그리기-전에-측정하기` | [7.3 그리기 전에 측정하기](c-renderer-guide/drawing-and-targets.ko.md#73-그리기-전에-측정하기) |
| <a id="8-타깃-픽셀-출력-버퍼와-콜백"></a><a id="8-타깃-픽셀이-가는-곳"></a>`#8-타깃-픽셀-출력-버퍼와-콜백`, `#8-타깃-픽셀이-가는-곳` | [8. 타깃: 픽셀 출력 버퍼와 콜백](c-renderer-guide/drawing-and-targets.ko.md#8-타깃-픽셀-출력-버퍼와-콜백) |
| <a id="81-32비트-서피스에-컬러-텍스트-그리기"></a><a id="81-32비트-서피스-위의-컬러-텍스트"></a>`#81-32비트-서피스에-컬러-텍스트-그리기`, `#81-32비트-서피스-위의-컬러-텍스트` | [8.1 32비트 서피스에 컬러 텍스트 그리기](c-renderer-guide/drawing-and-targets.ko.md#81-32비트-서피스에-컬러-텍스트-그리기) |
| <a id="82-콜백-타깃-만능-어댑터"></a>`#82-콜백-타깃-만능-어댑터` | [8.2 콜백 타깃: 만능 어댑터](c-renderer-guide/drawing-and-targets.ko.md#82-콜백-타깃-만능-어댑터) |
| <a id="9-스케일링"></a>`#9-스케일링` | [9. 스케일링](c-renderer-guide/drawing-and-targets.ko.md#9-스케일링) |
| <a id="10-한글-자모-페이스와-음절-조합"></a>`#10-한글-자모-페이스와-음절-조합` | [10. 한글: 자모 페이스와 음절 조합](c-renderer-guide/hangul-and-memory.ko.md#10-한글-자모-페이스와-음절-조합) |
| <a id="101-빌드-설정에-따른-자모-블록-지원-범위"></a><a id="101-사용자의-빌드가-읽는-것"></a>`#101-빌드-설정에-따른-자모-블록-지원-범위`, `#101-사용자의-빌드가-읽는-것` | [10.1 빌드 설정에 따른 자모 블록 지원 범위](c-renderer-guide/hangul-and-memory.ko.md#101-빌드-설정에-따른-자모-블록-지원-범위) |
| <a id="102-조합된-음절-캐시"></a>`#102-조합된-음절-캐시` | [10.2 조합된 음절 캐시](c-renderer-guide/hangul-and-memory.ko.md#102-조합된-음절-캐시) |
| <a id="11-메모리-예산"></a>`#11-메모리-예산` | [11. 메모리 예산](c-renderer-guide/hangul-and-memory.ko.md#11-메모리-예산) |
| <a id="12-컴파일-타임-스위치-세-가지-레시피"></a>`#12-컴파일-타임-스위치-세-가지-레시피` | [12. 컴파일 타임 스위치: 세 가지 레시피](c-renderer-guide/hangul-and-memory.ko.md#12-컴파일-타임-스위치-세-가지-레시피) |
| <a id="13-플랫폼"></a>`#13-플랫폼` | [13. 플랫폼](c-renderer-guide/platforms-and-integration.ko.md#13-플랫폼) |
| <a id="131-arduino-uno와-그-밖의-arduino-코어"></a>`#131-arduino-uno와-그-밖의-arduino-코어` | [13.1 Arduino Uno와 그 밖의 Arduino 코어](c-renderer-guide/platforms-and-integration.ko.md#131-arduino-uno와-그-밖의-arduino-코어) |
| <a id="132-wch-ch582risc-v-베어메탈"></a>`#132-wch-ch582risc-v-베어메탈` | [13.2 WCH CH582(RISC-V, 베어메탈)](c-renderer-guide/platforms-and-integration.ko.md#132-wch-ch582risc-v-베어메탈) |
| <a id="133-dosdjgpp"></a>`#133-dosdjgpp` | [13.3 DOS(DJGPP)](c-renderer-guide/platforms-and-integration.ko.md#133-dosdjgpp) |
| <a id="134-esp32esp-idf"></a>`#134-esp32esp-idf` | [13.4 ESP32(ESP-IDF)](c-renderer-guide/platforms-and-integration.ko.md#134-esp32esp-idf) |
| <a id="135-raspberry-pi-pico와-pico-2pico-sdk"></a>`#135-raspberry-pi-pico와-pico-2pico-sdk` | [13.5 Raspberry Pi Pico와 Pico 2(pico-sdk)](c-renderer-guide/platforms-and-integration.ko.md#135-raspberry-pi-pico와-pico-2pico-sdk) |
| <a id="136-sdl2와-sdl3"></a>`#136-sdl2와-sdl3` | [13.6 SDL2와 SDL3](c-renderer-guide/platforms-and-integration.ko.md#136-sdl2와-sdl3) |
| <a id="137-웹webassembly-emscripten"></a>`#137-웹webassembly-emscripten` | [13.7 웹(WebAssembly, Emscripten)](c-renderer-guide/platforms-and-integration.ko.md#137-웹webassembly-emscripten) |
| <a id="14-기존-텍스트-렌더링-경로에-통합하기"></a><a id="14-자체-텍스트-경로가-있는-애플리케이션에-통합하기"></a>`#14-기존-텍스트-렌더링-경로에-통합하기`, `#14-자체-텍스트-경로가-있는-애플리케이션에-통합하기` | [14. 기존 텍스트 렌더링 경로에 통합하기](c-renderer-guide/platforms-and-integration.ko.md#14-기존-텍스트-렌더링-경로에-통합하기) |
| <a id="15-통합-테스트"></a>`#15-통합-테스트` | [15. 통합 테스트](c-renderer-guide/platforms-and-integration.ko.md#15-통합-테스트) |
| <a id="16-문제-해결"></a>`#16-문제-해결` | [16. 문제 해결](c-renderer-guide/platforms-and-integration.ko.md#16-문제-해결) |

---

[프로젝트 개요](../README.ko.md) · [C API 참고](../c/README.ko.md) · [SVF 명세](../spec/SVF.ko.md)
