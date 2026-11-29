**English** | [한국어](sets-and-cases.ko.md)

# Choosing sets and case-by-case results

Up: [Jamo splitting index](../jamo-split.md) · Previous: [The problem and how fitting works](fitting.md) · Next: [Limitations and lessons learned](limits-and-lessons.md)

## 3. Choosing and adjusting the number of sets

8x4x4 is the DOS standard, not a universal default. Set count (벌) controls how many distinct context variants a jamo
can have, and each set adds one piece per jamo it serves. Pick a starting layout for the source and memory budget,
measure it, then scale up or down. The complete layout table and costs on two 16 px faces are in
[Choosing the number of sets](../recipes/sets.md#choosing-the-number-of-sets-벌-수).

### 3.1 The set systems and their limits

| System (`jamoset.py --layout`) | Sets I / M / F | Classes (lead x tail) | When |
|---|---|---|---|
| `621` | 6 / 2 / 1 | 1 x 2 | the smallest; Apple II era fonts; a pixel font whose jamo hardly change shape |
| `844` (`844-ihnm`, `844-hbios24`) | 8 / 4 / 4 | 2 x 2 | the DOS standard; fonts drawn on it fit exactly |
| `1044-san`, `hanterm-johab` | 10 / 4 / 4 | 2 x 2 (hanterm 2 x 3) | as 844, with separate no-final initial sets |
| `adaptive:NI,NM,NF` | 8-32 / 4-24 / 4-16, chosen by the font up to the cap (default 32 / 24 / 12) | up to 12 x 12 | precomposed designs: sets are split where the syllables that share a piece disagree ([2.3](fitting.md#23-layouts-what-is-fitted)) |
| BIG (`--jset-big`, an engine built with `SVF_JSET_BIG`) | up to 128 / 128 / 64 | up to 19 x 28 | a source's own larger tables (Mac fonts, `jamovec.py render --jset-big`); `jamoset.py --layout adaptive` still stops at 32 / 24 / 16 and 12 x 12 |

Standard JSET limits are 32 / 24 / 16 sets and 12 x 12 classes (`JSET_LIMITS` in `tools/jamoset.py`); larger tables
require BIG, which most MCU builds disable ([Jamo sets, chapter 5](../jamo-sets/jset-format.md#5-jset-version-2-and-big)).
Engines built before 2026-10 reject more than 8 x 8 classes.

### 3.2 What more sets buy: a measured curve

Two OFL outline fonts at 16 px (`jamoset.py --layout L --from-ttf FONT --size 16 --binarize threshold --mask-font none
--check`), scored over every syllable drawn (`--present-only` fits all 11,172 on both fonts in `ttf/`: 2,350 outline
glyphs + 8,822 composite glyphs). Sizes include ASCII and JSET v1; times are single-core:

| Layout | Sets used | NanumGothic Regular: bytes | IoU (p5) | Exact | Time | NanumMyeongjo Bold: bytes | IoU (p5) | Exact | Time |
|---|---|---:|---|---:|---:|---:|---|---:|---:|
| `621` | 6 / 2 / 1 | 12,232 | 0.641 (0.349) | 31 | 12.2 s | 12,156 | 0.704 (0.537) | 0 | 15.6 s |
| `844` | 8 / 4 / 4 | 18,616 | 0.707 (0.406) | 133 | 12.5 s | 18,652 | 0.772 (0.609) | 46 | 15.9 s |
| `1044-san` | 10 / 4 / 4 | 20,092 | 0.715 (0.404) | 154 | 12.3 s | 20,192 | 0.779 (0.611) | 42 | 15.4 s |
| `adaptive:8,4,4` | 8 / 4 / 4 | 25,704 | 0.749 (0.408) | 274 | 67.1 s | 25,956 | 0.809 (0.628) | 58 | 69.4 s |
| `adaptive:12,8,6` | 12 / 8 / 6 | 33,316 | 0.798 (0.449) | 854 | 66.3 s | 33,752 | 0.852 (0.671) | 189 | 71.6 s |
| `adaptive:16,12,8` | 16 / 12 / 8 | 40,784 | 0.836 (0.471) | 1,432 | 67.4 s | 41,320 | 0.873 (0.700) | 357 | 71.9 s |
| `adaptive:24,16,12` | 24 / 16 / 12 | 53,688 | 0.863 (0.508) | 1,994 | 67.9 s | 53,804 | 0.905 (0.750) | 866 | 72.2 s |
| `adaptive:32,24,16` | 32 / 24 / 16 | 69,084 | 0.881 (0.531) | 2,769 | 69.2 s | 69,428 | 0.923 (0.783) | 1,542 | 72.9 s |

Every adaptive run filled its cap and used 12 x 12 classes. Adaptive JSET blocks take 9,921–12,321 B in v1 (2,844–5,782
B with `--jset-version 2`), versus 1,101 / 272 B for `844`: `adaptive:8,4,4` spends 7 KB more for 12 x 12 classes, which
alone raises IoU by +0.04 (0.707 → 0.749).

![Mean IoU against bytes for each set system](../images/jamo-split/budget.png)

*Figure 5. Mean IoU versus face size from the table above (`a:` = `adaptive:`). Blue: NanumGothic Regular; orange:
NanumMyeongjo Bold.*

**Reading the curve.** Diminishing returns set in quickly: `844` to `adaptive:12,8,6` adds 15 KB for +0.09 IoU, while
`24,16,12` to `32,24,16` adds another 15 KB for +0.02. Because the gain flattens before 32 / 24 / 16, BIG buys little on
this kind of outline source at 16 px. Piece-based sources behave oppositely: the OS/2 bitmap face in
[Choosing the number of sets](../recipes/sets.md#choosing-the-number-of-sets-벌-수) hits 0.999 at `adaptive:12,8,6` and
stops splitting at 14 / 12 / 9 even under a 32 / 24 / 12 cap.

### 3.3 Going down: fitting a memory budget

`tools/jamomerge.py merge --face FACE --points BYTES ...` shrinks an existing face to byte budgets without drawing new
pieces, using three moves: a **tie** (all slots using variant `x` switch to `y`), a **set** merge (two sets combine,
keeping each jamo's lower-cost variant), and a **class** merge (two lead or tail classes combine). Each round evaluates
every move by pixel cost (against the unmerged face: `2 x lost + 1 x extra + 1 x overlap`, non-KS syllables weighted
0.1) **per byte saved** and picks the cheapest. Hard gates block moves that erase a ㅗ/ㅛ/ㅜ/ㅠ/ㅡ tick, push two KS
syllables of the ㅗ/ㅜ/ㅡ group closer together, drop a stroke from a KS syllable, or (with reference planes) leak ink
into another jamo; `--recog` adds an external recogniser check when available.

Measured on the NanumGothic Regular 844 face from [section 3.2](#32-what-more-sets-buy-a-measured-curve) (`merge
--points 17408 16384`, 36 steps, ~6 minutes), scored against the same 16 px targets. The last two columns count
syllables with fewer (merged) or more (split) 8-connected components than the target:

| Face | Bytes | Pieces | Mean IoU (p5) | Exact | Blobs merged | Blobs split |
|---|---:|---:|---|---:|---:|---:|
| 844 fit | 18,616 | 344 | 0.7074 (0.406) | 133 | 3,356 | 2,938 |
| merged to 17 K | 17,408 | 335 | 0.7069 (0.406) | 130 | 3,338 | 2,976 |
| merged to 16 K | 16,380 | 308 | 0.698 (0.402) | 125 | 3,226 | 3,358 |

Early steps are nearly free (tying rare variants to near-identical twins), then cost per byte rises; split syllables
(broken or detached strokes) grow by 420 by 16 K because gates block lost strokes rather than broken ones. The same tool
built the 12 px Seoul12 Uno presets from the 12,624 B derived face: S8K (8,160 B), S7K (7,012 B), S6K (6,144 B) and S5K
(5,548 B, where no valid move remained;
[Jamo sets, section 6.4](../jamo-sets/jmap-and-list.md#64-seoul12-one-font-two-structures)). In research, a jamo
recogniser read all three jamo correctly on 67.9 % of KS syllables before merging (11,936 B) and 67.2 % after (8,136 B)
— saving one-third of the bytes for under one percentage point.

**When merging hurts.** Gates protect strokes and ㅗ/ㅜ/ㅡ separation, not every piece's contextual identity: tying can
give a jamo a variant from another context that costs few pixels yet looks awkward. Merging cannot salvage a poor
initial fit, and it is slow on large faces (on the 65,136 B adaptive face of
[section 4.6](#46-outline-fonts-at-12-and-16-px), step 1 took several minutes to save 34 bytes). Fit close to budget
first, merge only the final few kilobytes, and inspect visually.

### 3.4 Going up: adaptive, BIG or exceptions

- **First fit exact or near-exact (IoU >= 0.98):** keep it or try a smaller layout; more sets buy almost nothing.
- **First fit ~0.90–0.98:** raise the cap (e.g., `adaptive:12,8,6`) while each step continues to gain.
- **Gain per KB flattens** (bottom rows of [section 3.2](#32-what-more-sets-buy-a-measured-curve)): stop adding sets. If
  errors cluster on frequent syllables, a LIST of whole syllables (`jamoexc.py`, up to 255) buys more per KB
  ([section 4.8](#48-exceptions-with-list)).
- **Format-limited rather than source-limited** (adaptive hits the cap with large split gains still available, or the
  source's native tables exceed 32 / 24 / 16 sets): use BIG if the target engine supports it.
- **Below ~0.90 at the cap:** keep the precomposed face, or pair a budget-sized set system with LIST exceptions; more
  sets will not turn a non-piece design into an OR of pieces.

### 3.5 Rule of thumb

| Target and use | Start with | Then check |
|---|---|---|
| Small MCU, under about 16 KB for all Hangul | `621` or `844`, then `jamomerge.py --points` to the budget | the gates' refusals; ㅗ ㅜ ㅡ and ㄲ in a sample line |
| A font drawn from pieces (DOS, ROM, pixel font) | `844` (or the font's own system, read directly) | IoU near 1.0; if not, `adaptive` with a small cap |
| Outline or precomposed design, 20-40 KB | `adaptive:12,8,6` or `16,12,8` | IoU and the gain over the cap below it; JSET v2 to save 6-7 KB |
| Outline or precomposed design, quality first | `adaptive` (32,24,12 or 32,24,16) | whether the last step still gained; LIST for the frequent syllables |
| 12-16 px outline font | `adaptive` with a cap that fits the memory | the identity of the frequent syllables by eye; the precomposed face if it fits |
| Desktop or web, memory not tight | the precomposed face | |

## 4. Case by case

| Source | Example | 8x4x4 | Adaptive or other | Keep |
|---|---|---|---|---|
| drawn from pieces (DOS johab, sprite fonts made from a jamo set) | Neo Dunggeunmo, Date Quiz Go Go, NKP | IoU 1.000 / 1.000 (2,347 exact) / 0.998 (2,324) | NKP adaptive 1.000 | the jamo set |
| hand-drawn bitmap face | OS/2 `$korZN16.FNT` | 0.984 (1,753 exact) | `adaptive:12,8,6` 0.999 | the jamo set |
| ROM precomposed | 86Box Trigem / ATI / Kasan | 0.968 / 0.919 / 0.872 | | Trigem jamo set; Kasan precomposed |
| ROM, not from pieces | CPC-400S; Quiz King of Fighters | 0.794; 0.835 | Quiz KOF adaptive 0.975 (62,084 B) | precomposed |
| outline design, 16-24 px | Gothic A1, NanumSquareRound, Single Day | | 12 x 12 classes, 24/16/16: 0.94-0.97; Single Day 0.998 | the jamo set when memory matters |
| outline at 12-16 px | NanumGothic Regular 12 / 16 px | 0.733 / 0.707 | 16 px adaptive 0.877 | precomposed, or a jamo set with LIST exceptions |
| Mac HangulTalk table font | Seoul12 | | derived 9/6/3 sets, KS exact | direct JMAP, or derived for small targets |
| 2 bpp | Gothic A1 16 px | | level difference / 3: 0.026 (KS) | the jamo set at 18 px and up |

### 4.1 Fonts drawn from pieces

Fonts originally composed by ORing pieces under an 8x4x4-like rule fit exactly. Neo Dunggeunmo's precomposed
`NEODG16.SVF` and fitted `NEODG16A.SVF` match on all 2,350 KS syllables (IoU 1.0000; `doc_figures_split.py`). Date Quiz
Go Go's sprite font fits to IoU 1.000 with 2,347 of 2,350 exact ("of a design none of the known DOS fonts has",
[MAME ROMs](../recipes/rom-mame.md#date-quiz-go-go-a-2350-syllable-sprite-font)). NKP fits 8x4x4 at 0.998 (2,324 exact)
and adaptive at 1.000 because NKP uses four with-final initial sets where 8x4x4 has three
([Programs and drivers](../recipes/programs-and-drivers.md#nkp-a-hercules-hangul-tsr-with-cropped-pieces)). Raw DOS
johab files need no fitting at all: `jamoset.py --layout 844 FILE` reads their pieces directly.

![An exact case and an approximate case](../images/jamo-split/exact.png)

*Figure 3. Left: Neo Dunggeunmo (drawn from pieces) — the jamo set reproduces every KS syllable exactly. Right: the
NanumGothic fit of Figure 1 — KS 2,350, 225 exact, IoU 0.772, with per-syllable IoU below each difference.*

### 4.2 Real precomposed designs

Syllable-by-syllable designs never fit exactly, and more sets keep helping. Shipped faces in `svf/jamo-extra/` use
12 x 12 classes and 24/16/16 sets ([FACES.TSV](../../svf/jamo-extra/FACES.TSV)). Mean IoU at 16 px across all drawn
syllables:

| Font | Syllables drawn | Mean IoU | Note |
|---|---:|---:|---|
| Gothic A1 Regular | 11,172 | 0.9411 | KS 0.9521, corpus-weighted 0.9769 |
| Gothic A1 Bold | 11,172 | 0.9595 | |
| NanumSquareRound Regular | 2,479 | 0.9716 | |
| NanumSquareRound Bold | 2,479 | 0.9760 | |
| Single Day | 11,172 | 0.9977 | 8 x 8 classes; a hand-lettered design close to an OR of pieces |

NanumSquareRound draws only 2,479 mostly common syllables, so its unweighted score is higher than Gothic A1's. Corpus
weighting raises scores because frequent syllables drive piece selection. At 16 px, Gothic A1 is 69,797 bytes versus
~357,504 bytes for 11,172 whole 16x16 cells.

### 4.3 Small pixel fonts: the blank medial ㅡ

Pixel fitting ignores jamo identity. In `NEODG16A`, the ㅡ bar lands inside the **initial** pieces: all 532 syllables
with medial ㅡ use an empty medial piece (#170, #191, #212, #233) yet compose identically because the corresponding
initial sets carry the bar. Because compatibility jamo ㅡ (U+3161) renders from medial set 0 (`compat`), it renders
**blank** in `NEODG16A`, `NEODG16B`, `NEODG16D` and `NEODG32`. `NEODG16C` stores a whole glyph for U+3161, while
`NEODG16G` (6x2x1) and Neo Dunggeunmo Pro (`NDGPR16`) have a 14 px medial ㅡ piece.

![The blank medial ㅡ of NEODG16A against NDGPR16](../images/jamo-split/blank.png)

*Figure 4. 그 글 으 고 and compatibility jamo ㅡ (U+3161) in `NEODG16A` (left) and `NDGPR16` (right). "빈 조각" = inkless
piece. Compositions match; pieces do not.*

To avoid blank compatibility jamo, store whole glyphs for them in the precomposed source
(`mkfont.py ... --unicode ascii,ksx1001-hangul,3131-3163`). `jamoset.py --from-svf` preserves those whole glyphs and
points JSET away from the piece (verified on Neo Dunggeunmo 8x4x4: all 2,350 syllables exact and U+3161 draws its 14 px
bar). On an existing face, `jamoexc.py` can add `"ㅡ": {"whole": "HEX"}` (no `NEODG16A` piece holds the bar alone, so
`"pieces"` cannot draw it, and a LIST requires at least one syllable entry alongside compatibility jamo).

### 4.4 ROM fonts

ROM fonts are 16x16 precomposed grids; fit quality depends on how the glyphs were designed, not on coming from ROM:

| ROM | 8x4x4 IoU (exact) | Note | Source |
|---|---|---|---|
| 86Box Trigem | 0.968 (1,576) | | [86Box ROMs](../recipes/rom-86box.md) |
| 86Box ATI | 0.919 (644) | | [86Box ROMs](../recipes/rom-86box.md) |
| 86Box Kasan | 0.872 (290) | | [86Box ROMs](../recipes/rom-86box.md) |
| MSX CPC-400S 256 KB | 0.794 (83) | | [MSX ROMs](../recipes/rom-msx.md) |
| Quiz King of Fighters | 0.835 | adaptive 0.975 (62,084 bytes against 123,640 precomposed); the recipe keeps the precomposed face | [MAME ROMs](../recipes/rom-mame.md#quiz-king-of-fighters-korea-a-2350-syllable-font-with-an-outline-pen) |

Most of these ROMs contain only the KS 2,350 syllables. CPC-400S holds 2,591 syllables: 2,217 of KS 2,350 (133 missing)
plus 374 outside KS listed by its driver. All missing syllables are extrapolated.

### 4.5 Mac HangulTalk table fonts

Seoul12 is the worked example
([Jamo sets, section 6.4](../jamo-sets/jmap-and-list.md#64-seoul12-one-font-two-structures);
[Classic Mac](../recipes/classic-mac.md#classic-mac-hangultalk-71)): direct JMAP keeps the 207 Mac pieces and draws the
KS 2,350 only (15,016 B without Latin), whereas derived JSET (8 x 4 classes, 9/6/3 sets, 219 pieces, 9,716 B) draws all
11,172 with KS 2,350 exact, 4,630 regular and **4,192 guessed**. Whether BIG's 19 lead classes would allow direct Mac
slots as a rule-form JSET has not been measured. These Apple faces are not distributed.

### 4.6 Outline fonts at 12 and 16 px

Small sizes are the hardest case ([What we do poorly](limits-and-lessons.md#5-what-we-do-poorly)). NanumGothic Regular
fitted with `jamoset.py --layout 844 --from-ttf ... --binarize threshold --mask-font none --check`:

| Size | Bytes | Mean IoU (p5) | F1 tol 1 | Exact of 11,172 | Time |
|---|---:|---|---:|---:|---:|
| 12 px | 15,932 | 0.733 (0.404) | 0.981 | 190 | 10.9 s |
| 16 px | 18,616 | 0.707 (0.406) | 0.991 | 133 | 12.1 s |
| 24 px | 27,832 | 0.694 (0.414) | 0.990 | 69 | 15.2 s |
| 16 px adaptive (32/24/12, 12 x 12) | 65,136 | 0.877 (0.513) | 0.995 | 2,734 | 66.8 s |

IoU does not rise with pixel size here: 1 px-tolerant F1 is 0.98–0.99, showing that most error comes from 1 px stroke
shifts, which penalize thin strokes harder in IoU. Adding sets helps more than adding pixels. Baked by `mkfont.py`
(FreeType hinting on) and fitted via `--from-svf`, the same font scores 0.772 over KS (Figure 1); NanumGothic Bold at
16 px scores 0.817 ([Outline fonts](../recipes/outline-fonts.md#jamo-sets-from-truetype-and-opentype-fonts)).

### 4.7 2 bpp faces

2 bpp fits from outlines ([section 2.5](fitting.md#25-2-bpp-jamoaapy)) and composes by maximum. NanumGothic Regular
16 px 8x4x4 at 2 bpp: 23,180 bytes, level error 0.2377 (0.522 on inked pixels), IoU at level 2 0.695, 8 syllables exact,
72.7 s (measured). Shipped adaptive 2 bpp faces fit much closer: Gothic A1 16 px scores 0.0297 (`level difference / 3`)
and Single Day scores 0.0012 ([FACES.TSV](../../svf/jamo-extra/FACES.TSV)).

### 4.8 Exceptions with LIST

When errors cluster on a few frequent syllables, `jamoexc.py` stores them whole (up to 255 entries: `118 + 8 x N` bytes
plus the whole cells). In research on two proprietary 12 px fonts, a LIST of whole syllables gained ~3x as much
usage-weighted IoU per KB as adding uniform sets (0.134 vs 0.045) and was smaller than isolating those syllables with
extra classes at every count tested ([section 6](limits-and-lessons.md#6-problems-met-and-what-was-learned)). In the
same corpus of Korean game translations, the top 100 syllables covered 68 % of text and the top 300 covered 88 %.

### 4.9 When to keep the precomposed face

Keep the precomposed face when memory allows and the fit is approximate: a 2,350-syllable 16x16 1 bpp precomposed face
is ~120 KB, and full adaptive jamo sets approach half that size. The recipes keep precomposed faces for CPC-400S, Kasan
and Quiz King of Fighters. Use a jamo set when memory is tight, or when all 11,172 syllables are needed and the font is
close to an OR of pieces.

---

[Jamo splitting index](../jamo-split.md) · Previous: [The problem and how fitting works](fitting.md) · Next: [Limitations and lessons learned](limits-and-lessons.md)
