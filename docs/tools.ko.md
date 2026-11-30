[English](tools.md) | **한국어**

# 도구

폰트 읽기, [SVFN](glossary.ko.md#svf-svfn) [페이스](glossary.ko.md#페이스-svf-svf-파일-face) 생성·변환, 검사에 쓰는 명령줄 도구의 참조 문서이다.
포맷과 용어는 [SVF 명세](../spec/SVF.ko.md)와 [용어집](glossary.ko.md),
조합 원리는 [자모 세트](jamo-sets.ko.md), 커버리지와 비트 깊이는 [안티앨리어싱](anti-aliasing.ko.md)을 참고한다.

입력 종류별 실행 예는 [레시피](recipes.ko.md)에 있다. 생성한 페이스를 사용하는 방법은
[C 렌더러 가이드](c-renderer-guide.ko.md), [렌더러 설계](../spec/renderer-design.ko.md),
[웹 렌더러 가이드](web-renderer-guide.ko.md)를 참고한다. GUI로 변환하려면
[데스크톱 앱](desktop-app.ko.md)과 [Maker 데스크톱](maker-desktop.ko.md)을 참고한다.
전체 문서 안내는 [README](../README.ko.md)에 있다.

일부 도구는 다른 도구가 import하는 라이브러리로도 쓰인다. 맞춤 모듈
`jamofit.py`, `jamoaa.py`, `jamoadapt.py`, `jamoseg.py`에는 자체 명령줄이 없다.

## 도구 참조 문서

| 문서 | 다루는 도구 |
|---|---|
| [완성형·합성 페이스 빌더](tools/face-builders.ko.md) | `mkfont.py`, `bdfface.py`, `johab844.py`, `macfbit_svf.py`, `svf_synth.py` |
| [페이스 변환과 내보내기](tools/face-transforms.ko.md) | `svfdy.py`, `svfscale.py`, `svf2to3.py`, `svf2ttf.py` |
| [자모 세트 빌더와 맞춤 모듈](tools/jamo-builders.ko.md) | `jamoset.py`, `jamovec.py`, 맞춤 모듈(`jamoaa.py`, `jamoadapt.py`, `jamofit.py`, `jamoseg.py`) |
| [학습 분리·채우기·병합·예외 도구](tools/jamo-hybrid-and-patch.ko.md) | `jamohybrid.py`, `jamonet.py`, `train_jamohybrid.py`, `jamofill.py`, `jamomerge.py`, `jamoexc.py` |
| [검사·문서 그림·빌드·웹 도구](tools/inspection-and-build.ko.md) | `facecheck.py`, `fontmetrics.py`, `svfline.py`, `vesa_lines.py`, `doc_figures_*.py`, `tools/build/*`, `web/*` |
| [바이너리와 ROM에서 폰트 찾기·잘라 내기](tools/extraction.ko.md) | `binscan.py`, `rawcarve.py`, `msxfont.py`, `msx1_harvest.py`, `nkpspec.py`, `hangulbios.py`, `os2dbcs.py`, `tbmfont.py`, Windows/HBIOS/삼보 그림 |
| [레거시 포맷 리더(Mac·HWP)](tools/legacy-readers.ko.md) | `macfbit3.py`, `hwpfont.py`, `macsfnt.py` |

이 문서에 남은 절: [1. 도구가 만드는 SVFN 종류](#1-도구가-만드는-svfn-종류) · [9. 레시피](#9-레시피-입력-포맷에서-svf로) · [10. 도구의 제약](#10-도구의-제약) · [11. 참고 문헌](#11-참고-문헌) · [옮긴 절](#옮긴-절).

## 1. 도구가 만드는 SVFN 종류

**SVFN** 파일(매직 `SVFN`, 리틀 엔디언)은 헤더, 코드 포인트 표, 선택적인 글리프별 메트릭, 글리프 레코드로 이루어진
비트맵 폰트이다. SVFN 작성기는 `jamoset.pack_svfn`을 통해 **버전 3**을 쓴다([명세](../spec/SVF.ko.md)). 버전 2(고정 셀)는 `svf2to3.py`가 변환하며
(`jamoset.parse_svfn`은 v2 페이스를 변환 안내 메시지와 함께 거부한다), 버전 1(코드 페이지 순서)은 없어졌다. 레이아웃을 선택할 수 있는 작성기는 `--profile NAME`과 `--box x|y|full`을 받는다.
프로파일 이름, `REC,ROW,TAB,OFF`의 의미와 기본값은 각 도구의 옵션 및 [`svf2to3.py`](tools/face-transforms.ko.md#toolssvf2to3py) 표를 참고한다.
`macfbit_svf.py`, `jamofill.py`, `jamomerge.py`는 이 옵션을 제공하지 않는다. 헤더 바이트 17과 18은 폰트 전체의 **dy** 범위를 담고,
메트릭 바이트 3은 각 글리프의 dy를 담는다(글리프는 셀 위치보다 dy행 아래에 그려진다). 메트릭 표가 있는 폰트만 dy를 가질 수 있다.

도구는 두 종류를 쓴다.

- **완성형 페이스**는 코드 포인트마다 글리프 하나를 저장한다(한글 음절, ASCII 문자, 기호). **1, 2, 8 bpp**로
  쓴다(1 bpp는 스텐실, 2 bpp는 4단계 커버리지, 8 bpp는 256단계). 4 bpp는 없다. 페이스는 글리프별 advance, 왼쪽 베어링,
  잉크 폭을 가진 메트릭 표(헤더 플래그 비트 0)를 가질 수 있으며, 이 경우 가변 폭이 된다.
  코드 포인트 목록에서 `mkfont.py`가 쓴 페이스는 플래그 비트 2도 설정한다(결합 표시는 펜을
  `max(0, -bearingX)`에 둔 채 저장된다).
- **자모 세트(jamo set)**(헤더 플래그 비트 1)는 위치별 자모 **조각(piece)**을
  `U+F0000 + 조각 번호`의 글리프로 저장하고, 코드 포인트 표 바로 뒤의 **JSET** 블록으로 음절을 조합한다.
  버전 1·2 블록은 클래스·벌 표를, 버전 3(JMAP)은 음절 매핑을 쓴다. 음절의 조각은 픽셀별 최댓값으로
  합친다(1 bpp에서는 비트 OR와 같다). JMAP은 일부 음절만 제공할 수도 있다.
  예를 들어 16 px, 1 bpp인 `svf/dos/NEODG16G.SVF`는 10,684바이트로 11,172개 음절을 합성한다(참고 문헌 1·2).
  조각을 만드는 빌더는 1 또는 2 bpp를 지원한다. ASCII, 기호와 개별 완성형 글리프도 함께 저장할 수 있다.
  호환 자모 U+3131..U+3163은 블록이 조각을 지정하면 그 조각으로 그려진다.
  JSET을 지원하지 않는 SVFN v3 리더는 저장된 일반 글리프만 사용할 수 있다.

두 종류 모두 **dy** 범위를 가질 수 있다. 자모 세트는 음절을 dy 0에서 합성한다(조각은 dy를 가질 수 없다).

**레이아웃(layout)**은 자모 세트의 벌 체계이다. 초성/종성 클래스, 초성/중성/종성 벌 표, 조각 표로 이루어진다. 이름이
있는 레이아웃은 `844`(DOS 8x4x4 표준), `844-ihnm`, `844-hbios24`, `844-hwp3`, `hwp1`, `1044-san`, `621`, `hanterm-johab`,
`hanterm-844`, `dkb-printer-7x2x2`, `dkb-printer-12x4x4`, `kyra-lok`, `mac-fbit-45sets`, `spec`, `adaptive[:NI,NM,NF]`이다.

한 문단으로 보는 지도: `mkfont.py`는 아웃라인 폰트에서 **완성형 페이스**를 굽고, `bdfface.py`/`johab844.py`는
비트맵 폰트에서 굽는다.
`jamoset.py`, `jamovec.py`, `svf_synth.py`는 **자모 세트**와 합성 페이스를 쓰고, `svfdy.py`는 기존 페이스의 **dy**를
편집하며, `tools/build/build_faces.py`와 `web/` 도구는 페이스를 다시 빌드하고 서비스한다. 도구별 자세한 내용은 다음과 같다.

- `mkfont.py`는 TTF/OTF에서 **완성형 페이스**를 쓴다(1/2/8 bpp, SVFN v3, 코드 포인트 목록 필요).
- `bdfface.py`는 한글 BDF와 ASCII BDF/HBF에서 **완성형 1 bpp 페이스**를 쓴다. `johab844.py`는 원시 8x4x4 Johab
  폰트로 **완성형 16x16 1 bpp 페이스**의 한글을 다시 그린다.
- `jamoset.py`는 DOS Johab 원시 폰트, hanterm BDF, Dokkaebi 프린터 FNT, Kyra `.BIT`, Mac HangulTalk `fbit` 리소스
  포크에서, 또는 아웃라인 폰트(`--from-ttf`)나 완성형 1 bpp 페이스(`--from-svf`)를 맞춰서 **자모 세트**(1 또는 2 bpp)를
  쓴다. `jamovec.py`는 폰트의 자모를 한 번 분리해 어떤 크기로든 렌더링하는 방식으로 **자모 세트**를 쓴다.
- `svfdy.py`는 기존 페이스의 **dy**를 편집한다. `svf_synth.py`는 C 테스트용 합성 페이스를 쓴다.
- `tools/build/build_faces.py`는 `svf/`의 페이스를 업스트림 폰트에서 다시 빌드한다(`tools/build/faces.tsv`, [recipes/svf-faces.ko.md](recipes/svf-faces.ko.md)).
- `web/` 도구는 WASM 선택기가 서비스하는 페이스를 인덱싱하고 복사한다.

## 9. 레시피: 입력 포맷에서 SVF로

입력 포맷별 지원 범위, 실행 예와 Maker 변환 경로는 [레시피](recipes.ko.md)를 참고한다.
TTF/OTF, TTC, 가변 폰트, Mac 폰트, BDF/PCF/HBF, DOS 원시 폰트와 기존 SVF를 다룬다.

<a id="도구에-남은-빈틈"></a>

<a id="도구에-남은-빈틈"></a>

## 10. 도구의 제약

- `mkfont.py`에는 `--unicode` 또는 `--chars-from`이 필요하며, 항상 메트릭 표를 쓴다.
  같은 전진 폭을 가진 글리프만 있어도 메트릭 표는 생략하지 않는다.
- `jamoset.py`의 옵션은 모드에 따라 적용 여부가 다르다. [`tools/jamoset.py`](tools/jamo-builders.ko.md#toolsjamosetpy)의 모드별 표를 참고한다.
- `jamoset.py --from-ttf --binarize mono`와 마스크 폰트 경로는 freetype-py와 uharfbuzz가 모두 필요하다.
  마스크 없이 `--binarize threshold|ridge` 또는 `--bpp 2`를 쓰는 아웃라인 경로는 fontTools를 사용한다.
- `mkfont.py`가 FreeType으로 여는 비트맵 폰트는 내장 스트라이크 크기를 사용한다.
  더 작은 비트맵이 필요하면 `svfscale.py`를 쓴다. 스트라이크 탐지는 `maker/detect.py`의 `bitmap_strikes`가 담당한다.
- `hwpfont.py`는 HWP `.HFT`를 지원하지 않는다. 지원하는 `.SFT`, `.PFT`, `.FNT`와 원시 덤프의 조건은 [`tools/hwpfont.py`](tools/legacy-readers.ko.md#toolshwpfontpy)를 참고한다.
- `svfscale.py --bpp 2`는 더 큰 1 bpp 비트맵을 축소한다. 같은 크기의 1 bpp 비트맵에서 중간 커버리지를 복원하는 기능은 없다.
  `mkfont.py --bpp 2`는 BDF/PCF도 열지만, 원래 이진 비트맵에 없던 가장자리 정보를 복원하지는 않는다.
  `jamoset.py --bpp 2`는 `--from-ttf`만 받으므로 비트맵에서 2 bpp 자모 세트를 직접 맞추지는 못한다.
- `mkfont.py --probe`는 주어진 크기의 잉크에 맞는 셀을 구하고, `--fit-cell`은 주어진 셀에 맞게 크기를 줄인다.
  대상 디스플레이의 줄 간격과 셀 크기는 호출자가 정해야 한다.
- 공통 라이브러리 API는 없다. `bdfface.build`, `jamoexc.build`, `svf2ttf.build_ttf`처럼 반환값을 주는 개별 함수는 있다.
  Maker는 `maker/toolrun.py`를 통해 도구를 하위 프로세스로 실행한다. 입력 탐지와 커버리지 보고는
  `maker/detect.py` 및 [Maker 데스크톱](maker-desktop.ko.md)을 참고한다.

## 11. 참고 문헌

1. [Unicode Standard: Hangul syllables](https://www.unicode.org/versions/Unicode16.0.0/core-spec/chapter-3/#G3307)
2. [Unicode: CP949 mapping](https://www.unicode.org/Public/MAPPINGS/VENDORS/MICSFT/WINDOWS/CP949.TXT)
3. [Pillow: ImageFont.truetype](https://pillow.readthedocs.io/en/stable/reference/ImageFont.html#PIL.ImageFont.truetype)
4. [FreeType: Glyph Retrieval](https://freetype.org/freetype2/docs/reference/ft2-glyph_retrieval.html)
5. [OpenType: EBDT](https://learn.microsoft.com/en-us/typography/opentype/spec/ebdt)
6. [OpenType: EBLC](https://learn.microsoft.com/en-us/typography/opentype/spec/eblc)
7. [OpenType: cmap](https://learn.microsoft.com/en-us/typography/opentype/spec/cmap)
8. [SIL Open Font License 1.1](https://openfontlicense.org/open-font-license-official-text/)
9. [MAME: graphics layout definitions](https://raw.githubusercontent.com/mamedev/mame/master/src/emu/drawgfx.h)
10. [MAME: SPC-1500 driver](https://raw.githubusercontent.com/mamedev/mame/master/src/mame/samsung/spc1500.cpp)
11. [Adobe: Glyph Bitmap Distribution Format (BDF) 2.2](https://adobe-type-tools.github.io/font-tech-notes/pdfs/5005.BDF_Spec.pdf)
12. [iolo: 8x4x4 fonts](https://github.com/iolo/8x4x4-fonts)

## 옮긴 절

이 문서는 `docs/tools/` 아래의 주제별 문서들로 나뉘었다. 예전 절·도구 앵커로 오는 링크는 아래 해당 행에 닿는다.

| `docs/tools.ko.md`의 예전 앵커 | 지금 위치 |
|---|---|
| <a id="2-핵심-빌더"></a>`#2-핵심-빌더` | [2. 핵심 빌더](tools/face-builders.ko.md) |
| <a id="toolsmkfontpy"></a>`#toolsmkfontpy` | [`tools/mkfont.py`](tools/face-builders.ko.md#toolsmkfontpy) |
| <a id="toolsbdffacepy"></a>`#toolsbdffacepy` | [`tools/bdfface.py`](tools/face-builders.ko.md#toolsbdffacepy) |
| <a id="toolsjohab844py"></a>`#toolsjohab844py` | [`tools/johab844.py`](tools/face-builders.ko.md#toolsjohab844py) |
| <a id="toolsmacfbit_svfpy"></a>`#toolsmacfbit_svfpy` | [`tools/macfbit_svf.py`](tools/face-builders.ko.md#toolsmacfbit_svfpy) |
| <a id="toolssvf_synthpy"></a>`#toolssvf_synthpy` | [`tools/svf_synth.py`](tools/face-builders.ko.md#toolssvf_synthpy) |
| <a id="toolssvfdypy"></a>`#toolssvfdypy` | [`tools/svfdy.py`](tools/face-transforms.ko.md#toolssvfdypy) |
| <a id="toolssvfscalepy"></a>`#toolssvfscalepy` | [`tools/svfscale.py`](tools/face-transforms.ko.md#toolssvfscalepy) |
| <a id="toolssvf2to3py"></a>`#toolssvf2to3py` | [`tools/svf2to3.py`](tools/face-transforms.ko.md#toolssvf2to3py) |
| <a id="toolssvf2ttfpy"></a>`#toolssvf2ttfpy` | [`tools/svf2ttf.py`](tools/face-transforms.ko.md#toolssvf2ttfpy) |
| <a id="toolsjamosetpy"></a>`#toolsjamosetpy` | [`tools/jamoset.py`](tools/jamo-builders.ko.md#toolsjamosetpy) |
| <a id="toolsjamovecpy"></a>`#toolsjamovecpy` | [`tools/jamovec.py`](tools/jamo-builders.ko.md#toolsjamovecpy) |
| <a id="3-맞춤-및-분리-모듈명령줄-없음"></a>`#3-맞춤-및-분리-모듈명령줄-없음` | [3. 맞춤 및 분리 모듈(명령줄 없음)](tools/jamo-builders.ko.md#3-맞춤-및-분리-모듈명령줄-없음) |
| <a id="toolsjamoaapy"></a>`#toolsjamoaapy` | [`tools/jamoaa.py`](tools/jamo-builders.ko.md#toolsjamoaapy) |
| <a id="toolsjamoadaptpy"></a>`#toolsjamoadaptpy` | [`tools/jamoadapt.py`](tools/jamo-builders.ko.md#toolsjamoadaptpy) |
| <a id="toolsjamofitpy"></a>`#toolsjamofitpy` | [`tools/jamofit.py`](tools/jamo-builders.ko.md#toolsjamofitpy) |
| <a id="toolsjamosegpy"></a>`#toolsjamosegpy` | [`tools/jamoseg.py`](tools/jamo-builders.ko.md#toolsjamosegpy) |
| <a id="toolsjamohybridpy"></a>`#toolsjamohybridpy` | [`tools/jamohybrid.py`](tools/jamo-hybrid-and-patch.ko.md#toolsjamohybridpy) |
| <a id="toolsjamonetpy"></a>`#toolsjamonetpy` | [`tools/jamonet.py`](tools/jamo-hybrid-and-patch.ko.md#toolsjamonetpy) |
| <a id="toolstrain_jamohybridpy"></a>`#toolstrain_jamohybridpy` | [`tools/train_jamohybrid.py`](tools/jamo-hybrid-and-patch.ko.md#toolstrain_jamohybridpy) |
| <a id="toolsjamofillpy"></a>`#toolsjamofillpy` | [`tools/jamofill.py`](tools/jamo-hybrid-and-patch.ko.md#toolsjamofillpy) |
| <a id="toolsjamomergepy"></a>`#toolsjamomergepy` | [`tools/jamomerge.py`](tools/jamo-hybrid-and-patch.ko.md#toolsjamomergepy) |
| <a id="toolsjamoexcpy"></a>`#toolsjamoexcpy` | [`tools/jamoexc.py`](tools/jamo-hybrid-and-patch.ko.md#toolsjamoexcpy) |
| <a id="4-검사와-확인"></a>`#4-검사와-확인` | [4. 검사와 확인](tools/inspection-and-build.ko.md#4-검사와-확인) |
| <a id="toolsfacecheckpy"></a>`#toolsfacecheckpy` | [`tools/facecheck.py`](tools/inspection-and-build.ko.md#toolsfacecheckpy) |
| <a id="toolsfontmetricspy"></a>`#toolsfontmetricspy` | [`tools/fontmetrics.py`](tools/inspection-and-build.ko.md#toolsfontmetricspy) |
| <a id="toolssvflinepy"></a>`#toolssvflinepy` | [`tools/svfline.py`](tools/inspection-and-build.ko.md#toolssvflinepy) |
| <a id="toolsvesa_linespy"></a>`#toolsvesa_linespy` | [`tools/vesa_lines.py`](tools/inspection-and-build.ko.md#toolsvesa_linespy) |
| <a id="toolsdoc_figures_jamopy"></a>`#toolsdoc_figures_jamopy` | [`tools/doc_figures_jamo.py`](tools/inspection-and-build.ko.md#toolsdoc_figures_jamopy) |
| <a id="toolsdoc_figures_splitpy"></a>`#toolsdoc_figures_splitpy` | [`tools/doc_figures_split.py`](tools/inspection-and-build.ko.md#toolsdoc_figures_splitpy) |
| <a id="toolsdoc_figures_jamoguidepy"></a>`#toolsdoc_figures_jamoguidepy` | [`tools/doc_figures_jamoguide.py`](tools/inspection-and-build.ko.md#toolsdoc_figures_jamoguidepy) |
| <a id="toolsdoc_figures_aapy"></a>`#toolsdoc_figures_aapy` | [`tools/doc_figures_aa.py`](tools/inspection-and-build.ko.md#toolsdoc_figures_aapy) |
| <a id="toolsdoc_figures_x11py"></a>`#toolsdoc_figures_x11py` | [`tools/doc_figures_x11.py`](tools/inspection-and-build.ko.md#toolsdoc_figures_x11py) |
| <a id="toolsdoc_figures_macpy"></a>`#toolsdoc_figures_macpy` | [`tools/doc_figures_mac.py`](tools/inspection-and-build.ko.md#toolsdoc_figures_macpy) |
| <a id="5-빌드-스크립트"></a>`#5-빌드-스크립트` | [5. 빌드 스크립트](tools/inspection-and-build.ko.md#5-빌드-스크립트) |
| <a id="toolsbuildbuild_facespy"></a>`#toolsbuildbuild_facespy` | [`tools/build/build_faces.py`](tools/inspection-and-build.ko.md#toolsbuildbuild_facespy) |
| <a id="toolsbuildfacestsv"></a>`#toolsbuildfacestsv` | [`tools/build/faces.tsv`](tools/inspection-and-build.ko.md#toolsbuildfacestsv) |
| <a id="6-웹wasm-선택기"></a>`#6-웹wasm-선택기` | [6. 웹(WASM 선택기)](tools/inspection-and-build.ko.md#6-웹wasm-선택기) |
| <a id="webbuildsh"></a>`#webbuildsh` | [`web/build.sh`](tools/inspection-and-build.ko.md#webbuildsh) |
| <a id="webcopyfacespy"></a>`#webcopyfacespy` | [`web/copyfaces.py`](tools/inspection-and-build.ko.md#webcopyfacespy) |
| <a id="webmkindexpy"></a>`#webmkindexpy` | [`web/mkindex.py`](tools/inspection-and-build.ko.md#webmkindexpy) |
| <a id="7-파일-안의-폰트를-찾아-잘라-내기"></a>`#7-파일-안의-폰트를-찾아-잘라-내기` | [7. 파일 안의 폰트를 찾아 잘라 내기](tools/extraction.ko.md#7-파일-안의-폰트를-찾아-잘라-내기) |
| <a id="toolsbinscanpy"></a>`#toolsbinscanpy` | [`tools/binscan.py`](tools/extraction.ko.md#toolsbinscanpy) |
| <a id="toolsmsx1_harvestpy"></a>`#toolsmsx1_harvestpy` | [`tools/msx1_harvest.py`](tools/extraction.ko.md#toolsmsx1_harvestpy) |
| <a id="toolsmsxfontpy"></a>`#toolsmsxfontpy` | [`tools/msxfont.py`](tools/extraction.ko.md#toolsmsxfontpy) |
| <a id="toolsnkpspecpy"></a>`#toolsnkpspecpy` | [`tools/nkpspec.py`](tools/extraction.ko.md#toolsnkpspecpy) |
| <a id="toolshangulbiospy"></a>`#toolshangulbiospy` | [`tools/hangulbios.py`](tools/extraction.ko.md#toolshangulbiospy) |
| <a id="toolsrawcarvepy"></a>`#toolsrawcarvepy` | [`tools/rawcarve.py`](tools/extraction.ko.md#toolsrawcarvepy) |
| <a id="toolsos2dbcspy"></a>`#toolsos2dbcspy` | [`tools/os2dbcs.py`](tools/extraction.ko.md#toolsos2dbcspy) |
| <a id="toolstbmfontpy"></a>`#toolstbmfontpy` | [`tools/tbmfont.py`](tools/extraction.ko.md#toolstbmfontpy) |
| <a id="toolsdoc_figures_windowspy"></a>`#toolsdoc_figures_windowspy` | [`tools/doc_figures_windows.py`](tools/extraction.ko.md#toolsdoc_figures_windowspy) |
| <a id="toolsdoc_figures_sambopy"></a>`#toolsdoc_figures_sambopy` | [`tools/doc_figures_sambo.py`](tools/extraction.ko.md#toolsdoc_figures_sambopy) |
| <a id="toolsdoc_figures_hbiospy"></a>`#toolsdoc_figures_hbiospy` | [`tools/doc_figures_hbios.py`](tools/extraction.ko.md#toolsdoc_figures_hbiospy) |
| <a id="8-레거시-포맷-리더"></a>`#8-레거시-포맷-리더` | [8. 레거시 포맷 리더](tools/legacy-readers.ko.md#8-레거시-포맷-리더) |
| <a id="toolsmacfbit3py"></a>`#toolsmacfbit3py` | [`tools/macfbit3.py`](tools/legacy-readers.ko.md#toolsmacfbit3py) |
| <a id="toolshwpfontpy"></a>`#toolshwpfontpy` | [`tools/hwpfont.py`](tools/legacy-readers.ko.md#toolshwpfontpy) |
| <a id="toolsmacsfntpy"></a>`#toolsmacsfntpy` | [`tools/macsfnt.py`](tools/legacy-readers.ko.md#toolsmacsfntpy) |

---

[프로젝트 개요](../README.ko.md) · [레시피](recipes.ko.md) · [SVF 명세](../spec/SVF.ko.md)
