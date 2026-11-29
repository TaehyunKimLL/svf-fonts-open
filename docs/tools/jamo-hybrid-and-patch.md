**English** | [한국어](jamo-hybrid-and-patch.ko.md)

# Learned splitting, filling, merging and exceptions

Up: [Tools index](../tools.md) · Previous: [Jamo-set builders and fitting libraries](jamo-builders.md) · Next: [Inspection, documentation figures, build and web tools](inspection-and-build.md)

Numbered references (1–12) are listed in [References](../tools.md#11-references).

## Learned splitting, filling, merging and exceptions

### `tools/jamohybrid.py`

**Purpose.** Build a jamo-set face from a precomposed one with a learned split ([Jamo splitting](../jamo-split.md), the
learned split): the composed syllables follow the source, and each piece is its jamo.

**Status.** Builder. Needs numpy (`--pylib DIR` or `$JAMOSET_PYLIB` if it is not on the path) and the weights
`tools/models/jamohybrid-v1.npz` (the default; `--model tools/models/jamohybrid-v2.npz` selects the variant that is
better on TrueType designers and worse on the large-cell pixel faces); freetype-py for `--from-ttf`. Not torch.

**Inputs.** `--from-svf FACE.SVF` (a 1 bpp precomposed face; its other glyphs, metrics and flags are kept) or
`--from-ttf FONT --size N [--cell WxH] [--baseline R]` (rendered as `jamoset.py --from-ttf` renders). An input face is
checked before it is parsed: at most 16 MiB, a cell of at most 64 x 64, at most 70,000 glyphs and 11,172 x 64 x 64
syllable pixels; a face with no Hangul syllables is refused with a message.

**Method.**
1. `tools/jamonet.py` gives each syllable's initial, medial and final planes, conditioned on its jamo. Every syllable
   the source holds is used: all a font draws with `--from-ttf`, all an SVF face holds with `--from-svf`.
2. Lead classes of the initials and tail classes of the finals (no final alone): Ward clustering of what the other
   slots show with each (`--rule derived`), or fixed classes (`--rule structural`).
3. Groups inside the exact JSET structure. The tables read a syllable as cell = (lead class, vowel, tail class), so the
   set limits hold per lead class for the initial, per vowel for the medial and per tail class for the final. In each
   of these the contexts start apart and the cheapest pair merges (cost: the pixels that then disagree with the
   group's probability-weighted majority piece), first down to the set limit, then on while a merge adds at most
   `--tol` pixels per syllable of its smaller group.
4. Identity gates, calibrated on the face's own planes: ink and extent, holes, the bars of ㄱ ㄲ ㅋ ㄷ ㄸ ㅌ (ㅋ and ㅌ
   carry one horizontal bar more than ㄱ and ㄷ), the ticks and stubs of the simple vowels
   (with a serif tolerance), ㅅ and ㅈ. A merge that would turn a passing piece into a failing one is refused, unless the
   set limit leaves no other. A group's piece that fails is replaced by the member proposal nearest to it that passes,
   else by the nearest passing piece of that jamo in another group.
5. `jamofit.fit_pieces` re-fits the pieces to the source, each pixel only in a slot the model gave it; a re-fit that
   fails a gate is dropped.
6. A context the source does not draw is placed by the cross-font ranker `--fill` (on by default; `--fill none` turns it
   off): for every candidate group it computes 60 scale-free numbers from the face's own pieces and geometry (the slot
   and vowel, the layout prediction, the lead- and tail-class mean boxes, the share of syllables without a final, and
   the group's member count, context distance, box, sibling vote and nearest-neighbour shares), and a 60-64-64-1
   float32 MLP (`tools/models/jamofill-v1.npz`) scores the group it expects to match the font's true piece best. It
   can only choose a group the face already stores, so bytes, pieces, sets and gates do not change. Fewer than two
   candidates, an invalid answer or no model fall back to the order in the next step.
7. The baseline placement: by where the initial's ink sits for that (vowel, final), an additive model of the initial's
   box (top, left, bottom, right), fitted to the syllables the source has -- the final is known even where the source
   never draws that pair, which is what a face of the 2,350 KS syllables mostly lacks -- gives the context the group
   whose pieces sit nearest. Only the initial is modelled: the same model for the medial was measured and lost more
   than it gained at the default class cap, and the final does better from its own cell. A model the source's cells
   cannot identify is not used. Where the model is absent the context joins the group the other lead classes (vowels,
   tail classes) most often put it with, else that of the nearest context. A jamo no syllable of its lead class (vowel,
   tail class) shows has no piece and draws blank.
8. Stopping rule. A (lead class, tail class) pair costs 63 table bytes and a piece its bitmap. The default face is
   built for the class caps 12x12, 12x6, 8x8, 6x6 and 4x4 at the default tolerance (cell height / 12 px), and the
   smallest within 0.005 composed IoU of the most accurate is kept.

**Options.**

| Option | Meaning |
|---|---|
| (default) | the standard JSET face: up to 32 / 24 / 16 sets and 12 x 12 classes, the stopping rule above |
| `--big` | JSET BIG: the tool's default limits become 64 / 48 / 32 sets and 19 x 28 classes (the format's BIG row allows 128 / 128 / 64); engines built with `SVF_JSET_BIG` read it |
| `--limits NI,NM,NF` | the set limits: 1 or more each, at most 32 / 24 / 16 (128 / 128 / 64 with `--big`) |
| `--tol PX` | the merge tolerance in pixels per syllable (default cell height / 12; 0 keeps every group the limits allow) |
| `--classes LC,TC` | fixed caps on the lead and tail classes instead of trying several (the standard points of a `--big` ladder take at most 12,12); not with `--rule structural` |
| `--max-bytes N` | the most accurate face within N bytes of the ladder: every class cap at 6, 4, 3, 2, 1 and 0.5 times the default tolerance, and with `--big` also BIG points |
| `--min-iou X` | the smallest face of the ladder whose composed IoU reaches X |
| `--rule derived\|structural` | lead and tail classes clustered from the face (default) or fixed (7 lead, 4 tail) |
| `--model PATH` | other weights |
| `--fill [MODEL.npz]` | choose the group of a context the source never draws with the cross-font ranker (default `tools/models/jamofill-v1.npz`; `--fill none` turns it off); it changes only which stored group such a context joins, so bytes, pieces, sets and gates are unchanged |
| `--report OUT.json` | the chosen point, what was tried, sets, classes, pieces, gates, composed IoU over all source syllables and over the KS X 1001 ones |
| `--check` | compose all 11,172 syllables of the output |
| `--jset-version 1\|2\|auto` | as `jamoset.py` |

