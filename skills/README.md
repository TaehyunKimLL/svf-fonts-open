**English** | [한국어](README.ko.md)

# Agent skills

The four instruction files here are for coding agents. Each one routes a task to the tool or document for the job; none
of them repeats the reference.

- [`svf-fonts-tools/SKILL.md`](svf-fonts-tools/SKILL.md) — which tool for which job, dependencies, safety, the checks a face ends with.
- [`svf-fonts-recipes/SKILL.md`](svf-fonts-recipes/SKILL.md) — the recipe document and section for a kind of source.
- [`svf-fonts-hangul-basics/SKILL.md`](svf-fonts-hangul-basics/SKILL.md) — Hangul and SVF background, sets, limits, pitfalls.
- [`svf-fonts-docs/SKILL.md`](svf-fonts-docs/SKILL.md) — writing a document, figure or README entry in this repository.

How to load them (Claude Code, Codex CLI and other agents), what each covers with example prompts, and the checks that
keep them in step: [docs/skills.md](../docs/skills.md) · [한국어](../docs/skills.ko.md).

Edit a skill only here, and run `python3 -B -m unittest tools.test_skills`. Do not keep an edited copy in a home
directory: the two drift and the test does not see the copy.
