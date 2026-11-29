**English** | [한국어](jset-format.ko.md)

# SVF jamo sets: JSET version 1, version 2 and BIG

Up: [Johab and jamo sets index](../jamo-sets.md) · Previous: [Sets and historical systems](sets-and-systems.md) · Next: [Version 3: JMAP, LIST and Seoul12](jmap-and-list.md)

## 4. Jamo sets in SVF: JSET version 1

### 4.1 The model

SVF holds all of these set systems in one format by encoding each system's rule as three tables
([spec/SVF.md](../../spec/SVF.md) "Jamo-set fonts"):

1. **Classes.** The 19 initials are grouped into LC lead classes and the 28 finals (including none) into TC tail
   classes. 8x4x4 uses two lead classes ({ㄱ, ㅋ} and the rest) and two tail classes (no final, with final).
2. **Set tables.** Each cell `(leadClass, medial, tailClass)` stores one initial, one medial and one final set number at
   index `(leadClass x 21 + vowel) x TC + tailClass`. A rule like "medial and final pick the initial set" is written out
   as this table.
3. **Piece tables.** Each `(set, jamo)` entry holds a piece number. A piece is stored as a normal glyph at code point
   **U+F0000 + piece number** (plane 15, private use), so pieces reuse standard glyph lookup. `0xFFFF` marks a blank
   piece.

