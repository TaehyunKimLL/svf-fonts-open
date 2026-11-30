**English** | [한국어](hangul-encodings.ko.md)

# Hangul encodings: from SBCS and DBCS to fonts and platforms

Start here before reading [Johab and jamo sets](jamo-sets.md) or converting legacy Korean fonts (for quick definitions of
unfamiliar terms, see the [Glossary](glossary.md)).
Most older Korean font files have no modern Unicode [character map](glossary.md#cmap--character-to-glyph-mapping-문자-글리프-매핑): their [glyphs](glossary.md#glyph-글리프) sit in the byte order of a [double-byte
character set (DBCS)](glossary.md#sbcs-dbcs-and-mbcs-sbcsdbcsmbcs), or as separate [jamo](glossary.md#jamo-자모-초성중성종성) pieces indexed by a 16-bit bit field. Understanding SBCS, DBCS, KS X 1001,
CP949 and Johab explains why conversion tools take switches such as `--grid 0xA1,0xA1,94`, `--dense` or `--layout 844`,
and why Korean fonts split historically into precomposed tables (완성형) and jamo sets (조합형).

## Contents

1. [SBCS and DBCS](#1-sbcs-and-dbcs)
2. [KS X 1001 and EUC-KR: the 94 x 94 grid](#2-ks-x-1001-and-euc-kr-the-94-x-94-grid)
3. [CP949 (UHC): adding the other 8,822 syllables](#3-cp949-uhc-adding-the-other-8822-syllables)
4. [Johab (CP1361): a 16-bit bit field, not a grid](#4-johab-cp1361-a-16-bit-bit-field-not-a-grid)
5. [How old fonts store glyphs](#5-how-old-fonts-store-glyphs)
6. [East Asian DBCS comparison](#6-east-asian-dbcs-comparison)
7. [History: Hangul before the standards (8-bit era to IBM PC)](#7-history-hangul-before-the-standards-8-bit-era-to-ibm-pc)
8. [Beyond the PC: Classic Mac, X Window / Unix and OS/2](#8-beyond-the-pc-classic-mac-x-window--unix-and-os2)
9. [References](#9-references)

Companion page: [Outline fonts and Hangul](hangul-encodings/outline-fonts.md) (PostScript Type 1 / OCF / CID, HWP `.HFT`, TrueType embedded bitmaps & composites, OpenType Hangul shaping).

---

## 1. SBCS and DBCS

A **single-byte character set (SBCS)** assigns one byte (0x00–0xFF, at most 256 slots) to each character [1]. ASCII uses
only the low 7 bits (0x00–0x7F: 33 control codes and 95 printable characters); 8-bit extensions such as ISO 8859-1 or
DOS CP437 fill 0x80–0xFF with accented Latin letters and box-drawing glyphs.

An SBCS cannot hold East Asian scripts. Modern Hangul alone has 19 initials × 21 medials × 28 finals (including no final)
= **11,172** syllables, and Korean text also uses thousands of Hanja. A **double-byte character set (DBCS)** keeps
standard ASCII as single bytes and encodes each non-ASCII character as a two-byte pair: a **lead byte** followed by a
**trail byte** [1][2].

| Byte role | Typical range | Purpose |
|---|---|---|
| Single-byte ASCII | `0x00–0x7F` | C0 controls (`0x00` NUL, `0x0A` LF), printable ASCII (`0x20–0x7E`, including `/`, `\`, `"`) |
| DBCS lead byte | `0x81–0xFE` (EUC: `0xA1–0xFE`) | High bit set (`>= 0x80`), telling the parser that another byte follows |
| DBCS trail byte | EUC: `0xA1–0xFE`; PC/Windows: may include `0x40–0x7E` | Selects the character within the lead byte's row |

Keeping `0x00–0x7F` single-byte preserves ASCII compatibility: C strings still end at `0x00`, newlines stay `0x0A`, and
plain English files remain valid text [3]. One crucial boundary separates Unix-style EUC encodings from PC/Windows DBCS
encodings:

- **EUC encodings** keep *both* lead and trail bytes in `0xA1–0xFE` (high bit always 1), so a trail byte can never equal
  an ASCII delimiter such as `/` or `\` [3][4].
- **PC/Windows DBCS encodings** (CP949, Johab, Shift-JIS, Big5) reuse parts of `0x40–0x7E` as trail bytes to pack more
  characters into two bytes [1][5]. A naive byte scanner that does not track lead/trail state can mistake a trail byte
  for an ASCII letter, quote or backslash.

---

## 2. KS X 1001 and EUC-KR: the 94 x 94 grid

South Korea's national coded character set **KS X 1001** (originally **KS C 5601-1987**, renamed KS X 1001 in 1997) is
organised as an ISO 2022 **94 × 94 grid**: 94 rows numbered 1–94, each with 94 cells numbered 1–94 (8,836 slots in
total) [6][7].

In 7-bit ISO 2022 form (GL, used in ISO-2022-KR mail [8] and X11 `KSC5601.1987-0` font indices), row *r* and cell *c*
are encoded as `(0x20 + r, 0x20 + c)` in `0x21–0x7E`. **EUC-KR** places the same grid in the upper half (GR) by adding
`0x80` to each byte, giving `(0xA0 + r, 0xA0 + c)` in `0xA1–0xFE × 0xA1–0xFE` [4][6].

Measured across Python 3.12's `euc_kr` codec (8,225 assigned two-byte codes across 89 populated rows; the 1987 edition
had 8,224 before `€` and `®` were added in row 2 and one slot adjusted) [7][9]:

| Rows (1–94) | EUC-KR lead | GL lead | Count | Contents |
|---|---|---|---:|---|
| 1–3 | `0xA1–0xA3` | `0x21–0x23` | 259 | Punctuation, math/arrows, full-width ASCII (`！`..`￣`), `€` `®` (row 2) |
| 4 | `0xA4` | `0x24` | 93 | Compatibility Hangul jamo: 51 modern (`U+3131..U+3163`), Hangul Filler (`0xA4D4`, `U+3164`), 41 Old Hangul |
| 5 | `0xA5` | `0x25` | 68 | Roman numerals, Greek uppercase and lowercase |
| 6 | `0xA6` | `0x26` | 68 | Box-drawing lines |
| 7 | `0xA7` | `0x27` | 79 | Metric and unit symbols |
| 8–9 | `0xA8–0xA9` | `0x28–0x29` | 185 | Extended Latin, circled/parenthesised letters and numerals, fractions |
| 10 | `0xAA` | `0x2A` | 83 | Japanese Hiragana |
| 11 | `0xAB` | `0x2B` | 86 | Japanese Katakana |
| 12 | `0xAC` | `0x2C` | 66 | Cyrillic uppercase and lowercase |
| 13–15 | `0xAD–0xAF` | `0x2D–0x2F` | 0 | Unassigned (often used for vendor/user-defined characters) |
| **16–40** | **`0xB0–0xC8`** | **`0x30–0x48`** | **2,350** | **Precomposed Hangul syllables** (25 full rows × 94 cells: `가` `0xB0A1` .. `힝` `0xC8FE`) |
| 41 | `0xC9` | `0x49` | 0 | Unassigned (user-defined area) |
| **42–93** | **`0xCA–0xFD`** | **`0x4A–0x7D`** | **4,888** | **Hanja** (52 full rows × 94 cells, ordered by Korean reading `가`..`힐`) |
| 94 | `0xFE` | `0x7E` | 0 | Unassigned (user-defined area) |

**The four-character (8-byte) filler sequence.** Because only 2,350 modern Hangul syllables received two-byte grid
slots, KS X 1001 defined a fallback composition sequence using the **Hangul Filler** (`0xA4D4`, `U+3164`) followed by
three two-byte jamo codes from row 4 (initial + medial + final, using `0xA4D4` again when there is no final) — four
two-byte codes = **8 bytes** per syllable [6][10]. For example, Python's `euc_kr` codec encodes `쀍` (`ㅃ` + `ㅞ` + `ㄺ`)
as `a4 d4 a4 b3 a4 ce a4 aa` [10]. Few terminal emulators or fonts ever rendered this 8-byte sequence as a single
composed cell, which left the other 8,822 syllables unusable in practice under pure EUC-KR.

---

## 3. CP949 (UHC): adding the other 8,822 syllables

Microsoft's **CP949** (also called **Unified Hangul Code / UHC** or extended Wansung, Windows code page 949) kept every
existing EUC-KR two-byte code at its exact byte values and placed the missing **8,822** modern Hangul syllables into
unused lead/trail combinations [5][11]. Measured with Python's `cp949` codec:

| Region | Lead bytes | Trail bytes | Hangul syllables |
|---|---|---|---:|
| Extension block A | `0x81–0xA0` (32 leads) | `0x41–0x5A`, `0x61–0x7A`, `0x81–0xFE` (178 trails/lead) | 5,696 |
| Extension block B | `0xA1–0xC6` (up to `0xC652`) | `0x41–0x5A`, `0x61–0x7A`, `0x81–0xA0` (84 trails/lead) | 3,126 |
| EUC-KR core (unchanged) | `0xB0–0xC8` | `0xA1–0xFE` (94 trails/lead) | 2,350 |
| **Total** | | | **11,172** |

This extension preserved backward compatibility with EUC-KR files, at three costs:

1. **No longer a 94 × 94 grid.** Row width jumps between 178 slots (`0x81–0xA0`), 84 + 94 slots (`0xA1–0xC6`), and 94
   slots (`0xC7–0xFE`).
2. **ASCII trail-byte overlap.** Trail bytes cover `A–Z` (`0x41–0x5A`) and `a–z` (`0x61–0x7A`), breaking ISO 2022's
   guarantee that multi-byte sequences never contain bytes below `0x80` [3][5].
3. **Broken sort order.** Syllables outside KS X 1001 sit before `0xB0A1` and in the low trail bytes of `0xB0–0xC6`,
   interleaved with the 2,350 core syllables rather than sorted as one contiguous `가`..`힣` sequence [5].

---

## 4. Johab (CP1361): a 16-bit bit field, not a grid

**Johab** (조합형; standardised in **KS C 5601-1992 Annex 3** and assigned **Windows code page 1361**, based on Sambo /
KSSM commercial Johab) does not look up syllables in a row-and-column table [11][12]. Instead, it packs the syllable's
three jamo directly into one 16-bit word (`1 + 5 + 5 + 5` bits):

```
bit  15 | 14 13 12 11 10 | 9 8 7 6 5  | 4 3 2 1 0
      1 |  initial (5)   | medial (5) | final (5)
```

| Field | Bits | Fill / empty value | Assigned jamo values | Unused gaps |
|---|---|---|---|---|
| Flag | 15 | — | `1` (marks a two-byte Hangul word; lead byte `0x84–0xD3`) | — |
| Initial (초성) | 14–10 | `1` (fill / none) | `2..20` (`ㄱ ㄲ ㄴ ㄷ ㄸ ㄹ ㅁ ㅂ ㅃ ㅅ ㅆ ㅇ ㅈ ㅉ ㅊ ㅋ ㅌ ㅍ ㅎ`) | `0`, `21..31` |
| Medial (중성) | 9–5 | `2` (fill / none) | `3..7` (`ㅏ ㅐ ㅑ ㅒ ㅓ`), `10..15` (`ㅔ ㅕ ㅖ ㅗ ㅘ ㅙ`), `18..23` (`ㅚ ㅛ ㅜ ㅝ ㅞ ㅟ`), `26..29` (`ㅠ ㅡ ㅢ ㅣ`) | `0, 1, 8, 9, 16, 17, 24, 25, 30, 31` |
| Final (종성) | 4–0 | `1` (no final) | `2..17` (`ㄱ..ㅁ`), `19..29` (`ㅂ..ㅎ`) | `0, 18, 30, 31` |

The gaps in the medial and final fields are deliberate: they keep the trail byte out of C0 control codes (`0x00–0x1F`),
space (`0x20`), `0x7F`, and problematic ASCII punctuation, leaving trail bytes in `0x31–0x7E` and `0x81–0xFE` [1][12].
For example, `한` (`ㅎ` = 20, `ㅏ` = 3, `ㄴ` = 5) packs into `1 10100 00011 00101` = `0xD065` (`가` is `0x8861`, `힣` is
`0xD3BD`). Every one of the 11,172 modern syllables gets a unique code in strict `가`..`힣` order (the same order as
Unicode `U+AC00..U+D7A3`, though field gaps prevent a single fixed offset) [12].

**Why Johab fonts are jamo sets.** Because a Johab code already carries `(initial, medial, final)`, a renderer does not
need 2,350 or 11,172 precomposed bitmaps. It extracts the three 5-bit fields, picks one positional shape ("set" / 벌)
for each jamo based on its neighbours (for instance, 8 initial sets × 4 medial sets × 4 final sets = 360 pieces, ~11.5
KB at 16×16 1 bpp), and overlays the three pieces into one cell. See [Johab and jamo sets](jamo-sets.md) for the full
conversion formulas, set systems, and SVF `JSET` blocks.

---

## 5. How old fonts store glyphs

Legacy Korean font files rarely carry a Unicode `cmap` table. Instead, they mirror the encoding of the system that read
them, in two main layouts:

1. **Grid- or code-ordered precomposed tables (KS X 1001 / DBCS order).**
   A flat binary file stores fixed-size bitmaps sequentially across either the whole 94 × 94 grid (starting at row
   `0xA1`, cell `0xA1`, 94 cells per row) or a dense 2,350-syllable block (`0xB0A1`..`0xC8FE`). That is why
   `tools/rawcarve.py bdf` takes `--grid 0xA1,0xA1,94` or `--dense` to label raw bitmaps with Unicode code points without
   an external map ([extraction tools](tools/extraction.md#toolsrawcarvepy)).
2. **Positional jamo-piece tables.**
   Raw DOS fonts, ROMs and Hangul drivers store a few hundred jamo pieces in fixed set order (such as 8×4×4, 6×2×1, or a
   machine-specific ROM rule) and compose syllables at draw time — even on systems whose text files used EUC-KR
   (converting EUC-KR to Johab before drawing).

| Source family | On-disk glyph layout | Tools and recipe |
|---|---|---|
| OS/2 System DBCS (`$korZN16.FNT`, `$korZN24.FNT`) | Compressed 94 × 94 KS X 1001 grid (`0xA1–0xFD`) | [`os2dbcs.py`](tools/extraction.md#toolsos2dbcspy) + `rawcarve.py bdf --grid 0xA1,0xA1,94` ([OS/2 recipe](recipes/os2.md)) |
| KS X 1001 raw dumps, HWP 3.0 `HAN*.FNT`, MAME arcade sprites | Dense 2,350 syllables (`0xB0A1–0xC8FE`) or 94 × 94 grid | [`hwpfont.py`](tools/legacy-readers.md#toolshwpfontpy) / `rawcarve.py bdf --dense` ([DOS fonts](recipes/dos-fonts.md#ks-x-1001-raw-dumps), [MAME ROMs](recipes/rom-mame.md)) |
| Windows 3.1 / 95 `.TBM`, `HFONT.SYS` | Inverted KS X 1001 Hangul/symbol/Hanja blocks | [`tbmfont.py`](tools/extraction.md#toolstbmfontpy) + `rawcarve.py bdf --invert` ([Windows recipe](recipes/windows.md)) |
| DOS raw jamo fonts (`HANGUL.FNT`), IBM HBIOS V3.0 | 8×4×4 pieces (11,520 B at 16 px; HBIOS 24 px puts 360 pieces before 2,350 syllables) | [`jamoset.py --layout 844`](tools/jamo-builders.md#toolsjamosetpy), [`johab844.py`](tools/face-builders.md#toolsjohab844py) ([DOS & HBIOS recipe](recipes/dos-fonts.md)) |
| Korean VGA BIOS ROMs, MSX ROMs, SPC-1500 ROMs | Hardware jamo-piece tables or port-banked precomposed ROMs | [`binscan.py`](tools/extraction.md#toolsbinscanpy), [`rawcarve.py compose`](tools/extraction.md#toolsrawcarvepy) ([86Box](recipes/rom-86box.md), [MSX](recipes/rom-msx.md), [MAME](recipes/rom-mame.md)) |
| X11 Korean BDF/PCF (`KSC5601.1987-0`, `johab844-1`) | BDF `ENCODING` holds GL `0x2121–0x7E7E` or piece slot `0–359` / `0–528` | [`bdfface.py`](tools/face-builders.md#toolsbdffacepy), `jamoset.py --layout hanterm-*` ([X Window recipe](recipes/x-window.md)) |

---

## 6. East Asian DBCS comparison

Korean DBCS encodings sit alongside three sibling East Asian encodings with similar ASCII-compatibility trade-offs
[1][13][14][15]:

| Encoding | Script / standard | Lead byte(s) | Trail byte(s) | 94 × 94 grid? | ASCII trail overlap? |
|---|---|---|---|---|---|
| **EUC-KR** | Korean (KS X 1001) | `0xA1–0xFE` | `0xA1–0xFE` | Yes | No |
| **CP949 (UHC)** | Korean (KS X 1001 + 8,822) | `0x81–0xFE` | `0x41–0x5A`, `0x61–0x7A`, `0x81–0xFE` | No (extended) | Yes (`A–Z`, `a–z`) |
| **Johab (CP1361)** | Korean (KS C 5601-1992 Annex 3) | `0x84–0xD3` (Hangul); `0xD8–0xFE` (other) | `0x31–0x7E`, `0x81–0xFE` (Hangul) | No (bit field) | Yes (`1–~`) |
| **Shift-JIS** | Japanese (JIS X 0208) | `0x81–0x9F`, `0xE0–0xEF` | `0x40–0x7E`, `0x80–0xFC` (odd/even split) | Transformed 94 × 94 | Yes (incl. `0x5C` `\`) |
| **Big5** | Traditional Chinese | `0x81–0xFE` (standard `0xA1–0xF9`) | `0x40–0x7E`, `0xA1–0xFE` | No (157/row) | Yes (incl. `0x5C` `\`) |
| **GB 2312 (EUC-CN)** | Simplified Chinese | `0xA1–0xF7` (grid `0xA1–0xFE`) | `0xA1–0xFE` | Yes | No (superset GBK does) |

---

## 7. History: Hangul before the standards (8-bit era to IBM PC)

Before KS C 5601-1987 and the 1992 Johab annex settled PC encodings, every home computer, expansion card and word
processor solved Hangul output on its own. This section is historical context for why the legacy fonts converted by this
repository look the way they do; details that could not be verified from primary technical documentation are marked
*unverified*.

### 7.1 Cheonggyecheon Hangul ("청계천 한글") and Apple II clones

In the early 1980s, Apple II imports and domestic clones (such as TriGem's **TriGem 20** in 1981–1982 and boards built
in Seoul's Sewoon Sangga and Cheonggyecheon electronics market) shipped with English-only character ROMs [16][17].
Engineers and small shops in Cheonggyecheon produced add-ons collectively remembered as **Cheonggyecheon Hangul
(청계천 한글)**. Two kinds are told apart here, and the fonts shown below belong to the first only: they are Apple II
Hangul *software* fonts of the 1980s, not the ROMs of the Cheonggyecheon clone boards.

- **Software HGR drivers and n-byte input.** Early Apple II Hangul utilities loaded jamo bitmaps into RAM and drew
  syllables onto the Apple II's Hi-Res Graphics (`HGR`) screen, activated from BASIC via `CALL` entry points, with
  variable-length n-byte jamo sequences delimited by shift codes [16][18]. One of them, **CALL-3327** (a Microsoftware
  listing of June 1986), is no longer a rumour: its original disk image and a restored source are public in
  [iolo/call3327](https://github.com/iolo/call3327) [35], and the composition rules of its font are in
  [iolo/call3327-fonts](https://github.com/iolo/call3327-fonts) [36]. Its font is only 128 pieces of 7×8 pixels (8 bytes
  each, 7 pixels a byte, bit 0 leftmost): the first 0x01–0x19 are extended vowels and compound finals, 0x20–0x5D ASCII,
  0x5E–0x70 the 19 initials and 0x71–0x7E the 14 basic vowels. A syllable is put together from these pieces in a 14×16
  cell (7×16 for the horizontal vowels), so all 11,172 syllables can be reached. The font sits at `$8FF`–`$CFE` of the
  loaded program (byte 0x718B of the disk image); the same font is also inside the disk `kor-luck.dsk` of
  [iolo/a2han](https://github.com/iolo/a2han) [37].
- **Hangul programs with 16×16 jamo-piece fonts.** Other Apple II programs carried a 6×2×1 piece font of 184 pieces of
  16×16 (32 bytes each: 2 byte columns × 16 rows, 8 pixels a byte): one blank piece, 2 medial sets (21 pieces without
  and 21 with a final), 6 initial sets of 19 (3 × without/with a final, chosen by the kind of vowel: vertical,
  horizontal, compound) and 27 finals. A syllable is the OR of an initial, a medial and a final piece. The files named
  after the programs (HGKEY, HLINK, JOONG, MR128, ROMAX, SCRN9, WCOMM, WOORI) were decoded here from iolo's public
  dumps [38]; iolo's `han_*.fnt` are the same pieces with every byte bit-reversed and re-ordered into Unicode's jamo
  order (183 of 183 non-blank pieces are equal for HGKEY, HLINK, JOONG, MR128, ROMAX, SCRN9 and WOORI; WCOMM differs in
  two). Older notes that call `han_woori.fnt` and its kin card ROMs are corrected: these are fonts of Apple II programs.
- **Hardware Hangul ROM cards and 7-bit Hangul.** Slot expansion cards carried Hangul font ROM chips to speed up display
  and free main RAM [16][17]. Because early 8-bit software stripped or reserved bit 7, some cards encoded Hangul inside
  the 7-bit ASCII range (using upper/lower letter pairs, known as "7-bit Hangul" or Cheonggyecheon 7-bit cards), which
  was cheap and compatible with 7-bit software but capped the syllable repertoire (~1,300 syllables in some cards) and
  collided with English text (famously rendering `dBASE` as broken Hangul) [17][18]. Exact ROM pinouts, card-by-card
  piece tables, which clone boards shipped which ROM, and complete syllable counts are *unverified* here; no ROM dump of
  such a card has been found.

![CALL-3327's 128 pieces of 7×8 pixels, the font composed in a 14×16 cell, x2](images/encodings/a2-call3327.png)

*CALL-3327 (Microsoftware, June 1986): the 128 pieces of 7×8 pixels of the restored font, from [iolo/call3327](https://github.com/iolo/call3327) [35]; syllables are composed from them in a 14×16 cell.*

![The 16×16 font of the Apple II Hangul program HLINK: 184 pieces of the 6×2×1 jamo set](images/encodings/a2-hlink-16x16.png)

*The 16×16 font of the Apple II Hangul program HLINK: a 6×2×1 jamo set of 184 pieces, decoded from iolo's dumps [38].*

![The piece sheet of the same font: medials in 2 sets, initials in 6 sets of 19, finals 27](images/encodings/a2-hlink-pieces.png)

*Its piece sheet: the medials in 2 sets, the initials in 6 sets of 19 and the 27 finals.*

### 7.2 Samsung SPC-1000 and SPC-1500

- **Samsung SPC-1000 (1983):** Samsung's first home computer (Z80A 4 MHz, Sharp MZ-inspired, 64 KB RAM, 32 KB Hu-BASIC
  ROM, built-in cassette deck) used a Motorola **MC6847** / AMI S68047 video display generator with 6 KB VRAM (32×16 text
  mode and 256×192 monochrome graphics) [19]. MAME's `spc1000.cpp` reads the character generator from video RAM
  (`m_p_videoram[0x1000 + (ch & 0x7f) * 16 + line]`), so the character table lives in the BIOS image (`spcall.rom`,
  sha256 `f6867816cf56ab0536687bc7922d0411ba6302cf49f4a64c4f957ee3c99a46d7`) and is copied to VRAM; the table is 8×12 cells from file offset 0x5000 (ASCII 0x20 at
  0x524C, `A` at 0x53E8) [39]. Among the cells are **Hangul pictographs**: a few jamo-like line fragments, the
  calendar and time words 일 월 화 수 목 금 토 and 년 시 분 초 개 대 인 도 원, and the Chinese weekday characters 日月火水木金土.
  They are whole-word cells, not a Hangul font: no jamo set and no syllable table. Which BIOS routine copies them to
  VRAM, which character code the BIOS or BASIC gives each cell (the 7-bit `ch & 0x7f` cannot reach the pictographs above
  0x5690 without a bank or attribute that was not traced) and the real keyboard labels are *unverified*. Whether any
  factory Hangul ROM or cartridge existed for the SPC-1000 is also *unverified* [19].
- **Samsung SPC-1500 (1987):** An unrelated Sharp X1-inspired Z80A machine (96 KB SR-BASIC ROM, 640×200 8-colour
  graphics) that added a dedicated Samsung Hangul display chip (`SSE-1500V`) and four 8 KB inverted font ROMs
  (`ss150fnt.bin` for 8×8/8×16 ASCII and `ss151fnt.bin`–`ss153fnt.bin` for initial, medial and final pieces) [20][21].
  Verified directly from MAME's `spc1500.cpp` (the four `ROM_LOAD` lines and `crtc_update_row`): hardware CRTC output
  splits Samsung's Johab code into `(h1, h2, h3)`, selects from **6 initial, 2 medial and 2 final sets** (210 active
  16×16 pieces stored in 8-pixel strips), and composes by bitwise AND (ink = 0 bits). The four ROMs are loaded one after
  another as a 32 KB region; `ss150fnt` holds the English 8×8 (at 0) and 8×16 (at 0x1000) fonts. Their SHA-256:
  `ss150fnt.bin` `ff02f30759e9d659f6401bf33b30cef60999b5f0ec494a9d00704c86ebc755ba`, `ss151fnt.bin` `61da3df619a733a085d6e4935fd78934b06e0efc1674433ef9c4feae88665888`, `ss152fnt.bin` `a4382b11315f7a5b43ac1cb234bcf19a79a5126d44534fc7dc3b069d6e709f15`, `ss153fnt.bin`
  `04eb63e4f6eff0ac0447b3bcda77c6d1e7e2b2fa1d199d43e3636aae9213ef5d`. See the exact extraction recipe
  and its commands in [Samsung SPC-1500](recipes/rom-mame.md#samsung-spc-1500-a-jamo-set-in-four-inverted-roms-exact).

![Hangul text drawn from the SPC-1500's font ROMs: 삼성 SPC-1500 한글, 대한민국 가나다라마바사, x3](images/encodings/spc1500-text.png)

*Samsung SPC-1500 Hangul sample, drawn from the jamo-set face built from the four font ROMs (210 pieces, 16×16, composed by the machine's own rule). The ASCII is the SPC-1500's own 8×16 English font; the rendering is ours (the real display had a CRT scan, no scaling).*

![Pieces of the SPC-1500 Hangul ROMs as 16×16 cells with ROM offsets and slot numbers](images/encodings/spc1500-pieces.png)

*Pieces of the SPC-1500 Hangul ROMs, drawn as 16×16 cells with the ROM offset rule and slot numbers: initial pieces (three of the six sets), medial set 0, final sets 0 and 1. A syllable is the AND of one piece of each kind. Which medial slot is which vowel was read from the picture, not from the driver (*unverified*).*

![The SPC-1000 BIOS character table's Hangul pictograph cells, 8×12, x3](images/encodings/spc1000-cells.png)

*The Hangul pictograph cells in the SPC-1000's character table (BIOS `spcall.rom`, 8×12 cells): jamo-like line fragments, then the words 일 월 화 수 목 금 토 and 년 월 일 시 분 초 개 대 인 도 원, and the Chinese weekday and time characters. Numbers are file offsets in hex.*

### 7.3 Korean MSX machines (Daewoo IQ/CPC, Goldstar FC, Samsung SPC-800)

Korean electronics makers adopted the MSX standard widely in 1984–1988, adding internal Hangul BIOS/SUB-ROMs so
MSX-BASIC and educational software ran in Korean without external cartridges [22][23]:

- **MSX1 — Daewoo IQ-1000 (`DPC-100`/`180`/`200`), Goldstar `FC-80U`, Samsung `SPC-800`:** Daewoo's DPC series and
  Goldstar's `FC-80U` share an MSX1 BIOS character table (`0x1B49` in `dpc-200_basic-bios1.rom`) holding 8×8 jamo cells,
  paired with a separate Hangul BASIC driver ROM (`dpc-200_hangul.rom`, `fc-80u_hangul.rom`) that composes each syllable
  across 2 text rows × 1–2 columns [22]. Samsung's **SPC-800** (1984) was Samsung's only MSX1 machine [24]. Its two
  dumps are marked `BAD_DUMP` ("need verification") in MAME's `msx1.cpp` [40], and they split the work as follows.
  `spc800han.rom` (16 KB, sha256 `a945daf925a52fee0cca2198887778d3dcb983e1a8ff4b30efd29b80248e92dd`, loaded into the `hangul` region at slot 0-2 page 1) is **Hangul BASIC
  code, not a font**: it starts with the MSX ROM header `AB` and Z80 code, carries the strings "HANOFF", "version 2.0"
  and "Copyright 1984 by Qnix", and its upper 8 KB is the single byte 0x5E. `spc800bios.rom` (32 KB, sha256
  `cda1e25c0859d33441f2c39485e98d31d13c0e82b7761213512c554e32fcaaab`), however, **does hold an 8×8 character table** (256 cells from file offset 0x1B47, `A` at 0x41), and
  its codes 0x86–0xFE (about 121 cells) are Hangul pieces: plain consonant-like shapes in 0x86–0x9F, then
  consonant-plus-vowel shapes and many stacked three-row pieces. How these pieces combine into syllables (two cells side
  by side, a three-row stacking, or something drawn by Hangul BASIC), what `HANOFF` switches and the real code mapping
  beyond ASCII are *unresolved* (it would take the Z80 code to be read), so no text sample is drawn. Whether the table is
  the same family as Daewoo's (its offset differs by two bytes from `0x1B49`) was not compared byte by byte (*unverified*).
- **MSX2 — Daewoo IQ-2000 (`CPC-300`/`300E`/`330K`) and `CPC-400`/`400S`:** The upper 16 KB of the MSX2 SUB-ROM holds a
  16×16 **6/2/2 jamo-piece font** that draws all 11,172 modern syllables cleanly. The `CPC-400`/`400S` also added a 256
  KB precomposed font ROM (`cpc-400s_hangulfont.rom`) accessed through I/O ports `D8h`/`D9h`, holding 2,591 Hangul
  syllables plus Hanja. See [Korean MSX fonts (MSX2 and MSX1)](recipes/rom-msx.md#korean-msx-fonts-msx2-and-msx1) for
  SHA1-verified ROM details and conversion recipes.

![The SPC-800 BIOS 8×8 character table, codes 0x80-0xFF, 16 to a row](images/encodings/spc800-bios-8x8.png)

*SPC-800 (MSX1) BIOS: the 8×8 character table at file offset 0x1B47, codes 0x80–0xFF, 16 a row: card suits, then Hangul pieces (single jamo and stacked consonant-and-vowel shapes) of an 8×8-cell Hangul text display. How the pieces compose is unresolved.*

For comparison, the face the [MSX recipe](recipes/rom-msx.md#korean-msx-fonts-msx2-and-msx1) builds from a Daewoo MSX1 BIOS, whose 8×8 jamo cells are laid out by the 모아쓰기 rule:

![The Daewoo MSX1 font: BIOS 8×8 jamo cells laid out by the 모아쓰기 rule, x2](images/recipes/msx/msx1.png)

### 7.4 7-bit, n-byte, and vendor Johab codes

Before 1987, three families of combination codes competed across mainframes, Unix hosts and PCs [1][12][18]:

- **KS C 5601-1974 / KS C 5601-1982 (7-bit n-byte Hangul):** Mapped 51 basic jamo into 7-bit code space and toggled
  between ASCII and Hangul with ISO 2022 shift controls **`SO` (`0x0E`)** and **`SI` (`0x0F`)** [1][8]. Syllables took a
  variable number of bytes (2–5 bytes plus shifts), which worked over 7-bit serial lines and early Korean Unix networks
  (SDN) but complicated cursor movement and fixed-width databases.
- **2-byte and 3-byte combination codes:** To give every syllable a fixed width without shift codes, PC vendors moved to
  2-byte (16-bit) packed Johab codes — and in some specialised tools, 3-byte (one byte each for initial, medial, final)
  internal representations [1][18].
- **Incompatible vendor 2-byte Johab variants:** In the mid-1980s, **Sambo (TriGem)**, **Samsung**, **Goldstar** and
  third-party drivers such as Hangul Dokkaebi each chose different bit assignments or jamo indices inside the 16-bit
  word [12][18]. Files moved between a Samsung PC and a TriGem PC appeared garbled. Sambo's layout (KSSM / commercial
  Johab) eventually became the de facto PC standard and entered KS C 5601-1992 Annex 3 (exact bit-mapping tables for the
  earlier Samsung and Goldstar 2-byte variants are *unverified* here).

### 7.5 IBM PC Hangul cards, Hercules TSRs, and Wansung vs Johab

On 16-bit IBM PC XT/AT compatibles in Korea, the monochrome **Hercules Graphics Card (HGC, 720×348)** dominated over
expensive colour adapters. Because HGC had no Hangul character generator, users initially bought hardware **Hangul
cards** — either Johab boards such as TriGem's **CHP card** or KS administrative-network Wansung cards from Samsung,
Goldstar, Hyundai and dozens of smaller makers [17][25].

#### Korean Hercules cards and their character ROMs

The IBM Monochrome Display Adapter (MDA) draws text from a fixed character ROM: 80 × 25 cells of 9 × 14 pixels (720 × 350)
and 256 glyphs of code page 437, driven by a 6845 CRT controller at an 18.432 kHz line rate [41]. The Hercules Graphics Card
keeps that text mode and adds a 720 × 348 graphics mode in which software can draw anything [42]. A Korean **Hangul card**
was a Hercules-class card with a Hangul (and often Hanja) **character ROM** added: a store of finished glyphs that the card
puts on the text screen, instead of the CPU drawing them [43]. In outline, the program writes a two-byte code into two
neighbouring text cells, and the card draws the left half of a 16 × 16 glyph in the first cell and the right half in the
second, from its font ROM; whether this is exactly what a given card did is known only where its ROMs were read (below).

What the sources say about the market:

- **Software graphic Hangul** (TSRs and programs drawing in graphics mode, such as NKP below) needed no extra hardware but
  ran at about 15 % of a card's speed by one account [43]; that is why cards sold.
- **7-bit 완성형 cards** carried a 완성형 font addressed by 7-bit codes, so English business software ran unchanged; their
  main drawback was a repertoire of only about 1,350 syllables [44]. Whether these are the cards §7.1 calls Cheonggyecheon
  7-bit cards is *unverified*.
- **Sambo's cards** ("한글 모노 카드", "모노 한글 Enhancement 카드") were 조합형 (Johab) cards,
  built into Sambo's machines and sold separately; the Hanja ROM came with 3,640 or 4,888 Hanja, and the "삼보 트라이젬
  한글" code with 125 graphic characters [44]. A 조합형 card stores no syllables: it ORs an initial-and-vowel cell and a final,
  both addressed by the bit fields of the Johab code.
- **KS 완성형 cards** for the government administrative computer network (행정전산망) held the 2,350 syllables and 4,888
  Hanja of KS C 5601 [44].
- By the late 1980s more than twenty makers sold Hangul cards, Sambo's among them under the name "엘리트보드" [43]
  (Economy21's article was not re-read for this page: its site certificate had expired; the figures follow the
  summary in the [Sambo ELITE recipe](recipes/sambo-elite.md#trigem-sambo-elite-hangul-display-card)).
- **Font cards behind a TSR.** Some products were a font card plus a software BIOS: the OMNI BLACKBOX Plus (Daou Tech, 1992)
  kept every glyph in the ROM of its card and drew through the VGA or Hercules adapter already in the machine, its
  `BBPVGA` and `BBPHER` drivers reading the glyphs from the card; an etnews column names 옴니테크's 「블랙박스」 among the
  popular Hangul cards of the early 1990s beside 마이한글, 한메한글 and 태백한글 [45] (see the [OMNI BLACKBOX recipe](recipes/omni-blackbox.md); the Eugene, Hyundai, Daewoo and Samsung drivers, which are software Hangul BIOS programs rather than font cards, are in [DOS Hangul BIOS drivers](recipes/hangul-drivers.md#hangul-drivers-summary)).

**A worked example: the TriGem "ELITE" card.** The owner's board (REV D, "SSE-7" on the solder side) is an 8-bit ISA card.
*Seen on the board:* a UM6845 CRT controller; four TriGem gate arrays TA2001–TA2004; a 16.257 MHz crystal; 64 KB of video
DRAM (two 64K × 4 chips); a 40-pin mask ROM labelled TA4001 (4 Mbit, 512 KB if the part number reads as usual; **not
dumped**); seven EPROMs labelled "ELITE" U18, U19 and U21–U25. *Inferred, not verified:* 16.257 MHz is the MDA/Hercules dot
clock and, with the 6845 and 64 KB of video memory, marks a monochrome Hercules-class card with a Hangul character
generator; "ELITE" matches the name "삼보컴퓨터(엘리트보드)" in a 2000 history of Hangul cards, and the 125 graphic glyphs
and 4,888 Hanja in the EPROMs match the 1989 description of Sambo's code, but the card's model name is not printed on
it. *Read from the EPROM dumps:* U18 and U19 hold a 조합형 font of initial-and-vowel cells and finals addressed by the
Johab code's own bits, with the Hangul-mode English font and a 14-row code page 437 font; U21–U25 hold the KS C 5601
symbols and all 4,888 Hanja addressed by their Johab codes. *Not known:* how the TA200x ASICs latch the code pair, what
the TA4001 holds (perhaps a second Hanja set or a 완성형 font), and what the JM1 jumper (marked S / W / J) selects. The
full ROM map and conversion commands are in the recipe (see the [Sambo ELITE recipe](recipes/sambo-elite.md#trigem-sambo-elite-hangul-display-card)).

By 1988–1989, memory-resident software drivers (**TSRs**) drawing jamo pieces directly into HGC graphics memory replaced
most hardware cards:

- **NKP (`NKP.COM`, 1989):** A Hercules Hangul TSR using Sambo (TriGem) Johab with 8 initial, 2 medial and 1 final
  row-cropped piece sets — see [NKP: a Hercules Hangul TSR](recipes/programs-and-drivers.md#nkp-a-hercules-hangul-tsr-with-cropped-pieces).
- **Hangul Dokkaebi (한글도깨비, 1988):** Choi Cheol-yong's software Hangul BIOS (later also sold as a ROM card) using
  8×4×4 raw piece fonts — see [Dokkaebi: the font inside the driver](recipes/programs-and-drivers.md#dokkaebi-the-font-inside-the-driver).
- **VGA BIOS font ROMs:** Later Korean VGA cards (Trigem, Kasan, ATI) moved 8×4×4 jamo tables onto the VGA BIOS ROM —
  see [Korean VGA font ROMs (86Box)](recipes/rom-86box.md).

Because vendor Johab codes were incompatible across manufacturers while government administrative-network workstations
needed a single interchange repertoire including Hanja, the 1987 revision of **KS C 5601** standardised the 2,350-syllable
precomposed (완성형) table [26]. That triggered the **Wansung vs Johab** dispute: word processors (such as early
Hangul / 아래아한글 and Bosuk-geul) and users needed all 11,172 syllables, leading to the 1992 Annex 3 Johab standard,
Microsoft's CP949 extension in Windows 95, and finally Unicode's 11,172-syllable `U+AC00..U+D7A3` block [12][26]. See
[Why the precomposed set stayed](jamo-sets/character-set.md#14-why-the-precomposed-set-stayed-background) for the
standardisation timeline.

---

## 8. Beyond the PC: Classic Mac, X Window / Unix and OS/2

### 8.1 Classic Mac OS: HangulTalk, WorldScript and MacKorean

Apple supported Korean on classic Macintosh systems through **HangulTalk** (starting with HangulTalk 1.0 on System 4.1
in 1988) and, from System 7.1 (1992), through the **Script Manager** and **WorldScript II** architecture for double-byte
scripts [27][28]. Users running English or other localized System 7 / Mac OS 8 installations could add Korean support
with the **Korean Language Kit (KLK)** [27].

- **Encoding (MacKorean):** Classic Mac Korean (`kTextEncodingMacKorean`, Windows code page 10003) is based on EUC-KR /
  KS X 1001 (`0xA1–0xFE × 0xA1–0xFE`) with Apple vendor extensions in single-byte `0x80–0xA0` and additional double-byte
  slots for symbols and compatibility glyphs, catalogued in the Unicode Consortium's `MAPPINGS/VENDORS/APPLE/KOREAN.TXT`
  [29]. Apple began moving away from WorldScript/MacKorean toward Unicode with ATSUI in Mac OS 8.5 (1998) and UTF-8 in
  Mac OS X [28].
- **Fonts (`fbit`, `NFNT`, `sfnt`) and input:** Early HangulTalk stored Hangul as jamo-piece **`fbit`** resources
  (`fdef` rule in 1.0; `HTBL` table in 7.1.x) paired with Latin `FONT`/`NFNT` bitmaps, before System 7.5.3–Mac OS 8.5
  switched to precomposed **`sfnt`** TrueType fonts with embedded `bloc`/`bdat` bitmap strikes. System and KLK input
  methods provided 2-beolsik and 3-beolsik keyboards with Hanja conversion. For measured font inventories and conversion
  commands, see [Classic Mac Korean bitmap fonts](recipes/classic-mac.md).

### 8.2 X Window and Unix

Korean support on Unix and Linux evolved through two distinct eras — byte-oriented EUC-KR / core X11 fonts, then
Unicode / UTF-8 with client-side FreeType rendering [30][31]:

- **Locales and C/GNU libraries:** Unix systems used the `ko_KR.EUC-KR` locale before migrating to `ko_KR.UTF-8`. Under
  GNU/Linux, **glibc** supplies locale definitions (`LC_CTYPE`, collation) and wide-character routines, **`iconv`**
  converts between EUC-KR, CP949, Johab and UTF-8, and **`gettext`** loads Korean UI message catalogues [32].
- **Core X11 i18n (`XFontSet` and XLFD):** Because an X11 Korean bitmap font contained no ASCII, Xlib's **`XFontSet`**
  (with **`XmbDrawString`** / `XwcDrawString`) automatically mapped a locale's character sets across several fonts
  selected by XLFD `CHARSET_REGISTRY` — pairing `iso8859-1` for ASCII with **`ksc5601.1987-0`** (KS X 1001 GL) or
  **`ksc5601.1992-3`** (Johab) for Korean [30].
- **`hanterm`:** Before XIM and UTF-8 terminals matured, **`hanterm`** was the standard Korean X11 terminal emulator. It
  included built-in Hangul input (ahead of widespread XIM support) and drove either KS C 5601 fonts or its own jamo-set
  bitmap fonts (`johab844-1` and `JOHAB-1` 10-6-6). For the X11 Korean font families (Daewoo, Baekmuk, Hanyang, KAIST,
  Mizi, hanterm) and conversion recipes, see [Korean fonts from X Window and Unix](recipes/x-window.md).
- **Input methods (XIM to IBus / Fcitx):** The X Input Method (**XIM**) protocol separated input engines from
  applications; **Ami** and later **Nabi** were the main Korean XIM servers [33]. Modern desktops moved to **IBus**
  (`ibus-hangul`) and **Fcitx** (`fcitx-hangul`), sharing **`libhangul`** for 2-beolsik/3-beolsik syllable composition
  and Hanja lookup [33].
- **Toolkits, Xft and `fontconfig`:** **GTK+ 1.x** rendered international text via `XFontSet` (`gdk_fontset_load`),
  whereas **GTK 2** moved to **Pango** for Unicode layout and shaping [31]. **Qt 2/3** bridged legacy locales with
  `QTextCodec` and `XFontSet` before adopting **Xft** and **fontconfig** [31]. In the modern **FreeType + Xft +
  fontconfig** stack, applications pass Unicode strings to a primary font and **`fontconfig`** automatically maps any
  missing Hangul or Hanja code points to fallback fonts according to language priority (`lang=ko` / `PANGO_LANGUAGE=ko`)
  [34].

### 8.3 OS/2 DBCS and Korean Unix workstations

- **OS/2 Korean (Warp 4):** IBM's OS/2 used CP949/EUC-KR DBCS code pages and shipped compressed KS X 1001 System DBCS
  bitmap fonts (`$korZN16.FNT`, `$korZN24.FNT`) laid out in 94 × 94 grid order — see
  [OS/2 Korean fonts (완성형)](recipes/os2.md).
- **Korean Unix workstations and terminals:** Commercial Unix workstations in Korea (Sun Hangul Solaris, HP-UX, IBM AIX)
  delivered `ko_KR.eucKR` locales, X11 `ksc5601.1987-0` bitmap and scalable fonts, and vendor XIM servers following the
  same ISO 2022 / EUC-KR model [1][30]. Earlier dedicated Korean serial terminals attached to university and
  administrative mainframes implemented KS C 5601 or 7-bit `SO`/`SI` Hangul composition in terminal firmware (exact
  firmware font layouts of specific terminal models are *unverified* here) [1][26].

---

## 9. References

[1] Ken Lunde, *CJKV Information Processing*, 2nd ed., O'Reilly Media, 2008 (SBCS/DBCS, KS C 5601-1982 n-byte, EUC-KR, Johab, Shift-JIS, Big5, GB 2312).  
[2] [Microsoft Learn: Double-Byte Character Sets (DBCS)](https://learn.microsoft.com/en-us/windows/win32/intl/double-byte-character-sets)  
[3] [The Open Group, XBD Chapter 6: Character Set](https://pubs.opengroup.org/onlinepubs/9699919799/basedefs/V1_chap06.html)  
[4] [Wikipedia: Extended Unix Code](https://en.wikipedia.org/wiki/Extended_Unix_Code) and [Wikipedia: EUC-KR](https://en.wikipedia.org/wiki/EUC-KR)  
[5] [Unicode Consortium: CP949 mapping table](https://www.unicode.org/Public/MAPPINGS/VENDORS/MICSFT/WINDOWS/CP949.TXT)  
[6] [Wikipedia: KS X 1001](https://en.wikipedia.org/wiki/KS_X_1001)  
[7] [Unicode Consortium: archived KS X 1001 mapping table](https://www.unicode.org/Public/MAPPINGS/OBSOLETE/EASTASIA/KSC/KSX1001.TXT)  
[8] [RFC 1557: Korean Character Encoding for Internet Messages (ISO-2022-KR)](https://www.rfc-editor.org/rfc/rfc1557.html)  
[9] [CPython 3.12: Korean codecs (`_codecs_kr.c`)](https://github.com/python/cpython/blob/3.12/Modules/cjkcodecs/_codecs_kr.c)  
[10] [Unicode Standard, Chapter 3.12: Conjoining Jamo Behavior](https://www.unicode.org/versions/Unicode16.0.0/core-spec/chapter-3/#G24646)  
[11] [Microsoft Learn: Code Page Identifiers (949, 1361, 10003)](https://learn.microsoft.com/en-us/windows/win32/intl/code-page-identifiers)  
[12] [Wikipedia (ko): 한글 상용 조합형 인코딩 (Commercial Johab)](https://ko.wikipedia.org/wiki/한글_상용_조합형_인코딩)  
[13] [Wikipedia: Shift JIS](https://en.wikipedia.org/wiki/Shift_JIS)  
[14] [Wikipedia: Big5](https://en.wikipedia.org/wiki/Big5)  
[15] [Wikipedia: GB 2312](https://en.wikipedia.org/wiki/GB_2312)  
[16] [Wikipedia (ko): 애플 II (Apple II clones and TriGem 20 in Korea)](https://ko.wikipedia.org/wiki/애플_II) and [Wikipedia (ko): 트라이젬 20](https://ko.wikipedia.org/wiki/트라이젬_20)  
[17] [ET News: Korean PC and Hangul card history (administrative mainframe & PC era)](https://www.etnews.com/201209110614)  
[18] [pat.im: Hangul representations in the 1980s (n-byte, 7-bit, vendor Johab)](https://pat.im/1150)  
[19] [Wikipedia (ko): 삼성 SPC-1000](https://ko.wikipedia.org/wiki/삼성_SPC-1000)  
[20] [Wikipedia (ko): 삼성 SPC-1500](https://ko.wikipedia.org/wiki/삼성_SPC-1500)  
[21] [MAME source: `src/mame/samsung/spc1500.cpp`](https://raw.githubusercontent.com/mamedev/mame/master/src/mame/samsung/spc1500.cpp)  
[22] [MSX Wiki: Daewoo CPC-300 / CPC-400S / DPC-200](https://www.msx.org/wiki/Category:Daewoo) and [Goldstar FC-80U](https://www.msx.org/wiki/Goldstar_FC-80U)  
[23] [openMSX: `src/MSXKanji.cc` (`hangul` font device)](https://raw.githubusercontent.com/openMSX/openMSX/master/src/MSXKanji.cc)  
[24] [MSX Wiki: Samsung SPC-800](https://www.msx.org/wiki/Samsung_SPC-800)  
[25] [Wikipedia (ko): 한글 도깨비](https://ko.wikipedia.org/wiki/한글_도깨비)  
[26] [National Institute of Korean Language (1990): Background of the KS C 5601 precomposed code](https://www.korean.go.kr/nkview/nklife/1990_2/21_9.html)  
[27] [Wikipedia: WorldScript](https://en.wikipedia.org/wiki/WorldScript) and [Apple Inside Macintosh: Text (Script Manager)](https://developer.apple.com/library/archive/documentation/mac/Text/Text-2.html)  
[28] [The Eclectic Light Company: History of text rendering on Mac (WorldScript to ATSUI)](https://eclecticlight.co/)  
[29] [Unicode Consortium: Apple MacKorean mapping (`MAPPINGS/VENDORS/APPLE/KOREAN.TXT`)](https://www.unicode.org/Public/MAPPINGS/VENDORS/APPLE/KOREAN.TXT)  
[30] [X.Org: Xlib C Language X Interface — Internationalization (`XFontSet`, `XmbDrawString`, XIM)](https://www.x.org/releases/current/doc/libX11/libX11/libX11.html) and [X Logical Font Description Conventions (XLFD)](https://www.x.org/releases/current/doc/xorg-docs/xlfd/xlfd.html)  
[31] [Pango documentation](https://docs.gtk.org/Pango/) and [Qt `QFont` documentation](https://doc.qt.io/)  
[32] [GNU C Library (`glibc`) Internationalization (`iconv`, `gettext`, locales)](https://www.gnu.org/software/libc/manual/html_node/Locales.html)  
[33] [`libhangul`](https://github.com/libhangul/libhangul) and [Nabi Hangul XIM](https://github.com/libhangul/nabi)  
[34] [fontconfig User Guide](https://fontconfig.pages.freedesktop.org/fontconfig/fontconfig-user.html) and [Korean orthography (`ko.orth`)](https://gitlab.freedesktop.org/fontconfig/fontconfig/-/blob/main/fc-lang/ko.orth)
[35] [iolo/call3327: CALL-3327 (Microsoftware, June 1986), restored disk image and source](https://github.com/iolo/call3327)  
[36] [iolo/call3327-fonts: composition rules and converters of the CALL-3327 font](https://github.com/iolo/call3327-fonts)  
[37] [iolo/a2han: Hangul I/O for Apple II VGA cards; disk `kor-luck.dsk` carries the CALL-3327 font](https://github.com/iolo/a2han)  
[38] iolo's public Apple II Hangul font dumps (`*_HAN.fnt` named after programs, and the bit-reversed `han_*.fnt`), as downloaded from his repositories (`samples/` of `iolo/fed`; the exact path is unverified). His README gives the originals' provenance only as "MCM and the Naver Apple II cafe" (cafe.naver.com/appleii); no licence is stated for the font data.  
[39] [MAME source: `src/mame/samsung/spc1000.cpp`](https://github.com/mamedev/mame/blob/master/src/mame/samsung/spc1000.cpp)  
[40] [MAME source: `src/mame/msx/msx1.cpp` (`ROM_START(spc800)`, "Samsung SPC-800 (MSX1, Korea)")](https://github.com/mamedev/mame/blob/master/src/mame/msx/msx1.cpp)  
[41] [Wikipedia: IBM Monochrome Display Adapter](https://en.wikipedia.org/wiki/IBM_Monochrome_Display_Adapter) (9 × 14 cells, 18.432 kHz, a 6845)  
[42] [Wikipedia: Hercules Graphics Card](https://en.wikipedia.org/wiki/Hercules_Graphics_Card) (720 × 348 graphics, MDA-compatible text)  
[43] Economy21, "[IT타임머신] 컴퓨터에서 한글을 쓰자니 고생이군", 2000-08-02 (the Hercules card as the root of Korean Hangul cards, the character ROM, "삼보컴퓨터(엘리트보드)", software Hangul at 15 % of a card's speed) [article](http://www.economy21.co.kr/news/articleView.html?idxno=1247)  
[44] 김충회, "국어 자료 처리를 위한 개인용 컴퓨터의 시스템 설치에 대하여", 국어생활 1989 봄 (삼보 한글 모노 카드, Hanja ROMs of 3,640 or 4,888, 125 graphic characters, 7-bit 완성형 cards with about 1,350 syllables, KS 완성형 2,350 + 4,888) [article](https://www.korean.go.kr/nkview/nklife/1989_1/16_2.html)  
[45] etnews, "[용어로 보는 컴퓨터 역사 31] 한글 바이오스", 1996-11-23 [article](https://m.etnews.com/199611230037)  

---

Next: [Outline fonts and Hangul](hangul-encodings/outline-fonts.md) · [Johab and jamo sets](jamo-sets.md) · [Recipes index](recipes.md) · [Project overview](../README.md)
