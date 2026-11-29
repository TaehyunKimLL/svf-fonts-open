**English** | [한국어](fitting.ko.md)

# Jamo splitting: the problem and how fitting works

Up: [Jamo splitting index](../jamo-split.md) · Next: [Choosing sets and case-by-case results](sets-and-cases.md)

## 1. What the problem is

### 1.1 The task

Given the precomposed syllables of a font, find:

- **pieces**: for each set and each jamo, a bitmap (1 bpp) or a level map (2 bpp);
- **tables**: lead and tail classes, and for each `(lead class, medial, tail class)` cell the initial, medial and final set
  ([JSET](../jamo-sets/jset-format.md#41-the-model));

so that composing the chosen pieces reproduces each syllable. Composition is fixed by the format: bitwise **OR** at
1 bpp, and **per-pixel maximum** of levels at 2 bpp
([Anti-aliasing, chapter 3](../anti-aliasing.md#3-jamo-sets-the-maximum-not-or-at-levels)). Fitting changes only the
pieces and tables, never the composition rule.

A result is **exact** when every syllable composes identically to the font's own glyph, and **approximate** otherwise.
Exactness is possible only when the font itself was built by ORing pieces under a set system the layout can express; a
font designed syllable by syllable can only be approximated, because each shared piece compromises across the syllables
that reuse it.

![A precomposed syllable, the fitted pieces, the recomposition and the difference](../images/jamo-split/split.png)

*Figure 1. NanumGothic Regular baked at 16 px (`mkfont.py` render, 1 bpp) and fitted to 8x4x4 (`jamoset.fit_font`, free
pieces). Columns: 완성형 = precomposed glyph; 초성 / 중성 / 종성 조각 = initial / medial / final piece (`#` = piece
number); 조합 (색) = pieces overlaid (black where two pieces overlap); 차이 = difference (grey both, orange only in the
precomposed glyph, sky blue only in the composition). Over the 2,350 KS X 1001 syllables this fit is 15,336 bytes, 225
syllables exact, mean IoU 0.772. Note 글: both the medial ㅡ piece (#212, with stray dots) and the final piece (#324)
carry a bar one row below the glyph's own bar, so the composition draws the bar twice in the wrong row and misses the
glyph's row (IoU 0.513). In 꽃, medial ㅗ (#223) keeps only a short stem while the final piece draws the bar.*

### 1.2 Why it is hard

- **Strokes overlap and touch.** Precomposed glyphs do not record which jamo owns a shared pixel. Where an initial's
  foot touches a vowel's bar, the fit assigns that stroke wherever it lowers pixel error, not necessarily to the jamo it
  belongs to (Figure 1: the ㅡ bar of 글 in both medial and final pieces; the ㅗ bar of 꽃 in the final piece).
- **The same jamo changes shape by context.** The ㄱ in 가, 고 and 각 differ. A small set budget forces distinct shapes
  to share one piece, and the designer's own context grouping is absent from the font
  ([Glyphs forum on divergent Hangul composition setups](https://forum.glyphsapp.com/t/divergent-hangeul-composition-setups/29856)).
- **Touching strokes merge at small sizes.** At 12–16 px, gaps between jamo often drop to zero pixels. NanumGothic
  Regular baked by `mkfont.py` (FreeType grey rendering thresholded at 128) averages 3.13 8-connected ink components per
  KS syllable at 32 px, 2.87 at 16 px and 2.60 at 12 px; 557 of 2,350 syllables have fewer components at 16 px than at
  32 px, and 1,059 at 12 px (measured with `doc_figures_split.bake` and `components`).
- **Hinting shifts strokes per glyph.** Hinting snaps outlines to the pixel grid
  ([FreeType: on slight hinting](https://freetype.org/freetype2/docs/hinting/text-rendering-general.html))
  independently for each syllable, so the same jamo lands on different pixels across syllables. With FreeType's
  monochrome renderer (`mkfont.py --mono-hint`), 12 px components drop to 2.03 per syllable (1,561 syllables merged
  relative to 32 px) and 2.68 at 16 px (839 merged).
- **Pixel agreement is not identity.** A fit with high mean pixel IoU can still steal a stroke from another jamo or drop
  a stroke a reader needs ([What we do poorly](limits-and-lessons.md#5-what-we-do-poorly)).

![Touching strokes of the outline font at 12, 16 and 24 px](../images/jamo-split/touch.png)

*Figure 2. NanumGothic Regular baked by `mkfont.py` at 12, 16 and 24 px: FreeType grey rendering cut at 128
(회색조 >= 128, default) and monochrome hinting (`--mono-hint`). "N 덩어리" = N 8-connected ink components. At 12 px
with `--mono-hint`, 꿇 and 됐 collapse into a single component where every stroke touches.*

## 2. How the fit works

### 2.1 The tools and the routes

| Tool | Role |
|---|---|
| `tools/jamoset.py` | the command line: `--from-ttf FONT --size N` or `--from-svf FACE.SVF`, a `--layout`, `--bpp 1\|2`; writes the jamo set and reports the fit |
| `tools/jamofit.py` | the 1 bpp fit (`fit_pieces`), the GSUB mask (`mask_pieces`), the metrics (`iou`, `f1_tol1`, `quality_report`) |
| `tools/jamoadapt.py` | the adaptive set system: classes by clustering, sets split where the syllables sharing a piece disagree |
| `tools/jamoaa.py` | 2 bpp: exact-area rasteriser, contours assigned to jamo, median consensus, level refinement under the maximum |
| `tools/jamoseg.py` | outline segmentation of a syllable into its jamo with path clipping (library; imported by no tool, only by `tools/test_jamoaa.py`; `jamoaa.py` has its own contour assignment, which `jamovec.py` uses) |
| `tools/jamovec.py` | vector fit: pieces as outlines chosen once at a decision size, rendered to any size |
| `tools/jamomerge.py` | shrinks a fitted face to a byte budget by merging piece variants, sets and classes |
| `tools/jamofill.py` | research builder: AND cores of a strike grown into pieces, coordinate descent on a weighted error |
| `tools/jamoexc.py` | LIST exceptions: up to 255 syllables drawn whole (or recombined) over the jamo set |
| `tools/macfbit_svf.py` | Mac HangulTalk 7.1.x fonts: the Mac's own planes (JMAP) or a derived rule form (AND medials and finals, residual initials) |

The maker wraps these as **routes** (`maker/routes.py`): *bdfface + from-svf fit* (`bdfface.py` builds a precomposed
face from BDF files, then `jamoset.py --from-svf`), *experimental fit* (`--from-ttf --binarize threshold --mask-font
none`, or `--bpp 2`), *mask fit* (`--mask-font` the font itself with `--no-clean`, offered only when the font has GSUB
`ljmo`/`vjmo`/`tjmo` and both `freetype-py` and `uharfbuzz` load), *vector fit* (`jamovec.py master` then `render`), and
*composite* (`jamovec.py master --components`). See [Desktop routes](../recipes/desktop-routes.md).

```mermaid
flowchart TD
  S["precomposed source"] --> K{"what is it?"}
  K -->|"outline font, 1 bpp"| T["jamoset --from-ttf<br/>render the syllables at --size<br/>(mono, threshold or ridge)"]
  K -->|"outline font, 2 bpp"| AA["jamoset --from-ttf --bpp 2<br/>jamoaa.build (2.5)"]
  K -->|"bitmap face, BDF, ROM"| B["bdfface / mkfont<br/>to a 1 bpp precomposed SVF"]
  B --> V["jamoset --from-svf"]
  K -->|"TrueType with composite syllables"| C["jamovec master --components"]
  K -->|"outline, vector route"| M["jamovec master<br/>(segment once at 48 px)"]
  T --> Q{"adaptive layout<br/>or --clean?"}
  V --> Q
  Q -->|yes| P["fit_prep: donors, adaptive sets,<br/>donor masks"]
  Q -->|no| F
  P --> F["fit_font: pieces by<br/>coordinate descent"]
  F --> R["fit_report: compose with the engine rule,<br/>IoU, exact, F1 tol 1, blobs"]
  AA --> RA["aa: level error,<br/>IoU at level 2"]
  C --> RV["jamovec render --size --bpp"]
  M --> RV
  R --> O["jamo-set SVF"]
  RA --> O
  RV --> O
```

### 2.2 Targets

`--from-ttf` renders every syllable the font draws (`--present-only`, default) into a cell of `--size` pixels, centering
the union ink box of all syllables in the cell (`ttf_targets`, or `jamoaa.outline_targets` for
`--binarize threshold|ridge`, whose exact-area rasteriser treats TrueType and CFF identically). `--from-svf` reads the
non-blank syllables of a 1 bpp precomposed SVF and preserves its other glyphs, cell size, ascent and syllable advance.

### 2.3 Layouts: what is fitted

The layout fixes lead/tail classes and context-to-set tables before fitting; fitting only optimizes piece pixels.

| Layout | Sets (initial / medial / final) | Classes | Selection |
|---|---|---|---|
| `844` | 8 / 4 / 4 | lead {ㄱ ㅋ} / other, tail none / final | initial set by vowel shape and final; medial by lead class and final; final by vowel |
| `1044-san`, `hanterm-johab` | 10 / 4 / 4 | as 844 (hanterm: 3 tail classes) | the no-final initial sets kept apart with a final |
| `621` | 6 / 2 / 1 | | the Apple II era system |
| `adaptive[:NI,NM,NF]` | from 8 / 4 / 4 up to 32 / 24 / 12 (default) | up to 12 x 12 | `jamoadapt.py` splits sets and clusters classes from the font |

DOS selection rules are diagrammed in
[Jamo sets, section 2.3](../jamo-sets/sets-and-systems.md#23-the-selection-rule-of-8x4x4); set counts and costs are
compared in [Choosing the number of sets](../recipes/sets.md#choosing-the-number-of-sets-벌-수).

**Adaptive** (`jamoadapt.adapt`) starts from 8x4x4 and operates on donors — each syllable's per-jamo region represented
as thermometer planes (one plane at 1 bpp, three at 2 bpp):

1. **Classes.** ㄱ and ㅋ get their own lead classes; the remaining 17 initials are clustered by average linkage on how
   adjacent medials look, into up to 10 more classes. Finals are clustered likewise into up to 11 classes alongside "no
   final".
2. **Splits.** Each set's contexts are split via 2-medians (seeded by the largest item and the farthest item from it, up
   to 8 Lloyd passes). Gain is the reduction in summed L1 distance from donors to their `(set, jamo)` median. The best
   split across all slots is applied while that slot is below its cap, both sides contain at least 4 syllables, and the
   gain is at least 0.05 % of the starting cost. Once no split qualifies, up to 4 reassignment passes run once to move
   contexts to their best-fitting sets.
3. Contexts with no syllable inherit the nearest used context that 8x4x4 places in the same set.

```mermaid
flowchart LR
  A["start: 8x4x4 sets,<br/>12 x 12 classes clustered"] --> B["for every set:<br/>2-medians split of its contexts"]
  B --> C{"best gain >= 0.05 %<br/>and >= 4 syllables a side<br/>and slot under its limit?"}
  C -->|yes| D["apply the split"]
  D --> B
  C -->|no| RA["reassign contexts<br/>(<= 4 rounds, once)"]
  RA --> E["layout: sets, classes,<br/>parent of each set"]
```

### 2.4 The 1 bpp fit (`jamofit.fit_pieces`)

Each glyph is packed into one Python integer (bit `y*(w+1)+x`), so whole-cell AND, OR and popcount are single
operations. Fitting runs deterministic **coordinate descent** over pieces in initial, medial, final order:

- Holding the other two pieces of each syllable fixed, a pixel of piece `k` is set when, among syllables using `k` that
  are not already inked at that pixel by their other pieces, **more have target ink than not** (strict majority; ties
  stay off).
- For free pieces and donor masks, **pass 0 is strict**: a pixel turns on only if *every* such syllable has target ink
  there (AND). Starting directly with majority lets initials swallow vowel ink so error stalls (`fit_pieces`). GSUB-masked
  fits start with majority because their masks already confine each piece to its jamo's region.
- Any active mask restricts which pixels a piece may set (below).
- Iteration stops after `--passes` (12) passes or when total Hamming error stops dropping.

```mermaid
flowchart TD
  I["pieces empty"] --> G{"GSUB masks?"}
  G -->|no| S["pass 0 (strict):<br/>pixel on where all free users have ink (AND)"]
  G -->|yes| L
  S --> L["pass n: for each piece in order<br/>initial, medial, final"]
  L --> V["pixel on where most free users<br/>have ink (majority), inside the mask"]
  V --> E{"Hamming error fell<br/>and n < passes?"}
  E -->|yes| L
  E -->|no| U["unused (set, jamo) pieces:<br/>parent set, else sibling set,<br/>else mask variant, else blank"]
```

**Masks.** Three modes bound where a piece may place ink:

- **GSUB masks** (`--mask-font FONT`): HarfBuzz shapes each syllable as conjoining jamo U+1100.. with precomposed glyphs
  hidden; the positional variant most syllables in `(set, jamo)` shape to is rasterized and dilated by `--mask-radius`
  (1 up to 16 px, 2 up to 24 px, else 3). Without `--mask-font`, the tool tries `$JAMOSET_MASK_FONT` only if the free
  fit's mean IoU is below 0.995 (`AUTO_EXACT`).
- **Donor masks** (`--clean`, default for adaptive and 2 bpp): pixels covered by at least 25 % of the jamo's donors,
  dilated by 1 px. When both are given, donor masks override a mask font. After fitting, components up to 1 px (2 px
  above 16 px) are dropped if removing them does not raise total Hamming error over the piece's syllables (a minority of
  those syllables may still have ink there).
- **None** (`--mask-font none --no-clean`): unconstrained free pieces.

**Unused pieces.** Any `(set, jamo)` with no fitted syllables (common outside KS X 1001 on 2,350-syllable sources)
copies from its parent set, else the same jamo's most-used set, else the mask variant, else stays blank (`fit_font`,
`unseen_pieces`). Such syllables are extrapolated rather than fitted.

### 2.5 2 bpp (`jamoaa.py`)

Thresholded 1 bpp fits cannot be refined into grey levels, so 2 bpp fits directly from outlines
(`jamoset.py --from-ttf --bpp 2`):

1. **Region fit:** free 1 bpp fit on coverage >= 0.5 (one medial set per tail class) to locate each jamo.
2. **Contours to jamo:** contours are grouped by containment. **Peer syllables decide first**: when syllables sharing a
   jamo clearly agree on where a contour belongs, it goes there (keeping ㅗ/ㅜ/ㅡ bars with their vowel). Unsettled
   groups straddling two regions (< 85 % inside one) and other unsettled groups are split pixel by pixel using peer
   pixels; only when no peer pixels exist does a group go whole to its highest-overlap region.
3. **Sets** (`--layout adaptive`): `jamoadapt.adapt` runs on these donors ([section 2.3](#23-layouts-what-is-fitted)).
4. **Consensus:** each piece takes the per-pixel median donor coverage quantized to levels 0..3; with at least 5 donors,
   outliers beyond `median + 3 x 1.4826 x MAD` are dropped.
5. **Refinement:** coordinate descent on levels — each pixel picks the level in `{current, 0, 1, 2, 3}` minimizing
   summed `|max(level, other pieces) - target|` across its syllables for `--aa-refine` (2) passes (restricted to donor
   masks under `--clean`, the 2 bpp default).
6. **Clean:** level-1 pixels survive only where at least half of donors have ink; small components lacking a level-3
   pixel are removed.

Composition by maximum has an irreducible floor: where two jamo cover disjoint halves of one pixel, the precomposed
glyph adds their coverages while piece maximum does not (`join_loss`).

### 2.6 Vector fit (`jamovec.py`)

`master` renders the font once at `--decision-px` (48), extracts donors (contour assignment from
[section 2.5](#25-2-bpp-jamoaapy), or `glyf` composite components with `--components`), builds 8x4x4 or adaptive sets,
and stores each piece as the **medoid donor's own contours** (the clean donor closest to the per-pixel median). `render`
then rasterizes those outlines to any size without refitting, keeping the font's true shapes from a single master. The
cost is build time: `master` took 172 s on NanumGothic on a heavily loaded host ([Maker capability audit](../maker-audit.md))
and 25 s on Neo Dunggeunmo with `--components`
([Outline fonts](../recipes/outline-fonts.md#jamo-sets-from-truetype-and-opentype-fonts)).

### 2.7 After the fit: shrinking and exceptions

- `jamomerge.py merge --points BYTES ...` greedily merges piece variants, sets and classes by objective increase per
  byte saved (`2 x lost + extra + overlap`, non-KS syllables weighted 0.1) under hard gates on ticks, medials, strokes
  and leaks; `--recog` re-scores top moves with an external recogniser.
- `jamoexc.py build FACE EXC.json OUT` adds a LIST-mode JMAP block for up to **255** syllables drawn whole (`"whole"`)
  or recombined (`"pieces"`), keeping the original JSET as fallback
  ([Jamo sets, chapter 6](../jamo-sets/jmap-and-list.md#6-version-3-jmap-list-and-rules-against-tables)).

### 2.8 Mac HangulTalk 7.1.x (`macfbit_svf.py`)

These Mac fonts hold 482 glyph slots plus a table naming up to three slots to OR for each of the 2,350 KS syllables.
Using every Mac slot directly in JSET fails because two initials that pick different medial or final slots for the same
vowel and final cannot share a lead class (130 of 171 initial pairs conflict in Seoul12;
[Jamo sets, section 6.4](../jamo-sets/jmap-and-list.md#64-seoul12-one-font-two-structures)). `macfbit_svf.py` therefore
offers two modes:

- **direct** (default): a JMAP block using the Mac slots directly for the KS 2,350 (`--with-jset` attaches a derived
  JSET fallback for other syllables);
- **derived** (`--mode derived`): agglomeratively merges classes from 19 x 28 down to limits, then sets each cell's
  **medial piece = AND** of its KS Mac medials, **final piece = AND** of its KS Mac finals, and **initial piece = OR of
  residuals** `syllable - medial - final` (residual transfer). Every KS syllable stays exact; the other 8,822 are
  "regular" (all three cells seen in KS) or "guessed" (filled from nearest context).

```mermaid
flowchart LR
  K["KS syllables of a cell"] --> MA["medial piece = AND<br/>of the Mac medials"]
  K --> FA["final piece = AND<br/>of the Mac finals"]
  MA --> RI["initial piece = OR of<br/>(syllable - medial - final)"]
  FA --> RI
  RI --> X["every KS syllable exact;<br/>others regular or guessed"]
```

### 2.9 Measuring the result

| Measure | Where | What it says | What it misses |
|---|---|---|---|
| mean IoU, p5 | `fit:` line, `quality_report` | intersection over union of composed and target ink ([Jaccard index](https://en.wikipedia.org/wiki/Jaccard_index)); 1.0 = identical | a 1 px shift costs as much as a missing stroke; lost identity |
| exact | `fit:` line | syllables identical to the font | how far the others are |
| F1 tol 1 | `fit:` line | ink agreement allowing a 1 px shift | strokes merged by a shift |
| blobs merged / split | `fit:` line | syllables whose 8-connected component count fell / rose | which jamo merged |
| level error, IoU at level 2 | `aa:` line | 2 bpp: mean absolute level difference (0..3); FACES.TSV divides it by 3 | the same as IoU |
| `--check` | `check:` line | the tables compose all 11,172 syllables, every piece has a glyph | quality: it passes on a poor fit |
| identity check | maker, `maker/recog_score.py` | per piece: the share of its syllables a jamo recogniser reads correctly on that slot (pass >= 0.95, warn >= 0.80) | needs `SVF_RECOG_DIR` naming the user's own `recog.py`; none ships |

The identity check was not run for this document because no recogniser ships in the repository and `SVF_RECOG_DIR` was
unset. Always inspect rendered text visually (`svfline.py line` or the `web/` picker): summary metrics do not show which
syllables broke.

---

[Jamo splitting index](../jamo-split.md) · Next: [Choosing sets and case-by-case results](sets-and-cases.md)
