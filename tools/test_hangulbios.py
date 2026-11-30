#!/usr/bin/env python3
"""hangulbios.py tests: synthetic driver images holding the instruction patterns and tables the real drivers have, the
specs read back, composed with rawcarve.py, and the glyph maps.

  python3 tools/test_hangulbios.py
"""

import json
import os
import struct
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hangulbios  # noqa: E402
import rawcarve  # noqa: E402

JV = hangulbios.JV
# the 8x4x4 classes by Unicode vowel: initial set without a final (0..4), with a final (5..7), final set (0..3)
INF = [0, 0, 0, 0, 0, 0, 0, 0, 1, 3, 3, 3, 1, 2, 4, 4, 4, 2, 1, 3, 0]
IFI = [5, 5, 5, 5, 5, 5, 5, 5, 6, 7, 7, 7, 6, 6, 7, 7, 7, 6, 6, 7, 5]
FS = [0, 2, 0, 2, 1, 2, 1, 2, 3, 0, 2, 1, 3, 3, 1, 2, 1, 3, 3, 1, 1]


def eugene_image():
    """A .COM image with Eugene's two Hangul routines, its six 32-word tables and an 8x2x4 font whose glyph k holds k."""
    d = bytearray(0x4000)
    font = 0x1000          # memory address; file 0xf00
    tabs = {"inf": 0x300, "ifi": 0x340, "fs": 0x380, "ini": 0x3c0, "vow": 0x400, "fin": 0x440}
    words = {k: [0] * 32 for k in tabs}
    for v, c in enumerate(JV):
        words["inf"][c] = INF[v] * 640
        words["ifi"][c] = IFI[v] * 640
        words["fs"][c] = FS[v] * 896
        words["vow"][c] = (v + 1) * 32
    for i in range(19):
        words["ini"][i + 2] = (i + 1) * 32
    for t in range(1, 28):
        words["fin"][t + 1 + (t > 17)] = t * 32     # Johab final code 19 (idx 19) is unused, as in the driver
    for k, a in tabs.items():
        d[a - 0x100:a - 0x100 + 64] = struct.pack("<32H", *words[k])
    w = lambda x: struct.pack("<H", x)  # noqa: E731
    head = b"\x81\xe5\xe0\x03\xc1\xcd\x04\x2e\x8b\xbe"
    mid = b"\x8b\xd8\x81\xe3\x00\x7c\xc1\xcb\x09\x2e\x8b\x9f"
    nofinal = (head + w(tabs["inf"]) + mid + w(tabs["ini"]) + b"\x81\xc3" + w(font) + b"\x03\xfb\xba"
               + w(font + 160 * 32) + b"\x80\xe4\x7c\x2e\x8b\x9e" + w(tabs["vow"]))
    final = (head + w(tabs["ifi"]) + mid + w(tabs["ini"]) + b"\x81\xc3" + w(font) + b"\x03\xfb\x8b\xc8\xba"
             + w(font + 182 * 32) + b"\x80\xe5\x7c\x2e\x8b\x9e" + w(tabs["vow"]) + b"\x03\xd3\x03\xd8\x2e\x8b\x8e"
             + w(tabs["fs"]) + b"\x83\xe0\x1f\xd1\xc0\x8b\xd8\x2e\x8b\x9f" + w(tabs["fin"]) + b"\x81\xc3"
             + w(font + 204 * 32))
    d[0x600:0x600 + len(nofinal)] = nofinal
    d[0x700:0x700 + len(final)] = final
    for k in range(316):
        o = font - 0x100 + k * 32
        d[o:o + 2] = struct.pack(">H", k)   # row 0 holds the glyph number
    return bytes(d)


HECON_ROWS = {"I": [10, 8, 7, 8, 8, 8, 7, 7, 6, 6], "M": [14, 14, 10, 10], "F": [6, 6, 6, 6]}   # as HECON.EXE 4.00.17


