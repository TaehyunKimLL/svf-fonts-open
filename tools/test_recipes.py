#!/usr/bin/env python3
"""The how-tos of docs/recipes.md and docs/recipes/*.md, run end to end on synthetic fonts built here and on OFL fonts in
ttf/ (no other font data). Each test runs the commands the documents give, as subprocesses, into a temp dir.
  python3 -m unittest tools.test_recipes
"""
import io
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import bdfface  # noqa: E402
import jamoset  # noqa: E402
import mkfont  # noqa: E402


def run(*argv):
    r = subprocess.run([sys.executable] + [str(a) for a in argv], capture_output=True, text=True)
    if r.returncode != 0:
        raise AssertionError("%s exit %d\n%s%s" % (argv[0], r.returncode, r.stdout, r.stderr))
    return r.stdout


def face(path):
    with open(path, "rb") as fh:
        return jamoset.parse_svfn(fh.read())


def raw_johab(px, slots, blank, bpr=None):
    """A raw jamo font: @p slots glyphs of px x px, row major; slot i draws a 2-pixel-high bar at row i % (px - 2) and
    a column mark at i % px, except the @p blank slots (the layout's empty slot 0 of every set)."""
    bpr = bpr or (px + 7) // 8
    out = bytearray()
    for i in range(slots):
        rows = [0] * px
        if i not in blank:
            r = i % (px - 2)
            rows[r] = rows[r + 1] = (1 << (bpr * 8)) - 1
            for y in range(px):
                rows[y] |= 1 << (bpr * 8 - 1 - (i % px))
        for v in rows:
            out += v.to_bytes(bpr, "big")
    return bytes(out)


def eng_8x16():
    """A raw 8x16 DOS English font (4096 bytes): every glyph a box with its code's low bits in the middle row."""
    out = bytearray()
    for c in range(256):
        g = [0] * 16
        if 0x21 <= c <= 0x7E:
            g[2] = g[13] = 0xFF
            for y in range(2, 14):
                g[y] |= 0x81
            g[7] = c & 0x7F
        out += bytes(g)
    return bytes(out)


def bdf(glyphs, w, h, ascent, registry, encoding):
    """A BDF text: @p glyphs {encoding: [row ints]} in a w x h box with the baseline at row @p ascent."""
    lines = ["STARTFONT 2.1", "FONT -synth-test-medium-r-normal--%d-%d-75-75-c-%d-%s-%s" % (h, h * 10, w * 10, registry, encoding),
             "SIZE %d 75 75" % h, "FONTBOUNDINGBOX %d %d 0 %d" % (w, h, ascent - h),
             "STARTPROPERTIES 4", "FONT_ASCENT %d" % ascent, "FONT_DESCENT %d" % (h - ascent),
             'CHARSET_REGISTRY "%s"' % registry, 'CHARSET_ENCODING "%s"' % encoding, "ENDPROPERTIES",
             "CHARS %d" % len(glyphs)]
    bpr = (w + 7) // 8
    for enc, rows in sorted(glyphs.items()):
        lines += ["STARTCHAR g%04X" % enc, "ENCODING %d" % enc, "SWIDTH 1000 0", "DWIDTH %d 0" % w,
                  "BBX %d %d 0 %d" % (w, h, ascent - h), "BITMAP"]
        lines += ["%0*X" % (bpr * 2, r << (bpr * 8 - w)) for r in rows]
        lines.append("ENDCHAR")
    lines.append("ENDFONT")
    return "\n".join(lines) + "\n"


