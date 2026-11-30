#!/usr/bin/env python3
"""Compose specs and glyph maps for the fonts of three DOS Hangul BIOS drivers, read from the drivers' own tables:
the worked examples of docs/recipes/hangul-drivers.md.

  hangulbios.py eugene HANGUL.COM -o SPEC.json    Eugene "Graphic Hangul BIOS for VGA" 3.10a: 8x2x4 jamo set
  hangulbios.py eugene-hanja HANJA.FNT -o MAP     its HANJA.FNT: rows CA..FD then A1..AC, 96 slots a row
  hangulbios.py hecon16 HECON.EXE -o SPEC.json    Daewoo HECON 4.00: the built-in 16 px generator (10x4x4, row-cropped)
  hangulbios.py hecon24 HECON.EXE EH24.SYS -o SPEC.json   the 24-dot jamo set of EH24.SYS (12x2x4)
  hangulbios.py hj24 HJ24.SYS -o MAP              Daewoo HJ24.SYS: box, KS symbols (no row A4), 4,888 Hanja
  hangulbios.py ksrows --rows A4[,A6...] -o MAP   consecutive glyphs holding the defined codes of KS X 1001 rows

A SPEC is a `rawcarve.py compose --spec` (and `jamoset.py --layout spec --spec`) file: offsets and rules, no glyph.
A MAP is a `rawcarve.py bdf --chars map --map` file: lines "GLYPH U+XXXX". Nothing here runs a driver: it reads bytes.
Every input is checked against its layout (sizes, header fields, table values, offsets inside the file); a file
that does not match is refused with a message (exit 1) instead of giving a spec or map that points outside it.

Eugene HANGUL.COM (a .COM: file offset = address - 0x100). Its two Hangul routines (without and with a final) split the
Johab code into 5-bit fields and look each up in tables of 32 words (byte offsets into the font):
`mov bp,ax; and bp,0x3e0; ror bp,4; mov di,cs:[bp+INITIAL_SET]; mov bx,ax; and bx,0x7c00; ror bx,9;
mov bx,cs:[bx+INITIAL]; add bx,FONT` then `mov dx,MEDIAL_SET; ... mov bx,cs:[bp+VOWEL]`, and in the final routine
`mov cx,cs:[bp+FINAL_SET] ... mov bx,cs:[bx+FINAL]; add bx,FINAL_BASE`. The font is 8 initial sets of 20 slots, 2 medial
sets of 22 and 4 final sets of 28, 32 bytes a glyph, slot 0 of each set blank (10,112 bytes): an initial set is chosen
by the vowel (and the final), the medial set by the final alone, the final set by the vowel.

Daewoo HECON.EXE carries the "HanGeul font generator module for DAEWOO HECON" (its segment starts 0x10 bytes before
the banner). Module offsets: 0x6e the initial set by vowel (21 bytes, +5 with a final), 0x83 the final set by vowel,
records of 4 bytes (u8 y byte offset = 2 a row, u8 rows, u16 module offset) at 0x198a (10 initial sets), 0x19b2 (4
medial: ㄱ/ㅋ without a final, others, ㄱ/ㅋ with, others) and 0x19c2 (4 final). Pieces are 16 px wide, row-cropped.
The 24-dot routine reads EH24.SYS: after 256 English glyphs of 16x24 (48 B), glyphs of 24x24 (72 B): 2 medial sets of
21, 4 final sets of 27, 12 initial sets of 19; its two 21-byte vowel tables (final set, initial set, +6 with a final)
follow the bytes 00 1B 36 51 00 13 26 39 4C 5F (the set bases) in HECON.EXE.
"""

import argparse
import json
import os
import re
import struct
import sys

