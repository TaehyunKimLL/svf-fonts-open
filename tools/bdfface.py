#!/usr/bin/env python3
"""Bake a 1 bpp SVF from a precomposed Hangul bitmap font (BDF) and an ASCII bitmap font (BDF or HBF).

A face for a 24 px tall cell is best drawn from a real 24 dot Hangul face rather than a 16 px face in a 24 px cell; this
tool makes one from a KS X 1001 BDF (a DOS-era 24 dot jamo font goes through jamoset.py --layout 844-hbios24 instead):

    python3 bdfface.py --hangul batang24b.bdf --ascii 12x24.hbf --cell 24x24 \\
        --chars-from korean.trs -o BATANG24.SVF

--hangul    a BDF whose ENCODING is a KS X 1001 GL code (CHARSET_REGISTRY ksx1001 / ksc5601, as Baekmuk's
            bdf/*.bdf) or a Unicode code point (iso10646). Only the syllables --chars-from names are written.
            Several BDFs (--hangul A.bdf B.bdf ...: syllables cut from a driver and its Hanja file) are read as one
            face: a character comes from the first BDF that has it, and a glyph of a later BDF keeps its row in
            the cell (its baseline moved to the first BDF's FONT_ASCENT).
--encoding  auto (default) | unicode | ksx1001: how ENCODING is read. auto follows CHARSET_REGISTRY; a BDF without one
            (Galmuri's) is read as Unicode when its XLFD FONT name ends in iso10646-1, else as KS X 1001 GL codes,
            but refused (it would invent wrong syllables) when 256 or more ENCODINGs lie in U+AC00..U+D7A3: then
            give --encoding unicode or ksx1001.
--ascii     a BDF or an HBF (12x24.hbf with its .bin / .bin.gz beside it); ASCII 0x20..0x7E is taken from it.
--ascent    the cell row of the ASCII baseline, which is also the SVF's ascent field (default: the ASCII face's own
            FONT_ASCENT). Syllables stand where the Hangul BDF puts them (its FONT_ASCENT as the baseline row, so a
            24 row face fills the 24 row cell); --hangul-ascent moves them.
--chars-from  what mkfont.py --chars-from reads (.trs, .map, plain text ...); only Hangul syllables are used.

The face stays precomposed (flag 5: variable width + marks at origin, as the other L faces): a syllable steps by
--hangul-advance (default: the BDF's DWIDTH of the first syllable), ASCII by its own width. U+2026 is three
square dots on the baseline and U+25A1 the missing-glyph box, both drawn here, so the SVF holds no glyph from
a face other than the two named. --symbols also takes the other characters --chars-from names (KS X 1001 symbols,
jamo, Hanja) from the Hangul BDF where it has them; a U+2026 / U+25A1 of the BDF then replaces the drawn one.
"""

import argparse
import errno
import gzip
import os
import re
import stat
import struct
import sys
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:  # python -I drops the script's directory
    sys.path.insert(0, HERE)
import jamoset  # noqa: E402


class FaceError(Exception):
    pass


class DamagedBitmapError(FaceError):
    """A bitmap file whose gzip stream is corrupt, truncated or empty."""


HBF_MAX = 128 << 20          # one HBF's bitmaps, decompressed, in total