**Outputs.** `-o OUT.SVF` (SVFN v3 with a JSET block); a summary line (bytes, composed IoU over all source syllables
and over the KS ones where they differ, exact syllables, pieces, sets, classes, pieces failing a gate); a warning line
when a jamo appears in no source syllable (it draws blank; `blank_jamo` in the report).

**Synopsis.** `python3 tools/jamohybrid.py --from-svf FACE.SVF -o OUT.SVF [--min-iou 0.9 | --max-bytes N] [--tol PX]
[--classes LC,TC] [--fill [MODEL.npz]|none] [--big] [--report R.json] [--check]`.

**Repository modules imported.** `jamoset.py`, `jamofit.py`, `jamonet.py`. **Third-party.** numpy; freetype-py with
`--from-ttf`. **Test.** `tools/test_jamohybrid.py`: `JAMOSET_PYLIB=DIR python3 -B -m unittest tools.test_jamohybrid` from the
repository root (`DIR` holds numpy built for the same Python; the tests skip without it).

**Speed.** With 4 threads, for 11,172 syllables: the model about 15 s, then one build 1.5-4 s, the default (five class
caps) 7-15 s, the `--max-bytes` / `--min-iou` ladder 30-90 s. A KS-only source has about 4,300 unseen contexts and the
fill adds about 2 s per build (about 10 s for the default's five class caps; the ranker scores a few candidates per
context); a source with every context shown does no fill work. These hold for cells up to about 24 px; time and memory
grow with the cell's pixels: at a 48 px cell the default took about 2 min and 1.4 GB peak
(v1: about 1 min, 1.6 GB). numpy uses every core by default; on a loaded many-core
machine set `OMP_NUM_THREADS` (for example 4): a 2,357-syllable face took 29 s with all threads and 6 s with 4 there.

