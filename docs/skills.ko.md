[English](skills.md) | **한국어**

# 에이전트 스킬

`skills/`에는 코딩 에이전트를 위한 지침 파일 네 개가 있다. 작업이 `description`과 맞으면 스킬이 로드되고, 그 작업에
맞는 도구나 문서로 에이전트를 안내하며 필요한 습관을 적어 둔다. 설명서를 다시 쓰지 않는다. 옵션 설명서는
[도구](tools.ko.md), 변환 절차는 [레시피](recipes.ko.md), 형식은 [명세](../spec/SVF.ko.md)에 있다.

왜 필요한가: 도구를 실행할 줄 아는 에이전트도 입력에 맞지 않는 도구를 고르고, `python3 -I`가 fontTools를 감추는 것을
잊고, 검사 없이 페이스를 끝났다고 한다. 스킬은 그 판단을 저장소가 적어 둔 자리에 둔다.

| 스킬 | 로드되는 때 | 가리키는 곳 |
| --- | --- | --- |
| [`svf-fonts-tools`](../skills/svf-fonts-tools/SKILL.md) | 도구를 골라 실행해야 하거나 import가 실패할 때 | [도구](tools.ko.md) |
| [`svf-fonts-recipes`](../skills/svf-fonts-recipes/SKILL.md) | 폰트를 페이스로 만들어야 하는데 경로가 불명확할 때 | [레시피](recipes.ko.md), `docs/recipes/` |
| [`svf-fonts-hangul-basics`](../skills/svf-fonts-hangul-basics/SKILL.md) | 한글·SVF 배경이 필요할 때 | [자모 세트](jamo-sets.ko.md), [자모 분리](jamo-split.ko.md) |
| [`svf-fonts-docs`](../skills/svf-fonts-docs/SKILL.md) | 문서·그림·README 항목을 쓸 때 | 아래의 규칙과 [레시피](recipes.ko.md) |

## 1. `svf-fonts-tools`

**적용.** *저장소의 도구를 골라 실행해 SVF 페이스를 만들거나 변환하거나 맞추거나 살펴볼 때, 또는 도구가 의존성
import에서 실패할 때.*

**알려 주는 것.** 일과 도구의 표(아웃라인에서 완성형 페이스나 자모 세트로, 편집, 검사, 프로그램 안의 폰트 찾기),
경로마다 필요한 패키지와 없을 때 잃는 것, `python3 -I`와 `-P`의 차이, 신뢰할 수 없는 폰트 데이터를 다루는 규칙,
끝난 페이스가 거치는 검사 명령, 크기·정확도와 실행 시간에 대한 주의.

**예시 프롬프트.**