class DosJohab(unittest.TestCase):
    """(f) DOS raw jamo fonts: 8x4x4 (16 px, 11,520 bytes) and 6x2x1 (6,144 bytes), with an 8x16 English font."""

    def test_raw_844_with_eng(self):
        with tempfile.TemporaryDirectory() as d:
            raw = os.path.join(d, "HANGUL.FNT")
            eng = os.path.join(d, "ENGLISH.FNT")
            blank = set(jamoset.slots_of(8, 4, 4, 160, 248))
            with open(raw, "wb") as fh:
                fh.write(raw_johab(16, 360, blank))
            with open(eng, "wb") as fh:
                fh.write(eng_8x16())
            out = os.path.join(d, "SYN16J.SVF")
            text = run(os.path.join(HERE, "jamoset.py"), "--layout", "844", raw, "--eng", eng, "--symbols", "--check",
                       "-o", out)
            self.assertIn("check: composed 11172 syllables", text)
            f = face(out)
            t = jamoset.unpack(f.jset)
            self.assertEqual((f.cell_w, f.cell_h, t.ni, t.nm, t.nf), (16, 16, 8, 4, 4))
            self.assertIn(0x41, f.glyphs)
            self.assertIn(0x2026, f.glyphs)
            # 가 = initial ㄱ of set 0 (slot 1) OR medial ㅏ of set 0 (slot 161): the raw rows themselves
            src = open(raw, "rb").read()
            want = bytes(a | b for a, b in zip(src[1 * 32:2 * 32], src[161 * 32:162 * 32]))
            self.assertEqual(jamoset.compose(f, t, 0xAC00), want)

    def test_raw_621(self):
        with tempfile.TemporaryDirectory() as d:
            raw = os.path.join(d, "APPLE2.FNT")
            # 192 glyphs of 32 bytes in byte-column order: column byte x of row y at x * 16 + y
            data = bytearray()
            for i in range(192):
                g = bytearray(32)
                if i % 20 and not (120 <= i < 164 and (i - 120) % 22 == 0) and i != 164:
                    g[i % 16] = 0xFF
                    g[16 + (i * 7) % 16] = 0x81
                data += g
            with open(raw, "wb") as fh:
                fh.write(bytes(data))
            out = os.path.join(d, "SYN6J.SVF")
            text = run(os.path.join(HERE, "jamoset.py"), "--layout", "621", raw, "--check", "-o", out)
            self.assertIn("check: composed 11172 syllables", text)
            t = jamoset.unpack(face(out).jset)
            self.assertEqual((t.lc, t.tc, t.ni, t.nm, t.nf), (1, 2, 6, 2, 1))

    def test_from_svf_fit_of_a_precomposed_face(self):
        """A precomposed 1 bpp face (a subset bake of neodgm) refitted to 8x4x4 pieces."""
        with tempfile.TemporaryDirectory() as d:
            out = os.path.join(d, "J.SVF")
            text = run(os.path.join(HERE, "jamoset.py"), "--layout", "844", "--from-svf",
                       os.path.join(ROOT, "svf", "dos", "NEODG16J.SVF"), "--mask", "none", "--check", "-o", out)
            self.assertIn("IoU 1.000", text)
            f = face(out)
            self.assertTrue(f.jset)
            src = face(os.path.join(ROOT, "svf", "dos", "NEODG16J.SVF"))
            t = jamoset.unpack(f.jset)
            for cp in [c for c in src.glyphs if 0xAC00 <= c <= 0xD7A3][:50]:
                self.assertEqual(jamoset.compose(f, t, cp), src.glyphs[cp], hex(cp))