def _open_nofollow_windows(path):
    """Windows has no O_NOFOLLOW: the file is opened with FILE_FLAG_OPEN_REPARSE_POINT (the open itself never follows
    a link, nor contacts what one names) and a name-surrogate reparse point (a symlink, a junction) is refused by the
    handle's reparse tag. Another kind of reparse point (a deduplicated or cloud placeholder file, read through its
    filter) is opened again normally from the first handle (ReOpenFile) and must be the same file (volume serial + file
    index)."""
    import ctypes
    import msvcrt
    from ctypes import wintypes
    k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    create = k32.CreateFileW
    create.restype = wintypes.HANDLE
    create.argtypes = (wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, wintypes.LPVOID, wintypes.DWORD,
                       wintypes.DWORD, wintypes.HANDLE)
    info = k32.GetFileInformationByHandleEx
    info.restype = wintypes.BOOL
    info.argtypes = (wintypes.HANDLE, ctypes.c_int, wintypes.LPVOID, wintypes.DWORD)
    k32.CloseHandle.argtypes = (wintypes.HANDLE,)
    reopen = k32.ReOpenFile
    reopen.restype = wintypes.HANDLE
    reopen.argtypes = (wintypes.HANDLE, wintypes.DWORD, wintypes.DWORD, wintypes.DWORD)

    class Tag(ctypes.Structure):
        _fields_ = [("FileAttributes", wintypes.DWORD), ("ReparseTag", wintypes.DWORD)]

    def opened(flags):
        handle = create(path, 0x80000000, 0x3, None, 3, flags, None)      # GENERIC_READ, share r/w, OPEN_EXISTING
        if handle in (None, wintypes.HANDLE(-1).value):
            exc = ctypes.WinError(ctypes.get_last_error())
            exc.filename = path
            raise exc
        return handle

    handle = opened(0x00200000)                                             # FILE_FLAG_OPEN_REPARSE_POINT
    try:
        tag = Tag()
        if not info(handle, 9, ctypes.byref(tag), ctypes.sizeof(tag)):     # FileAttributeTagInfo
            raise ctypes.WinError(ctypes.get_last_error())
        if tag.FileAttributes & 0x400 and tag.ReparseTag & 0x20000000:      # a name surrogate
            raise OSError(errno.ELOOP, "Too many levels of symbolic links", path)
        fd = msvcrt.open_osfhandle(handle, os.O_RDONLY)
    except BaseException:
        k32.CloseHandle(handle)
        raise
    if not tag.FileAttributes & 0x400:
        return fd
    try:                                       # opened again from the first handle: no name is looked up again
        first = os.fstat(fd)
        again = reopen(msvcrt.get_osfhandle(fd), 0x80000000, 0x3, 0)
        if again in (None, wintypes.HANDLE(-1).value):
            exc = ctypes.WinError(ctypes.get_last_error())
            exc.filename = path
            raise exc
    finally:
        os.close(fd)
    fd = msvcrt.open_osfhandle(again, os.O_RDONLY)
    st = os.fstat(fd)
    if not first.st_ino or (st.st_dev, st.st_ino) != (first.st_dev, first.st_ino):
        os.close(fd)
        raise OSError(errno.ELOOP, "Too many levels of symbolic links", path)
    return fd


def open_regular(path):
    """@p path opened without following a link, and only when it is a regular file (FaceError otherwise)."""
    try:
        if os.name == "nt":
            fd = _open_nofollow_windows(path)
        else:
            fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | getattr(os, "O_NONBLOCK", 0))
    except OSError as e:
        raise FaceError(f"{path}: {e.strerror or 'cannot open'}")
    try:
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            raise FaceError(f"{path}: not a regular file")
        return os.fdopen(fd, "rb")
    except BaseException:
        try:
            os.close(fd)
        except OSError:
            pass
        raise


def read_capped(path, gz=False, cap=HBF_MAX, keep=True, tick=None):
    """The bytes of a bitmap file (gunzipped when @p gz) read from one non-link regular fd, at most @p cap long
    decompressed. With keep=False only the length is returned (nothing is held). @p tick, called once a MiB, may raise.
    A corrupt or empty gzip is a FaceError, never a zlib.error."""
    parts, n = [], 0
    with open_regular(path) as raw:
        f = gzip.GzipFile(fileobj=raw) if gz else raw
        try:
            while True:
                chunk = f.read(1 << 20)
                if not chunk:
                    break
                n += len(chunk)
                if n > cap:
                    raise FaceError(f"{path}: bitmap larger than {cap} bytes")
                if keep:
                    parts.append(chunk)
                if tick is not None:
                    tick()
        except TimeoutError:          # a `tick` deadline is not damage (TimeoutError is an OSError)
            raise
        except (OSError, EOFError, zlib.error) as e:
            raise DamagedBitmapError(f"{path}: damaged {'gzip' if gz else 'bitmap'} ({e})")
    if gz and n == 0:
        raise DamagedBitmapError(f"{path}: empty gzip")
    return b"".join(parts) if keep else n


