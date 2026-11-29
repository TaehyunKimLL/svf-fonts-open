**English** | [한국어](learned-split.ko.md)

# A learned split (research, 2026-11)

Up: [Jamo splitting index](../jamo-split.md) · Previous: [Limitations and lessons learned](limits-and-lessons.md)

## 7. A learned split (research, 2026-11)

- **Source:** a 2026-11 research run in a private research repository.
- **Data:** mostly bitmaps of proprietary fonts (Apple, Microsoft, IBM). Only aggregate numbers are reported; rows for
  those fonts cannot be re-run from this repository.
- **Tools:** originally research code; since 2026-11-28 the builder ships as `tools/jamohybrid.py`
  ([section 7.8](#78-availability)).

### 7.1 Ground truth

Splitting can be checked directly against fonts that ship both positional piece bitmaps and pixel-identical precomposed
strikes:

| Pair | Syllables with exact pieces | Note |
|---|---|---|
| Mac HangulTalk 7.1.2 jamo planes vs System 7.5.3 strikes (Seoul 12, AppleMyungjo 12 / 24, AppleGothic 24) | 2,350 / 2,350 each; AppleGothic 24: 2,349 (the strike of 몰 has 2 extra pixels) | the strikes are pixel-identical to the composed planes |
| Windows 95 Gulim, bitmap strikes at 12 and 16 ppem (`EBDT` format 9 composites) | 1,928 / 2,350 KS syllables | built from 2 or 3 component bitmaps (initial, medial, final); the other 422 are whole bitmaps |
| AppleGothic 12 (7.1.2 planes vs the 7.5.3 strike) | none | the strike was redrawn (IoU 0.567); used as a held-out face |

Gulim strikes provide a second, independent designer where component order identifies the slots.

### 7.2 Why pixel fitting splits wrongly

`jamoset.py --from-svf` optimizes composed pixels without tracking which piece owns which pixel. Run blind on the four
Apple faces:

| Method | Composed IoU | Pixels in the right slot (label accuracy) | Syllables with all pieces right |
|---|---|---|---|
| `844` with the mask font | 0.82-0.90 | 0.78-0.92 | 0-764 |
| `adaptive` | 0.99-1.00 | 0.66-0.73 | 0-46 |

When a piece serves only one or two syllables, `adaptive` dumps the whole syllable into one slot (ㅞ syllables end up
entirely "initial"); elsewhere vowel bars or finals migrate to whichever slot is cheaper. High IoU does not guarantee
correct piece assignment ([What we do poorly, item 2](limits-and-lessons.md#5-what-we-do-poorly)).

### 7.3 A per-pixel model

A small U-Net (1.9 M parameters) takes a precomposed bitmap scaled by an integer factor onto a 32 x 32 canvas, conditioned
on the known initial, medial and final (L / V / T). It outputs one sigmoid plane per slot so shared junction pixels can
belong to two slots. Training takes ~35 s on a desktop GPU.

Leave-one-font-out evaluation (trained on the other faces plus synthetic compositions, tested on the held-out face):

| Test face | Label accuracy | Syllables with all pieces right |
|---|---|---|
| Seoul 12 | 0.991 | 2,058 |
| AppleMyungjo 12 | 0.988 | 1,639 |
| AppleMyungjo 24 | 0.992 | 1,341 |
| AppleGothic 24 | 0.995 | 1,632 (1,726 without L / V / T) |
| Seoul 12, trained on synthetic faces only (DOS 8x4x4, HangulTalk 1.0) | 0.975 | 1,636 |
| Gulim 12 / 16 (unseen designer, 1,928 syllables) | 0.989 / 0.986 | 1,339 / 999 |

L / V / T conditioning helps on three of four faces. Remaining errors are junction pixels at 24 px and stroke swaps at
12 px (Seoul's ㄱ before ㅑ/ㅕ/ㅐ: 갸 겨 갼 컸 캔).

### 7.4 Grouping into sets

Minimal context features read from designers' own tables:

| Rule | Initial | Medial | Final |
|---|---|---|---|
| Apple 7.1.2 | final present x 8 vowel groups | initial group x final kind (none / ㄴㅅ / other) | vowel class or group |
| HangulTalk 1.0 | vowel x final kind | final kind (x initial group for ㅓ ㅔ ㅕ) | vowel class (x initial) |
| DOS 8x4x4 | final present x 5 vowel groups | ㄱㅋ or not x final present | vowel |

The **hybrid** builds sets in two directions:

1. **Top-down structural sets:** initial = vowel group x final present, medial = initial class x final kind, final =
   vowel group, followed by greedy splits by one initial, vowel or final up to JSET limits.
2. **Bottom-up shapes:** each piece is a per-pixel vote of model outputs across sharing syllables; pieces of one jamo
   merge when the result passes identity gates ([section 7.5](#75-identity-gates)) and no syllable's error rises past
   1–2 px.
3. **Re-fit:** `jamofit` refits pieces to the precomposed syllables while confining each pixel to slots the model
   predicted.

That pipeline is the research builder and `tools/jamohybrid.py` v1. Builder v2 ([section 7.8](#78-availability)) drops
the top-down step and merges bottom-up directly inside the exact JSET structure, enforcing set limits per lead class,
vowel and tail class.

Grouping agreement with the designer's tables (adjusted Rand index, initial / medial / final):

| Face | Hybrid, standard limits | `adaptive` |
|---|---|---|
| Seoul 12 | 0.95 / 0.85 / 0.90 | 0.59 / 0.22 / 0.51 |
| AppleMyungjo 12 | 0.99 / 0.70 / 0.92 | 0.54 / 0.22 / 0.47 |
| AppleMyungjo 24 | 0.96 / 0.81 / 0.94 | 0.54 / 0.24 / 0.52 |
| AppleGothic 24 | 0.97 / 0.84 / 0.97 | 0.55 / 0.14 / 0.45 |
| Gulim 12 (vs its components) | 0.84 / 0.51 / 0.75 (BIG: 0.91 / 0.73 / 0.64) | 0.56 / 0.29 / 0.16 |
| Gulim 16 (vs its components) | 0.80 / 0.65 / 0.68 (BIG: 0.92 / 0.73 / 0.72) | 0.59 / 0.43 / 0.49 |

Medials agree least because Apple selects medials by initial more finely than 12 lead classes can express.

### 7.5 Identity gates

Every piece must preserve its jamo's recognizable form. Gates are hard constraints:

- a voted piece failing a gate is replaced by the nearest passing syllable proposal;
- any merge whose output would fail a gate is rejected;
- a re-fitted piece failing a gate reverts to its vote.

| Gate | Check |
|---|---|
| mass, extent | at least half the median ink and 60 % of the median ink box of that jamo |
| holes | ㅁ ㅂ ㅇ ㅎ ㅃ have a closed counter; ㄱ ㄴ ㄷ ㄹ ㅅ ㅈ ㅋ have none |
| bars | ㄱ 1, ㄲ 2, ㅋ 2, ㄷ 2, ㄸ 4, ㅌ 3 horizontal strokes: ㅋ is ㄱ with a middle bar and ㅌ is ㄷ with one, so a piece that loses the bar reads as the other jamo. A bar is a run at least twice the stroke width and half the piece's longest run; a 2-3 px thick bar counts one, and a double jamo is counted as two halves split at a blank column (or its middle) so touching halves count two. The count is the largest at least 95 % of the face's proposals reach, and the check is on only where it is above its partner's (ㅋ vs ㄱ, ㅌ vs ㄷ, ㄲ/ㄸ vs ㄱ/ㄷ); where it is not, the check is off and listed in the report's `gates_off` |
| ticks | ㅏ ㅓ: 1, ㅑ ㅕ: 2, ㅣ: 0, on the side the vowel opens to (right for ㅏ ㅑ, left for ㅓ ㅕ), none on the other side |
| stubs | ㅗ ㅜ: 1, ㅛ ㅠ: 2, ㅡ: 0, above the bar (ㅗ ㅛ) or below it (ㅜ ㅠ) |
| slant | ㅅ: an apex, wider at the bottom; ㅈ: a bar over a ㅅ |

Because Myungjo serifs at the top of ㅏ look like ticks to a naive counter, the tick check ignores side ink within a
per-face fraction of stroke length at each end:

| Face | Calibrated on | Share |
|---|---|---|
| a GT face | its own GT pieces | AppleMyungjo 0.2; Seoul 12 0 (at 0.2 its upper ㅑ ㅕ ticks would be ignored) |
| another size of a GT family | that family's GT face | as the family |
| any other face | its own model proposals | 0-0.25 |

Separately, each gate activates only where at least 90 % of the reference pieces pass it.

**Bars gate on the hard set** (`jamohybrid` at 12 x 12 class cap). Counts calibrate accurately across 9–24 px faces
(Seoul 9/10/12, Apple 10/16, Nanum 12/16/24, Gothic A1 12/16/24, Gulim XP 12/16, Un Batang 16/24, Neo Dunggeunmo 16):
ㅋ requires 2, ㄸ requires 4 (NanumGothic 12: 3), and ㅌ requires 3 wherever the face distinguishes it from ㄷ. Where a
face does not separate them, the gate turns off and is recorded in `gates_off`: ㅌ on Seoul 9, Apple 10, Nanum 12,
Gothic A1 12 and Gulim XP 12; ㄲ on Seoul 10; and all four on Un Batang 16 (where serif ㄱ reads 0 bars, so the partner
floor disables them rather than passing everything). On NanumGothic16 from-TTF, the check rejects a 1-bar final ㅋ and a
half-missing initial ㄸ (핰 U+D570 0.762, 햨 D5A8 0.773) and rebuilds them whole (홬 D66C 0.873 → 0.986; final ㄲ in 훾
D6FE 0.807 → 0.961 and 췎 CDCE 0.707 → 0.855; initial ㄸ in 쀈 U+C008 0.740 → 0.856). Seventeen of 160 hard syllables
change and hard-set mean IoU shifts 0.9439 → 0.9420 (exact 0.250 → 0.244): the passing ㅋ proposal is wider and one row
lower, so 홦/핰/햨 drop 0.10–0.18 IoU while actually reading as ㅋ. The cached-proposal build (whose pieces already have
their bars) is unchanged. On NanumGothic12, the check catches a broken ㄲ and ㄸ (꽨 U+AF68 1.000 → 0.884, thinner but
complete); Gothic A1 loses no hard syllable, and Un Batang and Neo Dunggeunmo are unchanged (full Neo Dunggeunmo 16 from
SVF stays 0.9742, exact 0.625). Because 12 px from-TTF builds differ in placement from cached 12 px rasters, those 12 px
numbers come from cached-proposal builds.

**Tick gate.** The tick check catches merged tick pairs (one run beside the stem) whenever the source font separates the
two ticks. End to end, 엯 엳 엱 옂 compose at IoU 1.000/1.000/0.984/1.000 from TTF at 16 px and 0.883/0.885/0.891/0.891
from cached proposals, all with two tick runs. That 0.88 comes from group voting, not merging: 엯 shares its medial piece
with 껵 (U+AEF5), whose source draws the ticks one row apart, pulling 엯's wider pair (three rows apart in source) closer
(unchanged with `refit` off; 엯's context is in source, so placement is not involved). The source is ground truth
(2026-11-29): if the source draws tight touching ticks, the gate stays off and keeps the tight piece. On the 12 px
cached build, those syllables score 0.850–0.860 with two runs while the gate stays off (358/401 proposals) because the
source font draws the two ticks as a single touching 2 px stroke.

### 7.6 Size and accuracy

Bytes are for the jamo face without ASCII; IoU compares composed versus precomposed over the 2,350 KS syllables. Hybrid
at standard limits (32 / 24 / 16 sets, 12 x 12 classes) and BIG (64 / 48 / 32, 19 x 28) alongside `adaptive`:

| Face | Precomposed | Hybrid standard | Hybrid BIG | `adaptive`, similar size | `adaptive` default |
|---|---|---|---|---|---|
| Galmuri11 16 px (open) | 103,452 | 22,112: 0.962 | 36,688: 0.988 | 22,300: 0.913 | 58,844: 0.985 |
| Baekmuk Gulim 16 (open) | 121,836 | 35,708: 0.894 | 56,908: 0.943 | 37,912: 0.876 | 66,516: 0.931 |
| Neo Dunggeunmo 16 (open; built from pieces) | 112,516 | 15,592: 0.999 | 29,540: 0.999 | 22,284: 1.000 | 22,284: 1.000 |
| Daewoo Gothic 16 | 121,796 | 32,836: 0.904 | 51,308: 0.958 | 30,712: 0.863 | 66,436: 0.953 |
| Seoul 10 | 83,660 | 18,000: 0.923 | 34,432: 0.957 | 19,956: 0.893 | 49,824: 0.954 |
| AppleGothic 10 | 93,860 | 19,172: 0.959 | 40,968: 0.981 | 21,272: 0.902 | 53,760: 0.976 |
| Gulim 12 | 103,232 | 23,196: 0.946 | 35,688: 0.982 | 22,284: 0.871 | 59,584: 0.985 |
| Gulim 16 | 121,836 | 26,108: 0.937 | 42,244: 0.978 | 23,596: 0.861 | 64,724: 0.973 |
| IBM HBIOS Myeongjo 24 | 215,088 | 50,552: 0.831 | 81,916: 0.899 | 46,628: 0.785 | 105,324: 0.883 |

- **At matched size, hybrid beats `adaptive` on every face except Neo Dunggeunmo** (which is piece-built and already
  exact in `844` at 13,464 B).
- **BIG hybrid matches `adaptive` default IoU in 62–86 % of the bytes** (except Gulim 12: 0.982 vs 0.985 in 60 %, and
  Neo Dunggeunmo).
- **Piece identity stays accurate:** Gulim label accuracy is 0.957 / 0.955 standard and 0.983 / 0.982 BIG, versus
  0.680 / 0.700 for `adaptive`.
- **Standard-limit IoU is still rising at 32 / 24 / 16:** accuracy is bounded by the set budget, not the model.

The builder walks a ladder of set limits to satisfy `--max-bytes N` (highest IoU within `N` bytes) or `--min-iou X`
(smallest face reaching IoU `X`):

| Use | Point |
|---|---|
| MCU | the smallest standard face with IoU ≥ 0.90: 12.3-32.8 KB on the faces above (Daewoo needs the full 32.8 KB). Baekmuk and HBIOS Myeongjo do not reach it. |
| Desktop / web | the top of the standard ladder (32 / 24 / 16); with BIG, near the knee (40 / 30 / 20 to 96 / 72 / 48) |

### 7.7 The JSET BIG option

Standard JSET is the default output; BIG is optional and requires an engine built with `SVF_JSET_BIG`
([Jamo sets](../jamo-sets.md)). BIG eliminates 1 px shifts that standard limits cannot afford (wrong pixels under
standard limits, fixed / derived groups: Seoul 10 써 20 / 24 and 호 12 / 25, AppleGothic 10 왜 38 / 40; all 0 with BIG).

### 7.8 Availability

The builder ships as `tools/jamohybrid.py` ([tools](../tools/jamo-hybrid-and-patch.md#toolsjamohybridpy)) and needs only NumPy, not PyTorch.
For worked examples on three OFL fonts, see the [Hands-on guide to jamo splitting](../jamo-split-guide.md).

- **Models:** `tools/models/jamohybrid-v1.npz` (default, 0.9 MB, MIT) is trained on Apple/Gulim ground truth,
  HangulTalk 1.0 faces and the open jamo-set faces in `svf/`
  ([model notes](../../tools/models/jamohybrid-v1.md)). `tools/models/jamohybrid-v2.npz` adds 26 composite TrueType
  faces (17 lineages) rendered from their own components and splits composite outlines better (+0.003–0.022 held-out
  accuracy; selected with `--model`). It is **not** the default because it mis-splits initial and medial on large-cell
  Neo Dunggeunmo faces (18–54 px: NEODG32A 0.9719 → 0.7733, NEODG16D 0.958 → 0.894, reproduced by every v2-recipe model;
  built-face cost NEODG16 0.9914 → 0.9879; see [v2 notes](../../tools/models/jamohybrid-v2.md)).
- **Default model held-out label accuracy:** 0.988–0.998 on Apple faces, 0.991 / 0.986 on Gulim, and 0.95–0.997 on
  SANS8J, Neo Dunggeunmo Pro and Single Day.
- **Built faces (fold models, standard limits):** 14–30 KB, composed IoU 0.93–0.995, label accuracy 0.95–0.996.
- **Options:** `--max-bytes`, `--min-iou`, `--tol`, `--classes`, `--big` (off by default), and `--fill` (on by default):
  a cross-font ranker (`tools/models/jamofill-v1.npz`, 32,928 B, MIT; [notes](../../tools/models/jamofill-v1.md)) picks
  the group of contexts absent from KS 2,350, falling back to the box layout model.
- **Speed (4 threads, 11,172 syllables, cells up to ~24 px):** ~15 s inference, 7–15 s for the default face, 30–90 s for
  a ladder. At 48 px, default took ~2 min and 1.4 GB peak RAM (v1: ~1 min, 1.6 GB).
- **Training:** `tools/train_jamohybrid.py` (PyTorch) trains new weights from a source manifest.

**Builder v2 (2026-11-28).** Grouping now runs bottom-up inside the exact JSET structure
([tools](../tools/jamo-hybrid-and-patch.md#toolsjamohybridpy), Method): contexts merge per lead class, vowel and tail class under identity
gates while adding at most a per-syllable pixel tolerance, testing five class caps and keeping the smallest face within
0.005 IoU of the best. Measured with identical weights for v1 and v2 on all syllables of four open TrueType fonts plus a
non-redistributable Windows Gulim outline (12 / 16 / 24 px mono and grey; font means; NanumGothic over its 8,822;
Gothic A1, Single Day and Win95 Gulim strikes were in training, but v1 and v2 share the same weights):

| Font | v1 | v2 at v1's bytes | v2 at its default limits | Pieces failing a gate, v1 / v2 |
|---|---|---|---|---|
| NanumGothic | 35.1 K, 0.895 | 33.8 K, 0.969 | 40.6 K, 0.984 | 4.0 / 0 |
| Single Day | 26.6 K, 0.998 | 25.2 K, 0.997 | 20.9 K, 0.993 | 5.7 / 0 |
| Gothic A1 | 49.9 K, 0.845 | 48.1 K, 0.938 | 57.3 K, 0.953 | 2.7 / 0 |
| Windows Gulim | 38.1 K, 0.924 | 36.9 K, 0.972 | 42.6 K, 0.985 | 10.3 / 0 |
| UnBatang | 43.4 K, 0.922 | 41.6 K, 0.952 | 48.0 K, 0.967 | 17.2 / 0 |

- At equal bytes, builder v2 gains +0.03–0.09 IoU (Single Day -0.001, both near 1.0) and +0.013–0.039 on Apple/Gulim
  KS bitmap faces (Seoul 9: 15.6 K / 0.952 vs 16.9 K / 0.914).
- Identity gates cost 0.001–0.009 IoU and eliminate stored gate failures across all measured v2 faces. Pieces with under
  half their true ink drop to 0–1 per font (v1: 0–19), UnBatang 13 (v1: 71, mostly unhinted 12 px).
- Builder v2's default limits produce larger faces on four of five fonts to preserve accuracy; pass `--max-bytes` to
  match v1's size (default model weights remain v1).
- **KS-only gap:** a face built from KS 2,350 alone leaves ~72 % of non-KS contexts unobserved. The box layout model
  lifted 11,172-syllable IoU from 0.8837 → 0.8910 on Galmuri11 12 px (0.9867 when built from all syllables), 0.7641 →
  0.7722 on Gothic A1 12 px (0.9705), and 0.8525 → 0.8536 on Windows Gulim 12 px (0.9882). Adding `--fill` (cross-font
  ranker first, box model fallback) raised non-KS IoU by +0.0414 on average across ten held-out 12 px composite faces
  (Pyunji +0.079, UnGungseo +0.061, UnBatang +0.045, Gothic A1 +0.026) with bytes, KS IoU and gate failures unchanged;
  KS-only Galmuri11 12 px scores 0.8687 on the 8,822 non-KS syllables (0.8930 overall; KS 0.9838 and 24,576 B unchanged).
  Supplying all syllables (e.g., from a TrueType font) remains far better. Tolerance (`cell height / 12 px`), 0.005 slack
  and class caps were tuned on the four open fonts (mono only); `--big` has had only a smoke run.

### 7.9 Open problems

| Problem | Measured |
|---|---|
| The final set budget at 9-16 px | final placement depends on the initial; the best split the budget refuses is worth 69-203 px per face |
| A complex final moves the medial | 흙 at 10 px: the ㅡ bar sits one row higher above ㄺ; 13 wrong pixels even with BIG |
| Faces below 0.90 at the standard limits | Baekmuk Gulim 16 (0.894) and HBIOS Myeongjo 24 (0.831); their precomposed glyphs vary more than sets can follow |
| Medial grouping | ARI against Apple 0.70-0.85; Apple's medial needs more initial classes than 12 |

---

[Jamo splitting index](../jamo-split.md) · Previous: [Limitations and lessons learned](limits-and-lessons.md)