class XWindow(unittest.TestCase):
    """(g) X11 Korean bitmap fonts: a KS X 1001 (ksc5601) BDF through bdfface.py, then jamoset.py --from-svf; and a
    hanterm johab-1 BDF through jamoset.py --layout hanterm-johab."""

    def test_ksc5601_bdf(self):
        sylls = "가각간갇갈감갑갓강개"
        glyphs = {}
        for k, ch in enumerate(sylls):
            gl = int.from_bytes(ch.encode("euc_kr"), "big") - 0x8080          # EUC-KR -> GL code, as in the BDF
            glyphs[gl] = [(0xFFFF if y in (1, 14) else 0x8001) | (1 << (k + 3)) for y in range(16)]
        ascii_glyphs = {c: [0x00 if y < 3 or y > 12 else 0x3C for y in range(16)] for c in range(0x20, 0x7F)}
        with tempfile.TemporaryDirectory() as d:
            han = os.path.join(d, "hanglm16.bdf")
            asc = os.path.join(d, "ascii8x16.bdf")
            with open(han, "w") as fh:
                fh.write(bdf(glyphs, 16, 16, 14, "KSC5601.1987", "0"))
            with open(asc, "w") as fh:
                fh.write(bdf(ascii_glyphs, 8, 16, 14, "ISO10646", "1"))
            chars = os.path.join(d, "chars.txt")
            with open(chars, "w", encoding="utf-8") as fh:
                fh.write(sylls)
            pre = os.path.join(d, "SYNKS16.SVF")
            run(os.path.join(HERE, "bdfface.py"), "--hangul", han, "--ascii", asc, "--cell", "16x16", "--chars-from", chars,
                "-o", pre)
            f = face(pre)
            self.assertEqual(sorted(c for c in f.glyphs if 0xAC00 <= c <= 0xD7A3), sorted(ord(c) for c in sylls))
            self.assertIn(0x41, f.glyphs)
            ga = f.glyphs[0xAC00]
            self.assertEqual(int.from_bytes(ga[2:4], "big"), 0xFFFF)             # row 1 of the BDF is row 1 of the cell
            self.assertEqual(int.from_bytes(ga[4:6], "big"), 0x8001 | (1 << 3))

    def test_euc_kr_and_johab_mapping(self):
        self.assertEqual(bytes((0xB0, 0xA1)).decode("euc_kr"), "가")
        self.assertEqual(0xB0A1 - 0x8080, 0x3021)                            # the GL code a ksc5601 BDF carries
        self.assertEqual(bytes((0x88, 0x61)).decode("johab"), "가")          # KS X 1001 annex 3 (johab)
        self.assertEqual(bytes((0xD3, 0xBD)).decode("johab"), "힣")
        # johab code -> (initial, medial, final) bit fields = the Unicode syllable formula
        code = 0x8861
        cho, jung, jong = (code >> 10) & 31, (code >> 5) & 31, code & 31
        self.assertEqual((cho, jung, jong), (2, 3, 1))                      # fill values: ㄱ, ㅏ, no final

    def test_hanterm_johab_bdf(self):
        glyphs = {}
        for i in range(529):                                               # johab-1: glyph numbers 0..528
            glyphs[i] = [((1 << (i % 16)) | (0xFFFF if y == i % 15 else 0)) & 0xFFFF for y in range(16)]
        with tempfile.TemporaryDirectory() as d:
            src = os.path.join(d, "johabm16.bdf")
            with open(src, "w") as fh:
                fh.write(bdf(glyphs, 16, 16, 14, "johab", "1"))
            out = os.path.join(d, "HTSYN16.SVF")
            text = run(os.path.join(HERE, "jamoset.py"), "--layout", "hanterm-johab", src, "--check", "-o", out)
            self.assertIn("check: composed 11172 syllables", text)
            t = jamoset.unpack(face(out).jset)
            self.assertEqual((t.ni, t.nm, t.nf), (10, 4, 4))

    def test_hanterm_844_bdf(self):
        # docs/recipes/x-window.md "hanterm johab fonts": a johab844-1 BDF (hanterm-font 8-4-4), ENCODING = the glyph
        # number of the DOS 8x4x4 order, with an ASCII base face; --check compares with johab844.py's composition
        raw = raw_johab(16, 360, [s * 20 for s in range(8)] + [160 + s * 22 for s in range(4)] + [248 + s * 28 for s in range(4)])
        glyphs = {i: [int.from_bytes(raw[i * 32 + 2 * y:i * 32 + 2 * y + 2], "big") for y in range(16)] for i in range(360)}
        ascii_glyphs = {c: [c if y == 7 else 0x00 if y < 3 or y > 12 else 0x81 for y in range(16)]  # each its own
                        for c in range(0x21, 0x7F)}
        with tempfile.TemporaryDirectory() as d:
            src = os.path.join(d, "dkbgoth.bdf")
            with open(src, "w") as fh:
                fh.write(bdf(glyphs, 16, 16, 14, "johab844", "1"))
            asc = os.path.join(d, "8x16.bdf")
            with open(asc, "w") as fh:		# 72 dpi: FreeType opens the strike at 16 px
                fh.write(bdf(ascii_glyphs, 8, 16, 14, "ISO8859", "1").replace("SIZE 16 75 75", "SIZE 16 72 72"))
            base = os.path.join(d, "ASCII16.SVF")
            run(os.path.join(HERE, "mkfont.py"), asc, base, "--size", 16, "--bpp", 1, "--unicode", "ascii")
            out = os.path.join(d, "HT844.SVF")
            text = run(os.path.join(HERE, "jamoset.py"), "--layout", "hanterm-844", src, "--base", base, "--check",
                       "-o", out)
            self.assertIn("identical to johab844.py", text)
            f = face(out)
            self.assertIn(0x41, f.glyphs)
            t = jamoset.unpack(f.jset)
            self.assertEqual((t.ni, t.nm, t.nf), (8, 4, 4))

    def test_ksc5601_bdf_with_symbols(self):
        # docs/recipes/x-window.md: bdfface.py --symbols takes the KS X 1001 symbols the list names from the Hangul BDF
        sym = {"※": 0x2158, "★": 0x215A, "→": 0x2166}
        glyphs = {0x3021: [0xFFFF] * 16}
        for k, gl in enumerate(sym.values()):
            glyphs[gl] = [1 << k] * 16
        ascii_glyphs = {c: [0x3C] * 16 for c in range(0x20, 0x7F)}
        with tempfile.TemporaryDirectory() as d:
            han = os.path.join(d, "hanglg16.bdf")
            asc = os.path.join(d, "8x16.bdf")
            with open(han, "w") as fh:
                fh.write(bdf(glyphs, 16, 16, 14, "KSC5601.1987", "0"))
            with open(asc, "w") as fh:
                fh.write(bdf(ascii_glyphs, 8, 16, 14, "ISO8859", "1"))
            chars = os.path.join(d, "ksnh.txt")
            with open(chars, "w", encoding="utf-8") as fh:
                fh.write("".join(chr(c) for c in mkfont.NAMED_RANGES["ksx1001-nohanja"]()))
            pre = os.path.join(d, "DW16.SVF")
            text = run(os.path.join(HERE, "bdfface.py"), "--hangul", han, "--ascii", asc, "--cell", "16x16",
                       "--chars-from", chars, "--symbols", "-o", pre)
            self.assertIn("3 other characters from the Hangul face", text)
            f = face(pre)
            for ch in sym:
                self.assertIn(ord(ch), f.glyphs)
            self.assertNotIn(ord("☆"), f.glyphs)


