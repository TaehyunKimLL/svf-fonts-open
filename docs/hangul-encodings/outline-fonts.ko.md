[English](outline-fonts.md) | **한국어**

# 아웃라인 폰트와 한글

상위: [한글 인코딩 입문](../hangul-encodings.ko.md) · 관련 문서: [아웃라인 폰트 레시피](../recipes/outline-fonts.ko.md), [Windows 비트맵 스트라이크](../recipes/windows.ko.md), [자모 분리](../jamo-split.ko.md)

본문인 [한글 인코딩 입문](../hangul-encodings.ko.md)은 8비트 ROM에서 X11 BDF, OS/2 DBCS 파일까지 고정 크기 비트맵
폰트를 따라갔다. 1980년대 후반부터 탁상출판(DTP), 워드프로세서, 현대 운영체제는 픽셀 격자 대신 수학적 곡선을 저장해
인쇄·화면 해상도에 맞춰 확대·축소할 수 있는 **아웃라인(벡터) 폰트**로 옮겨 갔다. 한글은 비트맵에서와 같은 규모 문제를
아웃라인에서도 겪었다. 원래 256글리프 라틴 알파벳용으로 설계된 형식에 수천 자의 음절과 한자를 담아야 했기 때문이다.
1차 명세나 저장소에서 확인하지 못한 세부는 *미확인(unverified)*으로 표시한다.

## 목차