def hecon_image():
    """An MZ file with the HECON 16 px generator module (header, banner, tables, contiguous piece sets ending at the
    record table) at 0x200, and the 24-dot set tables after it."""
    d = bytearray(0x5000)
    d[0:2] = b"MZ"
    struct.pack_into("<H", d, 8, 0x200 // 16)                            # header paragraphs: the image from 0x200
    m = 0x200
    struct.pack_into("<HH3BHH", d, m, hangulbios.HECON_MODULE_SIZE, 0x10, 1, 0, 0, 0x98, 0x19d2)
    d[m + 0x10:m + 0x10 + len(hangulbios.HECON_BANNER)] = hangulbios.HECON_BANNER
    d[m + 0x6e:m + 0x83] = bytes(INF)
    d[m + 0x83:m + 0x98] = bytes(FS)
    off = 0x178
    for prefix, at, count, y in (("I", 0x198a, 19, 2), ("M", 0x19b2, 21, 1), ("F", 0x19c2, 27, 9)):
        for k, rows in enumerate(HECON_ROWS[prefix]):
            struct.pack_into("<BBH", d, m + at + 4 * k, 2 * y, rows, off)
            off += rows * 2 * count
    assert off == 0x198a
    t = 0x4f00
    d[t:t + 10] = hangulbios.HECON24_BASES
    d[t + 10:t + 31] = bytes([0, 1, 0, 1, 0, 1, 0, 1, 2, 0, 3, 0, 2, 2, 0, 3, 0, 2, 2, 0, 0])
    d[t + 31:t + 52] = bytes([0, 1, 0, 1, 0, 1, 0, 1, 2, 4, 5, 4, 2, 3, 4, 5, 4, 3, 2, 4, 0])
    return bytes(d)


class HangulBiosTest(unittest.TestCase):
    def test_eugene_spec_from_the_routines(self):
        d = eugene_image()
        spec = hangulbios.eugene_spec(d)
        self.assertEqual(spec["initial"]["nofinal"], [f"I{s}" for s in INF])
        self.assertEqual(spec["initial"]["final"], [f"I{s}" for s in IFI])
        self.assertEqual(spec["final"]["by_vowel"], [f"F{s}" for s in FS])
        self.assertEqual(spec["medial"]["final"][20], ["M1", 21])
        self.assertEqual(spec["sets"]["I0"]["offset"], 0xf00 + 32)       # slot 0 of the set is blank
        self.assertEqual(spec["sets"]["M1"]["offset"], 0xf00 + 182 * 32)
        self.assertEqual(spec["sets"]["F3"]["offset"], 0xf00 + (204 + 3 * 28 + 1) * 32)
        # 각 (L 0, V 0, T 1) with a final: initial set 5 piece 0 = glyph 101, medial set 1 piece 1 = glyph 183,
        # final set 0 piece 0 = glyph 205; the composed cell's row 0 is their OR
        with tempfile.TemporaryDirectory() as tmp:
            src, sp, out = (os.path.join(tmp, n) for n in ("e.com", "e.json", "e.bdf"))
            with open(src, "wb") as fh:
                fh.write(d)
            with open(sp, "w") as fh:
                json.dump(spec, fh)
            r = subprocess.run([sys.executable, rawcarve.__file__, "compose", src, "--spec", sp, "-o", out],
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            with open(out) as fh:
                bdf = fh.read()
        block = bdf.split("ENCODING 44033\n")[1]
        bitmap = block.split("BITMAP\n")[1].split()[0]
        self.assertEqual(int(bitmap, 16), 101 | 183 | 205)

    def test_eugene_needs_the_routines(self):
        with self.assertRaises(hangulbios.SpecError):
            hangulbios.eugene_spec(bytes(0x2000))

    def test_hecon16_spec_from_the_module(self):
        spec = hangulbios.hecon16_spec(hecon_image())
        self.assertEqual(spec["initial"]["nofinal"], [f"I{s}" for s in INF])
        self.assertEqual(spec["initial"]["final"][13], "I7")              # ㅜ with a final: 2 + 5
        self.assertEqual(spec["sets"]["I0"], {"offset": 0x200 + 0x178, "stride": 20, "x": 0, "y": 2, "width": 16,
                                              "height": 10, "order": "rows"})
        self.assertEqual((spec["sets"]["M0"]["height"], spec["sets"]["F3"]["y"]), (14, 9))
        self.assertEqual(spec["medial"]["nofinal_kk"][0], ["M0", 0])
        self.assertEqual(spec["final"]["by_vowel"], [f"F{s}" for s in FS])

    def test_hecon24_spec_from_the_tables(self):
        spec = hangulbios.hecon24_spec(hecon_image(), hangulbios.EH24_SIZE)
        self.assertEqual(spec["cell"], [24, 24])
        self.assertEqual(spec["sets"]["I11"]["offset"], 0x3000 + (150 + 19 * 11) * 72)
        self.assertEqual(spec["initial"]["final"][9], "I10")              # ㅘ: 4 + 6
        self.assertEqual(spec["final"]["by_vowel"][10], "F3")

    def test_hecon_needs_its_module(self):
        with self.assertRaises(hangulbios.SpecError):
            hangulbios.hecon16_spec(bytes(0x3000))
        with self.assertRaises(hangulbios.SpecError):
            hangulbios.hecon24_spec(bytes(0x3000), hangulbios.EH24_SIZE)

    def assert_refused(self, fn, *args):
        with self.assertRaises(hangulbios.SpecError) as cm:
            fn(*args)
        return str(cm.exception)

    def test_hecon16_refuses_a_banner_without_the_module(self):
        # the banner alone (zero tables, no header) is not the module: the review's 7,000-byte case
        d = bytearray(7000)
        d[0x100:0x100 + len(hangulbios.HECON_BANNER)] = hangulbios.HECON_BANNER
        self.assertIn("header", self.assert_refused(hangulbios.hecon16_spec, bytes(d)))
        # the banner too early in the file (no room for the header before it)
        self.assert_refused(hangulbios.hecon16_spec, hangulbios.HECON_BANNER + bytes(0x3000))

    def test_hecon16_refuses_broken_modules(self):
        good = hecon_image()
        self.assertTrue(hangulbios.hecon16_spec(good))
        m = 0x200
        cases = {
            "truncated": good[:m + 0x1000],                              # the file ends inside the module
            "short module": good[:m + 0x2000],                           # the header's size runs past the file end
            "header word": good[:m + 2] + b"\x11\x00" + good[m + 4:],
            "entry": good[:m + 7] + b"\x99\x00" + good[m + 9:],
        }
        sel = bytearray(good)
        sel[m + 0x6e:m + 0x83] = bytes(21)                                # every vowel on initial set 0
        cases["selector"] = bytes(sel)
        rows0 = bytearray(good)
        rows0[m + 0x198a + 1] = 0                                         # I0 of no rows
        cases["no rows"] = bytes(rows0)
        tall = bytearray(good)
        tall[m + 0x19c2] = 2 * 12                                         # F0 from row 12, 6 rows: past the cell
        cases["tall"] = bytes(tall)
        gap = bytearray(good)
        struct.pack_into("<H", gap, m + 0x198a + 4 + 2, 0x300)            # I1 does not follow I0
        cases["gap"] = bytes(gap)
        far = bytearray(good)
        struct.pack_into("<H", far, m + 0x198a + 2, 0xf000)              # I0 far outside the module
        cases["out of range"] = bytes(far)
        for name, d in cases.items():
            with self.subTest(name):
                self.assert_refused(hangulbios.hecon16_spec, d)

    def test_hecon24_refuses_other_files(self):
        good = hecon_image()
        # the review's 52-byte blob: the bases and in-range tables, nothing else
        blob = good[0x4f00:0x4f00 + 52]
        self.assert_refused(hangulbios.hecon24_spec, blob, hangulbios.EH24_SIZE)
        self.assertIn("EH24.SYS", self.assert_refused(hangulbios.hecon24_spec, good, hangulbios.EH24_SIZE - 72))
        twice = good[:0x4000] + good[0x4f00:0x4f00 + 52] + good[0x4000 + 52:]
        self.assertIn("once", self.assert_refused(hangulbios.hecon24_spec, twice, hangulbios.EH24_SIZE))
        # the re-review's construction: a 1,000-byte MZ file with the banner, the bases and valid selector bytes, but
        # no valid 16 px generator module around the banner
        fake = bytearray(1000)
        fake[0:2] = b"MZ"
        fake[0x100:0x100 + len(hangulbios.HECON_BANNER)] = hangulbios.HECON_BANNER
        fake[0x300:0x334] = good[0x4f00:0x4f00 + 52]
        self.assertIn("not Daewoo HECON.EXE", self.assert_refused(hangulbios.hecon24_spec, bytes(fake),
                                                                  hangulbios.EH24_SIZE))
        # the same with a valid module: the tables inside the module or in the MZ header are not the program's
        inmod = bytearray(good)
        inmod[0x4f00:0x4f00 + 52] = bytes(52)
        inmod[0x200 + 0x1a00:0x200 + 0x1a00 + 52] = good[0x4f00:0x4f00 + 52]
        self.assertIn("not in the program", self.assert_refused(hangulbios.hecon24_spec, bytes(inmod),
                                                                hangulbios.EH24_SIZE))
        inhead = bytearray(good)
        inhead[0x4f00:0x4f00 + 52] = bytes(52)
        inhead[0x40:0x40 + 52] = good[0x4f00:0x4f00 + 52]
        self.assert_refused(hangulbios.hecon24_spec, bytes(inhead), hangulbios.EH24_SIZE)
        bad = bytearray(good)
        bad[0x4f00 + 10:0x4f00 + 31] = bytes([7] * 21)                    # a final set the file does not have
        self.assert_refused(hangulbios.hecon24_spec, bytes(bad), hangulbios.EH24_SIZE)

    def test_eugene_refuses_broken_tables(self):
        good = eugene_image()
        cut = good[:0xf00 + 100 * 32]                                     # the font runs past the file end
        self.assertIn("outside the file", self.assert_refused(hangulbios.eugene_spec, cut))
        bad = bytearray(good)
        struct.pack_into("<H", bad, 0x300 - 0x100 + 2 * 3, 640 * 9)       # ㅏ on initial set 9
        self.assert_refused(hangulbios.eugene_spec, bytes(bad))
        odd = bytearray(good)
        struct.pack_into("<H", odd, 0x380 - 0x100 + 2 * 3, 900)           # a final set offset off the 896-byte grid
        self.assert_refused(hangulbios.eugene_spec, bytes(odd))
        fin = bytearray(good)
        struct.pack_into("<H", fin, 0x440 - 0x100 + 2 * 2, 33)            # the final table names half a slot
        self.assert_refused(hangulbios.eugene_spec, bytes(fin))
        # random bytes holding nothing of the routines
        import random
        rnd = random.Random(1).randbytes(0x4000)
        self.assert_refused(hangulbios.eugene_spec, rnd)

    def test_maps_refuse_wrong_sizes(self):
        self.assert_refused(hangulbios.eugene_hanja_map, bytes(hangulbios.HANJA_FNT_SIZE - 32))
        self.assert_refused(hangulbios.eugene_hanja_map, bytes(hangulbios.HANJA_FNT_SIZE + 1))
        self.assert_refused(hangulbios.hj24_map, hangulbios.HJ24_SIZE - 72)
        self.assertEqual(len(hangulbios.hj24_map(hangulbios.HJ24_SIZE)), 5780)

    def test_maps(self):
        hj = hangulbios.hj24_map()
        self.assertEqual((len(hj), hj[0], hj[-1][0]), (5780, (1, 0x3000), 5780))
        self.assertIn((893, 0x4F3D), hj)                                  # 伽 CAA1, the first Hanja
        self.assertIn((1800, 0x5927), hj)                                 # 大 D3DE
        a4 = hangulbios.ksrows_map([0xA4])
        self.assertEqual((len(a4), a4[0], a4[51]), (94, (0, 0x3131), (51, 0x3164)))
        self.assertEqual(len(hangulbios.ksrows_map([0xA6])), 68)
        eug = dict(hangulbios.eugene_hanja_map())
        self.assertEqual((eug[1], eug[52 * 96 + 1]), (0x4F3D, 0x3000))   # CAA1, then row A1 after the 52 Hanja rows
        fnt = bytearray(hangulbios.HANJA_FNT_SIZE)
        fnt[0:32] = b"\xff" * 32                                          # the box
        fnt[2 * 32:3 * 32] = b"\xff" * 32                                 # slot 2 (CAA2) holds the box: left out
        left = dict(hangulbios.eugene_hanja_map(bytes(fnt)))
        self.assertNotIn(2, left)
        self.assertIn(1, left)

    def test_the_command_writes_a_map(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = os.path.join(tmp, "a4.map")
            r = subprocess.run([sys.executable, hangulbios.__file__, "ksrows", "--rows", "A4", "-o", out],
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            with open(out) as fh:
                self.assertEqual(fh.readline(), "0 U+3131\n")
            for argv in (["ksrows", "--rows", "20"], ["ksrows", "--rows", "zz"]):
                r = subprocess.run([sys.executable, hangulbios.__file__] + argv + ["-o", out],
                                   capture_output=True, text=True)
                self.assertEqual(r.returncode, 1, r.stderr)
            short = os.path.join(tmp, "HANJA.FNT")
            with open(short, "wb") as fh:
                fh.write(bytes(1000))
            out2 = os.path.join(tmp, "hanja.map")
            for argv in (["eugene-hanja", short], ["hj24", short]):
                r = subprocess.run([sys.executable, hangulbios.__file__] + argv + ["-o", out2],
                                   capture_output=True, text=True)
                self.assertEqual(r.returncode, 1, r.stderr)
                self.assertIn("bytes, not the", r.stderr)
                self.assertFalse(os.path.exists(out2))


if __name__ == "__main__":
    unittest.main()