class KsX1001(unittest.TestCase):
    """(h) the KS X 1001 sets of mkfont.py and jamoset.py agree with Python's euc_kr codec."""

    def test_sets(self):
        ks = [ord(bytes((hi, lo)).decode("euc_kr")) for hi in range(0xB0, 0xC9) for lo in range(0xA1, 0xFF)]
        self.assertEqual(len(ks), 2350)
        self.assertEqual(mkfont.NAMED_RANGES["ksx1001-hangul"](), ks)
        self.assertEqual([0xAC00 + s for s in jamoset.ks_x_1001_syllables()], sorted(ks))
        self.assertEqual(len(mkfont.NAMED_RANGES["hangul"]()), 11172)
        jamo = mkfont.NAMED_RANGES["jamo"]()
        self.assertEqual((jamo[0], jamo[-1], len(jamo)), (0x3131, 0x318E, 94))
        nohanja = mkfont.NAMED_RANGES["ksx1001-nohanja"]()
        self.assertFalse([c for c in nohanja if 0x4E00 <= c <= 0x9FFF])
        self.assertEqual(len(set(mkfont.NAMED_RANGES["ksx1001-symbols"]()) | set(ks)), len(nohanja))


class Outline(unittest.TestCase):
    """(c), (i), (j) on OFL fonts in ttf/: a variable font's instance, a TTC, the clip report and svfdy."""

    def test_variable_font_instance(self):
        from fontTools.varLib import instancer
        from fontTools.ttLib import TTFont
        with tempfile.TemporaryDirectory() as d:
            bold = os.path.join(d, "Caveat-Bold.ttf")
            instancer.instantiateVariableFont(TTFont(os.path.join(ROOT, "ttf", "caveat", "Caveat-VF.ttf")),
                                              {"wght": 700}).save(bold)
            a, b = os.path.join(d, "def.svf"), os.path.join(d, "bold.svf")
            for src, out in ((os.path.join(ROOT, "ttf", "caveat", "Caveat-VF.ttf"), a), (bold, b)):
                run(os.path.join(HERE, "mkfont.py"), src, out, "--size", "24", "--bpp", "2", "--unicode", "ascii", "--latin")
            fa, fb = face(a), face(b)
            self.assertEqual(len(fa.glyphs), len(fb.glyphs))
            ink = lambda f: sum(bin(x).count("1") for g in f.glyphs.values() for x in g)
            self.assertGreater(ink(fb), ink(fa))                             # the Bold instance, not the default

    def test_ttc_bakes_its_first_font(self):
        from fontTools.ttLib import TTFont
        from fontTools.ttLib.ttCollection import TTCollection
        with tempfile.TemporaryDirectory() as d:
            ttc = os.path.join(d, "g.ttc")
            c = TTCollection()
            c.fonts = [TTFont(os.path.join(ROOT, "ttf", "galmuri", n)) for n in ("Galmuri9.ttf", "Galmuri7.ttf")]
            c.save(ttc)
            one = os.path.join(d, "one.ttf")
            TTCollection(ttc).fonts[1].save(one)
            outs = []
            for src, size in ((ttc, 10), (os.path.join(ROOT, "ttf", "galmuri", "Galmuri9.ttf"), 10), (one, 8)):
                out = os.path.join(d, "%d-%s.svf" % (size, os.path.basename(src)))
                run(os.path.join(HERE, "mkfont.py"), src, out, "--size", size, "--bpp", "1", "--unicode", "ascii,AC00-AC10")
                outs.append(open(out, "rb").read())
            self.assertEqual(outs[0], outs[1])                               # index 0 of the TTC
            self.assertNotEqual(outs[1], outs[2])

    def test_clip_report_and_svfdy(self):
        with tempfile.TemporaryDirectory() as d:
            out = os.path.join(d, "c.svf")
            text = run(os.path.join(HERE, "mkfont.py"), os.path.join(ROOT, "ttf", "nanumgothic", "NanumGothic-Bold.ttf"),
                       out, "--size", "18", "--cell", "16", "--bpp", "1", "--unicode", "ascii,AC00-AC20", "--fit-cell")
            import re
            size, ascent = map(int, re.search(r"--fit-cell: (\d+)px, ascent (\d+)", text).groups())
            self.assertLess(size, 18)                                          # shrunk until every glyph fits
            self.assertIn("모두 셀 안", text)
            dy = os.path.join(d, "dy.svf")
            run(os.path.join(HERE, "svfdy.py"), out, dy, "--range", "0x67,0x6a,0x70,0x71,0x79", "--dy", "1")
            f = face(dy)
            self.assertEqual((f.dy_min, f.dy_max), (0, 1))