### `tools/jamonet.py`

**Purpose.** The numpy forward pass of the jamo split model: a small U-Net on a 32 x 32 canvas (larger cells on the
next multiple of 8), three sigmoid planes, conditioned on the syllable's jamo; BatchNorm folded into the convolutions.
Imported by `jamohybrid.py`; no command line.

**Weights format.** One `.npz`: `meta` (JSON, `format` `jamonet-1`, `base`, `cdim`), the convolution, transposed
convolution and embedding arrays as fp16. `tools/train_jamohybrid.py` writes it.

**Third-party.** numpy. **Test.** `tools/test_jamohybrid.py` (convolution, pooling and transposed convolution against
loops; a random tiny model).

### `tools/train_jamohybrid.py`

**Purpose.** Train the jamo split model and export its weights. Training-time only: needs torch and numpy; no tool or
test imports it.

**Inputs.** `--manifest SOURCES.tsv`: one source per line (`name kind path group weight licence note`). Kinds: `svf` (a
1 bpp jamo-set face of this repository: composed syllables and its pieces), `npz` (a ground-truth set prepared
elsewhere: `cps`, `jamo`, `pre`, `planes`, optional `has_planes`), `ttf` (a composite TrueType font, rendered while it
trains: the whole syllable and each component's contours give the target and its exact planes, mono and grey, 9-24 px,
KS and non-KS; `sizes=`, `sel=`, `modes=` and `cap=` in the note choose the renders). Further kinds plug in through
`SOURCES`; `--sizes` is passed to loaders that render. `ttf` needs fontTools and freetype-py once, at render time.

**Options.** `--holdout GROUP ...` (leave groups out), `--eval GROUP ...` (measure on them), `--base` (channels, 16
or 32), `--epochs`, `--seed`, `--cache DIR` (keep every render as npz, with the font's sha256, so a machine without the
fonts trains from labels alone), `--out DIR`.

**Outputs.** `DIR/jamohybrid.npz` (fp16 weights), `DIR/provenance.json` (every source with sha256 and licence, seed,
epochs, the largest numpy-vs-torch probability difference), `DIR/eval.json`.

**Third-party.** torch, numpy. **Test.** None (training only).

### `tools/jamofill.py`

**Purpose.** Build a small jamo-set face at a bitmap reference's own size: keep a set skeleton (classes, set tables,
optionally which slots share a piece) and take every piece from the reference's syllables. Used to build 12 px faces within a byte budget.

**Status.** Research builder.

**Inputs.** `--strike` a bitmap survey strike (`NAME-PX.npz`: `cp`, `glyphs`, `meta`, optional `adv`; read without
numpy). `--skeleton` `FACE.SVF` (its classes and set tables, every slot its own piece), `FACE.SVF:tied` (also its
sharing: slots whose pieces are one bitmap stay one piece), or a named structure: `111`, `224` (initial and medial by
final or not, final by the 8x4x4 vowel group), `621`, `844` (jamoset.py's layouts), `fine` (a 2 x 3 class, 63 / 6 / 42
set start for `sweep`, over the format limits until merged). `--pieces` optional extra jamo libraries
(`pieces-NAME.json` of `galmuri_jamo.py analyse`).