1. [PostScript, Type 1, OCF와 CID 키드 폰트](#1-postscript-type-1-ocf와-cid-키드-폰트)
2. [한/글 (HWP) 2.x와 자체 아웃라인 폰트](#2-한글-hwp-2x와-자체-아웃라인-폰트)
3. [TrueType, 내장 비트맵과 합성 글리프](#3-truetype-내장-비트맵과-합성-글리프)
4. [OpenType, 한글 셰이핑과 CJK 슈퍼패밀리](#4-opentype-한글-셰이핑과-cjk-슈퍼패밀리)
5. [아웃라인 폰트가 이 저장소와 이어지는 지점](#5-아웃라인-폰트가-이-저장소와-이어지는-지점)
6. [참고 문헌](#6-참고-문헌)

---

## 1. PostScript, Type 1, OCF와 CID 키드 폰트

Adobe의 페이지 기술 언어 **PostScript**(1984)는 초기 레이저 프린터와 DTP 이미지세터의 표준이었다 [1][2]. 그러나
동아시아 글꼴을 실용적으로 다루기까지 아웃라인 형식을 두 차례나 다시 설계해야 했다.

- **Type 1과 Type 3 (256칸의 병목).** 표준 **Type 1** 폰트는 힌팅이 붙은 3차 베지에 곡선 윤곽을 저장하고, **Type 3**
  폰트는 Type 1 힌팅 없이 임의의 PostScript 그리기 프로시저(비트맵 포함)를 허용한다 [1][4]. 둘 다 8비트 문자 코드를
  256칸 `Encoding` 벡터로 매핑한다. KS X 1001 음절 2,350자와 한자 4,888자(또는 현대 한글 11,172자 전부)는 256칸에
  들어가지 않는다 [2].
- **OCF / Type 0 합성 폰트.** Adobe의 첫 해법은 **Type 0** 합성 폰트(**OCF**, Original Composite Font)였다. 상위
  컨테이너 폰트가 다중 바이트 입력 코드를 수십 개의 256글리프 하위 Type 1 폰트로 분배하는 구조다 [2][4]. 동작은 했지만
  한글 서체 하나를 수많은 하위 폰트로 쪼개야 해서 크고 관리하기 어려웠다 [2].
- **CID 키드 폰트와 `Adobe-Korea1`.** Adobe는 OCF를 **CID 키드 폰트**(Type 0 래퍼 안의 `CIDFont` + `CMap`)로 대체했다
  [2][4]. 인코딩별 하위 폰트 대신 모든 글리프에 표준 **문자 모음(Character Collection)**의 정수 번호 **CID**(Character
  Identifier)를 붙이고, 외부 **CMap**이 임의의 바이트 인코딩을 그 CID로 변환한다.
  - **`Adobe-Korea1`**(보충판 `0`, `1`, `2`, 현대 작업에서는 **`Adobe-KR-9`**로 대체)은 KS X 1001 기호·한글 음절·자모·한자의
    표준 CID 번호 체계를 정의한다 [2][3].
  - **`KSC-EUC-H`**(가로 쓰기 EUC-KR)나 **`UniKS-UTF16-H`**(가로 쓰기 UTF-16) 같은 **CMap**이 윤곽 데이터를 복제하지 않고
    입력 스트림을 `Adobe-Korea1` CID로 매핑한다 [2][3].
- **한국 DTP 프린터, 1세대 폰트 회사와 "한글 폰트박스".** 1990년대 한국 매킨토시 DTP(QuarkXPress, PageMaker, Apple
  LaserWriter, QMS PostScript 프린터) 현장에서는 **산돌**, **윤디자인**, **한양**, **태시스템** 같은 1세대 국내 서체 회사가
  고해상도 인쇄용 PostScript Type 1 / OCF / CID 한글 서체를 공급했다 [5]. 인쇄할 때마다 수 메가바이트짜리 한글 아웃라인
  폰트를 LocalTalk나 직렬 회선으로 프린터에 내려보내면 출력이 극도로 느렸기 때문에, 고급 한글 PostScript 레이저 프린터
  ("2바이트 프린터")와 이미지세터에는 프린터 측 PostScript 윤곽을 상주시키는 내장 ROM 보드나 외장·내장 폰트 하드디스크
  장치, 이른바 **한글 폰트박스(Font Box)**를 달아 썼다 [5]. (이후 "폰트박스"는 박스형 CD 폰트 패키지나 현대 모바일·웹
  폰트 앱을 가리키는 이름으로도 쓰였다. 1990년대 프린터 폰트박스 개별 제품의 정확한 하드웨어 규격과 모델 목록은 여기서
  *미확인*이다.)

---

## 2. 한/글 (HWP) 2.x와 자체 아웃라인 폰트

Windows TrueType이 국내에 보편화되기 전, 한글과컴퓨터의 워드프로세서 **아래아한글(한/글, HWP)**은 DOS와 초기 Windows
3.x용 HWP 2.x부터 자체 확대·축소 글꼴 형식인 **`.HFT`**를 실었다 [6].

- **파일 이름과 헤더.** 초기 HWP 2.x 배포판에는 `HANMJ.HFT`(명조), `HANGT.HFT`(고딕), `HANSM.HFT`(샘물)와 신명조 계열
  (`FLSMJ.HFT`, `SPSMJ.HFT` 등)이 들어 있었다 [6]. 이 저장소가 HWP 3.0 CD 파일을 직접 확인한 결과, `"HWP 2.0 font file"`
  또는 `"Han Unified Font File 1.0"` 헤더를 가진 `.HFT` 파일 160개가 확인되었다([HWP 1.x와 2.x 폰트](../recipes/dos-fonts.ko.md#hwp-1x와-2x-폰트)).
- **자모 조합형 벡터 형식을 택한 이유.** 1990년대 초 DOS PC는 RAM과 플로피·하드 디스크 용량이 빠듯했지만, 아래아한글은
  현대 한글 11,172자와 옛한글까지 지원해야 했다. 모든 음절의 완성 윤곽을 저장할 수 없었으므로 HWP 2.x의 `.HFT`는 자모
  조각의 벡터·획 정보를 담아 두고 화면(그래픽 모드)과 도트·레이저 프린터 출력 시 실시간으로 조합했다 [6]. (`.HFT`는
  비공개 형식이어서 내부 곡선 부호화 세부나 후기 `.HFT`에서 완성형 윤곽과 자모 조각을 어떻게 혼용했는지는 여기서
  *미확인*이며, 이 저장소의 도구는 `.HFT`를 해독하지 않는다.)
- **TrueType으로의 전환.** Windows 95와 TrueType이 자리 잡으면서 `.TTF`는 모든 응용 프로그램이 공유할 수 있었지만 `.HFT`는
  아래아한글 안에서만 쓸 수 있었다. 최신 한컴오피스도 옛 공공 문서의 줄바꿈 호환성을 유지하기 위해 `HMKSM.HFT` 같은
  전통 `.HFT` 폰트를 선택 옵션 뒤에 남겨 두고, 일반 문서에는 `.TTF`/`.OTF`를 쓴다 [6].

---

## 3. TrueType, 내장 비트맵과 합성 글리프

Apple은 1980년대 후반 Adobe Type 1의 대안으로 **TrueType**을 개발했고 Microsoft와 교차 라이선스해 Windows 3.1(1992)에
탑재했다 [7]. TrueType은 **`sfnt`** 컨테이너 안의 **`glyf`** 표에 2차 B-스플라인 윤곽을 담고, 스택 기반 바이트코드
**힌팅** 엔진(`fpgm`, `prep`, `cvt`)으로 획을 픽셀 경계에 맞춘다 [7][8].

- **Windows 3.1 / 95 한글 기본 폰트와 내장 비트맵.** 한글 Windows 3.1과 Windows 95는 핵심 TrueType 네 가족 — **굴림**,
  **돋움**, **바탕**, **궁서**(한양정보통신 등과 제작해 `gulim.ttc`, `batang.ttc` 컬렉션으로 배포)를 기본 탑재했다 [9].
  1990년대 72–96 dpi VGA/SVGA CRT 모니터의 9–16 pt 작은 크기에서는 TrueType 힌팅으로도 복잡한 한글 윤곽을 깨끗하게
  래스터화하기 어려웠다. 그래서 Microsoft는 `.ttc` 안에 사람이 직접 다듬은 1 bpp 비트맵 **스트라이크**를 **`EBLC`**
  (Embedded Bitmap Location)와 **`EBDT`**(Embedded Bitmap Data) 표(Apple Mac에서는 `bloc`/`bdat`)로 함께 넣었다 [8].
  작은 크기(Windows 95: 12–21, 24, 25 ppem; Windows XP: 11–21, 24, 25 ppem)에서는 윤곽을 건너뛰고 내장 비트맵을
  그대로 그렸다 — [Windows TrueType 내장 비트맵 스트라이크](../recipes/windows.ko.md#windows-truetype-내장-스트라이크-95와-xp) 참고.
- **자모 조각으로서의 합성 글리프 (`glyf` component).** TrueType `glyf` 표는 **합성 글리프**가 다른 글리프의 ID와
  `(x, y)` 오프셋·변환을 참조하도록 허용한다 [8]. **나눔**, **KoPub**, **D2Coding**, **Galmuri** 같은 많은 현대 한글
  TrueType 폰트는 11,172자를 일일이 그리지 않고(특히 KS 밖 8,822자) 자모 조각 하위 글리프를 조합한 `glyf` 합성 글리프로
  구성한다(특정 상용 배포판의 KoPub·D2Coding이 11,172자 전체에 합성을 쓰는지 KS 밖만 쓰는지는 배포판마다 다르며, 이
  저장소는 입력 파일마다 `fontTools`로 합성 구조를 직접 확인한다 — [이미 자모를 가진 TrueType 폰트](../recipes/outline-fonts.ko.md#이미-자모를-가진-truetype-폰트)).
  이 저장소에서는 이런 컴포넌트 윤곽(그리고 Mac 7.1.2/7.5.3 조각·스트라이크 쌍)을 자모 분리 품질을 재는 픽셀 단위
  **정답(ground truth)**으로도 활용한다 — [자모 분리](../jamo-split/learned-split.ko.md#71-정답-자료).

---

## 4. OpenType, 한글 셰이핑과 CJK 슈퍼패밀리

**OpenType**(1996년부터 Microsoft와 Adobe가 공동 개발)은 `sfnt` 컨테이너 안에 TrueType과 PostScript를 통합했다 [8].

- **`glyf` 대 `CFF` 윤곽.** OpenType 파일은 `glyf` 표의 TrueType 2차 윤곽(보통 `.ttf`)이나 **`CFF`**/`CFF2`(Compact Font
  Format, 보통 `.otf`, CJK에서는 주로 CID 키드) 표의 PostScript 3차 윤곽 중 하나를 담는다 [2][8].
- **한글 셰이핑 (`ccmp`, `ljmo`, `vjmo`, `tjmo`)과 옛한글.** 현대 한글은 완성형 유니코드 코드 포인트(`U+AC00..U+D7A3`)가
  있어 `cmap`으로 바로 매핑할 수 있지만, **옛한글**은 가능한 조합이 수백만 가지여서 완성형 블록이 없다. 유니코드는 옛한글을
  결합 자모 열(`U+1100..U+11FF`, 한글 자모 확장-A `U+A960..U+A97F`, 확장-B `U+D7B0..U+D7FF`)로 부호화하고, OpenType
  **`GSUB`** 표가 셰이핑 엔진(HarfBuzz, DirectWrite, Core Text)에 다음 네 피처로 조합 규칙을 제공한다 [10].
  - **`ccmp`** (Glyph Composition/Decomposition): 가장 먼저 실행되어 기본 자모 묶음·분해를 처리한다.
  - **`ljmo`** (Leading Jamo Forms): 초성의 위치별 모양을 고른다.
  - **`vjmo`** (Vowel Jamo Forms): 중성의 위치별 모양을 고른다.
  - **`tjmo`** (Trailing Jamo Forms): 종성의 위치별 모양을 고른다.
- **범CJK 슈퍼패밀리와 가변 폰트.** OpenType의 폰트당 65,535글리프 한도 덕분에 Adobe **본고딕(Source Han Sans)**과
  Google **Noto Sans CJK**(한국어·일본어·간체·번체 전체와 현대 한글·옛한글 자모 셰이핑을 한 설계로 아우르는 슈퍼패밀리)가
  가능해졌다 [11]. **OpenType 가변 폰트**(`fvar`, `gvar`/`CFF2`)는 굵기(`wght`) 같은 연속 축을 한 파일에 담으며, 비트맵
  래스터화 전에 `fontTools.varLib.instancer` 등으로 정적 인스턴스를 잘라 쓴다 [12].

---

## 5. 아웃라인 폰트가 이 저장소와 이어지는 지점

SVF는 미리 래스터화한 비트맵 형식이므로 아웃라인 폰트는 이 저장소에 두 갈래로 들어온다. 첫째는 **래스터화**로,
완성형 1/2/8 bpp 페이스(`mkfont.py`), 축소 페이스(`svfscale.py`), 자모 세트(`jamoset.py`, `jamohybrid.py`, `jamovec.py`)를
만들며 가변 폰트 인스턴스 추출과 `.ttc`/`.otc` 분리를 포함한다([아웃라인 폰트 레시피](../recipes/outline-fonts.ko.md)).
둘째는 **자모 조각 정답(ground truth)**으로, 합성 `glyf` 윤곽과 `GSUB` 자모 셰이핑 폰트가 `jamovec.py --components`,
`--mask-font`, 학습 분리 평가에 정확한 조각 경계를 제공한다([자모 분리](../jamo-split.ko.md)).

---

## 6. 참고 문헌

[1] [Adobe Type 1 Font Format Specification (PDF)](https://adobe-type-tools.github.io/font-tech-notes/pdfs/T1_SPEC.pdf) 및 [Adobe Font Technical Notes](https://adobe-type-tools.github.io/font-tech-notes/)  
[2] Ken Lunde, *CJKV Information Processing*, 2nd ed., O'Reilly Media, 2008 (PostScript Type 1/3, OCF/Type 0, CID 키드 폰트, Adobe-Korea1, CMap, TrueType·OpenType CJK).  
[3] [Adobe CMap Resources (`KSC-EUC-H`, `UniKS-UTF16-H`)](https://github.com/adobe-type-tools/cmap-resources) 및 [Adobe-KR 문자 모음](https://github.com/adobe-type-tools/Adobe-KR)  
[4] [Wikipedia: PostScript fonts](https://en.wikipedia.org/wiki/PostScript_fonts) 및 [Wikipedia: CID-keyed font](https://en.wikipedia.org/wiki/CID-keyed_font)  
[5] [전자신문: 국내 DTP·폰트·전산화 역사](https://www.etnews.com/201209110614)  
[6] [한글과컴퓨터 공식 문서](https://www.hancom.com/) 및 저장소 파일 조사([HWP 1.x와 2.x 폰트](../recipes/dos-fonts.ko.md#hwp-1x와-2x-폰트))  
[7] [Wikipedia: TrueType](https://en.wikipedia.org/wiki/TrueType) 및 [Apple TrueType Reference Manual](https://developer.apple.com/fonts/TrueType-Reference-Manual/)  
[8] [Microsoft OpenType 명세: `glyf`](https://learn.microsoft.com/en-us/typography/opentype/spec/glyf), [`EBLC`](https://learn.microsoft.com/en-us/typography/opentype/spec/eblc), [`EBDT`](https://learn.microsoft.com/en-us/typography/opentype/spec/ebdt), [`CFF`](https://learn.microsoft.com/en-us/typography/opentype/spec/cff)  
[9] [Microsoft Typography: Batang](https://learn.microsoft.com/en-us/typography/font-list/batang) 및 [Gulim](https://learn.microsoft.com/en-us/typography/font-list/gulim)  
[10] [Microsoft OpenType: 한글 셰이핑 명세 (`ccmp`, `ljmo`, `vjmo`, `tjmo`)](https://learn.microsoft.com/en-us/typography/script-development/hangul)  
[11] [Adobe Source Han Sans](https://github.com/adobe-fonts/source-han-sans) 및 [Google Noto CJK](https://github.com/notofonts/noto-cjk)  
[12] [Microsoft OpenType 가변 폰트 개요](https://learn.microsoft.com/en-us/typography/opentype/spec/otvaroverview) 및 [fontTools `varLib.instancer`](https://fonttools.readthedocs.io/en/latest/varLib/instancer.html)

---

상위: [한글 인코딩 입문](../hangul-encodings.ko.md) · 다음: [조합형과 자모 세트](../jamo-sets.ko.md)