def _read(path, limit=-1):
    with open(path, "rb") as f:
        return f.read(limit)


def _gl_to_unicode(code):
    """KS X 1001 GL code (0x2121..0x7E7E; a GR code 0xA1A1..0xFEFE reads the same) -> code point, or None (also for
    an ENCODING outside two bytes, such as the -1 of an unencoded BDF glyph)."""
    if not 0 <= code <= 0xFFFF:
        return None
    try:
        return ord(bytes([(code >> 8) | 0x80, (code & 0xFF) | 0x80]).decode("cp949"))
    except (UnicodeDecodeError, TypeError):
        return None


class Face:
    """glyph(cp) -> (rows, w, advance) with rows as ints, bit (w-1-x) = pixel x, in the face's own box."""

    def __init__(self, ascent, glyphs, box_w, box_h):
        self.ascent, self._glyphs, self.box_w, self.box_h = ascent, glyphs, box_w, box_h

    def glyph(self, cp):
        return self._glyphs.get(cp)


def read_bdf(path, unicode_enc=None, encoding="auto"):
    """@p encoding: "unicode" / "ksx1001" force how ENCODING is read; "auto" (default) follows CHARSET_REGISTRY, and
    for a BDF without one the XLFD name's registry (iso10646-1 = Unicode); a BDF with neither whose codes sit in the
    Unicode Hangul block (a KS X 1001 reading would invent wrong syllables) is refused until the flag is given.
    @p unicode_enc (older API) True/False = "unicode"/"ksx1001" when given."""
    if unicode_enc is not None:
        encoding = "unicode" if unicode_enc else "ksx1001"
    t = _read(path).decode("latin-1").replace("\r\n", "\n")      # CRLF line ends (a BDF saved on Windows)
    if not t.startswith("STARTFONT"):
        raise FaceError(f"{path}: not a BDF")
    reg = re.search(r'CHARSET_REGISTRY\s+"?([^"\n]*)', t)
    reg = (reg.group(1).lower() if reg else "")
    if encoding == "unicode":
        uni = True
    elif encoding == "ksx1001":
        uni = False
    elif reg:
        uni = reg.startswith("iso10646")
    else:
        xl = re.search(r"^FONT\s+(\S+)", t, re.M)
        if xl and xl.group(1).lower().endswith(("-iso10646-1", "-iso10646")):
            uni = True
            print(f"bdfface: {path}: no CHARSET_REGISTRY, reading ENCODING as Unicode from the XLFD name "
                  "(--encoding unicode|ksx1001 to decide)", file=sys.stderr)
        else:
            uni = False
            hang = len(re.findall(r"^ENCODING\s+(?:4[4-9]\d\d\d|5[0-5]\d\d\d)\s*$", t, re.M))   # U+AC00..U+D7A3
            if hang >= 256:
                raise FaceError(f"{path}: no CHARSET_REGISTRY and {hang} ENCODINGs in the Unicode Hangul block: read "
                                "as KS X 1001 GL codes they would become wrong syllables; give --encoding unicode "
                                "or --encoding ksx1001")
    asc = re.search(r"FONT_ASCENT\s+(\d+)", t)
    desc = re.search(r"FONT_DESCENT\s+(\d+)", t)
    fb = re.search(r"FONTBOUNDINGBOX\s+(-?\d+)\s+(-?\d+)\s+(-?\d+)\s+(-?\d+)", t)
    if not asc or not fb:
        raise FaceError(f"{path}: no FONT_ASCENT or FONTBOUNDINGBOX")
    ascent = int(asc.group(1))
    glyphs = {}
    for block in t.split("STARTCHAR")[1:]:
        block = block.split("ENDCHAR")[0]
        enc = re.search(r"^ENCODING\s+(-?\d+)", block, re.M)
        bbx = re.search(r"^BBX\s+(-?\d+)\s+(-?\d+)\s+(-?\d+)\s+(-?\d+)", block, re.M)
        bm = re.search(r"^BITMAP[ \t]*\r?\n(.*)", block, re.M | re.S)     # a BDF saved with CRLF line ends too
        dw = re.search(r"^DWIDTH\s+(-?\d+)", block, re.M)
        if not enc or not bbx or not bm:
            continue
        code = int(enc.group(1))
        cp = code if uni else _gl_to_unicode(code)
        if cp is None or cp < 0:
            continue
        bw, bh, bx, by = map(int, bbx.groups())
        nb = (bw + 7) // 8
        lines = bm.group(1).split()
        if bw == 0 or bh == 0 or len(lines) < bh:
            glyphs[cp] = (bw, bh, bx, by, [], int(dw.group(1)) if dw else bw)
            continue
        rows = [int(x[:nb * 2], 16) >> (nb * 8 - bw) for x in lines[:bh]]
        glyphs[cp] = (bw, bh, bx, by, rows, int(dw.group(1)) if dw else bw)
    return Face(ascent, glyphs, int(fb.group(1)), int(fb.group(2))), glyphs


