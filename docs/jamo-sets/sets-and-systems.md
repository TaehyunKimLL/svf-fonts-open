**English** | [한국어](sets-and-systems.ko.md)

# Johab as a font technique: sets and historical systems

Up: [Johab and jamo sets index](../jamo-sets.md) · Previous: [Johab as a character set](character-set.md) · Next: [SVF JSET v1, v2 and BIG](jset-format.md)

## 2. Johab as a font technique: sets

### 2.1 Why pieces: memory

A 16x16 1 bpp glyph is 32 bytes. Storing all 11,172 syllables precomposed takes 357,504 bytes; the KS 2,350 alone take
75,200 bytes. An 8x4x4 johab font is **360 pieces x 32 bytes = 11,520 bytes** (`notes/dos.md` "Format findings":
`11520 B = 8x4x4 (360*32) 16x16`) and draws all 11,172 syllables. Other cell sizes from the same note:

| Cell | 8x4x4 piece file | 2,350 precomposed (computed) | 11,172 precomposed (computed) |
|---|---:|---:|---:|
| 16x16 | 11,520 | 75,200 | 357,504 |
| 24x24 | 25,920 | 169,200 | 804,384 |
| 40x40 | 72,000 | 470,000 | 2,234,400 |
| 48x48 | 103,680 | 676,800 | 3,217,536 |

The piece-file sizes come from `notes/dos.md`; the precomposed columns are syllables x cell bytes. SVF shows the same
ratio: precomposed Neo Dunggeunmo `NEODG16.SVF` is 133,720 bytes (2,905 glyphs: 95 ASCII, 2,803 KS X 1001 characters,
and 7 syllables outside KS: 갷 닏 떄 섥 슺 텊 햝; the KS set includes U+212B Å of KS row A1, which the source TTF lacks:
`tools/build/faces.tsv`), while the iolo SANS8J 8x4x4 jamo set `SANS8J.SVF` is **15,740 bytes** (439 glyphs, 344
pieces) and draws all 11,172 syllables (read with `jamoset.parse_svfn`, as in `tools/doc_figures_jamo.py`).

### 2.1.1 IoU: composition quality

For 1 bpp cells, IoU (intersection over union) is `|A ∩ B| / |A ∪ B|` over inked pixels in composed syllable A and the font's own precomposed glyph B. `tools/jamofit.py`'s `iou()` returns 1.0 when both are blank. Below, intersection 2 and union 5 give IoU = 2/5 = 0.4:

```
A  ##..    B  .##.
   .#..       .##.
intersection 2, union 5 → IoU = 2/5 = 0.4
```

`quality_report()` averages IoU over syllables; `exact` counts identical cells (IoU 1.0). In `svf/jamo-extra/FACES.TSV`, `ks2350` covers the KS 2,350, `all` every syllable the font draws, `freq` weights by corpus frequency, and `top500` averages the 500 most frequent syllables. For 2 bpp, `tools/jamoaa.py`'s `aa_quality()` reports the raw mean absolute level difference (0..3), and `maker/quality.py` divides it by 3 for the FACES.TSV score (0 is best). IoU ignores blank area and penalizes both missing and extra ink; a one-pixel stroke shift can cost heavily at 16 px, and IoU does not measure legibility.

### 2.2 Sets: a jamo's shape depends on where it sits

