[English](jamo-hybrid-and-patch.md) | **한국어**

# 학습 분리·채우기·병합·예외 도구

상위: [도구 목차](../tools.ko.md) · 이전: [자모 세트 빌더와 맞춤 모듈](jamo-builders.ko.md) · 다음: [검사·문서 그림·빌드·웹 도구](inspection-and-build.ko.md)

번호 참고 문헌(1–12)은 [참고 문헌](../tools.ko.md#11-참고-문헌)에 있다.

## 학습 분리·채우기·병합·예외 도구

### `tools/jamohybrid.py`

**목적.** 학습한 분리로 완성형 페이스에서 자모 세트 페이스를 만든다([자모 분리](../jamo-split.ko.md)의 학습한 분리). 조합한 음절은
원본을 따르고, 각 조각은 그 자모다.

**상태.** 빌더. numpy가 필요하다(경로에 없으면 `--pylib DIR`이나 `$JAMOSET_PYLIB`). 가중치는 기본으로
`tools/models/jamohybrid-v1.npz`이고, `--model tools/models/jamohybrid-v2.npz`는 트루타입 디자이너에 더 낫고 큰 칸
픽셀 글꼴에는 더 나쁜 변형이다. `--from-ttf`에는 freetype-py가 필요하다. torch는 필요 없다.

**입력.** `--from-svf FACE.SVF`(1 bpp 완성형 페이스. 다른 글리프, 메트릭, 플래그는 유지한다) 또는
`--from-ttf FONT --size N [--cell WxH] [--baseline R]`(`jamoset.py --from-ttf`와 같이 렌더링한다). 입력 페이스는
파싱하기 전에 확인한다. 최대 16 MiB, 셀 64 x 64 이하, 글리프 70,000개 이하, 음절 픽셀 11,172 x 64 x 64 이하다. 한글 음절이 없는
페이스는 메시지와 함께 거부한다.

**방법.**
1. `tools/jamonet.py`가 음절마다 초성, 중성, 종성 판을 준다. 음절의 자모를 조건으로 받는다. 원본에 있는 음절을 모두 쓴다.
   `--from-ttf`는 글꼴이 그리는 음절 전부, `--from-svf`는 SVF 페이스에 든 음절 전부다.
2. 초성 갈래와 종성 갈래(받침 없음은 혼자)를 정한다. 초성, 종성마다 다른 칸이 어떻게 보이는지를 Ward 군집으로
   묶거나(`--rule derived`), 고정 갈래를 쓴다(`--rule structural`).
3. JSET 구조 그대로 그 안에서 묶는다. 표는 음절을 셀 = (초성 갈래, 모음, 종성 갈래)로 읽으므로, 벌 한도는 초성은 초성 갈래마다,
   중성은 모음마다, 종성은 종성 갈래마다 따로 적용된다. 각각에서 문맥을 따로 둔 채 시작해 가장 싼 쌍부터 합친다(비용은 합친
   묶음의 확률 가중 다수결 조각과 어긋나는 픽셀 수). 먼저 벌 한도까지 합치고, 이어서 작은 쪽 묶음의 음절당 `--tol` 픽셀
   이하만 늘어나는 동안 더 합친다.
4. 정체 관문은 페이스 자신의 판으로 정한다. 잉크와 크기, 구멍, ㄱ ㄲ ㅋ ㄷ ㄸ ㅌ의 가로획(ㅋ과 ㅌ은 ㄱ과 ㄷ보다
   가로획이 하나 많다), 단순 모음의 곁획과 꼭지(세리프 허용), ㅅ과 ㅈ이다. 통과하던
   조각을 실패로 바꾸는 합치기는 하지 않는다(벌 한도 때문에 다른 길이 없을 때만 예외다). 묶음의 조각이 실패하면 그 조각에
   가장 가까우면서 통과하는 구성 음절의 판으로 바꾸고, 그것도 없으면 다른 묶음에 있는 같은 자모의 통과 조각 가운데 가장
   가까운 것을 쓴다.
5. `jamofit.fit_pieces`가 조각을 원본에 다시 맞춘다. 픽셀은 모델이 준 칸으로만 간다. 관문에 실패한 재맞춤은 버린다.
6. 원본이 그리지 않는 문맥은 글꼴 간 순위 모델 `--fill`이 먼저 정한다(기본은 켜짐. `--fill none`이면 끈다). 후보 묶음마다 페이스
   자신의 조각과 기하에서 얻은 크기 없는 수 60개(칸과 모음, 배치 예측, 초성·종성 갈래 평균 상자, 받침 없는 음절의 비율, 묶음의
   구성원 수·문맥 거리·상자·형제 투표·가까운 이웃 비율)를 계산하고, 60-64-64-1 float32 MLP(`tools/models/jamofill-v1.npz`)가
   글꼴이 실제로 그릴 조각에 가장 잘 맞을 묶음을 고른다. 페이스에 이미 있는 묶음만 고를 수 있어 바이트, 조각, 벌, 관문은
   바뀌지 않는다. 후보가 둘 미만이거나 답이 잘못됐거나 모델이 없으면 다음 단계의 순서로 돌아간다.
7. 기준 배치: 그 (모음, 종성)에서 초성의 잉크가 어디에 놓이는지로 정한다. 원본이 가진 음절에 맞춘 초성 칸 상자(위, 왼쪽,
   아래, 오른쪽)의 가산 모델이 그 문맥의 조각이 가장 가까운 묶음을 고른다. 원본에 그 짝이 아예 없어도 빠진 음절의 종성은
   알 수 있고, KS 2,350음절 페이스가 주로 빠뜨리는 것이 그 짝이다. 초성만 모델로 삼는다. 같은 모델을 중성에 쓰면 기본 갈래
   상한에서 얻는 것보다 잃는 것이 많았고, 종성은 제 칸에서 더 잘 정해진다. 원본의 칸으로 모델을 식별할 수 없으면 쓰지 않는다.
   모델이 없으면 다른 초성 갈래(모음, 종성 갈래)가 그 문맥을 가장 자주 함께 둔 묶음에 넣고, 그런 근거도 없으면 가장 가까운
   문맥의 묶음에 넣는다. 그 초성 갈래(모음, 종성 갈래)의 어느 음절도 보여 주지 않는 자모는 조각이 없어 빈 칸으로 그려진다.
8. 멈춤 규칙. (초성 갈래, 종성 갈래) 쌍 하나는 표 63바이트, 조각 하나는 그 비트맵만큼 든다. 기본 페이스는 갈래 상한 12x12,
   12x6, 8x8, 6x6, 4x4마다 기본 허용치(셀 높이 / 12 픽셀)로 만들고, 가장 정확한 것과 조합 IoU 차이가 0.005 안인 것 가운데 가장
   작은 것을 남긴다.

**옵션.**

| 옵션 | 뜻 |
|---|---|
| (기본) | 표준 JSET 페이스: 32 / 24 / 16벌, 12 x 12 갈래까지. 위의 멈춤 규칙을 쓴다 |
| `--big` | JSET BIG: 도구의 기본 한도가 64 / 48 / 32벌, 19 x 28 갈래가 된다(형식의 BIG 행은 128 / 128 / 64까지 허용한다). `SVF_JSET_BIG`으로 빌드한 엔진이 읽는다 |
| `--limits NI,NM,NF` | 벌 한도: 각각 1 이상, 최대 32 / 24 / 16(`--big`이면 128 / 128 / 64) |
| `--tol PX` | 합치기 허용치, 음절당 픽셀(기본은 셀 높이 / 12. 0이면 한도가 허용하는 묶음을 모두 남긴다) |
| `--classes LC,TC` | 여러 상한을 시험하지 않고 초성, 종성 갈래 상한을 고정한다(`--big` 사다리의 표준 지점은 최대 12,12). `--rule structural`과 함께 쓸 수 없다 |
| `--max-bytes N` | 사다리에서 N바이트 안에 드는 가장 정확한 페이스. 사다리는 갈래 상한마다 기본 허용치의 6, 4, 3, 2, 1, 0.5배이고, `--big`이면 BIG 지점도 더한다 |
| `--min-iou X` | 사다리에서 조합 IoU가 X에 이르는 가장 작은 페이스 |
| `--rule derived\|structural` | 초성, 종성 갈래를 페이스에서 군집으로 정하거나(기본) 고정 갈래(초성 7, 종성 4)를 쓴다 |
| `--model PATH` | 다른 가중치 |
| `--fill [MODEL.npz]` | 원본이 그리지 않는 문맥의 묶음을 글꼴 간 순위 모델로 고른다(기본 `tools/models/jamofill-v1.npz`. `--fill none`이면 끈다). 그런 문맥이 어느 저장된 묶음에 드는지만 바꾸므로 바이트, 조각, 벌, 관문은 그대로다 |
| `--report OUT.json` | 고른 지점, 시험한 지점, 벌, 갈래, 조각, 관문, 원본 음절 전체와 KS X 1001 음절의 조합 IoU |
| `--check` | 출력의 11,172자를 모두 조합한다 |
| `--jset-version 1\|2\|auto` | `jamoset.py`와 같다 |

**출력.** `-o OUT.SVF`(JSET 블록이 있는 SVFN v3). 요약 한 줄(바이트, 원본 음절 전체의 조합 IoU와 다를 때는 KS 음절의 IoU,
정확한 음절, 조각, 벌, 갈래, 관문에 실패한 조각). 원본 음절이 하나도 보여 주지 않는 자모가 있으면 경고 한 줄(그 자모는 빈 칸으로
그려진다. 보고서의 `blank_jamo`).

**사용법.** `python3 tools/jamohybrid.py --from-svf FACE.SVF -o OUT.SVF [--min-iou 0.9 | --max-bytes N] [--tol PX]
[--classes LC,TC] [--fill [MODEL.npz]|none] [--big] [--report R.json] [--check]`.

**가져오는 저장소 모듈.** `jamoset.py`, `jamofit.py`, `jamonet.py`. **외부 의존성.** numpy. `--from-ttf`에는 freetype-py.
**테스트.** `tools/test_jamohybrid.py`: 저장소 루트에서 `JAMOSET_PYLIB=DIR python3 -B -m unittest tools.test_jamohybrid`
(`DIR`에 같은 파이썬용 numpy가 있다. 없으면 테스트를 건너뛴다).

**속도.** 스레드 4개로 11,172자: 모델이 약 15초, 이어서 한 번 만들기 1.5-4초, 기본값(갈래 상한 다섯 가지) 7-15초,
`--max-bytes` / `--min-iou` 사다리 30-90초. KS만 있는 원본은 보이지 않는 문맥이 약 4,300개이고 fill이 만들기마다 약 2초를
더한다(기본값의 갈래 상한 다섯 가지면 약 10초. 문맥마다 후보 몇 개를 채점한다). 모든 문맥이 보이는 원본은 fill 작업을
하지 않는다. 이 수치는 셀이 약
24 px까지일 때다. 시간과 메모리는 셀 픽셀 수와 함께
늘어서, 48 px 셀의 기본값은 약 2분, 최대 메모리 1.4 GB(v1은 약 1분, 1.6 GB)였다. numpy는 기본으로 모든 코어를 쓴다. 부하가 큰 다코어 기계에서는
`OMP_NUM_THREADS`(예: 4)를 정한다. 그런 기계에서 2,357자 페이스가 모든 스레드로 29초, 4개로 6초 걸렸다.

### `tools/jamonet.py`

**목적.** 자모 분리 모델의 numpy 순전파. 32 x 32 캔버스(더 큰 셀은 다음 8의 배수)의 작은 U-Net이며, 시그모이드 판 셋을 내고
음절의 자모를 조건으로 받는다. BatchNorm은 합성곱에 접어 넣었다. `jamohybrid.py`가 import하며 명령줄은 없다.

**가중치 형식.** `.npz` 하나. `meta`(JSON: `format` `jamonet-1`, `base`, `cdim`)와 합성곱, 전치 합성곱, 임베딩 배열(fp16).
`tools/train_jamohybrid.py`가 쓴다.

**외부 의존성.** numpy. **테스트.** `tools/test_jamohybrid.py`(합성곱, 풀링, 전치 합성곱을 반복문과 비교, 무작위 작은 모델).

### `tools/train_jamohybrid.py`

**목적.** 자모 분리 모델을 학습하고 가중치를 내보낸다. 학습할 때만 쓴다. torch와 numpy가 필요하며, 어떤 도구나 테스트도
import하지 않는다.

**입력.** `--manifest SOURCES.tsv`: 한 줄에 원본 하나(`name kind path group weight licence note`). 종류는 `svf`(이 저장소의
1 bpp 조합형 페이스: 조합한 음절과 그 조각), `npz`(다른 곳에서 준비한 정답 자료: `cps`, `jamo`, `pre`, `planes`, 선택적
`has_planes`), `ttf`(조합형 트루타입 글꼴을 학습할 때 렌더링한다. 음절 전체와 컴포넌트별 윤곽선이 정답과 정확한 판을 주며,
모노와 그레이, 9~24 px, KS와 비KS를 쓴다. note의 `sizes=`, `sel=`, `modes=`, `cap=`이 렌더를 고른다)다. 다른 종류는
`SOURCES`에 끼워 넣는다. `--sizes`는 렌더링하는 로더에 넘긴다. `ttf`는 렌더할 때만 fontTools와 freetype-py가 필요하다.

**옵션.** `--holdout GROUP ...`(묶음을 뺀다), `--eval GROUP ...`(그 묶음에서 잰다), `--base`(채널 수, 16 또는 32),
`--epochs`, `--seed`, `--cache DIR`(렌더마다 글꼴의 sha256과 함께 npz로 남겨, 글꼴이 없는 기계도 정답만으로 학습한다),
`--out DIR`.

**출력.** `DIR/jamohybrid.npz`(fp16 가중치), `DIR/provenance.json`(원본마다 sha256과 라이선스, 시드, 에포크, numpy와 torch의
확률 차이 최댓값), `DIR/eval.json`.

**외부 의존성.** torch, numpy. **테스트.** 없음(학습 전용).

### `tools/jamofill.py`

**목적.** 비트맵 레퍼런스 자신의 크기로 작은 자모 세트 페이스를 만든다. 벌 골격(클래스, 벌 표,
선택적으로 어느 슬롯이 조각을 공유하는지)을 유지하고 모든 조각을 레퍼런스의 음절에서 가져온다. 바이트
예산 안에서 12 px 페이스를 만들 때 쓴다.

**상태.** 연구용 빌더.

**입력.** `--strike` 비트맵 조사 스트라이크(`NAME-PX.npz`: `cp`, `glyphs`, `meta`, 선택적인 `adv`. numpy 없이 읽는다). `--skeleton`은 `FACE.SVF`(그 클래스와 벌 표. 모든 슬롯이 각자의 조각), `FACE.SVF:tied`(그 공유도 함께: 조각이 하나의 비트맵인 슬롯은 하나의 조각으로 남는다), 또는 이름 있는 구조이다. `111`, `224`(초성과 중성은 종성 유무에 따라, 종성은 8x4x4 모음 그룹에 따라), `621`, `844`(jamoset.py의 레이아웃), `fine`(2 x 3 클래스, `sweep`의 63 / 6 / 42
벌 시작점. 병합되기 전까지는 포맷 한계를 넘는다). `--pieces`는 선택적인 추가 자모 라이브러리
(`galmuri_jamo.py analyse`의 `pieces-NAME.json`)이다.

**방법.** 스트라이크의 음절을 초성, 중성, 종성으로 나누고(`decompose_strike`: 문맥별 코어, 가로형 또는 혼합형 모음의 막대에 있는 긴 수평 구간은 모음의 것으로, 나머지는 잉크가 있는 이웃을 따라 geodesic 성장으로), 세 번 이상 쓰인 변형을 유지하며, 스트라이크 자체의 호환 자모보다 수평 또는 수직 획이 더 많은 변형은 버린다(`stroke_filter`: 이웃의 획을 가져온 것). 그런 다음 각 조각
(unit)은 좌표 하강으로, 그 unit들의 음절을 스트라이크 자체의 것과 비교해 가장 잘 합성하는 변형을 취한다. 빠진 레퍼런스 픽셀은 `MISS`(2), 남는 픽셀은 1, 두 조각 모두 잉크인 픽셀은 `OVERLAP`(3), 다른 조각에 닿는 픽셀은 `TOUCH`(0.25)의 비용이다. 가중치는 2,350개 KS X 1001 음절에 1.0, 나머지에 0.2이다. 형태를 검사하는 하드 게이트: 평행한 획의 폭이 다른 후보 조각(`width_violation`: 1 px와 2 px 줄기를 가진 ㅍ, 뭉개진 ㅃ), 또는 틱이 없거나 막대의 잘못된 쪽에 있는 중성(`tick_ok`: ㅗ ㅛ ㅘ ㅙ ㅚ는 위, ㅜ ㅠ ㅝ ㅞ
ㅟ는 아래, ㅡ는 없음), 또는 캡, 막대, 몸통을 잃은 ㅊ / ㅎ(`cap_ok`)은 거부된다(`shape_filter`,
`stroke_filter`, 그리고 픽셀 최선 조각에 대해). 그리고 중성 구별성(`Fill.medial_violations`)은 위반마다 `MEDIAL_PENALTY`(30, 가중 없음)의 비용이 든다. 같은 초성과 종성 아래에서 같은 그룹(ㅗㅛㅜㅠㅡ, ㅏㅑㅓㅕㅣ, ㅐㅒㅔㅖ,
ㅘㅙㅚㅝㅞㅟㅢ)의 다른 모음을 가진 음절과 min(2, 레퍼런스 자신의 거리) 픽셀보다 가까운 음절, 또는 틱이 다른 자모에 덮인 음절(다른 자모에 닿기만 하는 틱은 5분의 1의 비용)이다. 획 완전성(`complete_ok`, 표 `COMPLETE`): 단자음은 2픽셀 이상의 수평과
수직 획을 유지하고, ㄲ ㄸ ㅃ는 위 / 아래 잉크 행에 분리된 두 막대를 유지한다. 막대가
붙어 버린 ㄲ ㄸ ㅃ(Galmuri9는 12 px ㄲ를 그렇게 그린다)는 막대 사이를 한 픽셀 잘라 복구한 것이 제공된다(`split_double`).
누출(`leak_masks`, `Fill.leak_mask`): 문맥(모음 모양, 종성 그룹)에서 레퍼런스의 음절 5 % 미만에서만 자모가 잉크로 채우는 픽셀을, 거기서 다른 자모가 30 % 이상 채운다면 누출이며, 사용자당 픽셀마다 `LEAK_PENALTY`(40)이다. 호출자는 unit별로 비트맵을 금지할 수 있다(`Fill.banned`, {unit: set}). 금지된 후보는 절대 이기지 않는다(Uno 작업의 인식기 게이트가 이렇게 돈다: 잘못 읽힌 조각을 금지하고 fill을 다시 실행). `--pixel`이면
각 unit은 픽셀 단위 최선의 비트맵(분할이 그 자모에 준 픽셀만)도 취할 수 있으며, 풀에 추가된다. 벌
표는 쓸 때 압축된다(조각이 일치하는 벌이 병합되고, 그다음 벌 열이 일치하는 초성과 종성 클래스가 병합된다.
`build_face(fill, compact=False)` / `plain_tables`는 벌과 클래스를 그대로 둔다).
`--budget N`은 파일이 들어맞을 때까지 한 자모의 unit들을 묶는다(절약된 바이트당 손실이 가장 적은 것부터).

**출력.** `fill`: 페이스 하나(`-o`), SVFN v3 `mcu-strict`, JSET 버전 1, 스트라이크의 인쇄 가능한 ASCII(비례 폭,
`adv`에서)와 서로 다른 조각. 다시 읽어 모든 음절을 fill과 대조한다. `--report` JSON:
`bytes`, `pieces`, `jset_bytes`, 클래스와 벌 개수, `exact` / `exact_ks`, `mean_dist_ks`, `confuse_ks`(자모 하나 떨어진 음절과 2픽셀 이내인데 레퍼런스의 두 음절은 더 많이 다른 음절, 범주별: `oug` ㅗ ㅛ ㅜ ㅠ ㅡ,
`hieuh` 초성 ㅎ, `final`, `initial`, `vowel`), `overlap_ks`(모음 조각과 픽셀을 공유하는 종성 조각),
`missing3_ks`, `extra4_ks`, `medial_violations(_ks)`, `medial_pairs`(모음 쌍별: 문맥, 위반, 최소
거리, 최악의 문맥), `tick_merged_ks`(없거나 덮임), `tick_touch_ks`, `width_violation_count`,
`width_violations`(자모), `stem_widths`(자모별 수직 획 폭), `incomplete_pieces`(ㄲ 먼저),
`leak_units`와 `leak_pairs`(조각>이웃: 픽셀)이며 KS 예시가 붙는다. `sweep`: 골격에서 시작하는 탐욕적 벌 병합(손실이
가장 적은 병합), 각 `--points NI,NM,NF` 이하에 처음 이르는 상태의 페이스와 보고서, 그리고 `PREFIX-curve.json`. `sheet`:
`PREFIX-ks-{1,4}x.png`(2,350개 KS 음절, 한 줄에 50개), `PREFIX-text-{1,4}x.png`(샘플 텍스트), 그리고 `--strike`가 있으면
`PREFIX-vs-ref-4x.png`(레퍼런스 위에 올린 흔한 음절 20개).

**사용법.** `python3 tools/jamofill.py fill --strike S.npz --skeleton SK [--pixel] [--budget N] [--pieces J ...]
-o FACE.SVF [--report R.json]`; `python3 tools/jamofill.py sweep --strike S.npz --skeleton SK [--pixel] [--budget N]
--points NI,NM,NF ... [--prefix P] -o DIR`; `python3 tools/jamofill.py sheet FACE.SVF [--strike S.npz] -o PREFIX`.
실험을 위해 가중치는 `JAMOFILL_MISS`, `JAMOFILL_OVERLAP`, `JAMOFILL_TOUCH`,
`JAMOFILL_OWN`(기본 1; 0이면 `--pixel`이 어떤 픽셀이든 취할 수 있다), `JAMOFILL_MEDIAL_PENALTY`, `JAMOFILL_LEAK_PENALTY`로 바꿀 수 있다.

`fill`과 `sweep`은 `--no-decompose`(꺼짐), `--raw-variants`(꺼짐), `--no-stroke-filter`(꺼짐),
`--per-jamo N`(40)도 받는다. 각각 스트라이크 분리 생략, 원시 변형 추가, 획 필터 생략, 라이브러리별·자모별 변형 상한이다.
`sweep --prefix`의 기본값은 `SWP`이다. `sheet --text FILE`은 UTF-8 샘플 텍스트를 읽는다(기본: 내장 텍스트).
`-o`의 긴 이름은 `fill`에서 `--out`, `sweep`에서 `--outdir`, `sheet`에서 `--prefix`이다.

**내부 모듈.** `jamoset.py`. **서드파티.** Pillow(`sheet`만). **테스트.**
`tools/test_jamofill.py`(문맥에 무관한 자모의 합성 스트라이크: 분할, 정확한 1/1/1과 8x4x4 fill, 압축,
벌 병합, 예산 묶기, 획 폭, 틱, ㅊ/ㅎ 캡, 획 완전성과 ㄲ 복구, 누출 마스크,
중성 게이트, 명령줄).

### `tools/jamomerge.py`

**목적.** 변형이 많은 자모 세트 페이스의 변형을 병합해 더 작게 만들되, 모든 조각은 그린 그대로 유지한다. 변형이
많은 페이스(예: 모음 클래스와 종성에 따른 13개 초성 벌, 많은 중성 구간)를 Arduino Uno 예산(8,192 B, JSET 버전 1, ASCII 포함)에
맞춰야 해서 작성되었다.

**상태.** 연구용 빌더.

**입력.** `--face` 자모 세트 SVF(JSET 버전 1 또는 2; JMAP/LIST는 거부하며 출력 표는 표준 한계 안이어야 한다). `--ref` 레퍼런스 페이스(기본: 페이스
자신. 병합된 것에서 이어 가려면 병합되지 않은 페이스를 준다). `--planes` 선택적인 레퍼런스 자모 plane JSON(
`planes` 하위 명령이 Mac type-3 `fbit`와 그 `HTBL` 1에서 쓴다. KS 레퍼런스 음절은 그때 그것에서 온다).

**방법.** 페이스는 병합 상태이다. 초성과 종성 클래스, 세 벌 표, 쓰이는 슬롯마다의 비트맵으로 이루어진다. 이동(move):
`tie`(한 자모의 모든 슬롯에서 비트맵 x를 그리던 것이 그 자모의 다른 변형 y를 그린다), `set`(한 종류의 두 벌이
하나가 된다. 자모마다 그 자모의 존재하는 모든 변형 중에서 두 벌 사용자 전체에 대한 목적 함수가 가장 작은 변형을 취한다), 그리고 초성 / 종성 `class` 병합(
(모음, 다른 클래스) 셀과 종류별로 어느 한쪽의 벌. 초성 병합에서의 초성과 종성 병합에서의 종성은 양쪽 자모가 서로소이므로 양쪽 조각을 모두 담은 합집합 벌도 만든다. 빈 슬롯은 그 음절의 존재하는 비트맵으로 채운다). 각 이동 뒤에 쓰이지 않는 슬롯과 벌은
버려지고, 일치하는 벌이, 그다음 행이 일치하는 초성과 종성 클래스가 공짜로 병합된다. 탐욕적이다. 모든 이동은
절약된 바이트당 레퍼런스에 대한 픽셀 목적 함수(잃은 레퍼런스 픽셀 `MISS` 2, 남는 픽셀 1, 두 조각이 공유하는 픽셀 `OVERLAP` 1. KS X 1001 음절의 가중치는 1.0, 나머지는 `JAMOMERGE_OTHER`, 기본 0.1)로
점수가 매겨진다. `--recog`이면 상위 `JAMOMERGE_RECOG_TOP`(16)개를 recog-11-12(바뀐 음절에 대한 가중 top-1 오류 + 0.2 x
log-loss. 별도로 제공하는 `recog.py`, `SVF_RECOG_DIR`로 찾으며 추론만 한다)로 다시 채점하고 바이트당 최선을 적용한다. 하드
게이트는 음절별로, 그리고 이동이 더 나쁘게 만드는 것에 대해서만 적용된다. `tick`(ㅗ/ㅛ/ㅜ/ㅠ/ㅡ 유형 중성의 틱이 없거나
다른 조각에 덮임. 모든 음절), `medial`(같은 중성 그룹의 두 KS 음절이 같은 초성과
종성을 가지면서 min(2, 레퍼런스 거리) 픽셀보다 가까움), `stroke`(KS 음절의 레퍼런스에 있는 2픽셀 이상의 구간이 그 줄이나 이웃 줄에 대응물이 없거나, 한 픽셀을 뺀 전부를 덮는 대응물만 있음), `leak`(KS 음절의 한 컴포넌트가
레퍼런스의 두 컴포넌트를 잇는 것: 틈을 가로지르는 잉크), 그리고 `--recog`이면 `recog`(바뀐 슬롯의 가장
중립적인 음절이 전에는 그 자모로 올바르게 읽혔는데 후에는 잘못 읽힘). `--soft`이면 게이트가 걸리는 이동이 남지 않았을 때(
게이트 바닥. `PREFIX-floor.SVF`로 쓴다) `stroke`와 `leak`이 비용이 된다(`JAMOMERGE_SOFT`, KS 음절당 40).
`tick`과 `medial`은 계속 하드이다. KS가 아닌 음절은 KS 음절처럼 병합된 표에서 합성되며, 이들의 stroke
와 leak 플래그는 비용만 든다(20 x 가중치).

**출력.** `-o DIR`에: `--points` 예산마다 페이스 `PREFIXnK.SVF`(SVFN v3 `mcu-strict`, JSET 버전 1,
메트릭과 dy가 있는 페이스의 ASCII. 다시 읽어 모든 음절을 검사한다)와 `PREFIXnK.json`(바이트, 부분, 벌,
클래스, 조각, 게이트 개수, 그려진 자모별 줄기 폭, `--recog`이면 인식기 top-1, `soft_gates`).
`PREFIX-steps.json`(적용된 모든 이동: 종류, 절약된 바이트, 픽셀과 인식기 델타, 바뀐 음절, 게이트별
거부). 이동이 남지 않은 곳의 `PREFIX-stop.SVF/.json`. `baseline`은 페이스의 크기 부분을
`mcu-strict` / JSET v1로, 고정 부분(헤더, ASCII, 가장 작은 JSET), 게이트 개수, 줄기 폭을 출력한다(또는 `-o`).

**사용법.** `python3 tools/jamomerge.py baseline --face F.SVF [--planes P.json] [-o R.json]`;
`python3 tools/jamomerge.py merge --face F.SVF [--ref UNMERGED.SVF] [--planes P.json] --points 8192 7168 ... [--recog
[--threads N]] [--soft | --start-soft] [--batch] [--prefix P] -o DIR`(`--batch`: 다음 지점을 훨씬 넘을 때, 단계마다 음절이 서로소인 서로 다른 자모의 여러
tie를 묶어서 처리하며 픽셀 목적 함수만 쓴다. 함께 적용했을 때 게이트를 깨면 배치는 가장 좋은 이동까지 되돌려진다). `python3 tools/jamomerge.py planes FBIT.bin HTBL1.bin -o
P.json`.

`-o`의 긴 이름은 `baseline`과 `planes`에서 `--out`, `merge`에서 `--outdir`이다.

**내부 모듈.** `jamoset.py`, `jamofill.py`. **서드파티.** 없음(`--recog`이면 numpy와 torch).
**테스트.** `tools/test_jamomerge.py`(합성 페이스: 빌드 / 읽기 왕복과 크기, 정규화, 모든 이동이
약속대로 합성되는지, 탐욕 단계 하나, leak, stroke, tick 게이트).

### `tools/jamoexc.py`

**목적.** LIST 예외 페이스를 쓴다. 자모 세트 페이스에 선택한 음절과 호환 자모를 위한 온전한 글리프와 조각 재조합을 더한 것이며, list 모드의 JMAP 블록([SVF 명세](../../spec/SVF.ko.md), JMAP LIST)이다. 페이스 자신의 JSET 바이트는
폴백으로 남으므로 목록에 없는 모든 음절은 전과 같이 그려진다.

**사용법.** `python3 tools/jamoexc.py build FACE.SVF EXC.json OUT.SVF [--jset-version 1|2] [--profile P] [--box B]`.

**EXC 형식.** 음절 또는 호환 자모를 키로 하는 JSON 객체. 키는 문자(`"가"`, `"ㄱ"`) 또는 `"U+AC00"`이며, 두 번 쓴
키는 거부된다. 값은 `{"whole": "HEX"}`(`ceil(cell_w * bpp / 8)`바이트의 행 `cell_h`개를 16진수로. 16진 행만
받으며 PNG 입력은 없다) 또는 `{"pieces": [n, n, n]}`(페이스의 조각 번호: 음절은 1개에서 3개, 호환 키는 정확히 1개)이다. `whole` 셀은
페이스의 가장 높은 U+F0000 + n 코드 포인트보다 위의 번호를 가진 새 조각 글리프가 된다
(음절 오름차순, 그다음 호환 자모 오름차순). 번호 0xFFFF(BLANK)는 절대 부여되지 않는다. 값의 다른 키
(`dy`, `advance`, ...)는 거부된다. 예외 항목에는 dy나 메트릭을 지정할 수 없다. 합성은 조각 글리프의 메트릭을 사용하지 않는다.

**출력.** 한 줄, `jmap=BYTES ns=N whole=W recomb=R total=BYTES`. `jmap`은 JMAP 블록의 바이트 크기(LIST
헤더, 항목, 호환, 그대로 복사한 폴백), `ns`는 LIST의 음절 항목 수, `whole`은 쓴 새 온전한
글리프(`"whole"` 값마다 하나. 음절과 호환 자모), `recomb`는 `"pieces"`로 준 항목(
음절과 호환 자모. `"whole"`은 거기에 세지 않는다), `total`은 출력 파일의 바이트 크기이다. N >= 200이면
줄 끝에 ` sparse=BYTES`가 붙는다(1604 + 3 N: 항목 N개의 SPARSE 블록 크기이며 LIST와 견주기 위한 것).
`svf/dos/NEODG16G.SVF`에 `{"가": {"pieces": [1, 2]}, "ㄱ": {"pieces": [3]}}`를 준 예:
`jmap=779 ns=1 whole=0 recomb=2 total=10808`.

**충실도.** 출력은 원본의 레이아웃(rec/row/tab/꺼짐 단위 유지. `--box`가 없으면 박스 정책은 x, 픽셀은
동일. `--profile`은 요청 시 레이아웃을 바꾼다), JSET 버전과 바이트(`--jset-version 1|2`는 버전이 바뀔 때만 폴백을 `pack_fallback`으로 다시 인코딩하며 조각 번호는 유지한다. 그 밖에는 절대 다시 인코딩하지 않는다), 그리고 모든 원본 글리프의 셀, advance, 베어링, 잉크 폭, dy를 유지한다. 새
조각은 페이스의 첫 조각 글리프의 메트릭과 dy 0을 받는다. 출력 파일은 성공했을 때만, 임시 파일에 쓰고 이름을 바꾸는 방식으로 쓴다.

**거부(종료 코드 1, 텍스트는 stderr. 사용법 오류는 종료 코드 2).** 255개 초과 항목: `jmap_list: N LIST entries is over
255: use SPARSE (1604 + 3N B plus plane copies for recombinations)`. 버전 3 원본(`the face already has a JSET
version 3 block; start from the plain face`). 쓸 수 있는 JSET이 없는 페이스(`the face has no usable JSET block; start
from a jamo face whose JSET parses`). 길이가 잘못되었거나(기대하는 바이트 수를 알려 준다) 16진수가 아닌 `whole`, 조각이 하나가 아니거나 65535(BLANK. 폴백의 것을 유지하려면 키를 생략한다)인 호환
키, 두 번 쓴 키(JSON에 문자 그대로 두 번 쓴 경우도), 한 문자 또는 `U+` 뒤에 16진수 4에서 6자리가 아닌 키, 음절 항목이 없는 EXC
(`a LIST needs at least one syllable entry (L3); compat jamo alone cannot be listed`), u16
오프셋을 넘는 글리프 데이터(메시지가 해결책을 알려 준다: 온전한 셀을 줄이거나, u32 또는 auto 오프셋의 `--profile`), 조각이 0개이거나 3개를 넘는 음절, 글리프가 없는 조각 번호, 
U+AC00..U+D7A3과 U+3131..U+3163 밖의 키, 값 안의 알 수 없는 키.

**내부 모듈.** `jamoset.py`. **서드파티.** 없음.
**테스트.** `tools/test_jamoexc.py`(`svf/dos/NEODG16G.SVF` 위의 합성 셀: Python `compose`가 LIST 리더 빌드(매핑 및 스트리밍)의 `svfdump
syllables`와 같음. `default`와 `dos` 원본에 대한 레이아웃, 메트릭, dy 충실도. 200에서의 sparse 메모. 거부.
버전 재인코딩).

---

상위: [도구 목차](../tools.ko.md) · 이전: [자모 세트 빌더와 맞춤 모듈](jamo-builders.ko.md) · 다음: [검사·문서 그림·빌드·웹 도구](inspection-and-build.ko.md)
