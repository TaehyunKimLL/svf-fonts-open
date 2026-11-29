**English** | [한국어](limits-and-lessons.ko.md)

# Limitations and lessons learned

Up: [Jamo splitting index](../jamo-split.md) · Previous: [Choosing sets and case-by-case results](sets-and-cases.md) · Next: [A learned split (research, 2026-11)](learned-split.md)

## 5. What we do poorly

1. **Small sizes.** At 12–16 px every metric drops. NanumGothic Regular reaches only 0.733 / 0.707 mean IoU in 8x4x4 at
   12 / 16 px, with 5th percentile 0.40 ([4.6](sets-and-cases.md#46-outline-fonts-at-12-and-16-px)). Strokes touch
   ([1.2](fitting.md#12-why-it-is-hard): mean components drop from 3.13 at 32 px to 2.03 at 12 px with monochrome
   hinting; Figure 2) and hinting moves each syllable's strokes differently, so no single piece fits all syllables. In
   research, 12 px faces built from a proprietary font's own conjoining pieces scored only 0.58 mean IoU against its
   hinted precomposed glyphs (822 of 2,350 syllables below 0.5).
2. **Pixel IoU is not identity.** IoU counts pixels; readers need strokes. A high-IoU fit can put the ㅡ bar into the
   initial ([4.3](sets-and-cases.md#43-small-pixel-fonts-the-blank-medial-ㅡ)), let an initial swallow a vowel stroke, or
   drop the bar of ㄲ. In research, pieces of a 12 px exact split averaged 28–41 % pixels from other jamo while composing
   every syllable exactly. `--check` verifies table integrity, not jamo identity; the identity check requires an external
   recogniser that is not shipped. In research, a per-pixel model assigned 98–99.5 % of pixels to the right slot versus
   66–92 % for pixel fitting ([7.2](learned-split.md#72-why-pixel-fitting-splits-wrongly),
   [7.3](learned-split.md#73-a-per-pixel-model)); faces built from it with hard identity gates kept 95.5–99.7 % on Apple
   and Gulim ground truth ([7.4](learned-split.md#74-grouping-into-sets), [7.6](learned-split.md#76-size-and-accuracy)).
   `tools/jamohybrid.py` now builds such faces ([7.8](learned-split.md#78-availability)).
3. **Blank or degenerate pieces.** A piece no syllable needs ink in stays blank
   ([4.3](sets-and-cases.md#43-small-pixel-fonts-the-blank-medial-ㅡ)); a piece for an unseen context is copied from
   another set or left blank (`unseen_pieces`), causing compatibility jamo to render blank or wrong.
4. **Designs not built from pieces.** Kasan (0.872), CPC-400S (0.794) and Quiz King of Fighters (0.835) in 8x4x4 produce
   a look-alike rather than the source. Adding sets closes part of the gap while consuming most of the memory savings
   (Quiz KOF adaptive is half the precomposed size).
5. **Compound vowels and double finals.** ㅘ ㅙ ㅚ ㅝ ㅞ ㅟ ㅢ and ㄳ ㄵ ... ㅄ are wide, crowded shapes that touch
   neighbors and appear in few syllables (often zero in a 2,350-syllable source). The research recogniser read ㅚ
   correctly only 39–51 % of the time and misread ㅜ as ㅡ in 111 of 703 cases.
6. **2 bpp levels.** Per-pixel maximum cannot reproduce additive coverage where two jamo share an edge pixel
   ([2.5](fitting.md#25-2-bpp-jamoaapy)), and an 8x4x4 2 bpp outline fit at 16 px matches only 8 of 11,172 syllables
   exactly ([4.7](sets-and-cases.md#47-2-bpp-faces)). The identity check thresholds 2 bpp faces at level 2.
7. **Guessed syllables.** A 2,350-syllable source supplies no data for the remaining 8,822 syllables. Seoul12 derived
   guesses 4,192 of them from the nearest context; ROM and KS-only faces extrapolate all 8,822, and IoU measures only
   the syllables present in the source.
8. **Set-count and class limits.** Standard JSET allows 32 / 24 / 16 sets and 12 x 12 classes (BIG: 128 / 128 / 64,
   19 x 28). In research, an exact split of a 12 px pixel font needed 114 / 37 / 33 sets (or 65 / 91 / 41 with honest
   pieces and 19 x 27 classes; [section 6](#6-problems-met-and-what-was-learned)), and a refinement loop on 12 px gothic
   faces hit split refusals 73–376 times. The 2026-11 hybrid is still climbing at standard limits on 9–16 px strikes
   ([7.6](learned-split.md#76-size-and-accuracy), [7.9](learned-split.md#79-open-problems)).
9. **Speed.** Fixed layouts take 10–15 s on an outline font, adaptive ~1 minute (66.8 s at 16 px; Gowun Batang Bold
   20 px 89 s), 2 bpp over a minute (72.7 s), and a vector master minutes (172 s on a heavily loaded host). The maker's
   mask fit route has never been run inside the maker.
10. **Two routes with one name differ.** The maker page's *bdfface + from-svf fit* omits `--mask-font`, so on a host
    with a mask font and libraries installed, fits below IoU 0.995 get masked; the built-in recipe of the same name
    passes `--mask-font none`. Results can vary by machine.

## 6. Problems met and what was learned

Chronology of attempts in 2026-10 and 2026-11. Most used proprietary Windows and Mac system fonts as references; only
findings are reported here, with no font data.

| When | Goal | Method | Result | Decision |
|---|---|---|---|---|
| 2026-10-15 to 10-22 | jamo sets from any precomposed font | pixel fits with a fixed 8x4x4, then a plan to split outlines once at 128-256 px with path booleans and decide ambiguous cuts by a vision model | pixel fits "looked wrong on 가 / 고 even with good IoU"; picks by a model and a fixed rule differed by less than 1 px a syllable at 12-40 px, so the error was in grouping and in which donor became the piece | adaptive sets and vector segmentation kept (`jamoadapt.py`, `jamoseg.py`, `jamovec.py`); exact fitting given up as a goal ("don't try to fit it exactly") |
| 2026-10-23 to 10-26 | smaller tables | JSET version 2: the same tables in bits | the largest block 12,321 → 9,246 bytes; 95 faces 652,431 → 310,160 bytes (47.5 %) | kept: version 1 the standard, version 2 where it pays |
| 2026-10-24 | small-size (12-16 px) pieces, "approach P" | for each jamo a native prototype piece (from bitmap strikes and Mac planes, never cut from small syllables) placed within ±1 px, under a table of 228 features | judged by an automatic count of vanished strokes, it seemed to win | rebuilt: the maintainer decided that each jamo keeps its base form, overlap is acceptable and a lost stroke is not, and that jamo are never split at a small size |
| 2026-10-25 | the same, rebuilt | features in tiers (identity / structure / finish), identity a hard constraint | whole-stroke losses 0 in all six test cells, but the old count rose (e.g. 284 → 601) | the old count dropped as a yardstick: 78-89 % of its entries were displaced strokes, and it missed 86-100 % of the slots that lost identity |
| 2026-10-26 | a judge that agrees with people | judge v2 (100 x identity + 10 x structure + finish), then v2.1 / v2.2 learning which strokes may touch from many design families | v2 ranked hand-made strikes best at 12 px; a blind check of 60 syllables ranked hand 1.25 < P 2.18 < plain 2.57; tuning P against v2 gamed it (merges 28 → 163); at 16 px every version ranked P above the hand strike | 12 px only; a judge built from the candidate's own pieces is circular |
| 2026-10-26 | 12 px faces of three OFL gothic fonts with a refinement loop | 32 / 22-24 / 12-15 sets, loop on judge v2.2 | the loop lowered its own score by about 30 %; the set limits refused a split 73 / 376 / 139 times; 835-1,018 of 2,350 syllables got worse on at least one measure | paused: no independent check |
| 2026-10-26 | an exact split of a hand-made pixel font (Galmuri) | split without changing a pixel, sets unlimited | 21 px: exact for all 11,172 with 32 / 23 / 10 sets, 60,284 bytes against 543,904 precomposed; 12 px: 114 / 37 / 33 sets, and pieces with 28-41 % pixels of other jamo; with honest pieces 65 / 91 / 41 sets, 19 x 27 classes | abandoned: at 12 px a many-variant structure is not a sensible jamo-set base |
| 2026-10-26 | Mac fonts in SVF | the original table as JMAP; a derived JSET ([2.8](fitting.md#28-mac-hangultalk-71x-macfbit_svfpy)) | Seoul12 exact on KS in both; derived needs guesses outside KS | the original structure is canonical; derived faces only for small targets |
| 2026-10-26 to 10-27 | a 12 px face in 8 KB for a small MCU | pieces from other faces; Seoul12 shrunk by `jamomerge.py` | pieces taken from another design read worse than the source and showed noise dots, ㅡ ㅜ ㅗ that could not be told apart and a ㄲ without its bar; Seoul12 shrunk to 8,160 / 7,012 / 6,144 / 5,548 bytes | Seoul12 kept as the small preset; a hard-coded composition for one font (0.5-1 KB gain) abandoned for the table-driven form |
| 2026-10-27 to 10-28 | 12 px faces from fonts' own conjoining (GSUB) pieces | the font's positional variants as pieces; more sets; LIST of whole syllables | mean IoU 0.58 against the hinted glyphs (layout differs, ±1 px shift only reaches 0.64); a stroke filter costs about 0.03 IoU; LIST beat extra classes at every size and gained 0.134 IoU per KB against 0.045 for sets; split-half check 0.812 / 0.813 (no overfitting) | decomposing whole precomposed glyphs dropped at 12 px; the format judged expressive enough: the gaps are in pieces and evaluators |
| 2026-11-01 | | | | the follow-up face-quality research (evaluation-driven piece search, layout correction, evaluator reliability) cancelled; the findings kept in the research notes |
| 2026-11-09 | | | | jamo segmentation research stopped for now; the tools stay as they are |
| 2026-11-27 | a split checked against real pieces | ground-truth pairs (Mac 7.1.2 planes = 7.5.3 strikes; Windows 95 Gulim component strikes); a per-pixel model; structural sets with voting and identity gates ([chapter 7](learned-split.md)) | pixel fitting puts 66-92 % of pixels in the right slot, the model 98-99.5 %; the hybrid beats `adaptive` at equal bytes on every face measured | the standard JSET face stays the default, BIG an option |
| 2026-11-28 | the learned split as a tool | `tools/jamohybrid.py` with a numpy model (`tools/jamonet.py`, weights trained on the ground truth and the open faces) | held-out faces: label accuracy 0.988-0.998 for the model; built faces as in research ([7.8](learned-split.md#78-availability)) | shipped; maker integration is a follow-up |
| 2026-11-28 | `jamohybrid.py` v2 | bottom-up merging inside the exact JSET structure (set limits per lead class, vowel, tail class), merge tolerance and class caps as the stopping rule | at v1's bytes +0.03 to +0.09 composed IoU on four of five TrueType fonts; no stored piece fails a gate (v1: font means 2.7-17.2) ([7.8](learned-split.md#78-availability)) | shipped as the builder (the default model is still v1's weights, [section 7.8](learned-split.md#78-availability)); KS-only sources still weak |

**What was learned:**

- **Inspect visually and verify identity.** Pixel IoU and lost-pixel counts miss errors people immediately see. Every
  piece variant should read as its intended jamo both alone and with a neutral partner; zero error against a splitter's
  own labels proves nothing.
- **Keep each jamo's base form; tolerate overlap.** Merging strokes is a cost, losing a stroke is a failure. Touching
  hurts when it makes ㅗ/ㅜ/ㅡ (ㅛ/ㅠ) indistinguishable; touching halves of ㄲ or the top dot of ㅎ are acceptable.
- **Do not cut pieces at small sizes.** Pieces cut from 12 px syllables inherit neighboring strokes. Split at outline or
  decision size and render down, or reuse native pieces stored in the font.
- **Keep judges independent of candidates.** A judge trained on approach P's own pieces ranked P above hand-drawn
  strikes.
- **Exceptions beat extra sets for the last few percent.** Syllable frequency is heavily skewed; a LIST of common
  syllables gives the cheapest accuracy gain.
- **Evaluate against real pieces.** Fonts shipping both pieces and precomposed bitmaps provide exact ground truth and
  showed that high IoU and accurate pieces are separate goals ([7.2](learned-split.md#72-why-pixel-fitting-splits-wrongly)).
- **The format is not the bottleneck.** JSET v1/v2, BIG, JMAP and LIST already express what sources require; the hard
  part is piece generation and evaluation.

Related literature aligns with this: a TrueType embedded-bitmap compression study measured ~35 % savings on precomposed
Hangul versus 7 % on johab glyph data
([Hangul Bitmap Data Compression Embedded in TrueType Font, 2006](https://koreascience.kr/article/JAKO200629734288886.pub?lang=en)),
and Unifont composes Hangul from a 6/3/1 set system by superimposing pieces
([Unifoundry: Hangul syllable generation](https://unifoundry.com/hangul/hangul-generation.html)). No public literature
was found on choosing bitmap set counts.

---

[Jamo splitting index](../jamo-split.md) · Previous: [Choosing sets and case-by-case results](sets-and-cases.md) · Next: [A learned split (research, 2026-11)](learned-split.md)