class SvfToTtf(unittest.TestCase):
    """An SVF face back to a TTF bitmap font: the section's commands on the shipped jamo set NEODG16A."""

    def test_jamo_set_to_ttf_and_back(self):
        with tempfile.TemporaryDirectory() as d:
            face_path = os.path.join(ROOT, "svf", "dos", "NEODG16A.SVF")
            tool = os.path.join(HERE, "svf2ttf.py")
            ttf, bdf, back = (os.path.join(d, n) for n in ("NEODG16A.ttf", "NEODG16A.bdf", "back.svf"))
            self.assertIn("11319 glyphs", run(tool, "ttf", face_path, ttf, "--family", "My Pixel", "--style",
                                             "Regular", "--version", "1.001"))
            self.assertIn("11319 glyphs", run(tool, "bdf", face_path, bdf))
            cps = run(tool, "cps", face_path).strip()
            self.assertEqual(cps, "20-7e,25a1,3131-3163,ac00-d7a3")
            run(os.path.join(HERE, "mkfont.py"), ttf, back, "--size", 16, "--bpp", 1, "--probe", "--width", 16,
                "--only-listed", "--unicode", cps)
            out = run(tool, "compare", face_path, back)
            self.assertIn("compared 11318 glyphs: mismatches 0", out)
            self.assertIn("blank glyphs only one face has 1", out)


ELITE_VOWEL = (3, 4, 5, 6, 7, 10, 11, 12, 13, 14, 15, 18, 19, 20, 21, 22, 23, 26, 27, 28, 29)  # Johab vowel code, ㅏ..ㅣ
ELITE_FINAL = (1,) + tuple(range(2, 18)) + tuple(range(19, 30))  # Johab final code by Unicode T (0 = none: fill 1)