**Method.** The strike's syllables are split into initial, medial and final (`decompose_strike`: per-context cores, the
long horizontal runs of a horizontal or mixed vowel's bar as the vowel's, the rest by geodesic growth over inked
neighbours), the variants used at least three times are kept, and a variant with more horizontal or vertical strokes
than the strike's own compatibility jamo is dropped (`stroke_filter`: a neighbour's stroke taken in). Each piece
(unit) then takes, by coordinate descent, the variant that best composes the units' syllables against the strike's
own: a missing reference pixel costs `MISS` (2), an extra one 1, a pixel two pieces both ink `OVERLAP` (3), a pixel
touching another piece `TOUCH` (0.25); weights 1.0 for the 2,350 KS X 1001 syllables, 0.2 for the rest. Two hard
gates: a candidate piece whose parallel strokes differ in width (`width_violation`: ㅍ with a 1 px and a 2 px stem, a
crushed ㅃ) or a medial whose tick is missing or on the wrong side of its bar (`tick_ok`: ㅗ ㅛ ㅘ ㅙ ㅚ above, ㅜ ㅠ ㅝ ㅞ
ㅟ below, ㅡ none), or a ㅊ / ㅎ that lost its cap, bar or body (`cap_ok`), is refused (`shape_filter`,
`stroke_filter`, and for pixel-best pieces); and medial distinctness
(`Fill.medial_violations`) costs `MEDIAL_PENALTY` (30, unweighted) per violation: a syllable closer than min(2, the
reference's own distance) pixels to the syllable with another vowel of its group (ㅗㅛㅜㅠㅡ, ㅏㅑㅓㅕㅣ, ㅐㅒㅔㅖ,
ㅘㅙㅚㅝㅞㅟㅢ) under the same initial and final, or whose tick is covered by another jamo (a tick that only touches
one costs a fifth). Stroke completeness (`complete_ok`, table `COMPLETE`): a single consonant keeps its horizontal
and vertical strokes of 2+ pixels, ㄲ ㄸ ㅃ keep two separate bars in their top / bottom ink rows; a ㄲ ㄸ ㅃ whose bars
run together (Galmuri9 draws its 12 px ㄲ so) is offered repaired, one pixel cut between the bars (`split_double`).
Leaks (`leak_masks`, `Fill.leak_mask`): in a context (vowel shape, final group) a pixel the jamo inks in under 5 % of
its syllables of the reference split while another jamo there inks it in 30 % or more is a leak, `LEAK_PENALTY` (40)
per pixel per user. A caller can ban bitmaps per unit (`Fill.banned`, {unit: set}): a banned candidate never wins (the
recogniser gate of the Uno work runs this way: misread piece banned, fill re-run). With `--pixel`
each unit may also take its pixel-by-pixel best bitmap (only pixels the split gives its jamo), added to the pool. Set
tables are compacted on writing (sets whose pieces agree merge, then lead and tail classes whose set columns agree;
`build_face(fill, compact=False)` / `plain_tables` keep the sets and classes as they are).
`--budget N` ties units of one jamo (least loss per byte saved) until the file fits.

