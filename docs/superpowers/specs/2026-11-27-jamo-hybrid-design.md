# Learned jamo split in this repository (`tools/jamohybrid.py`) - design

> **Weights v2: composite TrueType labels (2026-11-28, card t_9715cf62)** on branch `jamo-model-v2`. Section 1.2 left
> the 69 composite families for a later version; this is that version. `tools/train_jamohybrid.py` gained a `ttf`
> source (labels rendered from the whole glyph's outline split by the component contour ranges, modes m / g as in the
> zero-shot research, sizes 9-24, per-font component order, KS and non-KS syllables). The training set is v1's sources
> plus 26 composite TrueType faces in 17 lineages, sampled per lineage. Folds hold out a whole lineage; the labels of
> a held-out one are
> rendered by the same recipe and measured with label accuracy (pixels in the right slot).
>
> First fold, Windows Gulim / Dotum / Batang / Gungsuh / New Gulim held out (all of the family, and the Windows 95
> Gulim strike): `--holdout gulim ttf-windows-gulim --eval gulim ttf-windows-gulim`, base 16, 20 epochs, 379.6 s.
>
> | face | v1 | v2 (family held out) |
> |---|---|---|
> | Windows 95 Gulim 12 / 16 (bitmap GT) | 0.991 / 0.986 | 0.9917 / 0.9860 |
> | Gulim outline 12 mono / grey | 0.9781 / 0.9691 | 0.9853 / 0.9904 |
> | Gulim outline 24 mono / grey | 0.9932 / 0.9945 | 0.9963 / 0.9964 |
>
> The bitmap ground truth does not move and the designer the model never saw gains 0.002-0.021.
>
> Then ten folds in all, each holding out a whole lineage (the bitmap source and every composite face of the same
> designer or foundry): Seoul 12, AppleMyungjo 12 / 24, AppleGothic 24, Windows 95 Gulim 12 / 16, SANS8J, Neo
> Dunggeunmo Pro 16 / 32, Gothic A1, Single Day, the Un fonts, the Windows Gulim family. Label accuracy against the
> bitmap ground truth: no fold is more than 0.0004 below v1's fold (Seoul 12 0.998 to 0.9976, SANS8J 0.997 to
> 0.9967); Neo Dunggeunmo Pro gains 0.035 (0.955 to 0.990 at 16) and Single Day 0.008-0.025. Held-out composite
> outlines at 12 / 16 / 24, mono and grey: Gulim 12 mono 0.978 to 0.985 and 24 mono 0.993 to 0.996, Un Batang 12 mono
> 0.959 to 0.981, Single Day 12 mono 0.986 to 0.989, Gothic A1 12 mono 0.985 to 0.990 and 12 grey 0.979 to 0.990;
> Single Day 16 / 24 lose 0.002-0.003. Built faces on five held-out fonts move by at most 0.001 either way (Gulim 12
> 0.9916 to 0.9908, Gulim 24 0.9952 to 0.9942, Single Day 12 0.9954 to 0.9956, Un Batang 12 0.9800 to 0.9805, Gothic A1
> 12 0.9652 to 0.9656), none fails a gate; the hard set is flat to +0.005 (NanumGothic 16 0.943 to 0.948, Gulim 12
> 0.978 both).
>
> **Decision: shipped, then withdrawn as the default.** It was made the default on 2026-11-29 on (a)-(d), and a review
> then measured the repository's own Neo Dunggeunmo faces: at 18-54 px cells v2 puts the initial and the medial in the
> wrong pixels (NEODG32A 0.9719 to 0.7733, NEODG16D 0.958 to 0.894), each of those faces being in its training data and
> every v2-recipe fold model reproducing the failure; built faces pay only 0.0015-0.0035 (NEODG16 0.9914 to 0.9879,
> Neo Dunggeunmo Pro 16 0.9961 to 0.9946, Pro 32 0.9985 to 0.9989). v1 is the default again and v2 stays selectable
> with `--model`, for the TrueType designers where it wins. Full evidence: [jamohybrid-v2.md](../../../tools/models/jamohybrid-v2.md).

