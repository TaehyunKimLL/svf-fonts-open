**English** | [한국어](jamo-split.ko.md)

# Jamo splitting: a jamo set from a precomposed font

A [precomposed](glossary.md#precomposed-and-combining-완성형과-조합형) (완성형) font draws every syllable whole. A [jamo set](glossary.md#jamo-set-자모-세트) (조합형) stores initial, medial and final [**pieces**](glossary.md#piece-조각) in
a few [**sets**](glossary.md#set-벌) (벌) and composes each syllable from two or three of them ([Jamo sets](jamo-sets.md)). **Jamo splitting**
(자모 분리) recovers those pieces from a precomposed font. These pages explain how the repository's tools fit pieces, how
different sources fare, where fitting struggles, what earlier attempts taught, and how the 2026-11 learned split works.
For a step-by-step walkthrough with three OFL fonts and copy-pasteable commands, see the
[Hands-on guide to jamo splitting](jamo-split-guide.md).

Chapters 1–4 and 8 use numbers measured with this repository's tools or cited from the recipe documents. Chapter 6,
chapter 7, and numbers marked "in research" come from earlier research runs (partly on proprietary fonts) and cannot be
reproduced from this repository. Figures are generated from OFL fonts in `ttf/` (NanumGothic Regular, Neo Dunggeunmo,
Neo Dunggeunmo Pro) by `python3 -I tools/doc_figures_split.py` (`--check` compares byte for byte).

## Contents

| Document | Covers |
|---|---|
| [1–2. The problem and how fitting works](jamo-split/fitting.md) | Task definition, why small sizes and touching strokes are hard, tools and maker routes, targets, layouts and adaptive splitting, 1 bpp / 2 bpp / vector / Mac HangulTalk fits, shrinking, exceptions, metrics |
| [3–4. Choosing sets and case-by-case results](jamo-split/sets-and-cases.md) | Set systems and limits, measured bytes-vs-IoU curves, shrinking with `jamomerge.py`, when to raise sets or use LIST, rule of thumb, results across piece fonts, outline designs, blank medial ㅡ, ROMs, Mac, 2 bpp |
| [5–6. Limitations and lessons learned](jamo-split/limits-and-lessons.md) | Ten known weaknesses (small sizes, IoU vs identity, blank pieces, non-piece designs, compound vowels, 2 bpp, guessed syllables, limits, speed, route differences) and chronology of 2026-10/11 attempts |
| [7. A learned split (research, 2026-11)](jamo-split/learned-split.md) | Apple/Gulim ground truth, why pixel fitting misassigns pixels, 1.9 M-param U-Net model, hybrid grouping, identity gates (bars/ticks), size vs accuracy, JSET BIG, `tools/jamohybrid.py` v1/v2, open problems |

On this page: [8. Practical guidance](#8-practical-guidance) · [9. References and links](#9-references-and-links) · [Moved sections](#moved-sections).

## 8. Practical guidance

```mermaid
flowchart TD
  A["precomposed font + target<br/>(memory, size, bpp)"] --> B{"memory for the<br/>precomposed face?"}
  B -->|"yes, and 2,350 syllables are enough"| KP["keep precomposed"]
  B -->|"no, or 11,172 needed"| C{"source kind"}
  C -->|"raw DOS johab file"| D["its own system, read directly<br/>(jamoset --layout 844 FILE: no fit)"]
  C -->|"composite TTF"| E["jamovec master --components"]
  C -->|"bitmap / ROM / outline"| S{"memory budget<br/>for the jamo set (3.5)"}
  S -->|"tight: about 12-20 KB"| F1["621 or 844"]
  S -->|"about 20-40 KB"| F2["adaptive:12,8,6<br/>or 16,12,8"]
  S -->|"quality first"| F3["adaptive (cap 32,24,12<br/>or 32,24,16)"]
  F1 --> G{"mean IoU"}
  F2 --> G
  F3 --> G
  G -->|">= 0.98: the source is<br/>an OR of pieces"| H["keep it; try a smaller<br/>system if memory matters"]
  G -->|"below, gain still rising<br/>with the cap (3.2)"| UP["next cap up;<br/>BIG only if the format limits"]
  G -->|"0.9 - 0.98, gain flat"| FL["keep it; LIST for the<br/>frequent syllables"]
  G -->|"< 0.9 at the cap that fits"| J{"size <= 16 px<br/>or a design not from pieces?"}
  UP --> G
  J -->|yes| K["precomposed, or a small system<br/>+ LIST of the frequent syllables"]
  J -->|no| L["largest cap; jamomerge<br/>--points to the budget (3.3)"]
  H --> M["look: svfline / picker;<br/>check compat jamo and ㅡ"]
  FL --> M
  K --> M
  L --> M
  M --> N{"over budget?"}
  N -->|yes| R["jamomerge --points (3.3)"]
  R --> M
  N -->|no| Q{"a few frequent syllables wrong?"}
  Q -->|yes| O["jamoexc LIST (<= 255)"]
  Q -->|no| P["done"]
```

- **Which layout:** start from the memory budget and source type ([rule of thumb](jamo-split/sets-and-cases.md#35-rule-of-thumb)),
  not `844`, and read the IoU. At >= 0.98 the source is close to an OR of pieces (more sets buy almost nothing; a
  smaller system may suffice). Below that, raise the cap while steps still gain
  ([3.2](jamo-split/sets-and-cases.md#32-what-more-sets-buy-a-measured-curve)) and shrink to budget with `jamomerge.py`
  ([3.3](jamo-split/sets-and-cases.md#33-going-down-fitting-a-memory-budget)). Below 0.9 at the fitting cap, keep the
  precomposed face or add LIST exceptions ([Choosing the number of sets](recipes/sets.md#choosing-the-number-of-sets-벌-수)).
- **Quality bar:** >= 0.98 when the face must match its source (0.995+ adaptive for piece-built fonts). For a usable
  outline face at 16–24 px, ~0.94–0.97 overall with corpus-weighted IoU near 0.98 (like `svf/jamo-extra/`). Below 0.9,
  inspect visually before deciding.
- **When to add LIST exceptions:** when frequent syllables carry the errors — sort by `usage x (1 - IoU)`, store top
  syllables whole, and stop at 255 or when the next entry gains less than adding a set.
- **2 bpp:** fit 2 bpp from outlines rather than downscaling a 1 bpp fit, read level error, and use adaptive sets for
  precomposed designs.
- **Always:** run `--check`, inspect a rendered line (`svfline.py line` or the picker), and verify compatibility jamo
  (especially blank ㅡ, [4.3](jamo-split/sets-and-cases.md#43-small-pixel-fonts-the-blank-medial-ㅡ)).

## 9. References and links

**In this repository**

- [Jamo sets](jamo-sets.md): format (JSET v1/v2, BIG, JMAP, LIST), set systems, IoU ([2.1.1](jamo-sets/sets-and-systems.md#211-iou-composition-quality)), Seoul12 ([6.4](jamo-sets/jmap-and-list.md#64-seoul12-one-font-two-structures)).
- [Anti-aliasing](anti-aliasing.md): composition by the maximum and 2 bpp metrics.
- Recipes: [Outline fonts](recipes/outline-fonts.md), [Faces of svf/](recipes/svf-faces.md), [Choosing the number of sets](recipes/sets.md), [86Box ROMs](recipes/rom-86box.md), [MAME ROMs](recipes/rom-mame.md), [MSX ROMs](recipes/rom-msx.md), [Programs and drivers](recipes/programs-and-drivers.md), [Classic Mac](recipes/classic-mac.md), [Desktop routes](recipes/desktop-routes.md).
- [Tools](tools.md): `jamoset.py`, `jamovec.py`, `jamomerge.py`, `jamofill.py`, `jamoexc.py`, `macfbit_svf.py`, `jamohybrid.py`, `doc_figures_split.py` and libraries.
- [SVF specification](../spec/SVF.md): JSET and JMAP blocks and limits.
- [`svf/jamo-extra/FACES.TSV`](../svf/jamo-extra/FACES.TSV): quality of the shipped fitted faces.

**External**

- [Wikipedia: Jaccard index](https://en.wikipedia.org/wiki/Jaccard_index) (intersection over union).
- [FreeType: text rendering and hinting](https://freetype.org/freetype2/docs/hinting/text-rendering-general.html).
- [Glyphs forum: divergent Hangeul composition setups](https://forum.glyphsapp.com/t/divergent-hangeul-composition-setups/29856).
- [Unifoundry: Hangul syllable generation (Johab 6/3/1)](https://unifoundry.com/hangul/hangul-generation.html).
- [Hangul Bitmap Data Compression Embedded in TrueType Font (KIISE, 2006)](https://koreascience.kr/article/JAKO200629734288886.pub?lang=en).

## Moved sections

This guide was split into focused part pages in `docs/jamo-split/`. Links to old section anchors land on the matching row below.

| Old anchor of `docs/jamo-split.md` | Now in |
|---|---|
| <a id="1-what-the-problem-is"></a>`#1-what-the-problem-is` | [1. What the problem is](jamo-split/fitting.md#1-what-the-problem-is) |
| <a id="11-the-task"></a>`#11-the-task` | [1.1 The task](jamo-split/fitting.md#11-the-task) |
| <a id="12-why-it-is-hard"></a>`#12-why-it-is-hard` | [1.2 Why it is hard](jamo-split/fitting.md#12-why-it-is-hard) |
| <a id="2-how-the-fit-works"></a>`#2-how-the-fit-works` | [2. How the fit works](jamo-split/fitting.md#2-how-the-fit-works) |
| <a id="21-the-tools-and-the-routes"></a>`#21-the-tools-and-the-routes` | [2.1 The tools and the routes](jamo-split/fitting.md#21-the-tools-and-the-routes) |
| <a id="22-targets"></a>`#22-targets` | [2.2 Targets](jamo-split/fitting.md#22-targets) |
| <a id="23-layouts-what-is-fitted"></a>`#23-layouts-what-is-fitted` | [2.3 Layouts: what is fitted](jamo-split/fitting.md#23-layouts-what-is-fitted) |
| <a id="24-the-1-bpp-fit-jamofitfit_pieces"></a>`#24-the-1-bpp-fit-jamofitfit_pieces` | [2.4 The 1 bpp fit (`jamofit.fit_pieces`)](jamo-split/fitting.md#24-the-1-bpp-fit-jamofitfit_pieces) |
| <a id="25-2-bpp-jamoaapy"></a>`#25-2-bpp-jamoaapy` | [2.5 2 bpp (`jamoaa.py`)](jamo-split/fitting.md#25-2-bpp-jamoaapy) |
| <a id="26-vector-fit-jamovecpy"></a>`#26-vector-fit-jamovecpy` | [2.6 Vector fit (`jamovec.py`)](jamo-split/fitting.md#26-vector-fit-jamovecpy) |
| <a id="27-after-the-fit-shrinking-and-exceptions"></a>`#27-after-the-fit-shrinking-and-exceptions` | [2.7 After the fit: shrinking and exceptions](jamo-split/fitting.md#27-after-the-fit-shrinking-and-exceptions) |
| <a id="28-mac-hangultalk-71x-macfbit_svfpy"></a>`#28-mac-hangultalk-71x-macfbit_svfpy` | [2.8 Mac HangulTalk 7.1.x (`macfbit_svf.py`)](jamo-split/fitting.md#28-mac-hangultalk-71x-macfbit_svfpy) |
| <a id="29-measuring-the-result"></a>`#29-measuring-the-result` | [2.9 Measuring the result](jamo-split/fitting.md#29-measuring-the-result) |
| <a id="3-choosing-and-adjusting-the-number-of-sets"></a>`#3-choosing-and-adjusting-the-number-of-sets` | [3. Choosing and adjusting the number of sets](jamo-split/sets-and-cases.md#3-choosing-and-adjusting-the-number-of-sets) |
| <a id="31-the-set-systems-and-their-limits"></a>`#31-the-set-systems-and-their-limits` | [3.1 The set systems and their limits](jamo-split/sets-and-cases.md#31-the-set-systems-and-their-limits) |
| <a id="32-what-more-sets-buy-a-measured-curve"></a>`#32-what-more-sets-buy-a-measured-curve` | [3.2 What more sets buy: a measured curve](jamo-split/sets-and-cases.md#32-what-more-sets-buy-a-measured-curve) |
| <a id="33-going-down-fitting-a-memory-budget"></a>`#33-going-down-fitting-a-memory-budget` | [3.3 Going down: fitting a memory budget](jamo-split/sets-and-cases.md#33-going-down-fitting-a-memory-budget) |
| <a id="34-going-up-adaptive-big-or-exceptions"></a>`#34-going-up-adaptive-big-or-exceptions` | [3.4 Going up: adaptive, BIG or exceptions](jamo-split/sets-and-cases.md#34-going-up-adaptive-big-or-exceptions) |
| <a id="35-rule-of-thumb"></a>`#35-rule-of-thumb` | [3.5 Rule of thumb](jamo-split/sets-and-cases.md#35-rule-of-thumb) |
| <a id="4-case-by-case"></a>`#4-case-by-case` | [4. Case by case](jamo-split/sets-and-cases.md#4-case-by-case) |
| <a id="41-fonts-drawn-from-pieces"></a>`#41-fonts-drawn-from-pieces` | [4.1 Fonts drawn from pieces](jamo-split/sets-and-cases.md#41-fonts-drawn-from-pieces) |
| <a id="42-real-precomposed-designs"></a>`#42-real-precomposed-designs` | [4.2 Real precomposed designs](jamo-split/sets-and-cases.md#42-real-precomposed-designs) |
| <a id="43-small-pixel-fonts-the-blank-medial-ㅡ"></a>`#43-small-pixel-fonts-the-blank-medial-ㅡ` | [4.3 Small pixel fonts: the blank medial ㅡ](jamo-split/sets-and-cases.md#43-small-pixel-fonts-the-blank-medial-ㅡ) |
| <a id="44-rom-fonts"></a>`#44-rom-fonts` | [4.4 ROM fonts](jamo-split/sets-and-cases.md#44-rom-fonts) |
| <a id="45-mac-hangultalk-table-fonts"></a>`#45-mac-hangultalk-table-fonts` | [4.5 Mac HangulTalk table fonts](jamo-split/sets-and-cases.md#45-mac-hangultalk-table-fonts) |
| <a id="46-outline-fonts-at-12-and-16-px"></a>`#46-outline-fonts-at-12-and-16-px` | [4.6 Outline fonts at 12 and 16 px](jamo-split/sets-and-cases.md#46-outline-fonts-at-12-and-16-px) |
| <a id="47-2-bpp-faces"></a>`#47-2-bpp-faces` | [4.7 2 bpp faces](jamo-split/sets-and-cases.md#47-2-bpp-faces) |
| <a id="48-exceptions-with-list"></a>`#48-exceptions-with-list` | [4.8 Exceptions with LIST](jamo-split/sets-and-cases.md#48-exceptions-with-list) |
| <a id="49-when-to-keep-the-precomposed-face"></a>`#49-when-to-keep-the-precomposed-face` | [4.9 When to keep the precomposed face](jamo-split/sets-and-cases.md#49-when-to-keep-the-precomposed-face) |
| <a id="5-what-we-do-poorly"></a>`#5-what-we-do-poorly` | [5. What we do poorly](jamo-split/limits-and-lessons.md#5-what-we-do-poorly) |
| <a id="6-problems-met-and-what-was-learned"></a>`#6-problems-met-and-what-was-learned` | [6. Problems met and what was learned](jamo-split/limits-and-lessons.md#6-problems-met-and-what-was-learned) |
| <a id="7-a-learned-split-research-2026-11"></a>`#7-a-learned-split-research-2026-11` | [7. A learned split (research, 2026-11)](jamo-split/learned-split.md#7-a-learned-split-research-2026-11) |
| <a id="71-ground-truth"></a>`#71-ground-truth` | [7.1 Ground truth](jamo-split/learned-split.md#71-ground-truth) |
| <a id="72-why-pixel-fitting-splits-wrongly"></a>`#72-why-pixel-fitting-splits-wrongly` | [7.2 Why pixel fitting splits wrongly](jamo-split/learned-split.md#72-why-pixel-fitting-splits-wrongly) |
| <a id="73-a-per-pixel-model"></a>`#73-a-per-pixel-model` | [7.3 A per-pixel model](jamo-split/learned-split.md#73-a-per-pixel-model) |
| <a id="74-grouping-into-sets"></a>`#74-grouping-into-sets` | [7.4 Grouping into sets](jamo-split/learned-split.md#74-grouping-into-sets) |
| <a id="75-identity-gates"></a>`#75-identity-gates` | [7.5 Identity gates](jamo-split/learned-split.md#75-identity-gates) |
| <a id="76-size-and-accuracy"></a>`#76-size-and-accuracy` | [7.6 Size and accuracy](jamo-split/learned-split.md#76-size-and-accuracy) |
| <a id="77-the-jset-big-option"></a>`#77-the-jset-big-option` | [7.7 The JSET BIG option](jamo-split/learned-split.md#77-the-jset-big-option) |
| <a id="78-availability"></a>`#78-availability` | [7.8 Availability](jamo-split/learned-split.md#78-availability) |
| <a id="79-open-problems"></a>`#79-open-problems` | [7.9 Open problems](jamo-split/learned-split.md#79-open-problems) |

---

[Project overview](../README.md) · [Jamo sets](jamo-sets.md) · [Hands-on guide](jamo-split-guide.md)