def elite_chips(seed=7):
    """Synthetic chips of the TriGem (Sambo) ELITE card laid out as docs/recipes/sambo-elite.md reads them, as
    {U number: bytes}: U18 (64 KB, ink = 0 bits) an initial-and-vowel cell at (i * 64 + v * 2 + has_final) * 32 in two
    8-pixel strips, U19 (16 KB, ink = 0 bits) the finals at f * 32 (four copies of 32) and an 8x16 English font at
    0x2000, U21..U25 (64 KB each, ink = 1 bits) a glyph per Johab symbol / Hanja code D8xx..FFxx, its left strip at
    ((lead & 7) * 256 + trail) * 16 and its right strip 0x8000 bytes later in chip (lead - 0xD8) // 8."""
    import random
    rnd = random.Random(seed)
    u18 = bytearray([0xFF] * 0x10000)
    for i in range(2, 21):
        for v in ELITE_VOWEL + (2,):
            for f in (0, 1):
                off = (i * 64 + v * 2 + f) * 32
                for k in range(32):
                    u18[off + k] = 0xFF ^ (rnd.getrandbits(8) & rnd.getrandbits(8))
    u19 = bytearray([0xFF] * 0x4000)
    for f in ELITE_FINAL[1:]:
        g = bytes(0xFF ^ (rnd.getrandbits(8) & rnd.getrandbits(8)) for _ in range(32))
        for copy in range(4):
            u19[(copy * 32 + f) * 32:(copy * 32 + f + 1) * 32] = g
    u19[0x2000:0x3000] = bytes(b ^ 0xFF for b in eng_8x16())
    kanji = {u: bytearray(0x10000) for u in (21, 22, 23, 24, 25)}
    for cp in ("\u3001", "\uff21", "\u4f3d", "\u6b4c", "\u8a70"):  # 、 Ａ 伽 歌 詰 (KS A1A2, A3C1, CAA1, CAA2, FDFE)
        lead, trail = cp.encode("euc_kr")
        r, c = lead - 0xA0, trail - 0xA0
        k, base = (r - 1, 0xD9) if r <= 15 else (r - 42, 0xE0)  # two KS rows a Johab lead (KS X 1001 annex 3)
        jl, jt = base + k // 2, (c + (0x30 if c <= 78 else 0x42)) if k % 2 == 0 else c + 0xA0
        chip, idx = kanji[21 + (jl - 0xD8) // 8], ((jl & 7) << 8) | jt
        chip[idx * 16:idx * 16 + 16] = bytes(rnd.getrandbits(8) | 1 for _ in range(16))
        chip[0x8000 + idx * 16:0x8000 + idx * 16 + 16] = bytes(rnd.getrandbits(8) for _ in range(16))
    return {18: bytes(u18), 19: bytes(u19), **{u: bytes(b) for u, b in kanji.items()}}


def elite_syllable(chips, L, V, T):
    """A syllable as the ELITE card's address lines read it (an independent reading of the layout, not rawcarve.py's
    spec): the OR of U18's cell for (initial code L + 2, vowel code, a final or not) and U19's final, ink = 0 bits."""
    i, v, f = L + 2, ELITE_VOWEL[V], ELITE_FINAL[T]
    a, b = (i * 64 + v * 2 + (f != 1)) * 32, f * 32
    rows = []
    for n in range(16):
        cv = (chips[18][a + n] << 8) | chips[18][a + 16 + n]
        fin = (chips[19][b + n] << 8) | chips[19][b + 16 + n] if f != 1 else 0xFFFF
        rows.append(0xFFFF ^ (cv & fin))
    return rows


class SamboElite(unittest.TestCase):
    """docs/recipes/sambo-elite.md on synthetic chips: region U18 U19 + compose --spec sambo-elite (and the exact jamo
    set), the English font of U19, and the symbol / Hanja chips joined by halves (cut, region --unit 16) and read by
    their Johab codes (bdf --chars ks-nonhangul --grid 0xD8,0x00,256 --code johab)."""

    def test_recipe_commands(self):
        chips = elite_chips()
        rc, js = os.path.join(HERE, "rawcarve.py"), os.path.join(HERE, "jamoset.py")
        with tempfile.TemporaryDirectory() as d:
            name = {u: os.path.join(d, f"M27512@DIP28_ELITE_U{u}.BIN") for u in (18, 21, 22, 23, 24, 25)}
            name[19] = os.path.join(d, "M27128A@DIP28_ELITE_U19.BIN")
            for u, data in chips.items():
                with open(name[u], "wb") as fh:
                    fh.write(data)
            o = lambda n: os.path.join(d, n)  # noqa: E731
            run(rc, "region", name[18], name[19], "-o", o("elite-hangul.bin"))
            run(rc, "eng", name[19], "--offset", "0x2000", "--count", 128, "--invert", "-o", o("elite-eng.bin"))
            run(rc, "compose", o("elite-hangul.bin"), "--spec", "sambo-elite", "--syllables", "all", "--ascent", 14,
                "-o", o("elite-hangul-all.bdf"))
            g = bdfface.read_bdf(o("elite-hangul-all.bdf"))[1]
            for cp in list(range(0xAC00, 0xD7A4, 89)) + [0xAC00, 0xAC01, 0xD7A3]:
                self.assertEqual(g[cp][4], elite_syllable(chips, *jamoset.decompose(cp)), hex(cp))
            out = run(js, "--layout", "spec", "--spec", "sambo-elite", o("elite-hangul.bin"), "--eng",
                      o("elite-eng.bin"), "--check", "--jset-big", "-o", o("ELITE16J.SVF"))
            self.assertIn("(43/2/1 sets, 1x2 classes)", out)
            self.assertIn("identical to rawcarve.py compose", out)
            f = face(o("ELITE16J.SVF"))
            t = jamoset.unpack(f.jset)
            for cp in (0xAC00, 0xB5A0, 0xD7A3):
                want = b"".join(r.to_bytes(2, "big") for r in elite_syllable(chips, *jamoset.decompose(cp)))
                self.assertEqual(jamoset.compose(f, t, cp), want, hex(cp))
            self.assertEqual(f.glyphs[0x41], b"".join(bytes((v, 0)) for v in eng_8x16()[0x41 * 16:0x42 * 16]))
            # the symbol and Hanja chips: each chip's halves are the left and right strips of its glyphs
            groups = []
            for u in (21, 22, 23, 24, 25):
                for half, off in (("l", 0), ("r", 0x8000)):
                    run(rc, "cut", name[u], "--offset", off, "--length", 0x8000, "-o", o(f"U{u}.{half}"))
                groups += ["--group", o(f"U{u}.l"), o(f"U{u}.r")]
            run(rc, "region", *groups, "--unit", 16, "-o", o("elite-kanji.bin"))
            text = run(rc, "bdf", o("elite-kanji.bin"), "--glyph", "16x16", "--order", "strips", "--chars",
                       "ks-nonhangul", "--grid", "0xD8,0x00,256", "--code", "johab", "--ascent", 14,
                       "-o", o("elite-symhanja.bdf"))
            self.assertIn("wrote", text)
            h = bdfface.read_bdf(o("elite-symhanja.bdf"))[1]
            self.assertEqual(sorted(h), [0x3001, 0x4F3D, 0x6B4C, 0x8A70, 0xFF21])
            for ch in "\u3001\u4f3d\u8a70":
                lead, trail = ch.encode("euc_kr")
                r, c = lead - 0xA0, trail - 0xA0
                k, base = (r - 1, 0xD9) if r <= 15 else (r - 42, 0xE0)
                jl, jt = base + k // 2, (c + (0x30 if c <= 78 else 0x42)) if k % 2 == 0 else c + 0xA0
                chip, idx = chips[21 + (jl - 0xD8) // 8], ((jl & 7) << 8) | jt
                want = [(chip[idx * 16 + n] << 8) | chip[0x8000 + idx * 16 + n] for n in range(16)]
                self.assertEqual(h[ord(ch)][4], want, ch)
            # a syllable has no Johab symbol code: --code johab refuses the syllable rows
            r = subprocess.run([sys.executable, rc, "bdf", o("elite-kanji.bin"), "--glyph", "16x16", "--chars",
                                "ks-all", "--grid", "0xD8,0x00,256", "--code", "johab", "-o", o("x.bdf")],
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 1)
            self.assertIn("ks-nonhangul", r.stderr)

    def test_row4_jamo_by_table_place(self):
        """--code johab places KS row 4 (the jamo) by its table place, DAA1..DAFE, where the ELITE ROM keeps it (Python's
        johab codec would move the 51 modern jamo to the syllable area), with the neighbours on either side of the row.
        The expected Johab codes are written out by hand (KS X 1001 annex 3), not computed by the code under test."""
        # (code point, KS code, Johab code): end of row 3, first and last of row 4, start of row 5, and two neighbours
        cases = ((0xFFE3, "A3FE", 0xDAA0), (0x3131, "A4A1", 0xDAA1), (0x3132, "A4A2", 0xDAA2),
                 (0x318D, "A4FD", 0xDAFD), (0x318E, "A4FE", 0xDAFE), (0x2170, "A5A1", 0xDB31))
        u21 = bytearray(0x10000)
        want = {}
        for n, (cp, ks, jc) in enumerate(cases):
            self.assertEqual(chr(cp).encode("euc_kr").hex().upper(), ks)
            idx = ((jc >> 8) & 7) << 8 | (jc & 0xFF)  # chip U21 holds leads D8-DF
            left = bytes(((n + 1) << 4) | y for y in range(16))
            right = bytes(0x80 | n for _ in range(16))
            u21[idx * 16:idx * 16 + 16], u21[0x8000 + idx * 16:0x8000 + idx * 16 + 16] = left, right
            want[cp] = [(left[y] << 8) | right[y] for y in range(16)]
        self.assertNotEqual(chr(0x3131).encode("johab"), bytes((0xDA, 0xA1)))  # the codec's place differs
        rc = os.path.join(HERE, "rawcarve.py")
        with tempfile.TemporaryDirectory() as d:
            o = lambda n: os.path.join(d, n)  # noqa: E731
            groups = []
            for u in (21, 22, 23, 24, 25):
                data = bytes(u21) if u == 21 else bytes(0x10000)
                for half, off in (("l", 0), ("r", 0x8000)):
                    with open(o(f"U{u}.{half}"), "wb") as fh:
                        fh.write(data[off:off + 0x8000])
                groups += ["--group", o(f"U{u}.l"), o(f"U{u}.r")]
            run(rc, "region", *groups, "--unit", 16, "-o", o("kanji.bin"))
            run(rc, "bdf", o("kanji.bin"), "--glyph", "16x16", "--order", "strips", "--chars", "ks-nonhangul",
                "--grid", "0xD8,0x00,256", "--code", "johab", "-o", o("s.bdf"))
            h = bdfface.read_bdf(o("s.bdf"))[1]
            self.assertEqual(sorted(h), sorted(want))
            for cp, rows in want.items():
                self.assertEqual(h[cp][4], rows, hex(cp))

    def test_doc_figures(self):
        """tools/doc_figures_sambo.py on the synthetic chips: four images, --check passes, a changed one fails."""
        chips = elite_chips()
        fig = os.path.join(HERE, "doc_figures_sambo.py")
        with tempfile.TemporaryDirectory() as d:
            roms, out = os.path.join(d, "roms"), os.path.join(d, "out")
            os.mkdir(roms)
            for u, data in chips.items():
                name = f"M27128A@DIP28_ELITE_U{u}.BIN" if u == 19 else f"M27512@DIP28_ELITE_U{u}.BIN"
                with open(os.path.join(roms, name), "wb") as fh:
                    fh.write(data)
            log = run(fig, "--roms", roms, "--out", out)
            self.assertEqual(sorted(os.listdir(out)), ["sambo-elite-hanja.png", "sambo-elite-text.png",
                                                       "sambo-elite-u18-row.png", "sambo-elite-u19-finals.png"])
            self.assertIn("sambo-elite-text.png", log)
            self.assertIn("check: ok", run(fig, "--roms", roms, "--out", out, "--check"))
            with open(os.path.join(out, "sambo-elite-hanja.png"), "ab") as fh:
                fh.write(b"x")
            r = subprocess.run([sys.executable, fig, "--roms", roms, "--out", out, "--check"], capture_output=True,
                               text=True)
            self.assertEqual(r.returncode, 1)


if __name__ == "__main__":
    unittest.main()