The ㄱ in 가 is tall on the left, the ㄱ in 고 is wide on top, and the ㄱ in 각 is shorter to make room for the final. A
johab font draws each jamo several times, once per context; one bundle of variants is a **set** (벌; see the
[glossary](../../spec/SVF.md#term-set)). "8x4x4" means 8 initial sets, 4 medial sets and 4 final sets. For each
syllable, the other jamo choose which set is used:

- the **initial's set** depends on the medial's shape (vertical, horizontal or compound vowel) and whether there is a final;
- the **medial's set** depends on whether the initial is ㄱ/ㅋ and whether there is a final;
- the **final's set** depends on the medial's shape.

The syllable is the bitwise **OR** (at 1 bpp) of the two or three chosen pieces in one cell. Each piece is stored at
full cell size, already positioned inside the cell, so composition shifts nothing.

How a DOS Hangul driver draws one character, following the Dokkaebi driver source (`han_disp` in `DKBB.ASM`, johab-fonts
`notes/hanme-dokkaebi.md` section 2). Other drivers (NKP, HWP 1.x, MSX Hangul BASIC) follow the same steps with
differently shaped tables ([section 3](#3-real-systems-what-the-research-read)):

```mermaid
flowchart LR
  K["input: a 16-bit johab code<br/>(keyboard, document)"] --> S["split the fields<br/>initial 14-10, medial 9-5, final 4-0"]
  S --> F{"final?<br/>(word & 0x1E) != 0"}
  F -->|without, with| I["initial piece<br/>han1 + hdisp1 or hdisp6[medial]<br/>+ hdisp3[initial]"]
  F -->|without, with| M["medial piece<br/>han2 + 704 (not ㄱㅋ)<br/>+ 1408 (final) + hdisp4[medial]"]
  F -->|with only| T["final piece<br/>han3 + hdisp2[medial]<br/>+ hdisp5[final]"]
  I --> O["OR into a 32-byte cell"]
  M --> O
  T --> O
  O --> V["copy to the screen buffer<br/>(graphics mode)"]
```

One set holds 640 bytes of initials (20 x 32), 704 of medials (22 x 32) and 896 of finals (28 x 32) (same note). The
composed cell is copied straight into a graphics-mode screen buffer.

![가 각 고 곡 한 흙: initial (vermillion), medial (blue) and final (green) pieces and their OR; SANS8J, one square = one pixel](../images/jamo-sets/compose.png)

*Figure 1. Pieces and composition in SANS8J. "벌 n #p" is the piece's set and its SVF piece number ([JSET v1](jset-format.md#4-jamo-sets-in-svf-jset-version-1)). The ㄱ of
가 and 각 (sets 0 and 5) and of 고 and 곡 (sets 1 and 6) changes with the final; the ㅗ of 고 and 곡 also switches sets
(medial sets 0 and 2: without and with a final). The medial ㅡ pieces are non-empty in this converted face. Column
headings: 초성 = initial, 중성 = medial, 종성 = final, 조합 (색) = composed (in colour), 조합 = composed; "벌 n" = set n,
"(종성 없음)" = no final.*

One 16x16 cell split into its pieces (SANS8J's 한: `I` initial piece 113, `M` medial piece 215, `F` final piece 239,
`.` blank; no pixel is shared):

```
     0123456789abcdef
  0  ................
  1  ....II.....MM...
  2  .IIIIIIII..MM...
  3  ...IIII....MM...
  4  .III..III..MMMMM
  5  .II....II..MM...
  6  .III..III..MM...
  7  ...IIII....MM...
  8  ................
  9  ..FF............
 10  ..FF............
 11  ..FF............
 12  ..FF............
 13  ..FFFFFFFFFFF...
 14  ................
 15  ................
```

### 2.3 The selection rule of 8x4x4

The rule of the DOS 8x4x4 file (`HANGUL.FNT` and its kin, 11,520 bytes) is in [tools/jamoset.py](../../tools/jamoset.py):
tables `I844_NOFIN`, `I844_FIN`, `F844` and `KK` (lines 72-77) and the `_844` layout (line 350). The same rule, read
from the Dokkaebi driver source, is in johab-fonts `notes/hanme-dokkaebi.md` section 2 (`han_disp`). Medials are in
Unicode order (ㅏ = 0 .. ㅣ = 20).

| Medial | ㅏ | ㅐ | ㅑ | ㅒ | ㅓ | ㅔ | ㅕ | ㅖ | ㅗ | ㅘ | ㅙ | ㅚ | ㅛ | ㅜ | ㅝ | ㅞ | ㅟ | ㅠ | ㅡ | ㅢ | ㅣ |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| initial set, no final (`I844_NOFIN`) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 3 | 3 | 3 | 1 | 2 | 4 | 4 | 4 | 2 | 1 | 3 | 0 |
| initial set, final (`I844_FIN`) | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 6 | 7 | 7 | 7 | 6 | 6 | 7 | 7 | 7 | 6 | 6 | 7 | 5 |
| final set (`F844`) | 0 | 2 | 0 | 2 | 1 | 2 | 1 | 2 | 3 | 0 | 2 | 1 | 3 | 3 | 1 | 2 | 1 | 3 | 3 | 1 | 1 |

The same rule grouped by set:

| Jamo | Set | Used for | Example |
|---|---:|---|---|
| initial | 0 | no final, vertical vowels ㅏ ㅐ ㅑ ㅒ ㅓ ㅔ ㅕ ㅖ ㅣ | 가 |
| initial | 1 | no final, ㅗ ㅛ ㅡ | 고 |
| initial | 2 | no final, ㅜ ㅠ | 구 |
| initial | 3 | no final, ㅘ ㅙ ㅚ ㅢ | 과 |
| initial | 4 | no final, ㅝ ㅞ ㅟ | 궈 |
| initial | 5 | final, vertical vowels | 각 |
| initial | 6 | final, ㅗ ㅛ ㅜ ㅠ ㅡ | 곡 |
| initial | 7 | final, compound vowels ㅘ ㅙ ㅚ ㅝ ㅞ ㅟ ㅢ | 곽 |
| medial | 0 | no final, initial ㄱ or ㅋ | 가 |
| medial | 1 | no final, any other initial | 나 |
| medial | 2 | final, initial ㄱ or ㅋ | 각 |
| medial | 3 | final, any other initial | 낙 |
| final | 0 | ㅏ ㅑ ㅘ | 악 |
| final | 1 | ㅓ ㅕ ㅚ ㅝ ㅟ ㅢ ㅣ | 억 |
| final | 2 | ㅐ ㅒ ㅔ ㅖ ㅙ ㅞ | 액 |
| final | 3 | ㅗ ㅛ ㅜ ㅠ ㅡ | 옥 |

As decision trees (initial, medial and final set):

```mermaid
flowchart TD
  A{"final?"} -->|no| B{"medial shape"}
  B -->|"ㅏㅐㅑㅒㅓㅔㅕㅖㅣ"| I0["initial set 0"]
  B -->|"ㅗㅛㅡ"| I1["initial set 1"]
  B -->|"ㅜㅠ"| I2["initial set 2"]
  B -->|"ㅘㅙㅚㅢ"| I3["initial set 3"]
  B -->|"ㅝㅞㅟ"| I4["initial set 4"]
  A -->|yes| C{"medial shape"}
  C -->|"vertical"| I5["initial set 5"]
  C -->|"ㅗㅛㅜㅠㅡ"| I6["initial set 6"]
  C -->|"compound"| I7["initial set 7"]
```

```mermaid
flowchart TD
  A{"initial ㄱ or ㅋ?"} -->|yes| B{"final?"}
  A -->|no| C{"final?"}
  B -->|no| M0["medial set 0"]
  B -->|yes| M2["medial set 2"]
  C -->|no| M1["medial set 1"]
  C -->|yes| M3["medial set 3"]
```

```mermaid
flowchart TD
  A{"final?"} -->|no| N["no final piece<br/>(2 pieces)"]
  A -->|yes| B{"medial"}
  B -->|"ㅏㅑㅘ"| F0["final set 0"]
  B -->|"ㅓㅕㅚㅝㅟㅢㅣ"| F1["final set 1"]
  B -->|"ㅐㅒㅔㅖㅙㅞ"| F2["final set 2"]
  B -->|"ㅗㅛㅜㅠㅡ"| F3["final set 3"]
```

"ㄱ or ㅋ" is `KK = (0, 15)` — ㄲ is not included. `tools/doc_figures_jamo.py` verifies while drawing Figure 2 that
each example syllable actually selects that set in SANS8J's tables.

![the initial ㄱ in its 8 sets, the medials ㅏ and ㅗ in their 4 sets, the final ㄱ in its 4 sets, each with a syllable that uses it](../images/jamo-sets/sets.png)

*Figure 2. SANS8J's sets. The initial ㄱ has 7 distinct bitmaps across 8 sets. Medial ㅏ shortens with a final (sets 2,
3); in this font ㅏ shares the same bitmap after ㄱ/ㅋ (sets 0, 2) as after other initials (1, 3), while ㅗ does not.
Final ㄱ shares the same bitmap in sets 1 and 3. Labels: 초성 = initial, 중성 = medial, 종성 = final, 벌 = set.
Identical bitmaps still keep separate piece numbers: of the 344 pieces, 283 bitmaps are distinct (compared through
`jamoset.unpack`).*

Inside the 8x4x4 file (`notes/hanme-dokkaebi.md` section 2,
[docs/recipes/dos-fonts.md](../recipes/dos-fonts.md#other-dos-era-korean-fonts)): 360 slots, with slot 0 of every set
blank.

```
slot  0          20         40   ...  140        160        182  ...  226        248        276  ...  332       359
      | init set 0 | init set 1 | ... | init set 7 | med set 0  | ... | med set 3  | fin set 0  | ... | fin set 3 |
      | 20 slots   | 20 slots   |     | 20 slots   | 22 slots   |     | 22 slots   | 28 slots   |     | 28 slots  |
initial = s x 20 + L + 1     medial = 160 + s x 22 + V + 1     final = 248 + s x 28 + T      (tools/jamoset.py _844)
```

### 2.4 Set systems compared

| System | Initial / medial / final sets | Pieces (file slots) | File bytes | What selects | Source |
|---|---|---:|---:|---|---|
| 8x4x4 (DOS raw `HANGUL.FNT`, Taebaek `GOTHIC16.FNT`, Dokkaebi `DKBBG`, HBIOS `$KGOZN16`) | 8 / 4 / 4 | 360 | 11,520 (16 px) | initial: 5 vowel kinds (no final) or 3 (final); medial: ㄱㅋ x final; final: 4 vowel kinds | `notes/dos.md`, `notes/hanme-dokkaebi.md` 2, `jamoset.py` `_844` |
| 8x4x4 IHNM | 8 / 4 / 4 | 360 | 11,520 | medial sets of ㄱㅋ swapped | [docs/recipes/dos-fonts.md](../recipes/dos-fonts.md#other-dos-era-korean-fonts) `844-ihnm` |
| 10x4x4 (san 1.0) | 10 / 4 / 4 | 400 | 12,800 | initial: the 5 no-final sets kept apart with a final too | `notes/dos.md`, `jamoset.py` `_san1044` |
| 6x2x1 (Apple II era) | 6 / 2 / 1 | 192 | 6,144 | initial: 3 vowel kinds (vertical, horizontal, compound) x final; medial: final; one final set | `notes/apple2.md`, `jamoset.py` `_621` |
| hanterm johab | 10 / (3 or 4) / 4 | 529 glyphs | BDF | three tail classes (none, ㄴ, other) | [docs/recipes/x-window.md](../recipes/x-window.md#hanterm) "hanterm", `jamoset.py` `_hanterm` |
| hanterm johab844-1 (hanterm-font `8-4-4`) | 8 / 4 / 4 | 360 glyphs | BDF | the 8x4x4 rule (hanterm's `convert_3_to_jo844font`) | [docs/recipes/x-window.md](../recipes/x-window.md#hanterm) `hanterm-844` |
| Dokkaebi printer 16/24 px | 7 / 2 / 2 | 240 (one face) | 15,360 (two faces) | initial: vowel x final | `notes/hanme-dokkaebi.md` 3 |
| Dokkaebi printer 40/48 px | 12 / 4 / 4 | 440 (one face) | 176,000 (40 px) and 253,440 (48 px), each file two faces | | the same |
| Hanme Hangul 3.11 `HANME.FNT` | 5 / 2 / 3 | 218 | 6,976 (one face) | initial: 5 vowel kinds; medial: final; final: 3 vowel kinds | `notes/hanme-dokkaebi.md` 1 |
| Kyrandia `MK15.BIT` | 10 / 4 / 4 (jamo-major order) | 385 | 11,550 (15x15) | the 8x4x4 rule, initial set = 2 x vowel kind + final | [docs/recipes/dos-fonts.md](../recipes/dos-fonts.md#other-dos-era-korean-fonts) `kyra-lok`, `jamoset.py` `_kyra` |
| HWP 1.x `HANGUL.SFT` | 10/4/4, 7/2/2, 6/2/2 (per face) | 1,193 (three faces) | | initial class (ㄱㅋ / other), final, 15 vowel shape classes | `notes/hwp1.md` |
| Daewoo MSX CPC-300 | 6 / 2 / 2 | 234 (210 used) | 9,280 (in the SUB-ROM) | initial: 3 vowel kinds x final; final: vowel | [docs/recipes/rom-msx.md](../recipes/rom-msx.md#korean-msx-fonts-msx2-and-msx1) "Korean MSX fonts" |
| Samsung SPC-1500 | 6 / 2 / 2 (8 initial sets in ROM) | 210 | four ROMs | initial: 3 vowel kinds x final | [docs/recipes/rom-mame.md](../recipes/rom-mame.md#samsung-spc-1500-a-jamo-set-in-four-inverted-roms-exact) "Samsung SPC-1500" |
| NKP (Hercules TSR) | 8 / 2 (each cut in four by shape) / 1 | cropped pieces | | initial: 4 vowel kinds x final | [docs/recipes/programs-and-drivers.md](../recipes/programs-and-drivers.md#nkp-a-hercules-hangul-tsr-with-cropped-pieces) "NKP: a Hercules Hangul TSR with cropped pieces" |
| Mac HangulTalk 1.0 `fbit` | 45 glyph sets; as SVF 20 / 15 / 4 in 8 x 4 classes | 688 (12 px) | | the 18 tables of the 'fdef' code | `notes/mac.md` "Format 1", [docs/recipes/classic-mac.md](../recipes/classic-mac.md#classic-mac-korean-bitmap-fonts) "Classic Mac Korean bitmap fonts" |
| Mac HangulTalk 7.1.x `fbit` type 3 | no rule: a table entry per syllable | 482 (2 banks x 241) | 8,760 (`fbit`) | a 4-byte entry per KS syllable | `notes/mac.md` "HangulTalk 7.1.x" |

The same set counts do not imply the same selection rule. NKP splits with-final initials into 4 vowel shapes where 8x4x4
uses 3, so fitting an NKP font to 8x4x4 stops at IoU 0.998
([NKP](../recipes/programs-and-drivers.md#nkp-a-hercules-hangul-tsr-with-cropped-pieces)). The SPC-1500 splits no-final
initials into 3 vowel shapes where 8x4x4 uses 5; fitting its precomposed face to 8x4x4 reaches IoU 0.987
([Samsung SPC-1500](../recipes/rom-mame.md#samsung-spc-1500-a-jamo-set-in-four-inverted-roms-exact)). SVF's JSET stores
each system's own rule directly ([JSET v1](jset-format.md#4-jamo-sets-in-svf-jset-version-1)).

## 3. Real systems: what the research read

### 3.1 DOS Hangul programs and games

- **Raw 8x4x4 files** are 360 x 32 bytes with no header. The tools recognize them by size: 11,520 bytes (11,522 with a
  2-byte header), and 25,920 / 72,000 / 103,680 bytes at 24 / 40 / 48 px
  ([Other DOS-era Korean fonts](../recipes/dos-fonts.md#other-dos-era-korean-fonts)). Most Korean indie DOS games use
  the same 11,520-byte 8x4x4 layout (`notes/games.md`).
- **HWP 3.0 for DOS**: `HAN16_*.FNT` stores the 2,350 precomposed syllables followed by a 360-glyph 8x4x4 jamo set; the
  24/40/96 px files are precomposed only (`notes/printer.md` 1).
- **IBM PC DOS HBIOS V3.0**: `$KGOZN16`/`$KMYZN16` are 360 x 32-byte 8x4x4 sets; `$KMYZN24` holds a 360-piece set plus
  the 2,350 precomposed syllables (`notes/os.md`).
- **Dokkaebi**: `DKBBG.FNT` (15,584 bytes) is an 11,520-byte 8x4x4 set plus 127 symbols, and the driver `DKBB.COM`
  contains the same bytes at offset 96 (`notes/hanme-dokkaebi.md` section 2;
  [Dokkaebi: the font inside the driver](../recipes/programs-and-drivers.md#dokkaebi-the-font-inside-the-driver)). The
  DKB3 form (912 glyphs) precomposes initial+medial pairs and ORs only the final — fewer overlays at the cost of more
  glyphs (same note, 2.1).
- **NKP** (a Hercules TSR, 1989) stores only the non-empty rows of each piece to save bytes; each record names the cell
  byte where drawing starts ([NKP](../recipes/programs-and-drivers.md#nkp-a-hercules-hangul-tsr-with-cropped-pieces)).

### 3.2 Hangul cards and VGA BIOS ROMs

The three Korean VGA cards in the 86Box ROM set (Trigem, Kasan, ATI) each have a 512 KB KS C 5601 font ROM of 16,384
32-byte slots — a 128 x 128 **precomposed grid**, not a johab font, with 가 at slot 0x1821
([Korean VGA font ROMs (86Box)](../recipes/rom-86box.md#korean-vga-font-roms-86box)). An 8x4x4 jamo set can be fitted to
these faces, but because many syllables were not drawn as ORs of pieces, IoU stays at 0.968 / 0.872 / 0.919. Korean
MS-DOS 6.22 is the opposite: `HFONT.SYS` holds no syllables and HBIOS composes them from its own jamo set
([section 1.4](character-set.md#14-why-the-precomposed-set-stayed-background)).

### 3.3 Mac: rules (HangulTalk 1.0) and a table (HangulTalk 7.1.x)

- **HangulTalk 1.0** (System 4.1) `fbit` fonts (Gotic12, Munjo12/16/24) hold 45 glyph sets governed by the 18 selection
  tables of the 68k `'fdef'` driver (`notes/mac.md` "Format 1"). `--layout mac-fbit-45sets` translates that rule directly
  into JSET: Munjo24 produces 653 pieces, 8 lead x 4 tail classes, 20/15/4 sets, 36,660 bytes, and matches the driver on
  all 11,172 syllables ([Classic Mac Korean bitmap fonts](../recipes/classic-mac.md#classic-mac-korean-bitmap-fonts)).
- **HangulTalk 7.1.x** Seoul12, AppleGothic12/24 and AppleMyungjo12/24 are `fbit` type 3: 482 glyphs (2 banks x 241) and
  **no rule**. `InputBackSupport`'s `'HTBL'` 1 resource holds a 4-byte entry `[bank][g1][g2][g3]` for each of the 2,350
  KS syllables (`notes/mac.md` "HangulTalk 7.1.x"), so the 8,822 syllables outside KS cannot be composed. Read back from
  the table, the font uses 13 initial sets (vowel kind x final, trimmed to KS initials), 3 final sets, and medials split
  finely by initial group and final width (473 of 482 slots used; `notes/mac.md` calls it "not an 8/4/4 or HangulTalk
  1.0 45-set layout"). [Section 6.4](jmap-and-list.md#64-seoul12-one-font-two-structures) compares the two SVF
  representations of Seoul12.

The two generations side by side — 1.0 picks sets from a johab code via rule tables, while 7.1.x looks up a fixed entry
per precomposed code (`notes/mac.md` "Format 1" and "HangulTalk 7.1.x"):

```mermaid
flowchart LR
  subgraph R["HangulTalk 1.0: rules"]
    direction LR
    J["johab code<br/>bit15, L, V, T"] --> P["plane loop 2, 1, 0<br/>(initial, medial, final)"]
    P --> Q["'fdef' tables A..R<br/>B[V], C[V], D[T], ... give<br/>set and glyph numbers"]
    Q --> O1["OR the glyphs of the 45 sets"]
  end
  subgraph Tb["HangulTalk 7.1.x: a table"]
    direction LR
    K["precomposed code<br/>(hi, lo)"] --> I["index<br/>(hi - 0xB0) x 94 + lo - 0xA1"]
    I --> H["HTBL 1 entry, 4 bytes<br/>bank, g1, g2, g3"]
    H --> G["glyph = (bank - 1) x 241 + g - 0x0F<br/>g = 0x00 / 0x0E: no plane"]
    G --> O2["OR the planes of the 482 glyphs"]
  end
```

The 7.1.x table covers only the 2,350 KS syllables and 51 compatibility jamo; any other syllable has no entry.

### 3.4 Others

- **Samsung SPC-1500** (1987, MAME `spc1500`): initial, medial and final pieces live in three inverted ROMs (0 bits are
  ink), so the MAME driver **ANDs** them. It uses 6 initial, 2 medial and 2 final sets, expressed exactly by one JSET
  (1 lead class, 6/2/2 sets): 10,652 bytes, 210 pieces, matching MAME on all 11,172 syllables
  ([Samsung SPC-1500](../recipes/rom-mame.md#samsung-spc-1500-a-jamo-set-in-four-inverted-roms-exact)).
- **Daewoo MSX CPC-300/400S**: the upper 16 KB of the MSX2 SUB-ROM hold 6 initial sets x 20, 2 medial sets x 28 and 2
  final sets x 29 pieces, selected by Hangul BASIC ROM routine 4DC4h. `tools/specs/msx2-daewoo.json` captures that rule
  and compiles into one exact JSET (1 lead class, 6/2/2 sets): 10,584 bytes, 210 pieces
  ([Korean MSX fonts](../recipes/rom-msx.md#korean-msx-fonts-msx2-and-msx1)). The CPC-400S also carries a 256 KB
  precomposed font ROM, and Korean MSX1 machines compose syllables from 8x8 BIOS cells by a layout rule read from the
  running machine (same section).
- **OS/2 Warp 4 Korean** system DBCS fonts store KS X 1001 precomposed glyphs compressed with Huffman coding and
  prediction (`notes/os2-dbcs.md`); the tools decode them into a precomposed face and fit jamo sets to it
  ([OS/2 Korean fonts](../recipes/os2.md#os2-korean-fonts-완성형-to-a-precomposed-face-and-a-jamo-set)).

---

[Johab and jamo sets index](../jamo-sets.md) · Previous: [Johab as a character set](character-set.md) · Next: [SVF JSET v1, v2 and BIG](jset-format.md)