A syllable is composed by taking the **maximum coverage** across its pieces: bitwise OR at 1 bpp, and per-pixel max at
2 and 8 bpp (not byte-wise OR, which would turn 2 bpp levels 1 and 2 into 3; see
[Anti-aliasing, section 3](../anti-aliasing.md#3-jamo-sets-the-maximum-not-or-at-levels)). A compatibility jamo
U+3131..U+3163 (51 entries) is drawn from the single piece named in `compatPiece`.

```mermaid
flowchart LR
  A["syllable U+AC00..U+D7A3"] --> B["s = cp - 0xAC00<br/>L = s / 588<br/>V = (s / 28) % 21<br/>T = s % 28"]
  B --> C["lc = leadClass[L]<br/>tc = tailClass[T]"]
  C --> D["cell = (lc x 21 + V) x TC + tc"]
  D --> E["initSet[cell]<br/>medSet[cell]<br/>finSet[cell]"]
  E --> F["initPiece[set x 19 + L]<br/>medPiece[set x 21 + V]<br/>finPiece[set x 27 + T - 1]"]
  F --> G["glyph U+F0000 + n"]
  G --> H["maximum coverage<br/>(1 bpp: OR)"]
```

### 4.2 Block layout

The SVFN header locates the JSET block at byte 36 (offset) and byte 40 (size), with header flag bit 1 (`0x2`) set. All
values are little-endian ([spec/SVF.md](../../spec/SVF.md) "Jamo-set fonts").

Position of JSET inside an SVFN file (table order may vary; bracketed numbers are SANS8J, 15,740 bytes, read with
`HEADER3` of `jamoset.py`; see [spec/SVF.md](../../spec/SVF.md) "Cells, layout bytes and reserved bytes"):

```mermaid
flowchart TD
  H["header, 48 bytes<br/>magic SVFN, version 3, flags 3<br/>(bit 0 metrics, bit 1 JSET)"]
  H -->|"byte 32"| C["code point table (48)<br/>439 x (u32 cp, u32 glyph)<br/>U+F0000 + n here too"]
  H -->|"bytes 36, 40"| J["JSET block (3,560, 1,101 bytes)"]
  H -->|"byte 20"| M["metrics table (4,664)<br/>439 x 4 bytes"]
  H -->|"byte 44"| O["glyph offset table (6,420)<br/>440 entries"]
  H -->|"bytes 24, 28"| D["glyph data (8,180, 7,560 bytes)<br/>records: x0 y0 wb h + rows"]
  O -.->|start of record i| D
```

Field order inside a version 1 block:

```mermaid
flowchart LR
  A["'JSET'<br/>4"] --- B["version<br/>2"] --- C["LC TC<br/>NI NM NF<br/>advance<br/>6"] --- D["leadClass<br/>19"] --- E["tailClass<br/>28"]
  E --- F["initSet<br/>medSet<br/>finSet<br/>3 x LC x 21 x TC"] --- G["initPiece<br/>NI x 19 x 2"] --- P["medPiece<br/>NM x 21 x 2"] --- Q["finPiece<br/>NF x 27 x 2"] --- R["compatPiece<br/>51 x 2"]
```

| Field | Bytes | Meaning | Limit (standard; BIG) |
|---|---|---|---|
| `"JSET"` | 4 | magic | |
| version | 2 | 1 | |
| LC | 1 | lead classes | 1..12; 1..19 |
| TC | 1 | tail classes | 1..12; 1..28 |
| NI | 1 | initial sets | 1..32; 1..128 |
| NM | 1 | medial sets | 1..24; 1..128 |
| NF | 1 | final sets | 1..16; 1..64 |
| advance | 1 | syllable advance (px), 0 = the cell width | |
| leadClass[19] | 19 | class of each initial ㄱ..ㅎ | < LC |
| tailClass[28] | 28 | class of each final (0 = none) | < TC |
| initSet | LC x 21 x TC | initial set per cell | < NI |
| medSet | LC x 21 x TC | medial set per cell | < NM |
| finSet | LC x 21 x TC | final set per cell (read only with a final) | < NF |
| initPiece | NI x 19 x u16 | piece per (set, initial) | 0xFFFF = blank |
| medPiece | NM x 21 x u16 | piece per (set, medial) | |
| finPiece | NF x 27 x u16 | piece per (set, final 1..27) | |
| compatPiece | 51 x u16 | piece of U+3131..U+3163 | 0xFFFF = not by piece |

Block size is `12 + 19 + 28 + 3 x LC x 21 x TC + 2 x (NI x 19 + NM x 21 + NF x 27 + 51)` bytes
([spec/SVF.md](../../spec/SVF.md)). Sample sizes (computed and verified against shipped faces):

| System | LC x TC | NI / NM / NF | v1 block | Real face |
|---|---|---|---:|---|
| 6x2x1 | 1 x 2 | 6 / 2 / 1 | 653 | JSET of `svf/dos/NEODG16G.SVF`: 653 |
| 8x4x4 | 2 x 2 | 8 / 4 / 4 | 1,101 | JSET of `svf/iolo/SANS8J.SVF`: 1,101 |
| SEOUL12J ([section 6.4](jmap-and-list.md#64-seoul12-one-font-two-structures)) | 8 x 4 | 9 / 6 / 3 | 2,933 | 2,933 |
| 8 x 8, 24/16/16 | 8 x 8 | 24 / 16 / 16 | 6,641 | `svf/jamo-extra/SGDAY16.SVF`: 6,641 |
| 12 x 12, 24/16/16 | 12 x 12 | 24 / 16 / 16 | 11,681 | `svf/jamo-extra/GOTHA16.SVF` and others: 11,681 |
| standard maximum | 12 x 12 | 32 / 24 / 16 | 12,321 | (the maximum of [spec/SVF.md](../../spec/SVF.md)) |
| BIG maximum | 19 x 28 | 128 / 128 / 64 | 47,373 | (the same) |

The real-face column comes from reading every face in `svf/dos` and `svf/jamo-extra` with `jamoset.unpack`. Every jamo
face shipped in `svf/` is version 1 ([spec/SVF.md](../../spec/SVF.md) "When to use version 2").

### 4.3 Following one syllable through a real face: 한 in SANS8J

`svf/iolo/SANS8J.SVF` (15,740 bytes, 16x16 1 bpp, 439 glyphs) stores its 1,101-byte JSET block at file offset 3,560
(read with `parse_svfn` and `unpack` of [tools/jamoset.py](../../tools/jamoset.py), `python3 -I`).

**First 12 bytes:** `4a 53 45 54 | 01 00 | 02 | 02 | 08 | 04 | 04 | 00` = "JSET", version 1, LC 2, TC 2, NI 8, NM 4, NF 4,
advance 0 (use the 16-pixel cell width).

**Offsets inside the block:** leadClass 12, tailClass 31, initSet 59, medSet 143, finSet 227 (each 2 x 21 x 2 = 84
bytes), initPiece 311 (8 x 19 x 2 = 304), medPiece 615 (168), finPiece 783 (216), compatPiece 999 (102), end 1,101.

**Class tables:**

```
leadClass  ㄱ ㄲ ㄴ ㄷ ㄸ ㄹ ㅁ ㅂ ㅃ ㅅ ㅆ ㅇ ㅈ ㅉ ㅊ ㅋ ㅌ ㅍ ㅎ
            0  1  1  1  1  1  1  1  1  1  1  1  1  1  1  0  1  1  1
tailClass  none = 0, the other 27 = 1
```

**Set tables** (columns: medial ㅏ..ㅣ; cell index by [section 4.1](#41-the-model)):

| Row (lc, tc) | Table | ㅏ | ㅐ | ㅑ | ㅒ | ㅓ | ㅔ | ㅕ | ㅖ | ㅗ | ㅘ | ㅙ | ㅚ | ㅛ | ㅜ | ㅝ | ㅞ | ㅟ | ㅠ | ㅡ | ㅢ | ㅣ |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| lc0 tc0 (ㄱㅋ, no final) | init | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 3 | 3 | 3 | 1 | 2 | 4 | 4 | 4 | 2 | 1 | 3 | 0 |
| | med | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| lc0 tc1 (ㄱㅋ, final) | init | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 6 | 7 | 7 | 7 | 6 | 6 | 7 | 7 | 7 | 6 | 6 | 7 | 5 |
| | med | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 |
| | fin | 0 | 2 | 0 | 2 | 1 | 2 | 1 | 2 | 3 | 0 | 2 | 1 | 3 | 3 | 1 | 2 | 1 | 3 | 3 | 1 | 1 |
| lc1 tc0 (other, no final) | init | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 3 | 3 | 3 | 1 | 2 | 4 | 4 | 4 | 2 | 1 | 3 | 0 |
| | med | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 |
| lc1 tc1 (other, final) | init | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 6 | 7 | 7 | 7 | 6 | 6 | 7 | 7 | 7 | 6 | 6 | 7 | 5 |
| | med | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 3 |
| | fin | 0 | 2 | 0 | 2 | 1 | 2 | 1 | 2 | 3 | 0 | 2 | 1 | 3 | 3 | 1 | 2 | 1 | 3 | 3 | 1 | 1 |

The `fin` rows of no-final classes (`tc0`) are all 0 and never read, so they are omitted. This table is the 8x4x4 rule
of [section 2.3](sets-and-systems.md#23-the-selection-rule-of-8x4x4) written out in full.

**Piece tables:** in SANS8J, initial set `s`, jamo `L` is piece `19s + L` (0..151); medial is `152 + 21s + V`
(152..235); final is `236 + 27s + T - 1` (236..343). None of the 344 piece-table slots uses the blank sentinel `0xFFFF`,
and all four medial ㅡ pieces (170, 191, 212, 233) are non-empty. `compatPiece` points to set 0 (for example, ㄱ -> 0,
ㄳ -> 238, ㅏ -> 152).

**Following 한 (U+D55C):**

| Step | Computation | Value | Block offset (file offset) |
|---|---|---|---|
| 1. decompose | s = 0xD55C - 0xAC00 = 10,588 | L = 18 (ㅎ), V = 0 (ㅏ), T = 4 (ㄴ) | |
| 2. classes | leadClass[18], tailClass[4] | lc = 1, tc = 1 | 30 (3,590), 35 (3,595) |
| 3. cell | (1 x 21 + 0) x 2 + 1 | cell = 43 | |
| 4. sets | initSet[43], medSet[43], finSet[43] | 5, 3, 0 | 102 (3,662), 186 (3,746), 270 (3,830) |
| 5. pieces | initPiece[5 x 19 + 18 = 113], medPiece[3 x 21 + 0 = 63], finPiece[0 x 27 + 4 - 1 = 3] | 113, 215, 239 | 537 (4,097), 741 (4,301), 789 (4,349) |
| 6. glyphs | U+F0000 + n | U+F0071, U+F00D7, U+F00EF | looked up in the code point table |
| 7. compose | OR of the three cells | the 16x16 picture of [section 2.2](sets-and-systems.md#22-sets-a-jamos-shape-depends-on-where-it-sits) | |

![the JSET version 1 lookup of 한: class tables, cell 43 of the three set tables, the three pieces and their OR](../images/jamo-sets/lookup.png)

*Figure 3. Looking up 한 in SANS8J. Yellow cells are the entries read. Labels: 초성 = initial, 중성 = medial, 종성 =
final, 셀 = cell; the top line reads "initial ㅎ = 18, medial ㅏ = 0, final ㄴ = 4".*

**쀍 (U+C00D, outside KS):** L = 8 (ㅃ), V = 15 (ㅞ), T = 9 (ㄺ); lc = 1, tc = 1; cell = (21 + 15) x 2 + 1 = 73; sets
7, 3, 2; pieces `initPiece[7 x 19 + 8 = 141]` = 141, `medPiece[3 x 21 + 15 = 78]` = 230, `finPiece[2 x 27 + 9 - 1 = 62]`
= 298. Although absent from KS X 1001, it takes the same eight table reads as 한 (2 class, 3 set, 3 piece; six reads
without a final).

Version 1 lookup flowchart (`pieces_v1` in [c/src/svf_jamo.c](../../c/src/svf_jamo.c), including the compat branch).
When the version 2 reader is also compiled in, two multiply-shifts (`s x 14267 >> 23`, `tail x 2341 >> 16`) compute L,
V and T without division; a v1-only build divides:

```mermaid
flowchart TD
  A["cp"] --> B{"U+3131..U+3163?"}
  B -->|yes| C["p = compatPiece[cp - 0x3131]"]
  C --> C2{"p = 0xFFFF?"}
  C2 -->|yes| Z["returns 0: not by piece<br/>(the cmap glyph is used)"]
  C2 -->|no| C3["1 piece"]
  B -->|no| D{"U+AC00..U+D7A3?"}
  D -->|no| Z2["returns 0"]
  D -->|yes| E["s = cp - 0xAC00<br/>L = s / 588, V = (s / 28) % 21, T = s % 28"]
  E --> F["cell = (leadClass[L] x 21 + V) x TC + tailClass[T]"]
  F --> G["i = initPiece[initSet[cell] x 19 + L]<br/>m = medPiece[medSet[cell] x 21 + V]"]
  G --> H{"T > 0?"}
  H -->|no| R2["2 pieces: i, m"]
  H -->|yes| I["f = finPiece[finSet[cell] x 27 + T - 1]"]
  I --> R3["3 pieces: i, m, f"]
```

In the C renderer, `svf_jamo_pieces(&face, 0xD55C, pieces)` returns 3 with 113, 215 and 239 in `pieces`, and `svf_glyph`
returns the composed cell ([C renderer guide, section 10](../c-renderer-guide/hangul-and-memory.md#10-hangul-jamo-faces-and-syllable-composition)).

### 4.4 Is it the same as the precomposed face?

SANS8J is a converted legacy 8x4x4 bitmap face (`jamoset.py --layout 844 --check` on its SANS `.fnt` source). Figure 4
compares it against the unrelated precomposed face `NEODG16` purely as a cross-font illustration: 274 of the KS 2,350
syllables match exactly, with mean IoU 0.9498. That number does not measure SANS8J's conversion fidelity; no precomposed
SANS8J twin is distributed. Fitting a rasterized outline font to 8x4x4 does lose fidelity — NanumGothic Bold at 16 px
reached IoU 0.795 and 126 exact syllables ([Choosing the number of sets](../recipes/sets.md#choosing-the-number-of-sets-벌-수)).

![comparison example: precomposed NEODG16 and 8x4x4 SANS8J](../images/jamo-sets/precomposed.png)

*Figure 4. Top: the comparison precomposed face. Middle: SANS8J composition. Bottom: their difference (grey = both,
orange = comparison only, sky blue = SANS8J only). Because the sources differ, this is an illustration rather than a
quality claim. Labels: 완성형 = precomposed, 조합형 = jamo set, 차이 = difference.*

### 4.5 Validation

The first two checks test file-level placement and fail the open (`c/src/svf_face.c` lines 124-131). Failing any content
check (the remaining rows) leaves the face open as a **plain face** that composes no Hangul and sets `SVF_FACE_JSET_BAD`
([spec/SVF.md](../../spec/SVF.md) "Jamo-set fonts", "Validation").

| Check | When it fails |
|---|---|
| a nonempty region at or after byte 48 and inside the file | `SVF_E_RANGE` (the open fails) |
| the offset a multiple of the table unit (2^TAB) | `SVF_E_LAYOUT` (the open fails) |
| size equal to the formula of the counts, not 0 | `JSET_BAD`, plain face |
| counts within the build's limits (standard or BIG) | `JSET_BAD` |
| classes < LC, TC; sets < NI, NM, NF (final sets only in classes with a final) | `JSET_BAD` |
| every named piece other than blank 0xFFFF has a glyph U+F0000 + n | `JSET_BAD` |

## 5. JSET version 2 and BIG

### 5.1 Version 2: the same tables in bits

Version 2 stores **the same tables** as version 1 in fewer bytes, without changing any bitmap, glyph record, cell,
composition rule or limit ([spec/SVF.md](../../spec/SVF.md) "JSET block version 2").

| Part | Version 1 | Version 2 |
|---|---|---|
| header | 12 bytes | 16 bytes (NA = alias count, a reserved u16) |
| class tables | 19 + 28 bytes | the same |
| set tables | 1 byte x 3 per cell | W = WI + WM + WF bits per cell, `width(n) = ceil(log2 n)`, 0 for n = 1 |
| piece tables | u16 per slot | one row per set: u16 base + presence bits (3 bytes initial and medial, 4 final); pieces numbered from base in order |
| shared pieces | any number | an alias table (NA x u16) and alias bits per row |
| compat | 51 x u16 | 51 x 1 byte (set number + table switch bit) |

An 8x4x4 cell (NI 8, NM 4, NF 4) takes 3 + 2 + 2 = 7 bits instead of 3 bytes. Block sizes (NA = 0,
[spec/SVF.md](../../spec/SVF.md)):

| System | v1 | v2 |
|---|---:|---:|
| 6 / 2 / 1, 1 x 2 classes | 653 | 181 |
| 8 / 4 / 4, 2 x 2 classes | 1,101 | 272 |
| 32 / 24 / 12, 8 x 8 classes | 7,065 | 2,818 |
| 24 / 16 / 16, 12 x 12 classes | 11,681 | 5,324 + aliases |
| standard maximum | 12,321 | 5,782 (NA 0), 9,246 (every slot an alias) |
| BIG maximum | 47,373 | 29,708 (NA 0), 45,068 (every slot an alias) |

Decoding a piece from version 2 (`pieces_v2`, `cell_set`, `slot_piece` in [c/src/svf_jamo.c](../../c/src/svf_jamo.c);
[spec/SVF.md](../../spec/SVF.md) "JSET block version 2"):

```mermaid
flowchart TD
  A["cell = (leadClass x 21 + V) x TC + tailClass<br/>(as in version 1)"] --> B["bit offset c x W<br/>W = WI + WM + WF"]
  B --> C["each field read on its own:<br/>initial at bit c x W, medial at c x W + WI,<br/>final at c x W + WI + WM"]
  C --> C2["fetch 2 bytes at that byte,<br/>shift by bit & 7, mask to the field width"]
  C2 --> D["row of set s = rows + s x R<br/>(R with NA = 0: 5 / 5 / 6 bytes)"]
  D --> E{"presence bit j?"}
  E -->|0| X["blank piece 0xFFFF"]
  E -->|1| F{"alias bit j?<br/>(only with NA > 0)"}
  F -->|1| G["alias[abase + popcount(aliasBits & below(j))]"]
  F -->|0| H["base + popcount((presence & ~alias) & below(j))"]
```

`j` is 0..18 for an initial, 0..20 for a medial, and `T - 1` for a final. A cell can span up to 14 bits (20 with BIG)
and start mid-byte, so each field gets its own two-byte fetch (at most 5 bits, or 7 with BIG, which always fits inside
two bytes; `cell_set`).

**Why it is slower.** Version 1 reads a set as one byte and a piece as one `u16`. Version 2 fetches two bytes, shifts
and masks each set number, and counts presence bits below slot `j` (`popcount(presenceBits & ~aliasBits & below(j))`).
Pico timing is in [section 5.3](#53-the-speed-of-version-2-pico). Converting all 67 jamo faces currently in `svf/` (all
version 1) to version 2 cuts total JSET bytes from 622,413 to 302,039; `--jset-version auto` (which uses v2 only when it
saves at least 1,024 bytes, `jamoset.choose_jset_version`) converts 57 faces and brings the total to 309,972 (measured
in memory with `jamoset.unpack` and `pack_jset`). The 95 faces / 652,431 / 310,160 / 58 faces / 337,695 figures in
[spec/SVF.md](../../spec/SVF.md) "When to use version 2" reflect an older 95-face inventory.

### 5.2 BIG: only the limits

`SVF_JSET_BIG` widens only the **limits** of versions 1 and 2 without adding a new version number: 19 lead classes (one
per initial), 28 tail classes (one per final), and 128 / 128 / 64 sets. Maximum block sizes become 47,373 bytes (v1) and
29,708 bytes (v2, NA 0). A reader compiled without `SVF_JSET_BIG` marks blocks above 12 x 12 / 32 / 24 / 16 as
`JSET_BAD`. Writers refuse tables beyond standard limits unless `--jset-big` is passed, and output within standard
limits is byte-identical either way ([spec/SVF.md](../../spec/SVF.md), `SVF_JSET_BIG` comment in
[c/include/svf.h](../../c/include/svf.h)).

Class limits rose from 8 x 8 (max block 6,641 bytes) to 12 x 12 after 2026-10; set limits rose in 2026-10 (v3) from
24 / 16 / 16 to 32 / 24 / 16 ([spec/SVF.md](../../spec/SVF.md)).

### 5.3 The speed of version 2 (Pico)

From [c/bench/MEASUREMENTS.md](../../c/bench/MEASUREMENTS.md) "Before -> after JSET v1 + v2", rp2040js at 125 MHz,
MONO_PAGE `-Os`, cycles per iteration. BASE is the pre-change v1 reader on `main`, "v1 face" is the v1 face in the
current build, and "v2 copy" is a v2 copy of the same face (`HGKEY6J`, 6x2x1, not in the public repo). Converting 8x4x4
SANS8J to v2 shrinks its JSET from 1,101 to 272 bytes and the whole file from 15,740 to 14,911 bytes
([An existing SVF](../recipes/svf-and-ttf.md#an-existing-svf)).

| Case | BASE | v1 face | v2 copy | v2 vs BASE | v2 vs v1 face |
|---|---:|---:|---:|---:|---:|
| `syl_ga` (가, 2 pieces) | 6,143 | 6,091 | 6,458 | +5.1 % | +6.0 % |
| `syl_bwelk` (뷁, 3 pieces) | 7,500 | 7,321 | 8,027 | +7.0 % | +9.6 % |
| `screen32` (one screen) | 194,583 | 188,251 | 206,545 | +6.1 % | +9.7 % |

The spec's "5-7 %" compares against BASE; against the v1 face in the same build, v2 is 6-10 % slower (last column).
These numbers are from 2026-10-26; a 2026-10-27 change to `svf_is_jamo` lowered the v1 face to 6,049 (`syl_ga`) and
7,279 (`syl_bwelk`) cycles ([c/bench/MEASUREMENTS.md](../../c/bench/MEASUREMENTS.md) lines 125-129), without re-measuring
the v2 copy.

---

[Johab and jamo sets index](../jamo-sets.md) · Previous: [Sets and historical systems](sets-and-systems.md) · Next: [Version 3: JMAP, LIST and Seoul12](jmap-and-list.md)
