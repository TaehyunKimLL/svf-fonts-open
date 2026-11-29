**English** | [한국어](character-set.ko.md)

# Johab as a character set

Up: [Johab and jamo sets index](../jamo-sets.md) · Read first: [Hangul encodings](../hangul-encodings.md) · Next: [Sets and historical systems](sets-and-systems.md)

Numbered citations (`[1]`–`[18]`) are listed in [References](../jamo-sets.md#references).

[Hangul encodings](../hangul-encodings.md) introduces SBCS vs DBCS, KS X 1001's 94 × 94 grid, CP949's extension bytes,
and Johab's 16-bit layout. This chapter builds on that primer to compare the four Korean syllable encodings side by side,
walk through the exact bit-field and Unicode conversion arithmetic used by SVF's tools, and trace why precomposed codes
persisted alongside jamo-set fonts.

## 1. Johab as a character set

### 1.1 Two ways: 2,350 and 11,172 syllables

Modern Hangul has 19 initials × 21 medials × 28 finals (including no final) = **11,172 syllables**. As shown in
[Hangul encodings](../hangul-encodings.md#2-ks-x-1001-and-euc-kr-the-94-x-94-grid), the KS X 1001 (EUC-KR) precomposed
grid gives two-byte codes to only **2,350** of them (rows `0xB0–0xC8`, 94 per row; Python's `euc_kr` codec encodes the
other syllables only as 8-byte filler sequences such as `a4 d4 a4 b3 a4 ce a4 aa` for `쀍` [18]).

A johab code packs one syllable into a single 16-bit word whose three bit fields hold the initial, medial and final
numbers, so all 11,172 syllables are representable. This document calls it "KS X 1001 annex 3" (the Python `johab`
codec; [docs/recipes.md](../recipes.md#encodings)). KS C 5601-1992 annex 3 is the Johab form assigned to Windows
code page 1361; in Python `codecs.lookup('cp1361')` returns the `johab` codec (checked 2026-11-26).

| Form | Syllables | Code | Syllable order | Name here |
|---|---:|---|---|---|
| KS X 1001 precomposed (EUC-KR) | 2,350 | 2 bytes, each 0xA1-0xFE | dictionary order, 0xB0A1 (가) to 0xC8FE (힝) | `euc_kr`, `ksx1001-hangul` |
| Johab (KS X 1001 annex 3, CP1361) | 11,172 | 16 bits, top bit 1 | by initial, medial, final field | `johab` |
| Unicode Hangul syllables | 11,172 | U+AC00..U+D7A3 | (initial x 21 + medial) x 28 + final | `hangul`, `cp949-hangul` |
| CP949 (Unified Hangul Code, UHC) | 11,172 | 2 bytes | the KS 2,350 at their precomposed codes, the other 8,822 at extension codes (before and between the precomposed rows) | `cp949` |

Measured with the Python codec, CP949 encodes all 11,172 syllables to two bytes: the KS 2,350 keep their EUC-KR bytes,
and the other **8,822** fall in 0x8141..0xC652 (first byte 0x81..0xC6). Of those, 5,696 use first byte 0x81..0xA0
(second byte 0x41..0xFE) and 3,126 use first byte 0xA1..0xC6 with second byte 0x41..0xA0. Extension codes are therefore
interleaved with the precomposed rows, using the low second bytes of the same lead bytes (0xB0..0xC6).

How the four forms relate (dates in [section 1.4](#14-why-the-precomposed-set-stayed-background)):

```mermaid
flowchart LR
  KS["KS X 1001 precomposed<br/>EUC-KR, 2,350"]
  CP["CP949 (UHC)<br/>11,172"]
  JO["Johab (annex 3, CP1361)<br/>11,172"]
  UN["Unicode U+AC00..U+D7A3<br/>11,172"]
  KS -->|same bytes + 8,822 added| CP
  KS -->|the 2,350 are a subset, by table| UN
  CP -->|codec table| UN
  JO -->|same order, a table per field| UN
```

### 1.1.1 EUC-KR and CP949

**EUC (Extended Unix Code)** is a family of multibyte encodings built on ISO 2022's G0–G3 code sets for Unix systems, including EUC-JP, EUC-KR, EUC-CN and EUC-TW. Its multibyte character bytes have the high bit set (normally 0xA1–0xFE), so they do not collide with ASCII or C0 controls [1]. In particular, character bytes contain neither NUL nor the path separator `/`, matching Unix character-set requirements [2] so byte-oriented C strings, shells and terminals can distinguish ASCII syntax from text [1].

ISO 2022's primary set is G0; auxiliary sets are G1–G3. EUC uses SS2 (0x8E) and SS3 (0x8F) to invoke G2 and G3 for one character, with set assignments defined per encoding [1]. EUC-KR places the 94×94 character table of KS C 5601 (now KS X 1001) in G1 and adds 0x80 to each row and cell byte (0x21–0x7E), so row r and cell c become `(0xA0+r, 0xA0+c)`. Hangul syllables occupy 25 rows (2,350 characters), which is why EUC-KR encodes only those 2,350 precomposed syllables [3][4]. RFC 1557's ISO-2022-KR defines ASCII/KS X 1001 switching for mail; it carries the same repertoire over an escape-based transport [5].

**CP949 (Unified Hangul Code, UHC, or extended Wansung)** is Microsoft's Korean Windows code page, listed as ANSI/OEM Korean [6]. Counting the Hangul entries outside EUC-KR in the CP949 mapping table gives **8,822 extension syllables**, with leads 0x81–0xC6 and trails in 0x41–0x5A, 0x61–0x7A or 0x81–0xFE; the EUC-KR assignments remain unchanged [16]. Because those trail bytes include ASCII letters, CP949 breaks ISO 2022's separation of ASCII and multibyte bytes [1][16], and keeping the original KS positions means CP949 byte order is not syllable order [16]. Johab (Windows code page 1361) is a separate encoding [6][12], and Unicode independently defines U+AC00..U+D7A3 [7]. Among the Windows fonts this repository compared, the first to draw all 11,172 syllables is noted in [Which font first draws all 11,172 CP949 syllables](../recipes/windows.md#windows-cp949-11172).

| Bytes/code | Use | Note |
|---|---|---|
| ASCII 0x00–0x7F | ASCII and C0 | no collision with EUC multibyte bytes |
| EUC-KR 0xA1–0xFE × 0xA1–0xFE | KS X 1001 94×94 table | 2,350 Hangul syllables |
| CP949 extension 0x81–0xC6 × (0x41–0x5A, 0x61–0x7A, 0x81–0xFE) | additional 8,822 syllables | outside EUC-KR pairs |
| Johab (CP1361) | composed-form fields | not an ISO 2022/EUC encoding |

### 1.1.2 Unicode and encoding forms

Unicode defines code points U+0000..U+10FFFF across 17 planes (0..16): plane 0 is the BMP (U+0000..U+FFFF), and planes 1..16 are supplementary planes. ISO/IEC 10646 (UCS) standardizes the same repertoire and code points jointly with Unicode. Planes 15 and 16 contain private-use areas; SVF jamo pieces use U+F0000+n in plane 15 as face-specific piece identifiers [9].

Hangul has both models in Unicode. Precomposed syllables occupy U+AC00..U+D7A3 (11,172), ordered by the arithmetic formula in [section 1.3](#13-the-unicode-formula-and-its-relation-to-johab). Conjoining jamo in U+1100..U+11FF encode a syllable as an initial, a medial and an optional final: 한 is U+1112 U+1161 U+11AB. Hangul Compatibility Jamo U+3131..U+318E are standalone compatibility letters (as in KS X 1001), while Hangul Jamo Extended-A and Extended-B hold Old Hangul jamo. A modern L·V or L·V·T sequence and its precomposed syllable are canonically equivalent: NFC composes L·V·T, and NFD decomposes the syllable [8].

An SVF syllable face is keyed by U+AC00..U+D7A3. Conjoining jamo arriving in UTF-8 must be normalized to NFC or shaped before lookup; otherwise three code points do not select a single syllable glyph.

Encoding forms turn code points into bytes. UCS-2 stores only the BMP in 16 bits; UTF-16 uses surrogate pairs for planes 1..16 (so U+F0000 needs a pair). UCS-4/UTF-32 stores every code point in 32 bits. UTF-8 uses 1–4 self-synchronizing bytes and stays ASCII-compatible. UTF-16LE/BE and UTF-32LE/BE fix byte order explicitly, whereas unsuffixed UTF-16 and UTF-32 can signal it with a BOM (U+FEFF) [9][10].

| Character | EUC-KR | CP949 | Johab | UTF-8 | UTF-16LE | UTF-16BE | UTF-32LE | Cannot represent |
|---|---|---|---|---|---|---|---|---|
| A U+0041 | 41 | 41 | 41 | 41 | 41 00 | 00 41 | 41 00 00 00 | — |
| 한 U+D55C | C7 D1 | C7 D1 | D0 65 | ED 95 9C | 5C D5 | D5 5C | 5C D5 00 00 | — |
| ㄱ U+3131 | A4 A1 | A4 A1 | 88 41 | E3 84 B1 | 31 31 | 31 31 | 31 31 00 00 | — |
| 한 (LVT) U+1112 U+1161 U+11AB | — | — | — | E1 84 92 E1 85 A1 E1 86 AB | 12 11 61 11 AB 11 | 11 12 11 61 11 AB | 12 11 00 00 61 11 00 00 AB 11 00 00 | EUC-KR, CP949, Johab |
| U+F0000 | — | — | — | F3 B0 80 80 | 80 DB 00 DC | DB 80 DC 00 | 00 00 0F 00 | EUC-KR, CP949, Johab |

```mermaid
flowchart LR
  C["character: 한 or LVT"] --> P["code points<br/>U+D55C or U+1112 U+1161 U+11AB"]
  P --> F["encoding / 인코딩<br/>EUC, CP949, UTF-8, UTF-16, UTF-32"]
  F --> B["bytes"]
  B --> S["SVF input<br/>UTF-8 text → svf_draw_utf8 → code points"]
  S --> V["lookup U+AC00..U+D7A3<br/>or normalize/shape first"]
```

### 1.2 The bit layout of the 16-bit johab code

```
 bit  15 | 14 13 12 11 10 | 9 8 7 6 5   | 4 3 2 1 0
      1  |  initial (5)   | medial (5)  | final (5)
```

| Bits | Width | Meaning | Values |
|---|---:|---|---|
| 15 | 1 | Hangul flag | 1 |
| 14-10 | 5 | initial | 1 = fill (no initial), 2..20 = ㄱ ㄲ ㄴ ㄷ ㄸ ㄹ ㅁ ㅂ ㅃ ㅅ ㅆ ㅇ ㅈ ㅉ ㅊ ㅋ ㅌ ㅍ ㅎ |
| 9-5 | 5 | medial | 2 = fill, 3..7 = ㅏ ㅐ ㅑ ㅒ ㅓ, 10..15 = ㅔ ㅕ ㅖ ㅗ ㅘ ㅙ, 18..23 = ㅚ ㅛ ㅜ ㅝ ㅞ ㅟ, 26..29 = ㅠ ㅡ ㅢ ㅣ |
| 4-0 | 5 | final | 1 = none, 2..17 = ㄱ ㄲ ㄳ ㄴ ㄵ ㄶ ㄷ ㄹ ㄺ ㄻ ㄼ ㄽ ㄾ ㄿ ㅀ ㅁ, 18 = unused, 19..29 = ㅂ ㅄ ㅅ ㅆ ㅇ ㅈ ㅊ ㅋ ㅌ ㅍ ㅎ |

The same layout as blocks, with 한 (0xD065) below:

```mermaid
flowchart LR
  subgraph W["16-bit johab code"]
    direction LR
    B15["bit 15<br/>1 = Hangul"] --- B14["bits 14-10<br/>initial, 5 bits"] --- B9["bits 9-5<br/>medial, 5 bits"] --- B4["bits 4-0<br/>final, 5 bits"]
  end
  subgraph H["한 = 0xD065"]
    direction LR
    H15["1"] --- H14["10100 = 20<br/>ㅎ"] --- H9["00011 = 3<br/>ㅏ"] --- H4["00101 = 5<br/>ㄴ"]
  end
  W --> H
```

The fill values and gaps match johab-fonts `notes/msx.md` ("CPC-300 ... jamo-set font": initial 1..20, 1 = fill; medial
2..29, gaps 8, 9, 16, 17, 24, 25; final 1..29, gap 18) and `notes/mac.md` ("Format 1": L 2..20, V 3..7, 10..15,
18..23, 26..29, T 1 = none, 2..17, 19..29). The medial values equal `JUNG_FIELD` in [tools/jamoset.py](../../tools/jamoset.py). The jamo
assignments in the table were verified by encoding all 11,172 syllables with Python's `johab` codec. Unused medial
values are 0, 1, 2 (fill), 8, 9, 16, 17, 24, 25, 30 and 31: split into four groups of eight, the first two slots of each
group are empty.

### 1.3 The Unicode formula and its relation to johab

Unicode lays out syllables arithmetically ([docs/recipes.md](../recipes.md#encodings)), with 0-based initial `L`
(0..18), medial `V` (0..20) and final `T` (0..27, 0 = none):

```
U = 0xAC00 + (L x 21 + V) x 28 + T
s = U - 0xAC00;   L = s / 588;   V = (s / 28) % 21;   T = s % 28
```

**Example: 한.** Initial ㅎ = 18, medial ㅏ = 0, final ㄴ = 4.

| Step | Value |
|---|---|
| (L x 21 + V) x 28 + T | (18 x 21 + 0) x 28 + 4 = 10,588 |
| Unicode | 0xAC00 + 10,588 = **U+D55C** |
| Johab | 1 10100 00011 00101 = **0xD065** (initial 20 = ㅎ, medial 3 = ㅏ, final 5 = ㄴ) |
| Precomposed (EUC-KR, CP949) | 0xC7D1 |

The U+AC00 block holds one 588-syllable group (= 21 x 28) per initial; inside each group, one 28-syllable row per
medial; inside each row, one column per final.

```mermaid
flowchart TD
  U["U+AC00..U+D7A3<br/>11,172"] --> L["19 initial groups<br/>588 each = 21 x 28"]
  L --> V["21 medial rows per group<br/>28 each"]
  V --> T["28 final columns per row<br/>column 0 = no final"]
  L -.->|ㅎ = 18| L18["ㅎ group starts at<br/>0xAC00 + 18 x 588 = U+D558 하"]
  L18 -.->|ㅏ = 0| V0["the same place, U+D558"]
  V0 -.->|ㄴ = 4| T4["U+D558 + 4 = U+D55C 한"]
```

Because johab fields have gaps, converting a johab code to Unicode uses a small table per field:

```mermaid
flowchart LR
  C["johab 0xD065"] --> F["split the fields<br/>initial 20, medial 3, final 5"]
  F --> T["a table per field<br/>initial: value - 2<br/>medial: inverse of JUNG_FIELD<br/>final: 1 = none, skip 18"]
  T --> I["L 18, V 0, T 4"]
  I --> A["0xAC00 + (18 x 21 + 0) x 28 + 4"]
  A --> U["U+D55C 한"]
```

A second example, **쀍** (outside KS): U+C00D, s = 5,133 = (8 x 21 + 15) x 28 + 9 (ㅃ 8, ㅞ 15, ㄺ 9); johab 0xAACA
(initial 10, medial 22, final 10); CP949 0x97CD in the extension area; no two-byte EUC-KR code.

Johab and Unicode share **the same syllable order**: encoding all 11,172 syllables in Unicode order produces strictly
increasing johab codes (0x8861 = 가 through 0xD3BD = 힣; checked with the Python codec). A fixed offset cannot convert
between them because of the field gaps; a converter maps each field with tables such as `JUNG_FIELD` in
[tools/jamoset.py](../../tools/jamoset.py) or equivalent conditional arithmetic.

### 1.4 Why the precomposed set stayed (background)

Korean PC software used johab codes and fonts widely in the 1980s, while the national standard chose a 2,350-syllable precomposed set [12][13][14]. Microsoft preserved those byte assignments and added the remaining 8,822 syllables in CP949 (11,172 in total) [16].

Selected systems and standards, with CP949 and Unicode shown alongside as related encodings [12]:

```mermaid
flowchart LR
  A["1987<br/>KS C 5601-1987 precomposed<br/>(named in HWP 1.20 SAMPLE.HWP,<br/>notes/hwp1.md)"]
  B["1987<br/>Samsung SPC-1500<br/>jamo set in ROM<br/>(docs/recipes/rom-mame.md)"]
  C["1988<br/>Mac HangulTalk 1.0<br/>fbit, 45 sets<br/>(notes/mac.md)"]
  D["1989<br/>NKP Hercules TSR<br/>(docs/recipes/programs-and-drivers.md)<br/>1989-1990 HWP 1.x"]
  E["1992<br/>KS C 5601-1992 annex 3<br/>johab"]
  F["1994<br/>IBM HBIOS V3.0<br/>8x4x4 + precomposed<br/>(notes/os.md)"]
  A --> B --> C --> D --> E --> F
  subgraph N["related encodings"]
    G["CP949 / UHC<br/>11,172"]
    H["Unicode U+AC00<br/>11,172"]
  end
```

Whatever character code a system used, many Korean systems of the 1980s and 1990s drew syllables with **johab fonts**.
Even Korean MS-DOS 6.22's `HFONT.SYS` holds no Hangul syllables — only 1,128 symbols and 4,888 Hanja — with the note
"HBIOS.SYS/COM composes Hangul from its own jamo set" (johab-fonts `notes/os.md`).

### 1.4.1 Commercial johab and the KS precomposed-code dispute

Sambo led the open industrial convention known as Sambo johab, KSSM or commercial johab [12]. Accounts of the 1980s also distinguish Sambo, Goldstar and Samsung variants [13].

Commercial johab sets bit 15 to 1 followed by 5-bit initial, medial and final fields, with fill values initial 1, medial 2 and final 1 (no final) [12]. Contemporary accounts describe hardware Hangul cards, Bosuk-geul running under NKP and Hangul Dokkaebi II BIOSes, and DOS Hangeul's Hancom two-byte johab extension [13].

The 1987 KS C 5601 precomposed code (revised 1987-08-31) was adopted for information interchange on administrative-network workstations and educational PCs [14]. Its two-byte table gave a common repertoire including Hanja, but omitted most modern Hangul syllables [14]. After ongoing debate, KS C 5601 annex 3 accepted commercial johab in 1992 [12].

| Period | Event | Sources |
|---|---|---|
| 1980s | Commercial johab and other variants used in PC software and Hangul display systems | [12][13] |
| 1987-08-31 | KS C 5601 precomposed code revised; used for administrative-network interchange | [14] |
| 1987–1991 | Administrative-network mainframes I and II developed | [15] |
| 1992 | KS C 5601 annex 3 accepted a composed form | [12] |
| 1995 onward | Korean Windows 95 dropped commercial johab support | [12] |

---

[Johab and jamo sets index](../jamo-sets.md) · Next: [Sets and historical systems](sets-and-systems.md)