**Outputs.** `fill`: one face (`-o`), SVFN v3 `mcu-strict`, JSET version 1, the strike's printable ASCII (proportional,
from its `adv`) and the distinct pieces; read back and every syllable checked against the fill. `--report` JSON:
`bytes`, `pieces`, `jset_bytes`, classes and set counts, `exact` / `exact_ks`, `mean_dist_ks`, `confuse_ks` (syllables
within 2 pixels of a syllable one jamo away where the reference's two differ more, by category: `oug` ㅗ ㅛ ㅜ ㅠ ㅡ,
`hieuh` initial ㅎ, `final`, `initial`, `vowel`), `overlap_ks` (final piece sharing pixels with the vowel piece),
`missing3_ks`, `extra4_ks`, `medial_violations(_ks)`, `medial_pairs` (per vowel pair: contexts, violations, smallest
distance, worst contexts), `tick_merged_ks` (missing or covered), `tick_touch_ks`, `width_violation_count`,
`width_violations` (jamo), `stem_widths` (vertical stroke widths per jamo), `incomplete_pieces` (ㄲ first),
`leak_units` and `leak_pairs` (piece>neighbour: pixels), with KS examples. `sweep`: greedy set merges from the skeleton (the merge that loses
least), a face and report at the first state at or below each `--points NI,NM,NF`, and `PREFIX-curve.json`. `sheet`:
`PREFIX-ks-{1,4}x.png` (the 2,350 KS syllables, 50 a row), `PREFIX-text-{1,4}x.png` (a sample text) and, with
`--strike`, `PREFIX-vs-ref-4x.png` (20 common syllables over the reference's).

**Synopsis.** `python3 tools/jamofill.py fill --strike S.npz --skeleton SK [--pixel] [--budget N] [--pieces J ...]
-o FACE.SVF [--report R.json]`; `python3 tools/jamofill.py sweep --strike S.npz --skeleton SK [--pixel] [--budget N]
--points NI,NM,NF ... [--prefix P] -o DIR`; `python3 tools/jamofill.py sheet FACE.SVF [--strike S.npz] -o PREFIX`.
The weights can be changed for experiments through `JAMOFILL_MISS`, `JAMOFILL_OVERLAP`, `JAMOFILL_TOUCH` and
`JAMOFILL_OWN` (default 1; 0: `--pixel` may take any pixel), `JAMOFILL_MEDIAL_PENALTY` and `JAMOFILL_LEAK_PENALTY`.

`fill` and `sweep` also accept `--no-decompose` (off), `--raw-variants` (off), `--no-stroke-filter` (off),
and `--per-jamo N` (40): skip strike decomposition, add raw variants, skip stroke filtering, and limit variants per library and jamo.
`sweep --prefix` defaults to `SWP`. `sheet --text FILE` reads UTF-8 sample text (default: built-in text).
The long form of `-o` is `--out` for `fill`, `--outdir` for `sweep`, and `--prefix` for `sheet`.

**Repository modules imported.** `jamoset.py`. **Third-party.** Pillow (`sheet` only). **Test.**
`tools/test_jamofill.py` (a synthetic strike of context-free jamo: split, exact 1/1/1 and 8x4x4 fills, compaction,
set merges, budget ties, stroke widths, ticks, the ㅊ/ㅎ cap, stroke completeness and the ㄲ repair, leak masks,
the medial gate, the command line).

### `tools/jamomerge.py`

**Purpose.** Make a many-variant jamo-set face smaller by merging its variants, keeping every piece as drawn. Written
for many-variant faces (for example 13 initial sets by vowel class and final, many medial runs) that must fit an
Arduino Uno budget (8,192 B, JSET version 1, ASCII included).

**Status.** Research builder.

**Inputs.** `--face` a jamo-set SVF (JSET version 1 or 2; JMAP/LIST is refused, and output tables must fit the standard limits). `--ref` the reference face (default: the face
itself; give the unmerged face to continue from a merged one). `--planes` optional reference jamo planes JSON (written
by the `planes` subcommand from a Mac type-3 `fbit` and its `HTBL` 1; the KS reference syllables then come from them).

**Method.** The face is a merge state: lead and tail classes, the three set tables and a bitmap per used slot. Moves:
`tie` (every slot of one jamo drawing bitmap x draws y, another variant of that jamo), `set` (two sets of one kind
become one; per jamo the variant, among all the jamo's present variants, with the least objective over both sets'
users), and lead / tail `class` merges (per (vowel, other class) cell and kind the set of either side; for the
initial in a lead merge and the final in a tail merge also a union set holding both sides' pieces, since their jamo
are disjoint; an empty slot is filled with the syllable's present bitmap). After each move unused slots and sets are
dropped and sets that agree, then lead and tail classes whose rows agree, are merged for free. Greedy: every move is
scored by the pixel objective against the reference (a lost reference pixel `MISS` 2, an extra one 1, a pixel two
pieces share `OVERLAP` 1; KS X 1001 syllables weight 1.0, the others `JAMOMERGE_OTHER`, default 0.1) per byte saved;
with `--recog` the best `JAMOMERGE_RECOG_TOP` (16) are re-scored by recog-11-12 (weighted top-1 errors + 0.2 x
log-loss over the changed syllables; the separately supplied `recog.py`, found through `SVF_RECOG_DIR`, inference only) and the best per byte is applied. Hard
gates, per syllable and only against what the move makes worse: `tick` (a ㅗ/ㅛ/ㅜ/ㅠ/ㅡ-type medial's tick missing or
covered by another piece, all syllables), `medial` (two KS syllables of one medial group with the same initial and
final closer than min(2, reference distance) pixels), `stroke` (a reference run of 2+ pixels in a KS syllable with no
counterpart on its line or a neighbouring one covering all but one pixel), `leak` (a component of the KS syllable
joining two components of the reference: ink bridging a gap), and with `--recog` `recog` (a changed slot's most
neutral syllable, read correctly on that jamo before, misread after). With `--soft`, once no gated move is left (the
gated floor, written as `PREFIX-floor.SVF`), `stroke` and `leak` become costs (`JAMOMERGE_SOFT`, 40 per KS syllable);
`tick` and `medial` stay hard. Non-KS syllables are composed from the merged tables like the KS ones; their stroke
and leak flags only cost (20 x weight).

**Outputs.** In `-o DIR`: per `--points` budget the face `PREFIXnK.SVF` (SVFN v3 `mcu-strict`, JSET version 1, the
face's ASCII with its metrics and dy; read back and every syllable checked) and `PREFIXnK.json` (bytes, parts, sets,
classes, pieces, gate counts, stem widths per jamo as drawn, recogniser top-1 with `--recog`, `soft_gates`);
`PREFIX-steps.json` (every applied move: kind, saved bytes, pixel and recogniser deltas, changed syllables, refusals
by gate); `PREFIX-stop.SVF/.json` where no move is left. `baseline` prints (or `-o`) the face's size parts in
`mcu-strict` / JSET v1, the fixed part (header, ASCII, smallest JSET), the gate counts and stem widths.

**Synopsis.** `python3 tools/jamomerge.py baseline --face F.SVF [--planes P.json] [-o R.json]`;
`python3 tools/jamomerge.py merge --face F.SVF [--ref UNMERGED.SVF] [--planes P.json] --points 8192 7168 ... [--recog
[--threads N]] [--soft | --start-soft] [--batch] [--prefix P] -o DIR` (`--batch`: far over the next point, several
ties of distinct jamo with disjoint syllables per step, pixel objective only; the batch is undone to its best move when
together they break a gate); `python3 tools/jamomerge.py planes FBIT.bin HTBL1.bin -o
P.json`.

The long form of `-o` is `--out` for `baseline` and `planes`, and `--outdir` for `merge`.

**Repository modules imported.** `jamoset.py`, `jamofill.py`. **Third-party.** None (numpy and torch with `--recog`).
**Test.** `tools/test_jamomerge.py` (synthetic faces: build / read round trip and size, normalisation, every move
composing as it promises, a greedy step, the leak, stroke and tick gates).

### `tools/jamoexc.py`

**Purpose.** Write a LIST exception face: a jamo-set face plus whole glyphs and piece recombinations for chosen
syllables and compat jamo, as a JMAP block in list mode ([SVF specification](../../spec/SVF.md), JMAP LIST). The face's own JSET bytes stay as the
fallback, so every syllable not listed draws as before.

**Synopsis.** `python3 tools/jamoexc.py build FACE.SVF EXC.json OUT.SVF [--jset-version 1|2] [--profile P] [--box B]`.

**EXC format.** A JSON object keyed by a syllable or a compat jamo, as the character (`"가"`, `"ㄱ"`) or `"U+AC00"`; a key
named twice is refused. A value is `{"whole": "HEX"}` (`cell_h` rows of `ceil(cell_w * bpp / 8)` bytes as hex; hex rows
only, no PNG input) or `{"pieces": [n, n, n]}` (piece numbers of the face: 1 to 3 for a syllable, exactly one for a
compat key). A `whole` cell becomes a new piece glyph numbered above the highest U+F0000 + n code point of the face
(syllables ascending, then compat jamo ascending); a number 0xFFFF (BLANK) is never given out. Any other key in a value
(`dy`, `advance`, ...) is refused: exception entries cannot specify dy or metrics. Composition does not use piece-glyph metrics.

**Output.** One line, `jmap=BYTES ns=N whole=W recomb=R total=BYTES`: `jmap` the byte size of the JMAP block (LIST
header, entries, compat and the verbatim fallback), `ns` the number of syllable entries in the LIST, `whole` the new
whole glyphs written (one per `"whole"` value, syllables and compat jamo), `recomb` the entries given as `"pieces"`
(syllables and compat jamo; a `"whole"` is not counted there), `total` the byte size of the output file. From N >= 200
the line ends ` sparse=BYTES` (1604 + 3 N: the size of a SPARSE block of N entries, to weigh against the LIST).
Example on `svf/dos/NEODG16G.SVF` with `{"가": {"pieces": [1, 2]}, "ㄱ": {"pieces": [3]}}`:
`jmap=779 ns=1 whole=0 recomb=2 total=10808`.

**Fidelity.** The output keeps the source's layout (rec/row/tab/off units kept; the box policy is x unless `--box` is given, pixels
identical; `--profile` changes the layout on request), its JSET version and bytes (`--jset-version 1|2` re-encodes the
fallback through `pack_fallback`, piece numbers kept, only when the version changes; nothing else ever re-encodes it), and every source glyph's cell, advance, bearing, ink width and dy. A new
piece gets the metrics of the face's first piece glyph and dy 0. The output file is written only on success, through a temporary file followed by a rename.

**Refusals (exit 1, text on stderr; usage errors exit 2).** More than 255 entries: `jmap_list: N LIST entries is over
255: use SPARSE (1604 + 3N B plus plane copies for recombinations)`. A version 3 source (`the face already has a JSET
version 3 block; start from the plain face`). A face without a usable JSET (`the face has no usable JSET block; start
from a jamo face whose JSET parses`). A `whole` of the wrong length (names the expected byte count) or not hex, a compat
key with other than one piece or with 65535 (BLANK; omit the key to keep the fallback's), a key written twice (also
literally in the JSON), keys other than one character or `U+` plus 4 to 6 hex digits, an EXC with no syllable entry
(`a LIST needs at least one syllable entry (L3); compat jamo alone cannot be listed`), glyph data that outgrows u16
offsets (the text names the way out: drop whole cells, or `--profile` with u32 or auto offsets), a syllable with 0 or more than 3, a piece number without a glyph, a key outside
U+AC00..U+D7A3 and U+3131..U+3163, an unknown key in a value.

**Repository modules imported.** `jamoset.py`. **Third-party.** None.
**Test.** `tools/test_jamoexc.py` (synthetic cells over `svf/dos/NEODG16G.SVF`: Python `compose` equals `svfdump
syllables` of the LIST reader build, mapped and streamed; layout, metrics and dy fidelity for a `default` and a `dos`
source; the sparse note at 200; the refusals; the version re-encode).

---

Up: [Tools index](../tools.md) · Previous: [Jamo-set builders and fitting libraries](jamo-builders.md) · Next: [Inspection, documentation figures, build and web tools](inspection-and-build.md)
