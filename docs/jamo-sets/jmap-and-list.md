**English** | [한국어](jmap-and-list.ko.md)

# Version 3: JMAP, LIST and Seoul12

Up: [Johab and jamo sets index](../jamo-sets.md) · Previous: [SVF JSET v1, v2 and BIG](jset-format.md) · Next: [MCU constraints and choosing](mcu-and-choosing.md)

## 6. Version 3: JMAP, LIST, and rules against tables

### 6.1 When the selection is not a function of the classes

JSET versions 1 and 2 assume that set numbers are a function of `(leadClass, medial, tailClass)`. Some fonts break that
assumption: fonts that pick pieces per syllable from a flat table (like Mac HangulTalk 7.1.x), or rule-based faces that
need a handful of syllable exceptions. Version 3's **JMAP** stores the syllable-to-pieces mapping directly in place of
set tables ([spec/SVF.md](../../spec/SVF.md) "Version 3: mapping table (JMAP)").

| Offset | Size | Field |
|---|---|---|
| 0 | 4 | `"JSET"` |
| 4 | u16 | version = 3 |
| 6 | u8 | flags: 0x01 4B (4-byte entries, else 3), 0x02 SPARSE, 0x04 FALLBACK, 0x08 LIST |
| 7 | u8 | advance |
| 8 | u16 | NS entries (dense = 11,172; LIST 1..255) |
| 10, 12, 14 | u16 x 3 | PI, PM, PF: pieces per plane (LIST: 0) |
| 16 | u16[51] | compat pieces |
| 118 | u16[44] | SPARSE: rank table (set bits before each 256-bit block) |
| 206 | u8[1397] | SPARSE: presence bitmap over U+AC00..U+D7A3 |
| 1603 | u8 | SPARSE: pad, 0 |
| E | NS x 3, 4 or 8 | entries; E = 1,604 (SPARSE) or 118 (dense, LIST) |
| F | rest | FALLBACK: a JSET version 1 or 2 block |

| Form | Entries | Bytes | Use |
|---|---|---|---|
| dense 3B | 11,172 x 3 | 33,634 | an entry for every syllable, up to 255 pieces a plane |
| dense 4B | 11,172 x 4 | 44,806 | more pieces (PI, PM <= 2,047, PF <= 1,023) |
| SPARSE 3B, KS 2,350, no fallback | 1,604 + 2,350 x 3 | 8,654 | the original Mac 7.1.x structure |
| SPARSE 4B, 11,172 | | 46,292 | |
| LIST | 118 + 8 x NS (<= 255) | <= 2,158 (NS 36: 406) | an exception list over a fallback JSET |

All sizes come from [spec/SVF.md](../../spec/SVF.md); the maximum region size is 65,534 bytes.

**Lookup.** Dense uses `idx = s`. SPARSE checks bit `s` in the bitmap; if set, `idx = rank[s >> 8]` + popcount of
earlier bytes in that 32-byte block + popcount of lower bits in the same byte. In entry `[i, m, f]`, `0` omits that
plane and `k` selects the `k`-th piece of the plane (initial `i - 1`, medial `PI + m - 1`, final `PI + PM + f - 1`);
**the entry itself** decides whether 2 or 3 pieces are drawn, regardless of the syllable's final. LIST binary-searches
the sorted key (`cp - 0xAC00`) and stores raw shared-pool piece numbers (`0xFFFF` = blank). On a miss (missing key or
zero bitmap bit), lookup falls through to the FALLBACK JSET v1/v2 block; without a fallback, the syllable is not
composed.

Indexing of dense, SPARSE and LIST:

```mermaid
flowchart LR
  subgraph DN["dense"]
    direction TB
    d1["idx = s"] --> d2["entry = E + idx x (3 or 4)"]
  end
  subgraph SP["SPARSE"]
    direction TB
    s1["byte = s >> 3, bit = s & 7"] --> s2["rank[s >> 8]<br/>+ popcount(bytes (s >> 8) x 32 .. byte - 1)<br/>+ popcount(lower bits of byte)"]
    s2 --> s3["entry = 1,604 + idx x (3 or 4)"]
  end
  subgraph LS["LIST"]
    direction TB
    l1["binary search for key = s<br/>(at 118 + 8j, increasing)"] --> l2["entry = u16 key, i, m, f"]
  end
```