| 사용자가 입력 | 에이전트가 하는 일 |
| --- | --- |
| "이 TTF를 자모 세트로 바꿔 줘." | `tools/jamoset.py --from-ttf`를 고르고 [도구](tools.ko.md)의 해당 절을 읽어 실행한 뒤 [페이스 점검](recipes.ko.md#페이스-점검)을 돈다 |
| "`mkfont.py`가 `ModuleNotFoundError: PIL`로 실패해." | 의존성 표로 인터프리터와 패키지를 맞추고 `-P`나 문서가 밝힌 환경을 쓴다. 도구는 고치지 않는다 |
| "Galmuri11로 2 bpp 페이스를 만들려면 어떤 도구?" | `jamoset.py --bpp 2`를 말하고 아웃라인 레시피의 [2 bpp 절](recipes/outline-fonts.ko.md#truetypeopentype-폰트에서-2-bpp-안티에일리어싱-페이스-만들기)로 보낸다 |

**다루지 않는 것.** 도구의 옵션([도구](tools.ko.md)와 `--help`), 입력 종류별 절차([레시피](recipes.ko.md)), 파일
형식([명세](../spec/SVF.ko.md)).

## 2. `svf-fonts-recipes`

**적용.** *어떤 형식의 폰트를 SVF 페이스로 만들어야 하고, 그 입력에 맞는 레시피 문서와 절이 필요할 때.*

**알려 주는 것.** 먼저 정할 두 가지(완성형 페이스인지 자모 세트인지, 그다음 어느 입력 행인지), 그리고 입력에서
문서·절로 가는 표: 아웃라인과 비트맵 폰트, DOS 시대 파일, ROM, OS/2, HWP, 클래식 Mac, 기존 페이스. 레시피 명령과
현재 도구가 어긋날 때 어느 쪽을 고칠지도 정한다.

**예시 프롬프트.**

| 사용자가 입력 | 에이전트가 하는 일 |
| --- | --- |
| "이 MSX ROM으로 한글 폰트를 만들어 줘." | [한국 MSX 폰트](recipes/rom-msx.ko.md#한국-msx-폰트-msx2와-msx1)로 보내고, 처음이면 [코딩 에이전트로](recipes/rom-msx.ko.md#코딩-에이전트로-권장)를 권한다 |
| "KS C 5601 BDF가 있어." | [KS C 5601 BDF와 PCF](recipes/bitmap-fonts.ko.md#ks-c-5601-bdf와-pcf)를 읽히고 완성형 행과 자모 행 중 하나를 고르게 한다 |
| "레시피 명령이 도구의 `--help`와 달라." | 어느 쪽이 낡았는지 찾아 같은 변경에서 문서를 고치고, 커밋에 그 사실을 적는다 |

**다루지 않는 것.** 옵션의 뜻, 바이너리 형식, 맞춤이 동작하는 방식([자모 분리](jamo-split.ko.md)).

## 3. `svf-fonts-hangul-basics`

**적용.** *음절 구조, 인코딩, 완성형 페이스와 자모 세트의 비교, 벌과 클래스, JSET/JMAP 한도, 흔한 함정 등 한글과
SVF의 배경이 필요할 때.*

**알려 주는 것.** 19 x 21 x 28 구조와 유니코드 공식, 인코딩마다 담는 글자 수(KS X 1001, CP949, 조합형, 유니코드),
페이스와 자모 세트의 크기, 벌이 고르는 규칙, JSET v1/v2/BIG/JMAP의 모양과 한도, 함정 넷과 대신 할 일.

**예시 프롬프트.**

| 사용자가 입력 | 에이전트가 하는 일 |
| --- | --- |
| "KS 밖 8,822자가 왜 비어 있어?" | KS만 담은 원본에는 그 데이터가 없다고 설명하고 [크기와 정확도](recipes/sets.ko.md#크기와-정확도)로 보낸다 |
| "조합형이 뭐야?" | 16비트 필드와 [비트 배치](jamo-sets/character-set.ko.md#12-조합형-16비트-코드의-비트-배치)를 함께 읽힌다 |
| "벌은 몇 개가 좋아?" | 벌 선택 규칙과 [벌 수 정하기](recipes/sets.ko.md#벌-수-정하기)를 가리킨다 |

**다루지 않는 것.** 실행할 명령, 특정 페이스의 수치. 그런 수치는 레시피에서 측정한다.

## 4. `svf-fonts-docs`

**적용.** *이 저장소의 문서, 그림, README 항목을 쓰거나 관리할 때.*

**알려 주는 것.** 모든 문서는 `X.md`와 `X.ko.md` 두 파일이고 첫 줄의 언어 전환을 가지며, 같은 커밋에서 함께 바뀐다.
앵커는 파일마다 다르다. 문체는 짧고 압축적이고, 수치는 측정한 값이며, 한 사실은 한 문서에 두고, 사적 자료(로컬 경로,
호스트 이름, 에이전트·카드 id)는 넣지 않는다. 그림은 `tools/doc_figures_*.py`가 그리고 `--check`로 확인하며, PNG를
직접 고치지 않는다. 새 문서는 두 언어의 README 색인에 넣는다.

**예시 프롬프트.**

| 사용자가 입력 | 에이전트가 하는 일 |
| --- | --- |
| "새 `--min-iou` 옵션을 문서에 적어 줘." | [도구](tools.ko.md)와 그 한국어 짝을 같은 절과 수치로 고치고 측정한 입력을 밝힌다. 다른 문서의 명령을 복사하지 않는다 |
| "README 색인에 내 새 문서가 없어." | 두 README에 행을 넣고 필요한 문서에서 링크한다 |
| "그림이 본문과 달라." | 그림 스크립트의 `--check`를 돌리고 `--out`으로 다시 만든다. PNG를 고치지 않는다 |

**다루지 않는 것.** 도구 코드와 테스트. 그리고 문서가 무슨 내용을 담아야 하는지는 그 주제의 문서가 정한다.

## 5. 스킬 로드하기

### 5.1. Claude Code

Claude Code는 프로젝트 루트의 `.claude/skills/<name>/SKILL.md`, 저장소 루트까지의 상위 디렉터리에 있는
`.claude/skills/`, 또는 사용자 수준 `~/.claude/skills/<name>/SKILL.md`에서 스킬을 읽는다. 이 저장소는 스킬을
`skills/`에 두므로, 하나씩 프로젝트 디렉터리로 링크한다.

```sh
mkdir -p .claude/skills
for s in skills/*/; do ln -sfn "../../$s" ".claude/skills/$(basename "$s")"; done
```

복사(`cp -r skills/svf-fonts-tools .claude/skills/`)도 되지만 어긋난다. 링크를 쓰고, 스킬을 고친 뒤에는 다시 실행한다.
링크는 로컬에만 두고 커밋하지 않는다. 가리키는 파일은 이미 `skills/`에 있다.

로드됐는지 확인한다.

| 명령 | 보여 주는 것 |
| --- | --- |
| `/skills` | 로드된 스킬을 `name`으로 보여 준다 |
| `/reload-skills` | 새 파일이나 고친 파일을 다시 읽는다(Claude Code는 디렉터리도 지켜본다) |
| `/context` | 스킬 목록이 컨텍스트에 어떻게 들어가는지 |
| `/skill-doctor` | 스킬마다 컨텍스트 비용과 사용량(v2.1.252 이후) |
| `/svf-fonts-tools` | 스킬을 직접 부른다. 부르지 않으면 `description`이 로드 여부를 정한다 |

이 절의 경로와 슬래시 명령은 2026-11-29에 Claude Code 공식 스킬 문서(`code.claude.com/docs/en/skills`)에서 확인했다.
그 문서가 설명하는 다른 필드(`disable-model-invocation`, `user-invocable`, `allowed-tools`, `context: fork`)는 이
스킬들이 쓰지 않는다.

### 5.2. OpenAI Codex CLI와 다른 에이전트

이 저장소는 특정 벤더의 설정 파일을 두지 않는다. `SKILL.md` 형식 지침을 읽는 에이전트라면 같은 방식으로 쓴다. 작업에
맞는 파일을 직접 가리키거나(`skills/svf-fonts-tools/SKILL.md` 등), 에이전트가 읽는 저장소 지침 파일(예:
`AGENTS.md`)에 폰트 작업 전에 맞는 스킬을 읽으라는 한 줄을 둔다. `description` 줄이 로드 조건이므로 `Use when`으로
시작하는 한 줄을 유지한다.

### 5.3. 스킬을 고치는 자리

이 저장소의 `skills/` 안에서만 고친다. 홈 디렉터리에 스킬을 복사해 고치면 둘이 어긋나고 테스트는 복사본을 보지
않는다. `tools/test_skills.py`가 `skills/`의 파일을 검사한다.

## 6. 스킬을 최신으로 유지하기

프로젝트 루트에서 실행한다.

```sh
python3 -B -m unittest tools.test_skills
```

| 검사 | 실패하는 때 |
| --- | --- |
| 프런트매터 | `---` 블록이 없거나, `name`이 폴더와 다르거나, `description`이 `Use when `로 시작하는 한 줄이 아닐 때 |
| 도구 경로 | 스킬이 적은 `tools/`, `maker/`, `web/`의 `.py` 경로가 없을 때 |
| 옵션 | `jamoset.py`나 `jamohybrid.py`를 적은 줄의 `--option`이 그 파일의 `add_argument`에 없을 때 |
| 링크 | 상대 링크의 파일이 없거나, 앵커가 대상의 제목·`<a id>`에 없을 때 |
| 사적 자료 | 로컬 절대 경로가 나올 때 |
| 기초 수치 | JSET 한도나 11,172가 `tools/jamoset.py`의 상수와 다를 때 |

바뀐 것에 따라 함께 고칠 곳:

| 바뀐 것 | 같은 커밋에서 고칠 곳 |
| --- | --- |
| 옵션이 늘거나 이름이 바뀌거나 없어짐 | 그 옵션을 적은 스킬 줄, [도구](tools.ko.md)와 그 짝 |
| 도구 파일이 늘거나 옮겨짐 | `svf-fonts-tools`의 일-도구 표 |
| 문서 제목이 바뀜 | 그 앵커를 쓰는 모든 스킬 링크 |
| JSET 한도나 음절 수가 바뀜 | `svf-fonts-hangul-basics`의 표(테스트가 상수를 읽는다) |
| 스킬이 늘거나 이름이 바뀜 | 폴더와 `name`, README 색인, 이 문서 위쪽의 표 |

이 문서의 짝(`docs/skills.md`, `docs/skills.ko.md`)도 다른 문서처럼 함께 바뀐다.

## 7. 호스트 전용 비공개 스킬

관리자는 자기 기계에서 쓰는 다섯 번째 스킬도 쓴다: 인터프리터와 환경, 메모리를 제한한 빌드, 병합 게이트와 리뷰
레인, 그곳에서 겪은 함정. 이 저장소 밖에 두며 공개 스킬 묶음에 들지 않는다. `skills/`의 어느 스킬도 그것에 기대지
않는다.
