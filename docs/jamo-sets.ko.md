[English](jamo-sets.md) | **한국어**

# 조합형: 문자 집합, 글꼴 기법, 그리고 SVF의 자모 세트

**먼저 읽기:** SBCS·DBCS, KS X 1001의 94 × 94 격자, CP949, 조합형 비트 필드, 옛 폰트의 저장 방식과 표준 이전 역사는
[한글 인코딩 입문](hangul-encodings.ko.md)에서 먼저 다룬다. 이 문서는 그 위에서 문자 집합으로서의 조합형과 SVF 자모 세트
형식을 집중적으로 설명한다.

"조합형"은 서로 관련되지만 독립적인 두 가지를 가리킨다. **문자 집합(인코딩)**으로서의 조합형은 음절 코드 하나에
초성·중성·종성 번호를 담는다. **글꼴 기법**으로서의 조합형은 음절을 통째로 저장하지 않고 자모 [조각(piece)](glossary.ko.md#조각-piece)을 몇 [벌(set)](glossary.ko.md#벌-set)
그려 두었다가 음절마다 알맞은 벌을 겹쳐 그린다. 둘은 독립적이다: MS-DOS 6.22 한국어판의 글꼴 파일에는 한글 음절이 없고
HBIOS가 자체 자모 세트로 조합하는 반면([1.4절](jamo-sets/character-set.ko.md#14-왜-완성형이-남았는가-배경),
[3.2절](jamo-sets/sets-and-systems.ko.md#32-한글-카드와-vga-bios-rom)), 한국어 VGA 카드 ROM은 완성형 격자로 음절을
담는다([3.2절](jamo-sets/sets-and-systems.ko.md#32-한글-카드와-vga-bios-rom)).

**그림의 페이스.** 이 문서들의 픽셀 그림은 모두 `svf/iolo/SANS8J.SVF`(iolo SANS8J 고딕, 16x16 1 bpp, 변환된 레거시 8x4x4
자모 세트, JSET 버전 1)와 `svf/dos/NEODG16.SVF`(비교용으로만 쓰는 다른 글꼴의 완성형)로 그렸다. SANS8J는 iolo
8x4x4-fonts에서 왔으며 [11], 라이선스는 OFL-1.1로 해석한다(`svf/iolo/IOLO.TXT`). `python3 -I tools/doc_figures_jamo.py`가
매번 같은 바이트로 그림을 생성하며 `--check`로 검증한다.

## 목차

| 문서 | 다루는 내용 |
|---|---|
| [1. 문자 집합으로서의 조합형](jamo-sets/character-set.ko.md) | 2,350자와 11,172자, EUC-KR·CP949, 유니코드와 인코딩 형식, 조합형 16비트 배치, 유니코드 공식, 상용 조합형과 완성형의 역사 |
| [2–3. 벌과 실제 시스템](jamo-sets/sets-and-systems.ko.md) | 메모리 비용, IoU 품질 지표, 벌(set) 개념, 8x4x4 선택 규칙, 16개 벌 체계 비교, DOS·VGA ROM·Mac HangulTalk·SPC-1500·MSX·OS/2 조사 결과 |
| [4–5. SVF JSET 버전 1, 2와 BIG](jamo-sets/jset-format.ko.md) | JSET v1 표 모델과 블록 배치, SANS8J "한" 조회 단계별 추적, 완성형 비교, 검증, 비트 압축 JSET v2, BIG 한도, Pico 속도 측정 |
| [6. 버전 3: JMAP, LIST와 Seoul12](jamo-sets/jmap-and-list.ko.md) | 직접 매핑 표(dense, SPARSE, LIST), 예외 덮어쓰기(`jamoexc.py`), 상태 비트, 규칙형과 표형 비교, Seoul12 direct vs derived와 Uno 프리셋 |
| [7–8. MCU 제약과 선택 기준](jamo-sets/mcu-and-choosing.ko.md) | 컴파일 스위치와 빌드 매트릭스, 코드 크기, 적재 한도, 스트리밍과 음절 캐시, RP2040 속도, 페이스 vs 펌웨어 크기, 메모리 예산별 권장 |

이 문서에 남은 절: [참고 파일](#9-참고-파일) · [참고 문헌](#참고-문헌--references) · [옮긴 절](#옮긴-절).

## 9. 참고 파일

| 파일 | 내용 |
|---|---|
| [docs/hangul-encodings.ko.md](hangul-encodings.ko.md) | 먼저 읽기: SBCS·DBCS, KS X 1001 격자, CP949, 조합형 비트 필드, 옛 폰트 저장 구조와 역사 |
| [spec/SVF.ko.md](../spec/SVF.ko.md) "자모 세트 폰트", "JSET 블록 버전 2", "버전 3" | 형식의 원본 |
| [c/include/svf.h](../c/include/svf.h), [c/src/svf_jamo.c](../c/src/svf_jamo.c) | C 리더, 스위치, 상태 비트 |
| [c/README.ko.md](../c/README.ko.md) "자모 세트: 각 빌드가 읽는 것" | 빌드 매트릭스 |
| [docs/c-renderer-guide.ko.md](c-renderer-guide.ko.md) 10-13장 | 한글, 메모리, 스위치, 플랫폼 |
| [c/cross/SIZES.md](../c/cross/SIZES.md), [c/bench/MEASUREMENTS.md](../c/bench/MEASUREMENTS.md) | 크기와 속도 측정 |
| [docs/recipes.ko.md](recipes.ko.md) | 글꼴별 레시피([레시피 문서](recipes.ko.md#레시피-문서) 색인)와 [벌 수 정하기](recipes/sets.ko.md) |
| [docs/jamo-split.ko.md](jamo-split.ko.md) | 자모 분리: 완성형 글꼴에서 자모 세트 만들기(맞춤, 경우별 처리, 약점, 시도의 역사, 2026년 11월 연구의 학습한 분리) |
| [docs/tools.ko.md](tools.ko.md) | `jamoset.py`, `macfbit_svf.py`, `jamoexc.py`, `jamomerge.py`, `doc_figures_jamo.py` |
| [tools/jamoset.py](../tools/jamoset.py) | 벌 체계 표(`I844_*`, `F844`, `_844` 등), `pack`, `unpack`, `pieces_of` |
| [렌더러 설계](../spec/renderer-design.ko.md) | 배치, 스케일링, 메모리 모델 |
| [웹 렌더러 가이드](web-renderer-guide.ko.md) | 브라우저에서 조합과 coverage 확인 |
| [데스크톱 앱](desktop-app.ko.md), [maker 데스크톱](maker-desktop.ko.md) | 페이스 생성과 미리보기 비교 |
| [README](../README.ko.md) | 문서와 응용 프로그램 진입점 |

## 참고 문헌 / References

[1] [Wikipedia: Extended Unix Code](https://en.wikipedia.org/wiki/Extended_Unix_Code)
[2] [The Open Group, XBD chapter 6: Character Set](https://pubs.opengroup.org/onlinepubs/9699919799/basedefs/V1_chap06.html)
[3] [Wikipedia: EUC-KR](https://en.wikipedia.org/wiki/EUC-KR)
[4] [Unicode: archived KS X 1001 mapping table](https://www.unicode.org/Public/MAPPINGS/OBSOLETE/EASTASIA/KSC/KSX1001.TXT)
[5] [RFC 1557, ISO-2022-KR](https://www.rfc-editor.org/rfc/rfc1557.html)
[6] [Microsoft Learn: Code page identifiers](https://learn.microsoft.com/en-us/windows/win32/intl/code-page-identifiers)
[7] [Unicode Standard, Hangul syllables](https://www.unicode.org/versions/Unicode16.0.0/core-spec/chapter-3/#G24646)
[8] [Unicode Standard, Chapter 3.12 Conjoining Jamo Behavior](https://www.unicode.org/versions/Unicode16.0.0/core-spec/chapter-3/#G24646)
[9] [Unicode Standard, Chapter 2.5 Encoding Forms](https://www.unicode.org/versions/Unicode16.0.0/core-spec/chapter-2/#G13708)
[10] [Unicode Standard, Chapter 2.6 Encoding Schemes](https://www.unicode.org/versions/Unicode16.0.0/core-spec/chapter-2/#G19273)
[11] [iolo 8x4x4-fonts](https://github.com/iolo/8x4x4-fonts)
[12] [한글 상용 조합형 인코딩](https://ko.wikipedia.org/wiki/한글_상용_조합형_인코딩)
[13] [1980년대 한글 표현 방식](https://pat.im/1150)
[14] [국립국어원, 완성형 한글 부호의 제정 배경](https://www.korean.go.kr/nkview/nklife/1990_2/21_9.html)
[15] [전자신문, 주전산기 역사](https://www.etnews.com/201209110614)
[16] [Unicode CP949 mapping table](https://www.unicode.org/Public/MAPPINGS/VENDORS/MICSFT/WINDOWS/CP949.TXT)
[18] [CPython: Korean codecs, EUC-KR Hangul composition](https://github.com/python/cpython/blob/3.12/Modules/cjkcodecs/_codecs_kr.c)

## 옮긴 절

이 문서는 `docs/jamo-sets/` 아래의 주제별 문서들로 나뉘었다. 예전 앵커로 오는 링크는 아래 해당 행에 닿는다.

| `docs/jamo-sets.ko.md`의 예전 앵커 | 지금 위치 |
|---|---|
| <a id="1-문자-집합으로서의-조합형"></a>`#1-문자-집합으로서의-조합형` | [1. 문자 집합으로서의 조합형](jamo-sets/character-set.ko.md#1-문자-집합으로서의-조합형) |
| <a id="11-두-방식-2350자와-11172자"></a>`#11-두-방식-2350자와-11172자` | [1.1 두 방식: 2,350자와 11,172자](jamo-sets/character-set.ko.md#11-두-방식-2350자와-11172자) |
| <a id="111-euc-kr과-cp949"></a>`#111-euc-kr과-cp949` | [1.1.1 EUC-KR과 CP949](jamo-sets/character-set.ko.md#111-euc-kr과-cp949) |
| <a id="112-유니코드와-인코딩-형식"></a>`#112-유니코드와-인코딩-형식` | [1.1.2 유니코드와 인코딩 형식](jamo-sets/character-set.ko.md#112-유니코드와-인코딩-형식) |
| <a id="12-조합형-16비트-코드의-비트-배치"></a>`#12-조합형-16비트-코드의-비트-배치` | [1.2 조합형 16비트 코드의 비트 배치](jamo-sets/character-set.ko.md#12-조합형-16비트-코드의-비트-배치) |
| <a id="13-유니코드-공식과-조합형과의-관계"></a>`#13-유니코드-공식과-조합형과의-관계` | [1.3 유니코드 공식과 조합형과의 관계](jamo-sets/character-set.ko.md#13-유니코드-공식과-조합형과의-관계) |
| <a id="14-왜-완성형이-남았는가-배경"></a>`#14-왜-완성형이-남았는가-배경` | [1.4 왜 완성형이 남았는가 (배경)](jamo-sets/character-set.ko.md#14-왜-완성형이-남았는가-배경) |
| <a id="141-상용-조합형과-ks-완성형의-갈등"></a>`#141-상용-조합형과-ks-완성형의-갈등` | [1.4.1 상용 조합형과 KS 완성형의 갈등](jamo-sets/character-set.ko.md#141-상용-조합형과-ks-완성형의-갈등) |
| <a id="2-글꼴-기법으로서의-조합형-벌"></a>`#2-글꼴-기법으로서의-조합형-벌` | [2. 글꼴 기법으로서의 조합형: 벌](jamo-sets/sets-and-systems.ko.md#2-글꼴-기법으로서의-조합형-벌) |
| <a id="21-왜-조각으로-그렸나-메모리"></a>`#21-왜-조각으로-그렸나-메모리` | [2.1 왜 조각으로 그렸나: 메모리](jamo-sets/sets-and-systems.ko.md#21-왜-조각으로-그렸나-메모리) |
| <a id="211-iou-조합-품질"></a>`#211-iou-조합-품질` | [2.1.1 IoU: 조합 품질](jamo-sets/sets-and-systems.ko.md#211-iou-조합-품질) |
| <a id="22-벌-자모의-모양은-놓인-자리에-따라-달라진다"></a>`#22-벌-자모의-모양은-놓인-자리에-따라-달라진다` | [2.2 벌: 자모의 모양은 놓인 자리에 따라 달라진다](jamo-sets/sets-and-systems.ko.md#22-벌-자모의-모양은-놓인-자리에-따라-달라진다) |
| <a id="23-8x4x4의-선택-규칙"></a>`#23-8x4x4의-선택-규칙` | [2.3 8x4x4의 선택 규칙](jamo-sets/sets-and-systems.ko.md#23-8x4x4의-선택-규칙) |
| <a id="24-벌-체계의-비교"></a>`#24-벌-체계의-비교` | [2.4 벌 체계의 비교](jamo-sets/sets-and-systems.ko.md#24-벌-체계의-비교) |
| <a id="3-실제-시스템들-연구가-읽어-낸-것"></a>`#3-실제-시스템들-연구가-읽어-낸-것` | [3. 실제 시스템들: 연구가 읽어 낸 것](jamo-sets/sets-and-systems.ko.md#3-실제-시스템들-연구가-읽어-낸-것) |
| <a id="31-dos-한글-프로그램과-게임"></a>`#31-dos-한글-프로그램과-게임` | [3.1 DOS 한글 프로그램과 게임](jamo-sets/sets-and-systems.ko.md#31-dos-한글-프로그램과-게임) |
| <a id="32-한글-카드와-vga-bios-rom"></a>`#32-한글-카드와-vga-bios-rom` | [3.2 한글 카드와 VGA BIOS ROM](jamo-sets/sets-and-systems.ko.md#32-한글-카드와-vga-bios-rom) |
| <a id="33-mac-규칙hangultalk-10과-표hangultalk-71x"></a>`#33-mac-규칙hangultalk-10과-표hangultalk-71x` | [3.3 Mac: 규칙(HangulTalk 1.0)과 표(HangulTalk 7.1.x)](jamo-sets/sets-and-systems.ko.md#33-mac-규칙hangultalk-10과-표hangultalk-71x) |
| <a id="34-그-밖"></a>`#34-그-밖` | [3.4 그 밖](jamo-sets/sets-and-systems.ko.md#34-그-밖) |
| <a id="4-svf의-자모-세트-jset-버전-1"></a>`#4-svf의-자모-세트-jset-버전-1` | [4. SVF의 자모 세트: JSET 버전 1](jamo-sets/jset-format.ko.md#4-svf의-자모-세트-jset-버전-1) |
| <a id="41-생각의-틀"></a>`#41-생각의-틀` | [4.1 생각의 틀](jamo-sets/jset-format.ko.md#41-생각의-틀) |
| <a id="42-블록-배치"></a>`#42-블록-배치` | [4.2 블록 배치](jamo-sets/jset-format.ko.md#42-블록-배치) |
| <a id="43-실제-페이스로-따라가기-sans8j의-한"></a>`#43-실제-페이스로-따라가기-sans8j의-한` | [4.3 실제 페이스로 따라가기: SANS8J의 "한"](jamo-sets/jset-format.ko.md#43-실제-페이스로-따라가기-sans8j의-한) |
| <a id="44-완성형과-같은가"></a>`#44-완성형과-같은가` | [4.4 완성형과 같은가](jamo-sets/jset-format.ko.md#44-완성형과-같은가) |
| <a id="45-검증"></a>`#45-검증` | [4.5 검증](jamo-sets/jset-format.ko.md#45-검증) |
| <a id="5-jset-버전-2와-big"></a>`#5-jset-버전-2와-big` | [5. JSET 버전 2와 BIG](jamo-sets/jset-format.ko.md#5-jset-버전-2와-big) |
| <a id="51-버전-2-같은-표를-비트로"></a>`#51-버전-2-같은-표를-비트로` | [5.1 버전 2: 같은 표를 비트로](jamo-sets/jset-format.ko.md#51-버전-2-같은-표를-비트로) |
| <a id="52-big-한도만-넓힌다"></a>`#52-big-한도만-넓힌다` | [5.2 BIG: 한도만 넓힌다](jamo-sets/jset-format.ko.md#52-big-한도만-넓힌다) |
| <a id="53-버전-2의-속도-pico"></a>`#53-버전-2의-속도-pico` | [5.3 버전 2의 속도 (Pico)](jamo-sets/jset-format.ko.md#53-버전-2의-속도-pico) |
| <a id="6-버전-3-jmap-list-그리고-규칙형과-표형의-비교"></a>`#6-버전-3-jmap-list-그리고-규칙형과-표형의-비교` | [6. 버전 3: JMAP, LIST, 그리고 규칙형과 표형의 비교](jamo-sets/jmap-and-list.ko.md#6-버전-3-jmap-list-그리고-규칙형과-표형의-비교) |
| <a id="61-규칙이-클래스의-함수가-아닐-때"></a>`#61-규칙이-클래스의-함수가-아닐-때` | [6.1 규칙이 클래스의 함수가 아닐 때](jamo-sets/jmap-and-list.ko.md#61-규칙이-클래스의-함수가-아닐-때) |
| <a id="62-검증과-상태-비트"></a>`#62-검증과-상태-비트` | [6.2 검증과 상태 비트](jamo-sets/jmap-and-list.ko.md#62-검증과-상태-비트) |
| <a id="63-규칙형과-표형"></a>`#63-규칙형과-표형` | [6.3 규칙형과 표형](jamo-sets/jmap-and-list.ko.md#63-규칙형과-표형) |
| <a id="64-seoul12-같은-글꼴-두-구조"></a>`#64-seoul12-같은-글꼴-두-구조` | [6.4 Seoul12: 같은 글꼴, 두 구조](jamo-sets/jmap-and-list.ko.md#64-seoul12-같은-글꼴-두-구조) |
| <a id="7-mcu의-제약"></a>`#7-mcu의-제약` | [7. MCU의 제약](jamo-sets/mcu-and-choosing.ko.md#7-mcu의-제약) |
| <a id="71-빌드마다-읽는-것"></a>`#71-빌드마다-읽는-것` | [7.1 빌드마다 읽는 것](jamo-sets/mcu-and-choosing.ko.md#71-빌드마다-읽는-것) |
| <a id="72-코드-크기"></a>`#72-코드-크기` | [7.2 코드 크기](jamo-sets/mcu-and-choosing.ko.md#72-코드-크기) |
| <a id="73-표-크기와-로드-한도"></a>`#73-표-크기와-로드-한도` | [7.3 표 크기와 로드 한도](jamo-sets/mcu-and-choosing.ko.md#73-표-크기와-로드-한도) |
| <a id="74-스트리밍과-음절-캐시"></a>`#74-스트리밍과-음절-캐시` | [7.4 스트리밍과 음절 캐시](jamo-sets/mcu-and-choosing.ko.md#74-스트리밍과-음절-캐시) |
| <a id="75-조합-속도"></a>`#75-조합-속도` | [7.5 조합 속도](jamo-sets/mcu-and-choosing.ko.md#75-조합-속도) |
| <a id="76-seoul12-페이스-크기와-펌웨어-크기"></a>`#76-seoul12-페이스-크기와-펌웨어-크기` | [7.6 Seoul12: 페이스 크기와 펌웨어 크기](jamo-sets/mcu-and-choosing.ko.md#76-seoul12-페이스-크기와-펌웨어-크기) |
| <a id="77-mcu-빌드에서-리더를-켜는-법"></a>`#77-mcu-빌드에서-리더를-켜는-법` | [7.7 MCU 빌드에서 리더를 켜는 법](jamo-sets/mcu-and-choosing.ko.md#77-mcu-빌드에서-리더를-켜는-법) |
| <a id="8-고르는-법-메모리-예산별-권장"></a>`#8-고르는-법-메모리-예산별-권장` | [8. 고르는 법: 메모리 예산별 권장](jamo-sets/mcu-and-choosing.ko.md#8-고르는-법-메모리-예산별-권장) |

---

[프로젝트 개요](../README.ko.md) · [자모 분리](jamo-split.ko.md) · [레시피](recipes.ko.md)
