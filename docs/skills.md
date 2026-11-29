**English** | [한국어](skills.ko.md)

# Agent skills

`skills/` holds four instruction files for coding agents. A skill is loaded when a task matches its `description`; it
routes the agent to the tool or the document for the job and lists the habits that job needs. It is not a second copy of
the reference: the option reference is [tools](tools.md), the conversion procedures are [recipes](recipes.md), the
format is the [specification](../spec/SVF.md).

Why they exist: an agent that can run the tools still picks the wrong one for a source, forgets that `python3 -I` hides
fontTools, or calls a face done without the checks. A skill keeps those decisions where the repository states them.

| Skill | Loads when | Reference it points to |
| --- | --- | --- |
| [`svf-fonts-tools`](../skills/svf-fonts-tools/SKILL.md) | a tool must be chosen or run, or an import fails | [tools](tools.md) |
| [`svf-fonts-recipes`](../skills/svf-fonts-recipes/SKILL.md) | a font must become a face and the route is unclear | [recipes](recipes.md), `docs/recipes/` |
| [`svf-fonts-hangul-basics`](../skills/svf-fonts-hangul-basics/SKILL.md) | Hangul or SVF background is needed | [jamo sets](jamo-sets.md), [jamo split](jamo-split.md) |
| [`svf-fonts-docs`](../skills/svf-fonts-docs/SKILL.md) | a document, figure or README entry is written | the rules below and [recipes](recipes.md) |

## 1. `svf-fonts-tools`

**Applies to.** *Use when choosing or running a tool of this repository to build, convert, fit or inspect an SVF face,
or when a tool fails to import a dependency.*

**What it tells the agent.** A job-to-tool table (outline to a precomposed face or a jamo set, edit, inspect, find a
font in a program), the package each path needs and what is lost without it, `python3 -I` against `-P`, the rules for
untrusted font data, the commands every finished face ends with, and the size, accuracy and run-time notes.

**Example prompts.**