JV = (3, 4, 5, 6, 7, 10, 11, 12, 13, 14, 15, 18, 19, 20, 21, 22, 23, 26, 27, 28, 29)  # Unicode vowel -> Johab 5-bit code
HECON_BANNER = b"HanGeul font generator module for DAEWOO HECON"
HECON24_BASES = bytes([0, 27, 54, 81, 0, 19, 38, 57, 76, 95])
EUGENE_NOFINAL = re.compile(rb"\x81\xe5\xe0\x03\xc1\xcd\x04\x2e\x8b\xbe(..)\x8b\xd8\x81\xe3\x00\x7c\xc1\xcb\x09"
                            rb"\x2e\x8b\x9f(..)\x81\xc3(..)\x03\xfb\xba(..)\x80\xe4\x7c\x2e\x8b\x9e(..)", re.S)
EUGENE_FINAL = re.compile(rb"\x81\xe5\xe0\x03\xc1\xcd\x04\x2e\x8b\xbe(..)\x8b\xd8\x81\xe3\x00\x7c\xc1\xcb\x09"
                          rb"\x2e\x8b\x9f(..)\x81\xc3(..)\x03\xfb\x8b\xc8\xba(..)\x80\xe5\x7c\x2e\x8b\x9e(..)"
                          rb"\x03\xd3\x03\xd8\x2e\x8b\x8e(..)\x83\xe0\x1f\xd1\xc0\x8b\xd8\x2e\x8b\x9f(..)\x81\xc3(..)", re.S)


class SpecError(Exception):
    pass


def _u16(b):
    return struct.unpack("<H", b)[0]


def _set(offset, stride, y, width, height):
    return {"offset": offset, "stride": stride, "x": 0, "y": y, "width": width, "height": height, "order": "rows"}