> **Scaling study (2026-11-29, card t_9715cf62 follow-up).** All obtainable composite families on the host (88 after
> deduplicating 181 valid faces to one per family), plus every bitmap ground truth and `svf/` source of v1: 88 + 46
> lineages, rendered at 9/12/16/24 px mono and grey, 400 syllables per render. Protocol for every sweep run: 12 epochs,
> base 16, 4 stages, seed 0, one lineage fold held out (the same command as the v2 folds). Held-out accuracy is the mean
> label accuracy over the held-out composite faces; the SVG-free ground truth (Apple, Windows 95 Gulim, `svf/`) is
> reported where the fold has one.
>
> | fold held out | held-out composite | bitmap / svf ground truth |
> |---|---|---|
> | Windows Gulim / Dotum / Batang / Gungsuh / New Gulim | 0.9778 | Gulim 95 0.9888 |
> | Un fonts (16 faces) | 0.9741 | - |
> | Naver (Nanum + D2Coding, 18 faces) | 0.9761 | - |
> | Gothic A1 + Single Day + NeoDunggeunmo (+ their svf and GT) | 0.9750 | svf GT gotha 0.963, gothb 0.946, sgday 0.978, ndgpr 0.991 |
>
> **Capacity** on the fourth fold, 12 epochs, mean over its three held-out composite families (Gothic A1, Single Day,
> Neo Dunggeunmo; 32 renders). Parameters as shipped, file fp16:
>
> | variant | params | file | held-out |
> |---|---|---|---|
> | base 16, 3 stages | 121,907 | 232 KB | **0.9857** |
> | base 32, 4 stages | 1,937,955 | 3.6 MB | 0.9845 |
> | base 16, 4 stages + coordinate channels | 489,043 | 912 KB | 0.9845 |
> | base 16, 5 stages | 1,948,595 | 3.6 MB | 0.9831 |
> | base 16, 4 stages (v2's shape) | 488,755 | 912 KB | 0.9790 |
> | base 64, 4 stages | 7,720,963 | 14.3 MB | 0.9783 |
> | base 16, 4 stages + ppem embedding | 489,395 | 913 KB | 0.9618 |
>
> At 20 epochs the same comparison holds: 3 stages 0.9862, 4 stages 0.9784. **Depth is worth more than width, and
> shallower is better here**: 3 stages beats v2's 4 stages by 0.007 at a quarter of the parameters, base 32 buys
> 0.0012 for 16x the parameters, and base 64 is worse (overfit at this budget) and 15x the recommended file. The ppem
> embedding is the one clear loss (it memorises the training sizes and misleads on a held-out designer, 0.9106 at
> 12 px); coordinates are neutral.
>
> **Learning curve**, whole lineages kept (fold D, mean over all its held-out faces): 25 % 0.9139, 50 % 0.9221,
> 100 % 0.9750. The last doubling is worth +0.053 and the first +0.008, so the curve has not flattened at 88 + 46
> lineages: data still moves the result much more than capacity does.
>
> **Upper bound.** Trained on everything (no holdout, 9/12/16/24 px, 20 epochs, 248 s): the same 3-stage model scores
> 0.9907 over the faces of the fourth fold (Gothic A1 0.9916, Single Day 0.9898, Neo Dunggeunmo 0.9907), 0.9931 on the
> Windows 95 Gulim strike and 0.953-0.993 on the `svf/` ground truth — the fit of the training distribution, not
> generalisation. The same configuration with the fourth fold held out scores 0.9862, so "all in" is worth about 0.005
> over a lineage fold.
>
> **Recommendation.** Base 16, 3 stages: 121,907 parameters, 232 KB fp16, 2.5 s per 2,350 syllables and 11.0 s per
> 11,172 on 4 CPU threads (v2: 2.8 s / 12.0 s), within 0.002 of every larger variant and the smallest of them. No
> weights ship from this study: the recommendation's shipping evidence is the four-fold table at 20 epochs, and only
> one of those folds was run at that budget before the study stopped (it agrees with the sweep, 0.9862 against 0.9784).
> The shipped default stays v1 (`jamohybrid-v2.npz` is selectable with `--model`; see the note above).

> **v2 implemented (2026-11-28)** on branch `jamo-hybrid-v2`, same weights. The top-down sets of the Goal and sections 3
> and 5 below are v1. v2 groups inside the exact JSET structure (set limits per lead class, per vowel, per tail class),
> merges bottom-up under the identity gates, and stops on a merge tolerance (`--tol`, default cell height / 12 px) and
> class caps (`--classes`; the default keeps the smallest of 12x12, 12x6, 8x8, 6x6, 4x4 within 0.005 IoU of the best).
> Measured ([Jamo splitting, 7.8](../../jamo-split.md#78-availability)):
>
> | Item | v1 | v2 |
> |---|---|---|
> | composed IoU at v1's bytes, five TrueType fonts (font means) | 0.845-0.998 | 0.938-0.997 (+0.03 to +0.09; Single Day -0.001) |
> | default, same fonts | 26.6-49.9 KB | 20.9-57.3 KB, 0.953-0.993 (larger on four fonts) |
> | Apple and Gulim strikes at v1's bytes | 0.914-0.960 | 0.952-0.980 |
> | stored pieces failing a gate | font means 2.7-17.2 | 0 in every face |
> | IoU cost of the gates | | 0.001-0.009 |
> | speed, 11,172 syllables, 4 threads, after the model | 5-9 s | default 7-15 s, ladder 30-90 s |
>
> Open: KS-only sources. On Galmuri11 12 px, 72 % of the non-KS syllables have a context the source never draws; their
> initial and medial score 0.69 / 0.72 IoU against the model's own proposals, against 0.79 / 0.85 where the context has
> a syllable and 0.99 in a face built from every syllable. The zero-cost merge is not the cause (a lead class of one
> initial has no disjoint jamo and fails the same way; `--tol 0` changes nothing); thin evidence is. Placing an unseen
> context by an additive model of where the slot's ink sits for that (vowel, final) -- known even where the source never
> draws the pair -- recovers 0.01-0.02 composed IoU (Galmuri11 0.8837 to 0.8910 over all 11,172 syllables; Gothic A1
> 0.7641 to 0.7722; a Windows Gulim outline 0.8525 to 0.8536). Footprint merge priors, merge ranking by disagreement per
> syllable, medoids, sibling-cell boxes, boxes keyed by the tail class, and transplanting pieces from real syllables were
> measured and did not help. The gap to a dense source is not halved; give the tool every syllable where possible. The default
> is larger than v1's; Gothic A1, Single Day and the Windows 95 Gulim strikes are in the weights' training data, so
> they are not held out; the tolerance, slack and class caps were chosen on four fonts, mono only; `--big` has had one
> smoke run, no evaluation.

> **Phase B implemented (2026-11-28)** on branch `jamo-hybrid`: `tools/jamohybrid.py`, `tools/jamonet.py`,
> `tools/train_jamohybrid.py`, `tools/test_jamohybrid.py`, `tools/models/jamohybrid-v1.npz` with
> `tools/models/jamohybrid-v1.md`. Owner decisions: train on everything available (section 1); the weights are MIT like
> the code, listed separately in NOTICE with their training provenance. Measured against this design:
>
> | Item | Design | Result |
> |---|---|---|
> | model | smallest within 0.003 of base 32 | base 16 (487,347 parameters as shipped), never more than 0.002 below base 32 on a held-out face |
> | weights | about 1 MB, fp16 | 910,733 bytes, fp16 |
> | numpy vs torch | max probability difference < 1e-3 | 3.7e-6 with float32 weights (TF32 off in torch); 0.0040 with the shipped fp16 weights, 15 of 1,918,350 slot pixels flipping at 0.5; fp32 weights would double the file |
> | speed | 2,350 syllables <= 5 s, 11,172 <= 20 s | 3.2 s and 14.8 s for the model (4 CPU threads); a standard face builds in about 6 s |
> | training data | section 1 table | as listed; composite TrueType fonts (1.2) left for a later version |
> | maker | follow-up | not done |

## Goal

A tool that builds a jamo-set face from a precomposed one, as `jamoset.py --from-svf` / `--from-ttf` do. The difference
is that it gets the **split** right as well as the composition. A per-pixel model proposes each syllable's initial,
medial and final. Sets are chosen top-down from the Korean layout rules, and pieces are voted bottom-up under identity
gates. [Jamo splitting](../../jamo-split.md) (its chapter on the 2026-11 learned split, under review) has the method and the measurements; this note covers what moves
into the repository and how.

Measured in research, for reference:

| | `jamoset adaptive` | Learned split (hybrid) |
|---|---|---|
| pixels in the right slot (Apple GT faces) | 0.66-0.73 | 0.98-0.995 |
| pixels in the right slot (Windows 95 Gulim, unseen designer) | 0.68-0.70 | 0.955-0.983 |
| composed IoU at a similar size (9-16 px strikes) | 0.86-0.90 | 0.90-0.96 |

## 1. Training data

**Rule (owner, 2026-11-27):** ship the best model, trained on everything available. Record the provenance honestly. Put
no font bitmaps in the repository.

| Source | Syllables with exact pieces | Kind |
|---|---|---|
| HangulTalk 7.1.2 jamo planes = System 7.5.3 strikes: Seoul 12, AppleMyungjo 12 / 24, AppleGothic 24 | 4 x 2,350 | real precomposed = composition (proprietary, Apple) |
| Windows 95 Gulim 12 / 16 ppem strikes, `EBDT` component composites | 2 x 1,928 (the 422 whole-bitmap syllables masked out) | real precomposed = composition (proprietary, Microsoft) |
| HangulTalk 1.0 `fbit` fonts: Gotic12, Munjo12 / 16 / 24 | 4 x 2,350 | synthetic composition (proprietary, Apple) |
| svf/ 1 bpp jamo-set faces: 36 faces, 16-54 px (NEODG16*, NEODG32*, SANS8J, MARUS20 / 24, NSQR*, GOTH*, SGDAY*, NDGPR*) | 36 x 2,350, or all 11,172 where useful | synthetic composition (OFL-1.1; SANS8J OFL / MIT) |

The training samples are composed in memory by the training script from the source files. Nothing derived from them is
written into the repository.

- **Composite TrueType fonts** are a further source with many designers and every size (1.2).
- **Augmentation:** a shift of ±1 source pixel only, as in research.

### 1.1 Evaluation

| Set | How | Committed? |
|---|---|---|
| leave-one-font-out over the 4 Apple GT faces | train without the face, test on it (as research: 0.988-0.995) | numbers only |
| held-out designer: Gulim 12 / 16 | one fold trained without Gulim (research: 0.986-0.989) | numbers only |
| held-out open families | folds without SANS8J, without NDGPR*, without SGDAY* | numbers only |
| held-out composite TrueType families | per family or foundry (1.2) | numbers only |
| the shipped model | trained on all of the above; its numbers are the folds' | weights only |

Metrics: pixels in the right slot (label accuracy), syllables whose pieces are all exact, and the built face's composed
IoU and bytes against `adaptive`. The private evaluation sets and their bitmaps stay outside the repository.

### 1.2 Composite TrueType fonts (assessment)

A scan of the TrueType fonts available for training found **69 families** that draw Hangul syllables as `glyf`
composites. Each component glyph is one of the designer's jamo variants.

| Coverage | Families (licence) |
|---|---|
| 11,172 of 11,172 (the 399 two-component syllables are the ones without a final) | Un fonts: UnBatang, UnDotum, UnGraphic, UnGungseo, UnPilgi, UnShinmun, UnJamo* (GPL); Neo Dunggeunmo and Pro, ThinMulmaru, Single Day, Sahmyook, WenQuanYi Zen Hei (open licences); Windows New Gulim, Pyunji, Magic, Headline (proprietary) |
| 10,750 | Gulim, Dotum, Batang, Gungsuh and their Che variants (proprietary) |
| 8,822 | the Nanum families (OFL) |
| partial | D2Coding, Gothic A1, KoPub Batang, NEXON Lv1 / Lv2, Kakao Big / Small Sans, Mabinogi Classic, Iropke Batang, HSSaemaeul, Dovemayo, Tuktakpotato, goorm Sans Code, NanumSquareRound, NanumBarunGothic, and others |

**What each composite gives.**
- **Labels:** each component rasterised at the target size is one exact plane, at any size from 9 to 24 px.
- **Grouping ground truth:** the component glyph id is the designer's variant. A family's (slot, jamo, context) → glyph id
  table is its set rule. It can be scored with the ARI as Apple's was, and it is training data for a learned rule
  (`--rule derived`).

**Slots.** Component order is not always initial, medial, final.
- Slots are assigned by the component glyph itself: a glyph id must be used by one slot and one jamo only, as Gulim's
  `EBDT` components are (0 clashes).
- Where the file order is not consistent, `jamovec.py composite_parts`' position rule decides.
- Families with any clash are left out.

**Rasterisation.** The target is what a precomposed face would hold: the whole composite rendered by FreeType mono, as
`mkfont.py` renders.
- Labels are the components rendered alone, at their offsets, by the same renderer.
- A pixel of the whole raster that two component rasters cover is in both planes (overlap, as in the Apple ground truth).
- A pixel no component raster covers goes to the component with the largest exact-area coverage (`jamoaa.py`'s
  rasteriser).
- A component pixel outside the whole raster is dropped.
- Per family and size, the share of pixels decided by these rules is recorded. A (family, size) where it exceeds 2 % is
  not used.

**Hinting.**
- A composite and its components are hinted separately, so the union of the component rasters can differ from the
  whole raster at 9-12 px.
- Both hinted and unhinted renders are measured, and training uses the one that `mkfont.py` uses for faces.
- The model must still see real hand-drawn strikes (the Apple and Gulim ground truth): outline renders do not show the
  per-syllable tuning of a bitmap strike.

**Hold-out.** Folds are by family: all weights, sizes and Che / proportional variants of a family stay together.
- Families of one foundry are held out together: Gulim, Dotum, Batang and Gungsuh as one fold, and the Un fonts as one
  fold.
- Reported per fold: label accuracy against the component planes, ARI against the component grouping, and the built
  face's IoU and bytes against `adaptive`.

**Volume.** Up to 69 families x 11,172 syllables x 8 sizes, about 6 M samples. Each epoch samples (family, size) pairs
uniformly, so no family dominates. The data is rendered on the fly by the training script. Nothing rendered is stored in
the repository; the font list with hashes goes into the provenance file (4).

## 2. Inference without torch

- **Model.** The research U-Net: a 32 x 32 canvas, 3 sigmoid planes, and L / V / T embeddings.
  - The research model had base 32 channels and 1.94 M parameters. Phase B also trains base 16 (about 0.5 M) and ships
    the smallest model within 0.003 label accuracy of base 32 on the folds.
- **Weights.** One `tools/models/jamohybrid-v1.npz`.
  - BatchNorm is folded into the convolutions at export. Arrays are stored as fp16 and computed in float32.
  - Size: about 1 MB for base 16, about 4 MB for base 32. int8 only if fp16 is over 4 MB.
- **Forward pass in numpy.**
  - 3x3 convolution by `numpy.lib.stride_tricks.sliding_window_view` plus `tensordot` (im2col).
  - 2x2 max-pool and the 2x2 stride-2 transposed convolution by reshapes.
  - Batches of 512 syllables.
  - Target: a face of 2,350 syllables in at most 5 s, and 11,172 in at most 20 s, on one desktop CPU. Research shapes
    estimate 60 M multiply-adds per syllable at base 32, a quarter of that at base 16.
- **Dependencies.**
  - `jamohybrid.py` needs numpy only, an optional dependency like freetype / uharfbuzz for `--from-ttf`.
  - `jamoset.py` stays stdlib-only.
  - The research code's scipy uses (linkage on at most 28 items; 4-connected hole labelling) are rewritten in numpy.
- **Training** is a separate script, `tools/train_jamohybrid.py`. It needs torch and is never imported by the tool or
  the tests.

## 3. CLI: a new `tools/jamohybrid.py`

I chose a separate tool, not `jamoset.py --layout hybrid`:
- `jamoset.py` is stdlib-only and 3,500 lines. The hybrid needs numpy and a model file, and is built from proposals, not
  from a layout's tables.
- It reuses jamoset's writer and checks (`build_from_source`, `check`, `ttf_targets`, `svf_targets`) and jamofit's refit,
  as `jamovec.py` and `jamomerge.py` already do.

```
python3 tools/jamohybrid.py (--from-svf FACE.SVF | --from-ttf FONT --size N [--cell WxH] [--baseline R])
    -o OUT.SVF [--rule structural|derived] [--max-bytes N | --min-iou X | --limits NI,NM,NF]
    [--big] [--model PATH] [--report OUT.json] [--check] [--jset-version 1|2|auto]
```

| Option | Meaning |
|---|---|
| default | the standard JSET face: 32 / 24 / 16 sets, 12 x 12 classes |
| `--big` | opt-in BIG limits: 64 / 48 / 32 sets, 19 x 28 classes; engines built with `SVF_JSET_BIG` (owner's rule) |
| `--max-bytes N` | the most accurate point of the limit ladder within N bytes |
| `--min-iou X` | the smallest point that reaches composed IoU X |
| `--rule` | `derived` (default): vowel groups, initial classes and final kinds learned from the face's own proposals; `structural`: the fixed groups of the layout rules (in research called "apple") |
| `--report` | JSON: the chosen point and the whole ladder, sets, classes, gates, disagreements |
| `--check` | compose all 11,172 syllables (jamoset `check`); the build also runs the `svf2to3` check |

The ladder points are as in research:
- standard: 16 / 21 / 8, 20 / 22 / 10, 24 / 22 / 12, 28 / 23 / 14, 32 / 24 / 16;
- BIG: 40 / 30 / 20 up to 96 / 72 / 48.

Identity gates (mass, extent, holes, serif-tolerant ticks / stubs, ㅅ / ㅈ slant) are calibrated on the face's own
proposals.

## 4. Weights: provenance and licence

- **`tools/models/jamohybrid-v1.md`** (next to the weights) records:
  - every training face, with its source description, format, size, sha256 of the source file, and licence;
  - the training script and its git commit, the seed, the epochs, and the fold results.
- **The plain statement**, in that file and in NOTICE: "The weights were trained on bitmaps of proprietary fonts (Apple
  HangulTalk 7.1.2 / System 7.5.3 and HangulTalk 1.0 fonts; Microsoft Windows 95 Gulim) and on the open faces of `svf/`.
  No font bitmap is included. Licence questions about using the weights are the user's responsibility, as with the
  fonts in this project."
- **Licence.** I propose no new licence grant beyond the repository's terms for code. The weights file is listed in
  NOTICE as a separate item with the statement above, the way `docs/images/recipes/` is set apart today. Your decision
  is needed here: MIT like the code, or "no licence granted beyond what the training data allows".
- **NOTICE.md / NOTICE.ko.md** get a section "Model weights (`tools/models/`)" with the statement and a pointer to
  `jamohybrid-v1.md`.

## 5. Tests (synthetic only, seconds)

`tools/test_jamohybrid.py` uses no font bitmaps beyond the repository's open faces:

1. **numpy convolution:** im2col conv, pool and transposed conv match naive loops on random small tensors.
2. **forward pass:** a tiny random model (generated in the test, base 4) gives the right shapes, is deterministic, and
   loads from the fp16 `.npz` format.
3. **end to end:** the shipped model on 300 KS syllables composed from `svf/iolo/SANS8J.SVF`. The face builds, `check`
   composes all 11,172, and the label accuracy against SANS8J's own planes is ≥ 0.9 (a smoke threshold: SANS8J is in
   training).
4. **knobs:** ladder selection for `--max-bytes` / `--min-iou` on stubbed points; `--big` off by default.
5. **provenance:** the weights' sha256 is listed in `jamohybrid-v1.md`, and NOTICE names the file.

Total under 30 s. Tests needing torch do not exist.

## 6. Maker integration

A follow-up, not this card. After the tool and its report format settle, the desktop route list gets "learned split
(jamohybrid)" next to "bdfface + from-svf fit". It needs a numpy check in `/api/caps`, the model path, and the
size / accuracy choice in the UI.

## 7. `--fill`: the cross-font group ranker

A KS-only source leaves about 4,300 contexts with no syllable of their own. The baseline places the initial by an
additive ink-box model, then sibling votes, then the nearest context. `--fill` asks a cross-font ranker first: for every
unseen context, one row of 60 features per candidate group (the face's own pieces and geometry only -- no font
identity, no file I/O), scored by a 60-64-64-1 float32 MLP trained on rows recorded from the training lineages; the
argmax group is used when it is a valid index, else the baseline order runs unchanged. It can only choose a group the
face already stores, so bytes, pieces, sets and gates do not change; a context with fewer than two candidates is not
touched, and a source with every context shown builds byte-identically.

- **Weights.** `tools/models/jamofill-v1.npz`: 32,928 B, 8,309 parameters, MIT, loaded with `allow_pickle=False` and
  checked by array name, shape and float dtype, with a 1 MiB / 65,536-parameter budget. Provenance and held-out results
  are in `tools/models/jamofill-v1.md`; NOTICE names the file and its training lineages (open fonts only).
- **Feature parity.** The port is checked against a fixture computed by the research code: 18 rows across all three
  slots, features and (slot, context, group) keys only, no glyph bitmap (`tools/testdata/jamofill-parity.json`).
- **Default.** On by measurement: on ten held-out composite faces at 12 px the ranker raised non-KS IoU by 0.042 on
  average (Gothic A1 +0.026, Pyunji +0.079, Un Batang +0.045), with bytes, KS IoU and gates unchanged. `--fill none`
  restores the box-only baseline. Four synthetic tests cover loading, features, choice and fallback; two more assert the
  unchanged bytes / KS / gates and the all-syllable identity.
- **Cost.** About 4,300 contexts per KS-only face, about 2 s per build (about 10 s for the default's five class caps);
  a source with every context shown does no fill work.

## Phase B outline

1. Port the research code (`hybrid2`, gates, refit) to `tools/jamohybrid.py` with numpy-only inference.
2. Add `tools/train_jamohybrid.py` (torch); train the folds on a GPU machine, then the shipped model.
3. Export with BatchNorm folded and fp16; check that numpy and torch outputs agree (max abs diff < 1e-3 on the folds).
4. Run the evaluation of 1.1 and compare against `adaptive`.
5. Tests; then the documentation: [Jamo splitting](../../jamo-split.md) chapter 7 and [Choosing the number of
   sets](../../recipes/sets.md) move from "research only" to "available", plus a `tools.md` entry.