def read_hbf(path):
    """An HBF (HBF_CODE_RANGE lines naming bitmap files beside it): single-byte ranges only; returns the same
    glyph tuples as read_bdf."""
    t = _read(path).decode("latin-1").replace("\r\n", "\n")      # CRLF line ends (a BDF saved on Windows)
    if "HBF_START_FONT" not in t:
        raise FaceError(f"{path}: not an HBF")
    bb = re.search(r"HBF_BITMAP_BOUNDING_BOX\s+(-?\d+)\s+(-?\d+)\s+(-?\d+)\s+(-?\d+)", t)
    asc = re.search(r"FONT_ASCENT\s+(\d+)", t)
    if not bb or not asc:
        raise FaceError(f"{path}: no HBF_BITMAP_BOUNDING_BOX or FONT_ASCENT")
    bw, bh, bx, by = map(int, bb.groups())
    nb = (bw + 7) // 8
    gsize = nb * bh
    glyphs = {}
    cache, used = {}, 0
    for m in re.finditer(r"HBF_CODE_RANGE\s+0x([0-9A-Fa-f]+)-0x([0-9A-Fa-f]+)\s+(\S+)\s+(\d+)", t):
        lo, hi, name, off = int(m.group(1), 16), int(m.group(2), 16), m.group(3), int(m.group(4))
        if hi > 0xFF:
            raise FaceError(f"{path}: a code range above 0xFF is not an ASCII face")
        bin_path = os.path.join(os.path.dirname(os.path.abspath(path)), name)
        if "/" in name or "\\" in name or name in (".", ".."):
            raise FaceError(f"{path}: bitmap name {name!r} is not a plain file name")
        if name not in cache:         # one read per distinct bitmap file, however many ranges name it
            gz = not os.path.lexists(bin_path) and os.path.lexists(bin_path + ".gz")
            if not gz and not os.path.lexists(bin_path):
                raise FaceError(f"{path}: bitmap file {name} (or {name}.gz) is missing")
            cache[name] = read_capped(bin_path + (".gz" if gz else ""), gz, HBF_MAX - used)
            used += len(cache[name])
        data = cache[name]
        for code in range(lo, hi + 1):
            p = off + (code - lo) * gsize
            if p + gsize > len(data):
                break
            rows = [int.from_bytes(data[p + y * nb:p + (y + 1) * nb], "big") >> (nb * 8 - bw) for y in range(bh)]
            glyphs[code] = (bw, bh, bx, by, rows, bw)
    return Face(int(asc.group(1)), glyphs, bw, bh), glyphs


def read_face(path, unicode_enc=None, encoding="auto"):
    head = _read(path, 64)
    return read_hbf(path) if b"HBF_START_FONT" in head else read_bdf(path, unicode_enc, encoding)


def merge_faces(faces):
    """Several (Face, glyphs) read as one: a code comes from the first face that has it; a later face's glyph is
    moved by the difference of the ascents, so it keeps its row in the cell under the first face's FONT_ASCENT."""
    first, glyphs = faces[0][0], dict(faces[0][1])
    for face, more in faces[1:]:
        dy = first.ascent - face.ascent
        for cp, (bw, bh, bx, by, rows, adv) in more.items():
            glyphs.setdefault(cp, (bw, bh, bx, by + dy, rows, adv))
    return Face(first.ascent, glyphs, first.box_w, first.box_h), glyphs