def eugene_spec(d):
    """The compose spec of Eugene HANGUL.COM from the table addresses its two Hangul routines name."""
    a, b = EUGENE_NOFINAL.search(d), EUGENE_FINAL.search(d)
    if not a or not b:
        raise SpecError("the Hangul routines were not found (not Eugene HANGUL.COM 3.10a?)")
    iset_nf, ini, font, m0, vow = (_u16(x) for x in a.groups())
    iset_f, ini2, font2, m1, vow2, fset, fin, fbase = (_u16(x) for x in b.groups())
    if (ini, font, vow) != (ini2, font2, vow2):
        raise SpecError("the two Hangul routines name different tables")

    def tab(addr):
        o = addr - 0x100
        if not 0 <= o <= len(d) - 64:
            raise SpecError(f"table address 0x{addr:x} is outside the file")
        return struct.unpack("<32H", d[o:o + 64])

    t_inf, t_ifi, t_fs, t_ini, t_vow, t_fin = (tab(x) for x in (iset_nf, iset_f, fset, ini, vow, fin))
    if [x // 32 for x in t_ini[2:21]] != list(range(1, 20)) or [t_vow[c] // 32 for c in JV] != list(range(1, 22)):
        raise SpecError("the initial or vowel table is not the 8x2x4 numbering")
    if any(x % 32 for x in t_ini[2:21]) or any(t_vow[c] % 32 for c in JV) or \
            [t_fin[c] for c in range(2, 30) if c != 19] != [t * 32 for t in range(1, 28)]:
        raise SpecError("the initial, vowel or final table does not name whole 32-byte slots of an 8x2x4 font")
    for name, t, unit, sets in (("initial set (no final)", t_inf, 640, range(0, 5)),
                                ("initial set (final)", t_ifi, 640, range(5, 8)), ("final set", t_fs, 896, range(4))):
        vals = [t[c] for c in JV]
        if any(v % unit for v in vals) or {v // unit for v in vals} != set(sets):
            raise SpecError(f"the {name} table is not the 8x2x4 rule (sets {list(sets)} by vowel)")
    if (m0 - font, m1 - font, fbase - font) != (160 * 32, 182 * 32, 204 * 32):
        raise SpecError("the medial and final sets are not where an 8x2x4 font has them")
    if not 0 <= font - 0x100 <= len(d) - 316 * 32:
        raise SpecError(f"the 316-glyph font at address 0x{font:x} is outside the file")
    base = font - 0x100
    sets = {f"I{k}": _set(base + (k * 20 + 1) * 32, 32, 0, 16, 16) for k in range(8)}
    sets.update({f"M{k}": _set(a - 0x100, 32, 0, 16, 16) for k, a in enumerate((m0, m1))})
    sets.update({f"F{k}": _set(fbase - 0x100 + (k * 28 + 1) * 32, 32, 0, 16, 16) for k in range(4)})
    return {"cell": [16, 16], "sets": sets,
            "initial": {"nofinal": [f"I{t_inf[c] // 640}" for c in JV], "final": [f"I{t_ifi[c] // 640}" for c in JV],
                        "novowel": "I0"},
            "medial": {"nofinal": [["M0", t_vow[c] // 32] for c in JV], "final": [["M1", t_vow[c] // 32] for c in JV]},
            "final": {"by_vowel": [f"F{t_fs[c] // 896}" for c in JV]}}


HECON_MODULE_SIZE = 0x2592       # the module's own u16 size field in HECON.EXE 4.00.17


def hecon16_spec(d):
    """The compose spec of the 16 px font generator module inside Daewoo HECON.EXE. The banner alone is not trusted: the
    module header (u16 size, u16 0x10, version, u16 entry 0x98, u16 row A4 table), the selector tables and the piece-set
    records must be the generator's, every set must lie inside the module and the sets must fill the space from the
    first piece to the record table without a gap."""
    ban = d.find(HECON_BANNER)
    if ban < 0x10:
        raise SpecError("no Daewoo HECON font generator module in the file")
    m = ban - 0x10
    if len(d) < m + 0x19d2:
        raise SpecError("the file ends inside the font generator module")
    size, ten, entry, a4 = struct.unpack_from("<HH", d, m) + struct.unpack_from("<HH", d, m + 7)
    if ten != 0x10 or entry != 0x98 or not 0x19d2 <= a4 <= size - 94 * 32 or m + size > len(d):
        raise SpecError(f"the module header at file 0x{m:x} is not the font generator's (size 0x{size:x}, "
                        f"word 0x{ten:x}, entry 0x{entry:x}, row A4 0x{a4:x})")
    ini_t, fin_t = list(d[m + 0x6e:m + 0x83]), list(d[m + 0x83:m + 0x98])
    if set(ini_t) != set(range(5)) or set(fin_t) != set(range(4)):
        raise SpecError("the set tables of the module are not 5 initial / 4 final sets by vowel")
    sets, end = {}, None
    for prefix, at, n, count in (("I", 0x198a, 10, 19), ("M", 0x19b2, 4, 21), ("F", 0x19c2, 4, 27)):
        for k in range(n):
            y, rows, addr = struct.unpack_from("<BBH", d, m + at + 4 * k)
            name = f"{prefix}{k}"
            if rows == 0 or y % 2 or y // 2 + rows > 16:
                raise SpecError(f"piece set {name}: {rows} rows from byte {y} do not fit a 16-row cell")
            if end is not None and addr != end:
                raise SpecError(f"piece set {name} at module 0x{addr:x} does not follow the previous set (0x{end:x})")
            end = addr + count * rows * 2
            if addr < 0x98 or end > 0x198a:
                raise SpecError(f"piece set {name} (module 0x{addr:x}..0x{end:x}) is outside the module's pieces")
            sets[name] = _set(m + addr, rows * 2, y // 2, 16, rows)
    if end != 0x198a:
        raise SpecError(f"the piece sets end at module 0x{end:x}, not at the record table 0x198a")
    return {"cell": [16, 16], "sets": sets,
            "initial": {"nofinal": [f"I{s}" for s in ini_t], "final": [f"I{s + 5}" for s in ini_t], "novowel": "I0"},
            "medial": {"nofinal_kk": [["M0", v] for v in range(21)], "nofinal": [["M1", v] for v in range(21)],
                       "final_kk": [["M2", v] for v in range(21)], "final": [["M3", v] for v in range(21)]},
            "final": {"by_vowel": [f"F{s}" for s in fin_t]}}


EH24_SIZE = 0x3000 + 541 * 72     # 256 English glyphs of 48 B, then 541 glyphs of 72 B: 51,240 bytes


def hecon24_spec(d, eh24_size):
    """The compose spec of EH24.SYS (@p eh24_size: its length, which must be the 51,240 bytes of the layout) from the
    24-dot set tables in Daewoo HECON.EXE: an MZ program that also holds the 16 px font generator module, with the
    set bases followed by the two vowel tables exactly once."""
    if d[:2] != b"MZ" or len(d) < 0x1c:
        raise SpecError("not Daewoo HECON.EXE (an MZ program with the HECON font generator module)")
    try:
        hecon16_spec(d)             # the whole 16 px module check: header, selector tables, piece-set records
    except SpecError as e:
        raise SpecError(f"not Daewoo HECON.EXE: {e}") from None
    m = d.find(HECON_BANNER) - 0x10
    module_end = m + struct.unpack_from("<H", d, m)[0]
    image = struct.unpack_from("<H", d, 8)[0] * 16       # MZ header paragraphs: the load image starts here
    if eh24_size != EH24_SIZE:
        raise SpecError(f"EH24.SYS is {eh24_size} bytes, not the {EH24_SIZE} of its layout")
    t = d.find(HECON24_BASES)
    if t < 0 or d.find(HECON24_BASES, t + 1) >= 0:
        raise SpecError("the 24-dot set tables were not found once in the file")
    if t < image or m <= t < module_end or t + 52 > len(d):
        raise SpecError(f"the 24-dot set tables at file 0x{t:x} are not in the program's code (load image from "
                        f"0x{image:x}, outside the generator module 0x{m:x}..0x{module_end:x})")
    finsel, inisel = list(d[t + 10:t + 31]), list(d[t + 31:t + 52])
    if set(finsel) != set(range(4)) or set(inisel) != set(range(6)):
        raise SpecError("the 24-dot vowel tables are not 4 final / 6 initial sets")
    base, g = 0x3000, 72
    sets = {f"M{k}": _set(base + 21 * k * g, g, 0, 24, 24) for k in range(2)}
    sets.update({f"F{k}": _set(base + (42 + 27 * k) * g, g, 0, 24, 24) for k in range(4)})
    sets.update({f"I{k}": _set(base + (150 + 19 * k) * g, g, 0, 24, 24) for k in range(12)})
    return {"cell": [24, 24], "sets": sets,
            "initial": {"nofinal": [f"I{s}" for s in inisel], "final": [f"I{s + 6}" for s in inisel], "novowel": "I0"},
            "medial": {"nofinal": [["M0", v] for v in range(21)], "final": [["M1", v] for v in range(21)]},
            "final": {"by_vowel": [f"F{s}" for s in finsel]}}


def ks_char(lead, trail):
    try:
        return bytes([lead, trail]).decode("cp949")
    except UnicodeDecodeError:
        return None


HANJA_FNT_SIZE = 64 * 96 * 32
HJ24_SIZE = 5781 * 72


def eugene_hanja_map(fnt=None):
    """[(glyph, code point)] of Eugene HANJA.FNT: 64 rows of 96 slots (slot s = trail A0 + s; slots 0 and 95 the
    missing-glyph box), rows CA..FD (the Hanja) then A1..AC (symbols, jamo). With the file, slots that hold the box
    (codes the font lacks) are left out."""
    if fnt is not None and len(fnt) != HANJA_FNT_SIZE:
        raise SpecError(f"HANJA.FNT is {len(fnt)} bytes, not the {HANJA_FNT_SIZE} of 64 rows of 96 glyphs of 32 bytes")
    out = []
    for r in range(64):
        lead = 0xCA + r if r < 52 else 0xA1 + r - 52
        for s in range(1, 95):
            ch = ks_char(lead, 0xA0 + s)
            i = r * 96 + s
            if ch is None or (fnt and fnt[i * 32:i * 32 + 32] == fnt[:32]):
                continue
            out.append((i, ord(ch)))
    return out


def hj24_map(size=None):
    """[(glyph, code point)] of Daewoo HJ24.SYS: glyph 0 the box, 1..892 the KS C 5601-1987 symbols of rows A1..AC in
    code order without row A4 (row A2 to A2E5), 893..5780 the 4,888 Hanja CAA1..FDFE. @p size: the file's length when
    given, which must be the layout's 416,232 bytes."""
    if size is not None and size != HJ24_SIZE:
        raise SpecError(f"HJ24.SYS is {size} bytes, not the {HJ24_SIZE} of 5,781 glyphs of 72 bytes")
    out, i = [], 1
    for r in range(0xA1, 0xAD):
        if r == 0xA4:
            continue
        for c in range(0xA1, 0xFF):
            ch = ks_char(r, c)
            if ch is None or (r == 0xA2 and c > 0xE5):
                continue
            out.append((i, ord(ch)))
            i += 1
    for r in range(0xCA, 0xFE):
        for c in range(0xA1, 0xFF):
            out.append((i, ord(ks_char(r, c))))
            i += 1
    return out


def ksrows_map(rows):
    """[(glyph, code point)]: glyph 0, 1, ... are the defined codes of the KS X 1001 rows in code order."""
    out = []
    for r in rows:
        for c in range(0xA1, 0xFF):
            ch = ks_char(r, c)
            if ch is not None:
                out.append((len(out), ord(ch)))
    return out


def write_map(path, pairs):
    with open(path, "w") as f:
        f.write("".join(f"{g} U+{cp:04X}\n" for g, cp in pairs))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0], formatter_class=argparse.RawDescriptionHelpFormatter,
                                 epilog=__doc__.split("\n\n", 1)[1])
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("eugene", "hecon16", "hecon24"):
        p = sub.add_parser(name, help=f"the compose spec ({name})")
        p.add_argument("file")
        if name == "hecon24":
            p.add_argument("eh24", help="EH24.SYS (its size is checked: the spec's offsets point into it)")
        p.add_argument("-o", "--output", required=True)
    p = sub.add_parser("eugene-hanja", help="the glyph map of Eugene HANJA.FNT")
    p.add_argument("file", help="HANJA.FNT (196,608 bytes; the slots that hold the box are left out)")
    p.add_argument("-o", "--output", required=True)
    p = sub.add_parser("hj24", help="the glyph map of Daewoo HJ24.SYS")
    p.add_argument("file", help="HJ24.SYS (its size is checked: 416,232 bytes)")
    p.add_argument("-o", "--output", required=True)
    p = sub.add_parser("ksrows", help="the glyph map of consecutive KS X 1001 rows")
    p.add_argument("--rows", required=True, help="rows as hex leads, comma-separated (A4 or A4,A6)")
    p.add_argument("-o", "--output", required=True)
    args = ap.parse_args()
    try:
        if args.cmd in ("eugene", "hecon16", "hecon24"):
            with open(args.file, "rb") as f:
                d = f.read()
            if args.cmd == "hecon24":
                spec = hecon24_spec(d, os.path.getsize(args.eh24))
            else:
                spec = {"eugene": eugene_spec, "hecon16": hecon16_spec}[args.cmd](d)
            with open(args.output, "w") as f:
                json.dump(spec, f, indent=1)
            print(f"wrote {args.output}: {len(spec['sets'])} piece sets; initial sets by vowel "
                  f"{' '.join(spec['initial']['nofinal'])} / {' '.join(spec['initial']['final'])}; final sets "
                  f"{' '.join(spec['final']['by_vowel'])}")
            return
        if args.cmd == "eugene-hanja":
            with open(args.file, "rb") as f:
                pairs = eugene_hanja_map(f.read())
        elif args.cmd == "hj24":
            pairs = hj24_map(os.path.getsize(args.file))
        else:
            try:
                rows = [int(x, 16) for x in args.rows.split(",")]
            except ValueError:
                rows = [0]
            if any(not 0xA1 <= r <= 0xFE for r in rows):
                raise SpecError("--rows: KS X 1001 leads A1..FE, in hex, comma-separated")
            pairs = ksrows_map(rows)
        write_map(args.output, pairs)
        print(f"wrote {args.output}: {len(pairs)} glyphs mapped")
    except (SpecError, OSError) as e:
        sys.exit(f"hangulbios: {e}")


if __name__ == "__main__":
    main()
