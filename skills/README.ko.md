[English](README.md) | **한국어**

# 에이전트 스킬

이 디렉터리의 지침 파일 네 개는 코딩 에이전트를 위한 것이다. 각각 작업을 그 일에 맞는 도구나 문서로 안내하며,
설명서를 다시 쓰지 않는다.

- [`svf-fonts-tools/SKILL.md`](svf-fonts-tools/SKILL.md) — 일과 도구, 의존성, 안전, 끝난 페이스가 거치는 검사.
- [`svf-fonts-recipes/SKILL.md`](svf-fonts-recipes/SKILL.md) — 입력 종류에 맞는 레시피 문서와 절.
- [`svf-fonts-hangul-basics/SKILL.md`](svf-fonts-hangul-basics/SKILL.md) — 한글·SVF 배경, 벌, 한도, 함정.
- [`svf-fonts-docs/SKILL.md`](svf-fonts-docs/SKILL.md) — 이 저장소의 문서·그림·README 항목 작성.

로드하는 법(Claude Code, Codex CLI와 다른 에이전트), 스킬마다의 적용 범위와 예시 프롬프트, 어긋나지 않게 하는 검사:
[docs/skills.ko.md](../docs/skills.ko.md) · [English](../docs/skills.md).

스킬은 여기서만 고치고 `python3 -B -m unittest tools.test_skills`를 실행한다. 홈 디렉터리에 복사해 고치지 않는다.
둘이 어긋나고 테스트는 복사본을 보지 않는다.