def place(glyph, cell_w, cell_h, ascent):
    """The glyph's rows in the cell: its baseline (BDF y offset 0) on row @p ascent, its origin on column 0. Ink
    that falls outside the cell is dropped; returns (rows, clipped)."""
    bw, bh, bx, by, rows, adv = glyph
    top = ascent - (by + bh)
    out = [0] * cell_h
    clipped = False
    for k, r in enumerate(rows):
        y = top + k
        if not 0 <= y < cell_h:
            clipped = clipped or bool(r)
            continue
        sh = cell_w - (bx + bw)
        v = (r << sh) if sh >= 0 else (r >> -sh)
        if sh < 0 and r & ((1 << -sh) - 1):
            clipped = True
        if bx < 0:
            clipped = True
        out[y] = v & ((1 << cell_w) - 1)
    return out, clipped


def dots(cell_w, cell_h, ascent, adv):
    """U+2026: three 3x3 dots with their bottom on the baseline row, 4 px apart, centred in the advance. What falls outside
    the cell (a cell or advance narrower than the 11 px run, an ascent under 3) is clipped."""
    left = (adv - 11) // 2
    run = jamoset.clipped_row(cell_w, [(left + k * 4, left + k * 4 + 2) for k in range(3)])
    rows = [0] * cell_h
    for y in range(max(0, ascent - 3), min(cell_h, ascent)):
        rows[y] = run
    return rows


def box(cell_w, cell_h, ascent):
    """U+25A1: a 2 px square outline, 16 px wide and 16 px tall, standing on the baseline (smaller in a smaller cell)."""
    n = max(0, min(16, cell_w, cell_h))
    x0 = (cell_w - n) // 2
    rows = [0] * cell_h
    for k in range(n):
        y = ascent - n + k
        if not 0 <= y < cell_h:
            continue
        if k in (0, 1, n - 2, n - 1):
            rows[y] = jamoset.clipped_row(cell_w, [(x0, x0 + n - 1)])
        else:
            rows[y] = jamoset.clipped_row(cell_w, [(x0, x0 + 1), (x0 + n - 2, x0 + n - 1)])
    return rows


def pack_rows(rows, w):
    nb = (w + 7) // 8
    return b"".join((r << (nb * 8 - w)).to_bytes(nb, "big") for r in rows)


def ink(rows, w):
    cols = 0
    for r in rows:
        cols |= r
    used = [x for x in range(w) if cols >> (w - 1 - x) & 1]
    return (used[0], used[-1] - used[0] + 1) if used else (0, 0)


def write_face(cell_w, cell_h, ascent, glyphs, profile="default"):
    """@p glyphs: {cp: (packed, advance, ink x, ink w)}. A plain variable-width SVFN v3 (jamoset.write_svfn in
    @p profile) with flag 5 (variable width, marks at origin), like the other L faces."""
    return jamoset.write_svfn(cell_w, cell_h, ascent, [(cp, g[0], g[1], g[2], g[3]) for cp, g in sorted(glyphs.items())],
                              b"", jamoset.FLAG_MARKS_AT_ORIGIN, profile=profile)


def fill_rows(placed, absent, cell_w, cell_h, mask_font=None, pylib=None):
    """Rows for the syllables @p absent that the face lacks (a KS X 1001 face holds 2,350 of the 11,172): jamo pieces
    are fitted to the face's own syllables @p placed ({code point: rows}) the way jamoset.py --from-svf does and the
    missing ones composed from them. Returns {code point: rows}."""
    jf = jamoset._jamofit()
    layout = jamoset.LAYOUTS["844"]
    targets = {cp - 0xAC00: jf.from_rows(rows, cell_w) for cp, rows in placed.items() if any(rows)}
    out, _ = jamoset.fit_font(layout, targets, cell_w, cell_h, None, None, None, None, False, mask_font, None, 12,
                              pylib, mask_font is not None)
    f = jamoset.parse_svfn(out)
    t = jamoset.unpack(f.jset)
    res = {}
    for cp in absent:
        g = jamoset.compose(f, t, cp)
        nb = (cell_w + 7) // 8
        res[cp] = [int.from_bytes(g[y * nb:(y + 1) * nb], "big") >> (nb * 8 - cell_w) for y in range(cell_h)]
    return res


