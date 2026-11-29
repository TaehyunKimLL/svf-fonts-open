[English](jamo-split.md) | **한국어**

# 자모 분리: 완성형 글꼴에서 조합형 만들기

[완성형](glossary.ko.md#완성형과-조합형-precomposed-and-combining) 글꼴은 음절마다 글자 전체를 그린다. 조합형([자모 세트](glossary.ko.md#자모-세트-jamo-set))은 초성·중성·종성 [**조각**](glossary.ko.md#조각-piece)을 몇 [**벌**](glossary.ko.md#벌-set)로 저장하고 음절마다
두세 개를 겹쳐 그린다([자모 세트](jamo-sets.ko.md)). **자모 분리**는 완성형 글꼴에서 원래 저장되지 않았던 조각을 되찾는
과정이다. 이 문서들은 이 저장소의 도구가 자모 분리를 수행하는 방법, 원본 종류별 결과, 약점, 앞선 시도의 교훈, 그리고
2026년 11월의 학습한 분리를 다룬다. 실제 OFL 폰트로 명령을 따라 해 보려면
[자모 분리 실습 가이드](jamo-split-guide.ko.md)를 본다.

1–4장과 8장 수치는 이 저장소 도구로 측정했거나 레시피 문서에서 인용했다. 6장, 7장, 그리고 "연구에서"라고 표시한 수치는 일부
독점 글꼴이 포함된 이전 연구 실행 결과로 이 저장소에서 재현할 수 없다. 그림은 `ttf/`의 OFL 글꼴(나눔고딕 Regular, Neo둥근모,
Neo둥근모 Pro)만으로 `python3 -I tools/doc_figures_split.py`가 생성하며 `--check`가 바이트 단위로 검증한다.

## 차례

| 문서 | 다루는 내용 |
|---|---|
| [1–2. 문제와 맞춤 동작 방식](jamo-split/fitting.ko.md) | 문제 정의, 작은 크기와 획 닿음이 어려운 이유, 도구와 메이커 경로, 목표 글자, 레이아웃과 적응형 분할, 1 bpp·2 bpp·벡터·맥 HangulTalk 맞춤, 축소와 예외, 측도 |
| [3–4. 벌 수 정하기와 경우별 처리](jamo-split/sets-and-cases.ko.md) | 벌 체계와 한도, 바이트 대 IoU 측정 곡선, `jamomerge.py` 예산 맞춤, 벌 늘리기 vs LIST, 어림 규칙, 조각 글꼴·완성형·빈 중성 ㅡ·ROM·맥·2 bpp 결과 |
| [5–6. 한계와 배운 점](jamo-split/limits-and-lessons.ko.md) | 알려진 약점 10가지(작은 크기, IoU와 정체, 빈 조각, 비조합 디자인, 겹모음·겹받침, 2 bpp, 추정 음절, 한도, 속도, 경로 차이)와 2026-10/11 시도 연표 |
| [7. 학습한 분리(연구, 2026-11)](jamo-split/learned-split.ko.md) | 애플·굴림 정답 자료, 픽셀 맞춤의 한계, 190만 매개변수 U-Net 모델, 혼합 벌 묶기, 정체 관문(가로획·곁획), 크기 대 정확도, JSET BIG, `tools/jamohybrid.py` v1/v2, 남은 문제 |

이 문서에 남은 절: [8. 실무 지침](#8-실무-지침) · [9. 참고 자료와 링크](#9-참고-자료와-링크) · [옮긴 절](#옮긴-절).

## 8. 실무 지침

```mermaid
flowchart TD
  A["완성형 글꼴 + 대상<br/>(메모리, 크기, bpp)"] --> B{"완성형을 담을<br/>메모리가 있나?"}
  B -->|"있고, 2,350자로 충분"| KP["완성형 유지"]
  B -->|"없거나 11,172자 필요"| C{"원본 종류"}
  C -->|"DOS 조합형 원본 파일"| D["그 글꼴의 체계를 바로 읽음<br/>(jamoset --layout 844 FILE: 맞춤 없음)"]
  C -->|"합성 TTF"| E["jamovec master --components"]
  C -->|"비트맵 / ROM / 윤곽선"| S{"자모 세트의<br/>메모리 예산 (3.5)"}
  S -->|"빠듯함: 약 12-20 KB"| F1["621 또는 844"]
  S -->|"약 20-40 KB"| F2["adaptive:12,8,6<br/>또는 16,12,8"]
  S -->|"품질 우선"| F3["adaptive (상한 32,24,12<br/>또는 32,24,16)"]
  F1 --> G{"평균 IoU"}
  F2 --> G
  F3 --> G
  G -->|">= 0.98: 원본이<br/>조각의 OR"| H["유지; 메모리가 중요하면<br/>더 작은 체계도 시도"]
  G -->|"그 아래, 상한을 올리면<br/>아직 오름 (3.2)"| UP["다음 상한으로;<br/>포맷이 막을 때만 BIG"]
  G -->|"0.9 - 0.98, 이득이 평평"| FL["유지; 자주 쓰는<br/>음절은 LIST"]
  G -->|"맞는 상한에서도 < 0.9"| J{"16 px 이하이거나<br/>조각으로 만들지 않은 디자인?"}
  UP --> G
  J -->|예| K["완성형, 또는 작은 체계<br/>+ 자주 쓰는 음절의 LIST"]
  J -->|아니오| L["가장 큰 상한; jamomerge<br/>--points로 예산까지 (3.3)"]
  H --> M["눈으로 확인: svfline / 피커;<br/>호환 자모와 ㅡ 확인"]
  FL --> M
  K --> M
  L --> M
  M --> N{"예산 초과?"}
  N -->|예| R["jamomerge --points (3.3)"]
  R --> M
  N -->|아니오| Q{"자주 쓰는 음절 몇 개가 틀렸나?"}
  Q -->|예| O["jamoexc LIST (<= 255)"]
  Q -->|아니오| P["끝"]
```

- **어느 레이아웃을 쓰나:** `844` 대신 메모리 예산과 원본 종류에서 시작해([어림 규칙](jamo-split/sets-and-cases.ko.md#35-어림-규칙))
  IoU를 본다. 0.98 이상이면 원본이 조각 OR에 가까워 더 작은 체계도 가능하고, 그 아래에서는 이득이 나오는 동안 상한을 올린
  ([3.2절](jamo-split/sets-and-cases.ko.md#32-벌을-늘리면-얻는-것-측정한-곡선)) 뒤 `jamomerge.py`로 예산에 맞춘다
  ([3.3절](jamo-split/sets-and-cases.ko.md#33-줄이기-메모리-예산에-맞추기)). 맞는 상한에서도 0.9 미만이면 완성형을 남기거나
  LIST 예외를 더한다([벌 수 정하기](recipes/sets.ko.md#벌-수-정하기)).
- **품질 기준:** 원본과 같아야 하면 0.98 이상(조각 기반은 적응형 0.995 이상). 16–24 px 윤곽선 글꼴은 `svf/jamo-extra/`처럼
  전체 0.94–0.97, 말뭉치 가중 0.98 안팎이 실용선이다. 0.9 미만은 반드시 눈으로 보고 판단한다.
- **LIST 예외 추가 시점:** 자주 쓰는 음절에 오차가 몰릴 때 `사용 빈도 x (1 - IoU)` 순으로 통째 글리프를 추가하고, 255개에
  이르거나 다음 항목의 이득이 벌 추가보다 작아지면 멈춘다.
- **2 bpp:** 1 bpp 맞춤을 축소하지 말고 윤곽선에서 직접 2 bpp로 맞추며, 완성형 디자인에는 적응형 벌을 쓴다.
- **항상 확인할 것:** `--check` 실행, `svfline.py line` 또는 피커로 육안 점검, 호환 자모 확인(특히 빈 ㅡ,
  [4.3절](jamo-split/sets-and-cases.ko.md#43-작은-픽셀-글꼴-비어-있는-중성-ㅡ)).

## 9. 참고 자료와 링크

**이 저장소**

- [자모 세트](jamo-sets.ko.md): 포맷(JSET v1/v2, BIG, JMAP, LIST), 벌 체계, IoU([2.1.1](jamo-sets/sets-and-systems.ko.md#211-iou-조합-품질)), 서울12([6.4](jamo-sets/jmap-and-list.ko.md#64-seoul12-같은-글꼴-두-구조)).
- [안티앨리어싱](anti-aliasing.ko.md): 최댓값 조합과 2 bpp 측도.
- 레시피: [윤곽선 글꼴](recipes/outline-fonts.ko.md), [svf/의 글꼴](recipes/svf-faces.ko.md), [벌 수 정하기](recipes/sets.ko.md), [86Box ROM](recipes/rom-86box.ko.md), [MAME ROM](recipes/rom-mame.ko.md), [MSX ROM](recipes/rom-msx.ko.md), [프로그램과 드라이버](recipes/programs-and-drivers.ko.md), [클래식 맥](recipes/classic-mac.ko.md), [데스크톱 경로](recipes/desktop-routes.ko.md).
- [도구](tools.ko.md): `jamoset.py`, `jamovec.py`, `jamomerge.py`, `jamofill.py`, `jamoexc.py`, `macfbit_svf.py`, `jamohybrid.py`, `doc_figures_split.py`와 라이브러리.
- [SVF 명세](../spec/SVF.ko.md): JSET, JMAP 블록과 그 한도.
- [`svf/jamo-extra/FACES.TSV`](../svf/jamo-extra/FACES.TSV): 배포하는 맞춤 글꼴의 품질.

**외부**

- [Wikipedia: Jaccard index](https://en.wikipedia.org/wiki/Jaccard_index)(교집합 / 합집합).
- [FreeType: 텍스트 렌더링과 힌팅](https://freetype.org/freetype2/docs/hinting/text-rendering-general.html).
- [Glyphs 포럼: 서로 다른 한글 조합 설정](https://forum.glyphsapp.com/t/divergent-hangeul-composition-setups/29856).
- [Unifoundry: 한글 음절 생성(조합형 6/3/1)](https://unifoundry.com/hangul/hangul-generation.html).
- [Hangul Bitmap Data Compression Embedded in TrueType Font (KIISE, 2006)](https://koreascience.kr/article/JAKO200629734288886.pub?lang=en).

## 옮긴 절

이 문서는 `docs/jamo-split/` 아래의 주제별 문서들로 나뉘었다. 예전 앵커로 오는 링크는 아래 해당 행에 닿는다.

| `docs/jamo-split.ko.md`의 예전 앵커 | 지금 위치 |
|---|---|
| <a id="1-문제가-무엇인가"></a>`#1-문제가-무엇인가` | [1. 문제가 무엇인가](jamo-split/fitting.ko.md#1-문제가-무엇인가) |
| <a id="11-할-일"></a>`#11-할-일` | [1.1 할 일](jamo-split/fitting.ko.md#11-할-일) |
| <a id="12-왜-어려운가"></a>`#12-왜-어려운가` | [1.2 왜 어려운가](jamo-split/fitting.ko.md#12-왜-어려운가) |
| <a id="2-맞춤이-동작하는-방식"></a>`#2-맞춤이-동작하는-방식` | [2. 맞춤이 동작하는 방식](jamo-split/fitting.ko.md#2-맞춤이-동작하는-방식) |
| <a id="21-도구와-경로"></a>`#21-도구와-경로` | [2.1 도구와 경로](jamo-split/fitting.ko.md#21-도구와-경로) |
| <a id="22-목표-글자"></a>`#22-목표-글자` | [2.2 목표 글자](jamo-split/fitting.ko.md#22-목표-글자) |
| <a id="23-레이아웃-무엇을-맞추는가"></a>`#23-레이아웃-무엇을-맞추는가` | [2.3 레이아웃: 무엇을 맞추는가](jamo-split/fitting.ko.md#23-레이아웃-무엇을-맞추는가) |
| <a id="24-1-bpp-맞춤-jamofitfit_pieces"></a>`#24-1-bpp-맞춤-jamofitfit_pieces` | [2.4 1 bpp 맞춤 (`jamofit.fit_pieces`)](jamo-split/fitting.ko.md#24-1-bpp-맞춤-jamofitfit_pieces) |
| <a id="25-2-bpp-jamoaapy"></a>`#25-2-bpp-jamoaapy` | [2.5 2 bpp (`jamoaa.py`)](jamo-split/fitting.ko.md#25-2-bpp-jamoaapy) |
| <a id="26-벡터-맞춤-jamovecpy"></a>`#26-벡터-맞춤-jamovecpy` | [2.6 벡터 맞춤 (`jamovec.py`)](jamo-split/fitting.ko.md#26-벡터-맞춤-jamovecpy) |
| <a id="27-맞춤-뒤-줄이기와-예외"></a>`#27-맞춤-뒤-줄이기와-예외` | [2.7 맞춤 뒤: 줄이기와 예외](jamo-split/fitting.ko.md#27-맞춤-뒤-줄이기와-예외) |
| <a id="28-맥-hangultalk-71x-macfbit_svfpy"></a>`#28-맥-hangultalk-71x-macfbit_svfpy` | [2.8 맥 HangulTalk 7.1.x (`macfbit_svf.py`)](jamo-split/fitting.ko.md#28-맥-hangultalk-71x-macfbit_svfpy) |
| <a id="29-결과-재기"></a>`#29-결과-재기` | [2.9 결과 재기](jamo-split/fitting.ko.md#29-결과-재기) |
| <a id="3-벌-수-정하기와-조정"></a>`#3-벌-수-정하기와-조정` | [3. 벌 수 정하기와 조정](jamo-split/sets-and-cases.ko.md#3-벌-수-정하기와-조정) |
| <a id="31-벌-체계와-한도"></a>`#31-벌-체계와-한도` | [3.1 벌 체계와 한도](jamo-split/sets-and-cases.ko.md#31-벌-체계와-한도) |
| <a id="32-벌을-늘리면-얻는-것-측정한-곡선"></a>`#32-벌을-늘리면-얻는-것-측정한-곡선` | [3.2 벌을 늘리면 얻는 것: 측정한 곡선](jamo-split/sets-and-cases.ko.md#32-벌을-늘리면-얻는-것-측정한-곡선) |
| <a id="33-줄이기-메모리-예산에-맞추기"></a>`#33-줄이기-메모리-예산에-맞추기` | [3.3 줄이기: 메모리 예산에 맞추기](jamo-split/sets-and-cases.ko.md#33-줄이기-메모리-예산에-맞추기) |
| <a id="34-늘리기-적응형-big-또는-예외"></a>`#34-늘리기-적응형-big-또는-예외` | [3.4 늘리기: 적응형, BIG, 또는 예외](jamo-split/sets-and-cases.ko.md#34-늘리기-적응형-big-또는-예외) |
| <a id="35-어림-규칙"></a>`#35-어림-규칙` | [3.5 어림 규칙](jamo-split/sets-and-cases.ko.md#35-어림-규칙) |
| <a id="4-경우별-처리"></a>`#4-경우별-처리` | [4. 경우별 처리](jamo-split/sets-and-cases.ko.md#4-경우별-처리) |
| <a id="41-조각으로-그린-글꼴"></a>`#41-조각으로-그린-글꼴` | [4.1 조각으로 그린 글꼴](jamo-split/sets-and-cases.ko.md#41-조각으로-그린-글꼴) |
| <a id="42-진짜-완성형-디자인"></a>`#42-진짜-완성형-디자인` | [4.2 진짜 완성형 디자인](jamo-split/sets-and-cases.ko.md#42-진짜-완성형-디자인) |
| <a id="43-작은-픽셀-글꼴-비어-있는-중성-ㅡ"></a>`#43-작은-픽셀-글꼴-비어-있는-중성-ㅡ` | [4.3 작은 픽셀 글꼴: 비어 있는 중성 ㅡ](jamo-split/sets-and-cases.ko.md#43-작은-픽셀-글꼴-비어-있는-중성-ㅡ) |
| <a id="44-rom-글꼴"></a>`#44-rom-글꼴` | [4.4 ROM 글꼴](jamo-split/sets-and-cases.ko.md#44-rom-글꼴) |
| <a id="45-맥-hangultalk-표-글꼴"></a>`#45-맥-hangultalk-표-글꼴` | [4.5 맥 HangulTalk 표 글꼴](jamo-split/sets-and-cases.ko.md#45-맥-hangultalk-표-글꼴) |
| <a id="46-12-16-px-윤곽선-글꼴"></a>`#46-12-16-px-윤곽선-글꼴` | [4.6 12, 16 px 윤곽선 글꼴](jamo-split/sets-and-cases.ko.md#46-12-16-px-윤곽선-글꼴) |
| <a id="47-2-bpp-글꼴"></a>`#47-2-bpp-글꼴` | [4.7 2 bpp 글꼴](jamo-split/sets-and-cases.ko.md#47-2-bpp-글꼴) |
| <a id="48-list-예외"></a>`#48-list-예외` | [4.8 LIST 예외](jamo-split/sets-and-cases.ko.md#48-list-예외) |
| <a id="49-완성형을-남길-때"></a>`#49-완성형을-남길-때` | [4.9 완성형을 남길 때](jamo-split/sets-and-cases.ko.md#49-완성형을-남길-때) |
| <a id="5-우리가-잘-못하는-부분"></a>`#5-우리가-잘-못하는-부분` | [5. 우리가 잘 못하는 부분](jamo-split/limits-and-lessons.ko.md#5-우리가-잘-못하는-부분) |
| <a id="6-겪은-문제와-배운-점"></a>`#6-겪은-문제와-배운-점` | [6. 겪은 문제와 배운 점](jamo-split/limits-and-lessons.ko.md#6-겪은-문제와-배운-점) |
| <a id="7-학습한-분리연구-2026-11"></a>`#7-학습한-분리연구-2026-11` | [7. 학습한 분리(연구, 2026-11)](jamo-split/learned-split.ko.md#7-학습한-분리연구-2026-11) |
| <a id="71-정답-자료"></a>`#71-정답-자료` | [7.1 정답 자료](jamo-split/learned-split.ko.md#71-정답-자료) |
| <a id="72-픽셀-맞춤이-잘못-나누는-이유"></a>`#72-픽셀-맞춤이-잘못-나누는-이유` | [7.2 픽셀 맞춤이 잘못 나누는 이유](jamo-split/learned-split.ko.md#72-픽셀-맞춤이-잘못-나누는-이유) |
| <a id="73-픽셀-단위-모델"></a>`#73-픽셀-단위-모델` | [7.3 픽셀 단위 모델](jamo-split/learned-split.ko.md#73-픽셀-단위-모델) |
| <a id="74-벌로-묶기"></a>`#74-벌로-묶기` | [7.4 벌로 묶기](jamo-split/learned-split.ko.md#74-벌로-묶기) |
| <a id="75-정체-관문"></a>`#75-정체-관문` | [7.5 정체 관문](jamo-split/learned-split.ko.md#75-정체-관문) |
| <a id="76-크기와-정확도"></a>`#76-크기와-정확도` | [7.6 크기와 정확도](jamo-split/learned-split.ko.md#76-크기와-정확도) |
| <a id="77-jset-big-선택지"></a>`#77-jset-big-선택지` | [7.7 JSET BIG 선택지](jamo-split/learned-split.ko.md#77-jset-big-선택지) |
| <a id="78-쓸-수-있는-도구"></a>`#78-쓸-수-있는-도구` | [7.8 쓸 수 있는 도구](jamo-split/learned-split.ko.md#78-쓸-수-있는-도구) |
| <a id="79-남은-문제"></a>`#79-남은-문제` | [7.9 남은 문제](jamo-split/learned-split.ko.md#79-남은-문제) |

---

[프로젝트 개요](../README.ko.md) · [자모 세트](jamo-sets.ko.md) · [실습 가이드](jamo-split-guide.ko.md)