| You type | What the agent does |
| --- | --- |
| "Turn this TTF into a jamo set." | picks `tools/jamoset.py --from-ttf`, reads that section in [tools](tools.md), runs it, then the [face checks](recipes.md#checking-a-face) |
| "`mkfont.py` fails with `ModuleNotFoundError: PIL`." | uses the dependency table to match the interpreter and the package, tries `-P` or the environment the docs name; it does not patch the tool |
| "Which tool gives me a 2 bpp face from Galmuri11?" | names `jamoset.py --bpp 2` and sends it to the [2 bpp section](recipes/outline-fonts.md#2-bpp-anti-aliased-faces-from-a-truetypeopentype-font) of the outline recipe |

**Does not cover.** A tool's options (that is [tools](tools.md) and `--help`), the procedure for an input kind (that is
[recipes](recipes.md)), or the file format (that is the [specification](../spec/SVF.md)).

## 2. `svf-fonts-recipes`

**Applies to.** *Use when a font of some format must become an SVF face and you need the recipe document and section
for that source.*

**What it tells the agent.** The two decisions first (precomposed face or jamo set, then which source row), and the
source-to-document table for outline and bitmap fonts, DOS-era files, ROMs, OS/2, HWP, classic Mac and existing faces.
It also says what to do when a recipe command and the current tool disagree.

**Example prompts.**

| You type | What the agent does |
| --- | --- |
| "Make a Korean font out of this MSX ROM." | sends it to [Korean MSX fonts](recipes/rom-msx.md#korean-msx-fonts-msx2-and-msx1), and for a first pass to [With a coding agent](recipes/rom-msx.md#with-a-coding-agent-recommended) |
| "I have a BDF in KS C 5601." | reads [KS C 5601 BDF and PCF](recipes/bitmap-fonts.md#ks-c-5601-bdf-and-pcf), then takes the precomposed or the jamo row |
| "The recipe command does not match the tool's `--help`." | finds which side is stale, fixes the document in the same change, and says which side in the commit |

**Does not cover.** What an option means, the binary format, or how a fit works (that is
[jamo splitting](jamo-split.md)).

## 3. `svf-fonts-hangul-basics`

**Applies to.** *Use when you need the Hangul and SVF background for a font task: syllable structure, encodings,
precomposed faces against jamo sets, sets and classes, the JSET/JMAP limits and the usual surprises.*

**What it tells the agent.** The 19 x 21 x 28 structure and the Unicode formula, what each encoding covers (KS X 1001,
CP949, johab, Unicode), the size of a face against a jamo set, how a set (벌) is chosen, the shapes and limits of JSET
v1/v2/BIG/JMAP, and four pitfalls with what to do instead.

**Example prompts.**

| You type | What the agent does |
| --- | --- |
| "Why are the 8,822 syllables outside KS blank in my face?" | explains that a KS-only source holds no data for them, and points at [Size and accuracy](recipes/sets.md#size-and-accuracy) |
| "Explain johab to me." | gives the 16-bit fields and reads [the bit layout](jamo-sets/character-set.md#12-the-bit-layout-of-the-16-bit-johab-code) with it |
| "How many sets (벌) should this face have?" | gives the selection rule and [Choosing the number of sets](recipes/sets.md#choosing-the-number-of-sets) |

**Does not cover.** The commands to run, or the numbers of one face; those are measured in the recipes.

## 4. `svf-fonts-docs`

**Applies to.** *Use when writing or maintaining a document, figure or README entry in this repository.*

**What it tells the agent.** Every document is a pair (`X.md`, `X.ko.md`) with a one-line language switch, and the pair
changes in the same commit. Anchors belong to each file. The style is plain and compact, numbers are measured, a fact
lives in one document, and no private material (local paths, host names, agent or card ids) enters the text. Figures
come from `tools/doc_figures_*.py` and are checked with `--check`. A new document enters the README index in both
languages.

**Example prompts.**

| You type | What the agent does |
| --- | --- |
| "Document the new `--min-iou` option." | edits [tools](tools.md) and its Korean pair with the same sections and numbers, names the measured input, and copies no command that lives elsewhere |
| "The README index is missing the document I added." | adds the row in both READMEs and links the document from the pages that need it |
| "The figure does not match the text." | runs the figure script's `--check`, regenerates with `--out` instead of editing a PNG |

**Does not cover.** Tool code or the tests, and it does not decide what a document should say; that belongs to the
topic's own document.

## 5. Loading a skill

### 5.1. Claude Code

Claude Code reads a skill from `.claude/skills/<name>/SKILL.md` in the project root, from `.claude/skills/` in parent
directories up to the repository root, or from the user-level `~/.claude/skills/<name>/SKILL.md`. This repository keeps
the skills in `skills/`, so link each one into the project directory:

```sh
mkdir -p .claude/skills
for s in skills/*/; do ln -sfn "../../$s" ".claude/skills/$(basename "$s")"; done
```

A copy (`cp -r skills/svf-fonts-tools .claude/skills/`) works too but drifts; prefer the link, and run the loop again
after a skill changes. The links are local: do not commit them, since the files they point to are already in `skills/`.

Check that a skill is loaded:

| Command | Shows |
| --- | --- |
| `/skills` | the loaded skills, under their `name` |
| `/reload-skills` | reloads the skills after a new or edited file (Claude Code also watches the directory) |
| `/context` | the skill listing among the context |
| `/skill-doctor` | each skill's context cost and usage (v2.1.252 and later) |
| `/svf-fonts-tools` | invokes one skill explicitly; without it, the `description` decides |

The paths and slash commands in this section were checked against the official Claude Code skills page
(`code.claude.com/docs/en/skills`) on 2026-11-29. The other fields that page documents (`disable-model-invocation`,
`user-invocable`, `allowed-tools`, `context: fork`) are not used by these skills.

### 5.2. Codex CLI and other agents

This repository ships no configuration for one vendor. An agent that reads `SKILL.md`-style instructions uses these
files the same way: point it at the file for the task (`skills/svf-fonts-tools/SKILL.md` and the others), or put one
line in the repository instruction file the agent reads (for example `AGENTS.md`) saying to read the matching skill
before a font task. The `description` line is the trigger text, so keep it one line starting with `Use when`.

### 5.3. Where a skill is edited

Only in `skills/` of this repository. Do not copy a skill into a home directory and edit there: the two copies drift and
the tests do not see the copy. `tools/test_skills.py` checks the files in `skills/`.

## 6. Keeping the skills in step

Run from the repository root:

```sh
python3 -B -m unittest tools.test_skills
```

| Check | Fails when |
| --- | --- |
| frontmatter | there is no `---` block, `name` differs from the folder, or `description` is not one line starting `Use when ` |
| tool paths | a `tools/`, `maker/` or `web/` `.py` path the skill names does not exist |
| options | a line naming `jamoset.py` or `jamohybrid.py` carries a `--option` that file's `add_argument` does not define |
| links | a relative link points at a missing file, or an anchor at a heading or `<a id>` the target lacks |
| private material | a local absolute path appears |
| basics numbers | the JSET limits or the 11,172 count differ from the constants in `tools/jamoset.py` |

What follows from a change:

| Change | Update in the same commit |
| --- | --- |
| an option is added, renamed or removed | the skill line that names it; [tools](tools.md) and its pair |
| a tool file is added or moved | the job-to-tool table in `svf-fonts-tools` |
| a document heading changes | every skill link that carries that anchor |
| the JSET limits or the syllable count change | the tables in `svf-fonts-hangul-basics`; the test reads the constants |
| a skill is added or renamed | its folder and `name`, the README index, and the table at the top of this page |

The pair of this page (`docs/skills.md`, `docs/skills.ko.md`) changes together like every other document.

## 7. The private host skill

Maintainers also use a fifth skill for operations on their own machine: interpreters and environments, memory-capped
builds, the merge gate and review lanes, and the pitfalls met there. It is kept outside this repository, is not part of
the public set, and no skill in `skills/` depends on it.