def build(hangul, ascii_face, cell_w, cell_h, ascent, chars, hangul_advance=None, hangul_ascent=None, fill=False,
          mask_font=None, pylib=None, profile="default", symbols=False):
    """Returns (font bytes, info dict). @p ascent is the cell row of the ASCII baseline (and of the dots and the box);
    syllables stand on @p hangul_ascent (default: the Hangul face's own FONT_ASCENT). With @p symbols the characters of
    @p chars that are neither syllables nor ASCII are also taken from the Hangul face where it has them (KS X 1001
    symbols, jamo, Hanja), on the syllables' baseline with their own DWIDTH; a U+2026 or U+25A1 of the face then
    stands instead of the drawn one."""
    hface, hglyphs = hangul
    aface, aglyphs = ascii_face
    out = {}
    clipped = []
    missing = []
    adv_h = hangul_advance
    for cp in sorted(c for c in chars if 0xAC00 <= c <= 0xD7A3):
        g = hglyphs.get(cp)
        if g is None or not g[4]:
            missing.append(cp)
            continue
        if adv_h is None:
            adv_h = g[5]
        rows, clip = place(g, cell_w, cell_h, hangul_ascent if hangul_ascent is not None else hface.ascent)
        if clip:
            clipped.append(cp)
        ix, iw = ink(rows, cell_w)
        out[cp] = (pack_rows(rows, cell_w), adv_h, ix, iw)
    if adv_h is None:
        raise FaceError("no requested Hangul syllable is in the Hangul face")
    filled = 0
    if fill and missing:
        placed = {}
        for cp, g in hglyphs.items():
            if 0xAC00 <= cp <= 0xD7A3 and g[4]:
                placed[cp] = place(g, cell_w, cell_h, hangul_ascent if hangul_ascent is not None else hface.ascent)[0]
        for cp, rows in fill_rows(placed, missing, cell_w, cell_h, mask_font, pylib).items():
            ix, iw = ink(rows, cell_w)
            out[cp] = (pack_rows(rows, cell_w), adv_h, ix, iw)
            filled += 1
    taken = 0
    if symbols:
        for cp in sorted(c for c in chars if not 0xAC00 <= c <= 0xD7A3 and not 0x20 <= c <= 0x7E):
            g = hglyphs.get(cp)
            if g is None or not g[4]:
                continue
            rows, clip = place(g, cell_w, cell_h, hangul_ascent if hangul_ascent is not None else hface.ascent)
            if clip:
                clipped.append(cp)
            ix, iw = ink(rows, cell_w)
            out[cp] = (pack_rows(rows, cell_w), g[5], ix, iw)
            taken += 1
    for cp in range(0x20, 0x7F):
        g = aglyphs.get(cp)
        if g is None:
            continue
        rows, clip = place(g, cell_w, cell_h, ascent)
        if clip:
            clipped.append(cp)
        ix, iw = ink(rows, cell_w)
        out[cp] = (pack_rows(rows, cell_w), g[5], ix, iw)
    sp = aglyphs.get(0x20)
    adv_sp = sp[5] if sp else (aface.box_w or 12)
    if 0x2026 not in out:
        dots_rows = dots(cell_w, cell_h, ascent, adv_sp)
        ix, iw = ink(dots_rows, cell_w)
        out[0x2026] = (pack_rows(dots_rows, cell_w), adv_sp, ix, iw)
    if 0x25A1 not in out:
        box_rows = box(cell_w, cell_h, ascent)
        ix, iw = ink(box_rows, cell_w)
        out[0x25A1] = (pack_rows(box_rows, cell_w), hangul_advance or adv_h, ix, iw)
    info = {"cell": [cell_w, cell_h], "ascent": ascent, "syllables": sum(1 for c in out if 0xAC00 <= c <= 0xD7A3),
            "syllable_advance": adv_h, "missing_syllables": len(missing) - filled, "filled": filled, "clipped": len(clipped), "glyphs": len(out),
            "symbols": taken}
    return write_face(cell_w, cell_h, ascent, out, profile), info


