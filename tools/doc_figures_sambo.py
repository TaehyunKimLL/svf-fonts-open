#!/usr/bin/env python3
"""The sample images of docs/recipes/sambo-elite.md and .ko.md (the TriGem / Sambo "ELITE" Hangul display card).

  python3 -I tools/doc_figures_sambo.py --roms DIR [--out DIR] [--check]

--roms is the folder holding the card's seven EPROM dumps under the names the recipe gives
(M27512@DIP28_ELITE_U18.BIN, M27128A@DIP28_ELITE_U19.BIN, M27512@DIP28_ELITE_U21.BIN .. U25.BIN); no path is written in
the script. The dumps are read as data by the recipe's commands, run as subprocesses with `python3 -I` in a temporary
directory:

  sambo-elite-text.png      four lines drawn with the syllables composed by `rawcarve.py compose --spec sambo-elite
                            --syllables all` (bdfface.py, only the sample's characters), the Hangul-mode English font
                            of U19 and the symbols / Hanja of U21-U25 (`cut`, `region --unit 16`, `bdf --code johab`,
                            mkfont.py --only-listed), drawn as tools/doc_figures_windows.py draws (x2, no metadata)
  sambo-elite-u18-row.png   U18's 64 cells of initial ㄱ (Johab vowel codes 0..31, without and with a final), x2
  sambo-elite-u19-finals.png  U19's first set of 32 finals (Johab final codes 0..31), x2
  sambo-elite-hanja.png     the first 64 Hanja of the joined U21-U25 region (Johab E031..), x2

Needs Pillow (mkfont.py, for the symbol and Hanja face).
"""

import argparse
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
if HERE not in sys.path:  # python -I drops the script's directory
    sys.path.insert(0, HERE)
import doc_figures_windows as W  # noqa: E402

U18, U19 = "M27512@DIP28_ELITE_U18.BIN", "M27128A@DIP28_ELITE_U19.BIN"
KANJI = tuple(f"M27512@DIP28_ELITE_U{u}.BIN" for u in (21, 22, 23, 24, 25))
LINES = ("다람쥐 헌 쳇바퀴에 타고파",
         "똠방각하 펲시콜라 쀍 햏 (조합형)",
         "The quick brown fox jumps over 0123",
         "大韓民國 漢字 歌伽佳 ※☆★○●◎◇◆□■△▲→←↑↓")
SCALE = 2


def faces(roms, tmp):
    """[symbol and Hanja face, precomposed face] by the recipe's commands."""
    def o(n):
        return os.path.join(tmp, n)

    sample = o("sample.txt")
    with open(sample, "w", encoding="utf-8") as fh:
        fh.write("".join(LINES))
    W.tool("rawcarve.py", "region", os.path.join(roms, U18), os.path.join(roms, U19), "-o", o("elite-hangul.bin"))
    W.tool("rawcarve.py", "eng", os.path.join(roms, U19), "--offset", "0x2000", "--count", 128, "--invert",
           "-o", o("elite-eng.bin"))
    W.tool("rawcarve.py", "compose", o("elite-hangul.bin"), "--spec", "sambo-elite", "--syllables", "all",
           "--ascent", 14, "-o", o("elite-hangul-all.bdf"))
    W.tool("rawcarve.py", "bdf", o("elite-eng.bin"), "--glyph", "8x16", "--chars", "ascii", "--ascent", 14,
           "-o", o("elite-ascii.bdf"))
    face = o("face.svf")
    W.tool("bdfface.py", "--hangul", o("elite-hangul-all.bdf"), "--ascii", o("elite-ascii.bdf"), "--cell", "16x16",
           "--chars-from", sample, "-o", face)
    groups = []
    for name in KANJI:
        for half, off in (("l", 0), ("r", 0x8000)):
            W.tool("rawcarve.py", "cut", os.path.join(roms, name), "--offset", off, "--length", 0x8000,
                   "-o", o(f"{name}.{half}"))
        groups += ["--group", o(f"{name}.l"), o(f"{name}.r")]
    W.tool("rawcarve.py", "region", *groups, "--unit", 16, "-o", o("elite-kanji.bin"))
    W.tool("rawcarve.py", "bdf", o("elite-kanji.bin"), "--glyph", "16x16", "--order", "strips", "--chars",
           "ks-nonhangul", "--grid", "0xD8,0x00,256", "--code", "johab", "--ascent", 14, "-o", o("elite-symhanja.bdf"))
    syms = o("symbols.txt")
    with open(syms, "w", encoding="utf-8") as fh:
        fh.write("".join(sorted(set(LINES[3]) - {" "})))
    sface = o("symbols.svf")
    W.tool("mkfont.py", o("elite-symhanja.bdf"), sface, "--size", 16, "--bpp", 1, "--unicode", "file:" + syms,
           "--only-listed")
    return [sface, face]


def sheet(path, offset, count, cols, tmp, invert):
    """binscan.py render's PNG of @p count 16x16 strip glyphs from @p offset of @p path."""
    png = os.path.join(tmp, "sheet.png")
    W.tool("binscan.py", "render", path, "--offset", offset, "--glyph", "16x16", "--order", "strips",
           *(["--invert"] if invert else []), "--count", count, "--cols", cols, "--scale", SCALE, "--png", png)
    with open(png, "rb") as fh:
        return fh.read()


def render(roms):
    out = {}
    need = (U18, U19) + KANJI
    if not all(os.path.isfile(os.path.join(roms, f)) for f in need):
        print("skipped: --roms needs " + ", ".join(need))
        return out
    saved = W.LINES
    W.LINES = LINES
    try:
        with tempfile.TemporaryDirectory() as tmp:
            chain = faces(roms, tmp)
            out["sambo-elite-text.png"] = W.draw(chain)
            out["sambo-elite-u18-row.png"] = sheet(os.path.join(tmp, "elite-hangul.bin"), 2 * 64 * 32, 64, 32, tmp,
                                                   True)
            out["sambo-elite-u19-finals.png"] = sheet(os.path.join(roms, U19), 0, 32, 32, tmp, True)
            out["sambo-elite-hanja.png"] = sheet(os.path.join(tmp, "elite-kanji.bin"), (0x800 + 0x31) * 32, 64, 32,
                                                 tmp, False)
    finally:
        W.LINES = saved
    for png, data in out.items():
        print(f"{png}: {len(data)} bytes")
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--roms", required=True, help="the folder with the seven ELITE EPROM dumps (read as data)")
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images", "recipes", "sambo-elite"))
    ap.add_argument("--check", action="store_true", help="compare with the files in --out instead of writing")
    args = ap.parse_args(argv)
    images = render(args.roms)
    if not images:
        ap.error("no image could be drawn from --roms")
    return W.write_or_check(images, args.out, args.check)


if __name__ == "__main__":
    sys.exit(main())