Full lookup including fallback:

```mermaid
flowchart TD
  S["s = cp - 0xAC00"] --> K{"flags"}
  K -->|dense| D["idx = s"]
  K -->|SPARSE| B{"bitmap bit s"}
  B -->|1| R["idx = rank + popcount"]
  B -->|0| FB{"FALLBACK?"}
  K -->|LIST| L{"binary search of keys"}
  L -->|hit| P2["i, m, f = piece numbers<br/>(shared pool)"]
  L -->|miss| FB
  D --> E["entry i, m, f<br/>(index in plane, 0 = none)"]
  R --> E
  FB -->|yes| J["JSET v1/v2 rule<br/>(section 4.1)"]
  FB -->|no| N["not composed<br/>(cmap glyph or missing)"]
  E --> O["maximum coverage"]
  P2 --> O
  J --> O
```

**Whole glyphs and exceptions.** A LIST entry with a piece number in `i` and `m = f = 0xFFFF` draws that single piece as
the whole syllable — keeping a precomposed cell intact. `tools/jamoexc.py` builds LIST faces with up to 255 exceptions
(either `"whole"` or `"pieces"`) while keeping the original JSET as the fallback (`tools/jamoexc.py` docstring).
[Choosing the number of sets](../recipes/sets.md#choosing-the-number-of-sets-벌-수) recommends adding a few LIST
exceptions to an 8x4x4 set rather than adding more sets for poorly fitting outline rasters.

What `jamoexc.py build` does:

```mermaid
flowchart LR
  F["FACE.SVF<br/>JSET v1 or v2"] --> P["parse_svfn"]
  E["EXC.json<br/>'가': whole HEX<br/>'각': pieces [3, 7, 9]<br/>'ㄱ': pieces [5]"] --> X["parse_exc<br/>keys and cell size checked"]
  P --> L["jmap_list"]
  X --> L
  L --> W["a new piece per whole cell<br/>numbered above the highest U+F0000 + n"]
  L --> B["LIST block<br/>at most 255 entries, keys increasing"]
  P -->|"the original JSET bytes"| FB["FALLBACK<br/>(verbatim, or re-encoded by --jset-version)"]
  W --> O["OUT.SVF"]
  B --> O
  FB --> O
```

Compatibility jamo (U+3131..U+3163) follow a separate path ([spec/SVF.md](../../spec/SVF.md) "Version 3", "Compat"):

```mermaid
flowchart TD
  A["cp = U+3131 + k"] --> B{"JMAP compat[k]<br/>= 0xFFFF?"}
  B -->|no| P["that one piece"]
  B -->|yes| C{"FALLBACK?"}
  C -->|yes| D{"fallback JSET's compat<br/>blank?"}
  D -->|no| P2["the fallback's piece"]
  D -->|yes| G["cmap glyph U+3131 + k<br/>(else missing)"]
  C -->|no| G
```

A jamo that no single piece can draw (such as a multi-plane Mac compatibility jamo) is stored as a whole glyph at
U+3131 + k with a blank (`0xFFFF`) JMAP compat entry.

### 6.2 Validation and status bits

In a build that reads a JMAP form (`SVF_JMAP` for dense/SPARSE, plus `SVF_JMAP_LIST` for LIST), breaking any rule
(R1-R8; for LIST: R1', L2, L3, R4, L5-L7) marks the whole block `SVF_FACE_JMAP_BAD` and opens the face plain ("one
block, one verdict"). Builds that do not read that form check less: `SVF_JMAP_LIST=0` checks only the LIST header rules
(R1', L2, L3, R4), so a LIST with unsorted keys is marked `JMAP_UNREAD` and its fallback JSET is used; a
`SVF_JMAP_RECOG` build checks only the header rules (flags, NS, fallback advance, and a region of exactly 65,535 bytes;
see [section 7.1](mcu-and-choosing.md#71-what-each-build-reads)), sets `JMAP_UNREAD`, and evaluates the fallback
separately (`JSET_BAD` or `JSET_UNREAD`). `SVF_JSET_TRUSTED` also skips R5-R8 (L5-L7 for LIST)
([spec/SVF.md](../../spec/SVF.md) "Reader statuses"). Status bits ([c/include/svf.h](../../c/include/svf.h) lines
75-86):

| Bit | Value | Meaning |
|---|---|---|
| `SVF_FACE_JSET_BAD` | 0x0008 | the JSET part is malformed, or of version 0 or >= 4; version 3 too in a build that does not know it |
| `SVF_FACE_JSET_UNREAD` | 0x0010 | a well-formed version 1 or 2 header whose reader is not compiled |
| `SVF_FACE_JMAP_BAD` | 0x0020 | a version 3 block (its fallback included) breaks a rule |
| `SVF_FACE_JMAP_UNREAD` | 0x0040 | recognised only, by `SVF_JMAP_RECOG` without `SVF_JMAP`, or a LIST block with `SVF_JMAP_LIST=0` |

### 6.3 Rules against tables

| Aspect | Rule form (JSET v1/v2) | Table form (JMAP dense/SPARSE) | Exception form (LIST + fallback JSET) |
|---|---|---|---|
| Holds | classes, set tables, piece tables | three pieces per syllable | <= 255 exceptions + a rule |
| Syllables covered | all 11,172 | those with an entry (SPARSE: some) | 11,172 (with a fallback) |
| Syllables never seen | drawn by the rule | not drawn (without a fallback) | drawn by the rule |
| Table bytes | v1 examples: 653 to 12,321 (BIG 47,373); v2 in [section 5.1](jset-format.md#51-version-2-the-same-tables-in-bits) | 8,654 (SPARSE 3B, KS 2,350) to 46,292 (SPARSE 4B, 11,172); a region with a fallback up to 65,534 | 118 + 8 NS + fallback |
| Lookup cost | eight table reads (six without a final) | dense: one; SPARSE: popcounts | binary search + the rule on a miss |
| Reader code | v1 in every default build (only the KS-only build sets `SVF_JSET_V1=0`) | desktop default; off by default on MCUs | desktop default; off by default on MCUs |
| Suits | DOS fonts, ROMs, pixel fonts | fonts without a rule (Mac 7.1.x) | a rule that nearly fits + a few fixes |

### 6.4 Seoul12: one font, two structures

Seoul12 (12 px) from Mac HangulTalk 7.1.x can be represented in SVF either directly as a JMAP or as a derived JSET. The
file sizes below match [HangulTalk 7.1.x type-3 `fbit` fonts](../recipes/classic-mac.md#classic-mac-hangultalk-71); the
preset sizes are from the Uno conversions.

**Naming note.** In this section, "SEOUL12J" refers to the Uno preset's **derived** face (rule form, with Latin, 12,624
bytes). The command examples in
[HangulTalk 7.1.x type-3 `fbit` fonts](../recipes/classic-mac.md#classic-mac-hangultalk-71) use `SEOUL12J.SVF` for the
**direct** JMAP output and `SEOUL12D.SVF` for the derived output. The table below distinguishes them as "Original
structure" (direct) and "SEOUL12J" (derived), comparing both without and with Latin.

| Item | Original structure (direct, table form) | SEOUL12J (derived, rule form) |
|---|---|---|
| Block | JMAP SPARSE 3B, NS 2,350, no fallback | JSET version 1 |
| Classes | (none) | 8 lead x 4 tail |
| Sets | (none) | 9 initial, 6 medial, 3 final |
| Pieces | 90 / 64 / 53 = 207 (the Mac planes as they are) | 219 (recomputed) |
| JSET bytes | 8,654 | 2,933 |
| File bytes, no Latin | 15,016 | 9,716 |
| File bytes, with Latin (`--latin`) | 17,924 | 12,624 |
| Syllables composed | the KS 2,350 only | 11,172: KS 2,350 exact + 4,630 regular + 4,192 guessed |
| Tool | `tools/macfbit_svf.py build` | `tools/macfbit_svf.py build --mode derived` |

**Why the rule form could not reuse the Mac pieces unchanged.** The Mac table picks medials (and finals ㄱ, ㄹ, ㅇ)
finely by initial. Keeping each Mac slot as its own piece prevents two initials from sharing a lead class whenever they
pair with different medial or final glyphs for the same vowel and final. Out of 171 initial pairs (`slot_conflicts` in
`tools/macfbit_svf.py`), Seoul12 has **130** conflicting pairs (`slot_conflict_pairs` in `macfbit_svf.py analyse`,
though pair count alone does not determine the minimum number of lead classes). `derived` mode therefore recomputes the
pieces:

- medial piece of a cell = **AND** of the Mac medial glyphs across the cell's KS syllables;
- final piece of a cell = **AND** across the cell's KS syllables in the same way;
- initial piece of a cell = **OR** over the cell's syllables of `(syllable - medial piece - final piece)` (the residual).

```mermaid
flowchart TD
  M["Mac input<br/>fbit 482 glyphs + HTBL 1<br/>(the planes of the KS 2,350)"] --> C["class search, search_classes<br/>lead <= 12, tail <= 12<br/>result: 8 x 4"]
  C --> K["collect the KS syllables per cell"]
  K --> MD["medial piece<br/>= AND of the cell's Mac medials"]
  K --> FN["final piece<br/>= AND of the cell's Mac finals"]
  MD --> IN["initial piece<br/>= OR(syllable - medial piece - final piece)"]
  FN --> IN
  IN --> V{"OR inside every syllable of the cell?"}
  V -->|yes| KS["KS 2,350 exact"]
  KS --> EX{"8,822 outside KS:<br/>all three cells hold a KS syllable?"}
  EX -->|yes| RG["regular 4,630"]
  EX -->|no| GS["guessed 4,192<br/>Mac glyph of the nearest context"]
  RG --> J["SEOUL12J: JSET v1, 9/6/3 sets, 219 pieces"]
  GS --> J
```

All 2,350 KS syllables then match the Mac output exactly. Of the remaining 8,822 syllables, 4,630 are regular (all three
cells use pieces observed in KS syllables) and 4,192 are guessed (an unobserved cell filled from the nearest context
with a Mac glyph); both are extrapolations rather than original Mac glyphs.

**With BIG?** `SVF_JSET_BIG` provides 19 lead classes — one per initial — eliminating initial-pair conflicts, so a
rule-form block using the Mac slots directly may be possible. **This has not been measured yet**: block size,
composition results and non-KS syllables remain untested.

**Shrunk for MCUs.** The Seoul12 Uno presets shrink SEOUL12J with `tools/jamomerge.py merge`; all use SVFN v3
`mcu-strict`, JSET v1, with ASCII:

```mermaid
flowchart LR
  J["SEOUL12J<br/>12,624"] -->|"merge --points 8192"| R1["rec1/SM8K<br/>= S8K0 8,136"]
  R1 -->|"merge 42 reverted"| S8["S8K 8,160"]
  R1 -->|"merge --start-soft<br/>--points 7168 6144 4096"| S7["S7K 7,012"]
  R1 --> S6["S6K 6,144"]
  R1 --> S5["S5K 5,548<br/>(where no move was left)"]
```

The second merge produces S7K, S6K and S5K in a single run (`--start-soft --points 7168 6144 4096`). S8K0 is the
8,136-byte intermediate; S8K is the 8,160-byte variant with merge 42 reverted.

| Preset | Bytes | Uno flash ([c/cross/SIZES.md](../../c/cross/SIZES.md) "Uno presets") |
|---|---:|---:|
| S8K | 8,160 | 21,730 |
| S7K | 7,012 | 20,582 |
| S6K | 6,144 | 19,714 |
| S5K | 5,548 | 19,118 |
| (input) SEOUL12J | 12,624 | |

These Apple-derived faces are not distributed; their names, sizes and sha256 values identify the measured variants
([docs/STATUS.md](../STATUS.md), note on the open edition).

---

[Johab and jamo sets index](../jamo-sets.md) · Previous: [SVF JSET v1, v2 and BIG](jset-format.md) · Next: [MCU constraints and choosing](mcu-and-choosing.md)