def main():
    ap = argparse.ArgumentParser(description="1 bpp SVF from a precomposed Hangul BDF and an ASCII BDF/HBF")
    ap.add_argument("--hangul", required=True, nargs="+", help="Hangul BDF (KS X 1001 or Unicode ENCODING); several "
                    "are read as one face, a character from the first that has it")
    ap.add_argument("--encoding", choices=("auto", "unicode", "ksx1001"), default="auto",
                    help="how the --hangul BDFs' ENCODING is read: auto (default: CHARSET_REGISTRY; without one the XLFD "
                    "name's iso10646, else KS X 1001 GL codes, refused when the codes look like Unicode Hangul), "
                    "unicode, or ksx1001")
    ap.add_argument("--ascii", required=True, help="ASCII BDF or HBF")
    ap.add_argument("--cell", default="24x24", help="cell WxH (default 24x24)")
    ap.add_argument("--ascent", type=int, help="cell row of the ASCII baseline (default: the ASCII face's FONT_ASCENT)")
    ap.add_argument("--hangul-ascent", type=int, help="cell row of the Hangul BDF's baseline (default: its FONT_ASCENT)")
    ap.add_argument("--chars-from", nargs="+", required=True, help="files naming the characters (mkfont.py rules)")
    ap.add_argument("--hangul-advance", type=int, help="syllable advance (default: the BDF's DWIDTH)")
    ap.add_argument("--fill-absent", action="store_true", help="compose the requested syllables the face lacks (outside "
                    "KS X 1001) from jamo pieces fitted to the face (jamoset.py --from-svf's fit; roughly drawn, but "
                    "not a missing-glyph box)")
    ap.add_argument("--mask-font", help="--fill-absent: mask font as for jamoset.py (default: $JAMOSET_MASK_FONT or the "
                    "shipped NotoSansKR when freetype/uharfbuzz import; 'none' = free pieces)")
    ap.add_argument("--pylib", help="directory holding freetype and uharfbuzz (also $JAMOSET_PYLIB)")
    ap.add_argument("--symbols", action="store_true", help="also take the other characters --chars-from names (KS X 1001 "
                    "symbols, jamo, Hanja) from the Hangul BDF where it has them")
    jamoset.add_profile_args(ap)
    ap.add_argument("-o", "--output", required=True)
    args = ap.parse_args()
    profile = jamoset.profile_arg(ap, args)
    try:
        import mkfont
        cps, counts = mkfont.collect_chars_from_files(args.chars_from)
        cell_w, cell_h = (int(x) for x in args.cell.lower().split("x"))
        hangul = merge_faces([read_face(p, encoding=args.encoding) for p in args.hangul])
        ascii_face = read_face(args.ascii, unicode_enc=True)
        ascent = args.ascent if args.ascent is not None else ascii_face[0].ascent
        mask = None
        if args.fill_absent and (args.mask_font or "").lower() != "none":
            jf = jamoset._jamofit()
            mask = args.mask_font or jamoset.default_mask_font()
            if mask and not jf.libs_available(args.pylib):
                print("bdfface: no freetype/uharfbuzz, fitting without the mask font", file=sys.stderr)
                mask = None
        data, info = build(hangul, ascii_face, cell_w, cell_h, ascent, set(cps), args.hangul_advance,
                           args.hangul_ascent, args.fill_absent, mask, args.pylib, profile, args.symbols)
    except (FaceError, OSError) as e:
        sys.exit(f"bdfface: {e}")
    with open(args.output, "wb") as f:
        f.write(data)
    print(f"{args.output}: {len(data)} bytes, {info['syllables']} syllables, cell {cell_w}x{cell_h}, ascent {ascent}, "
          f"step {info['syllable_advance']}, {info['filled']} absent syllables composed, "
          f"{info['missing_syllables']} left absent, "
          + (f"{info['symbols']} other characters from the Hangul face, " if args.symbols else "")
          + f"{info['clipped']} glyphs clipped")


if __name__ == "__main__":
    main()
