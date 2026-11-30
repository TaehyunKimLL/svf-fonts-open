#!/usr/bin/env python3
"""Train the jamohybrid split model (tools/jamonet.py) and export its weights. Training-time only: needs torch and numpy;
the tool and the tests never import this file.

  python3 tools/train_jamohybrid.py --manifest SOURCES.tsv --out DIR [--holdout GROUP ...] [--base 16|32]
      [--epochs N] [--seed N] [--eval GROUP ...] [--sizes 12,16,...]

SOURCES.tsv lists the training data, one source per line (tab separated, '#' comments):
  name  kind  path  group  weight  licence  note
kind:
  svf   a 1 bpp jamo-set SVF (JSET): its composed syllables are the precomposed targets and its pieces the planes
        (the KS X 1001 syllables; 'all' in note: all 11,172)
  npz   arrays cps, jamo (N, 3), pre (N, h, w), planes (N, 3, h, w), optional has_planes (N,) mask: a ground-truth
        set prepared elsewhere (kept outside this repository)
  (further kinds plug in through SOURCES below: a loader gets (path, note, sizes) and returns a list of
   (pre, planes, jamo, mask) arrays, one per size.)
--holdout drops every source of a group from training; --eval measures the trained model on the named groups (all
their syllables with planes) and writes the numbers to DIR/eval.json. DIR/jamohybrid.npz is the exported weights (fp16,
BatchNorm folded); DIR/provenance.json lists every source used with its sha256, size, group, licence and syllables, the
seed, the epochs and this script's arguments. The export is checked against tools/jamonet.py's numpy forward pass
(largest probability difference, DIR/provenance.json "numpy_check").
"""

import argparse
import hashlib
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np  # noqa: E402
import jamonet  # noqa: E402

KS = None


def ks2350():
    global KS
    if KS is None:
        KS = [ord(bytes([0xB0 + i // 94, 0xA1 + i % 94]).decode("euc_kr")) - 0xAC00 for i in range(2350)]
    return KS


def lvt(n):
    return n // 588, (n // 28) % 21, n % 28


# ---- sources ---------------------------------------------------------------------------------------------------

def load_svf(path, note, sizes):
    import jamoset as J
    f = J.parse_svfn(open(path, "rb").read())
    if not f.flags & J.FLAG_JAMO or f.bpp != 1:
        raise ValueError(f"{path}: not a 1 bpp jamo-set face")
    t = J.unpack(f.jset)
    w, h = f.cell_w, f.cell_h
    nb = (w + 7) // 8
    syl = list(range(11172)) if "all" in note.split(",") else ks2350()
    planes = np.zeros((len(syl), 3, h, w), np.uint8)
    cache = {}
    for i, s in enumerate(syl):
        for k, p in enumerate(J.pieces_of(t, 0xAC00 + s)):
            if p == J.BLANK:
                continue
            if p not in cache:
                g = f.glyphs[J.PIECE_BASE + p]
                rows = [int.from_bytes(g[y * nb:(y + 1) * nb], "big") >> (nb * 8 - w) for y in range(h)]
                cache[p] = np.array([[(r >> (w - 1 - x)) & 1 for x in range(w)] for r in rows], np.uint8)
            planes[i, k] = cache[p]
    jamo = np.array([lvt(s) for s in syl], np.int64)
    return [(planes.max(axis=1), planes, jamo, np.ones(len(syl), bool))]


def load_npz(path, note, sizes):
    z = np.load(path, allow_pickle=False)
    mask = z["has_planes"].astype(bool) if "has_planes" in z.files else np.ones(len(z["cps"]), bool)
    if "gt_exact" in z.files:
        mask &= z["gt_exact"].astype(bool)
    return [(z["pre"].astype(np.uint8), z["planes"].astype(np.uint8), z["jamo"].astype(np.int64), mask)]


# ---- composite TrueType labels, rendered at training time ---------------------------------------------------------
# A composite syllable glyph is one component per slot. The whole glyph is loaded and its scaled outline split by the
# components' contour ranges; the whole and each part are rasterised by the same FreeType rasteriser at the same origin.
#   mode m  monochrome rasteriser on the outline hinted by the font's own bytecode, auto-hinter off (what mkfont.py
#           renders for a face)
#   mode g  grey rasteriser on the unhinted outline, a pixel is on at coverage >= 128/255
# planes[k] = part k AND whole; a whole-on pixel no part has goes to the part with the largest coverage there. The
# target is the whole raster, so the labels are what a precomposed face holds at that size. Per font the component
# order is found (Un Batang is initial, final, medial); a component glyph must serve one slot and one jamo only. A
# (font, size, mode) whose pixels decided by the orphan rule exceed 2 % of the ink is not used. Needs fontTools and
# freetype-py at training time only.

TTF_CACHE = None                      # DIR of rendered label npz (--cache); None renders every time
TTF_RECIPE = "split-whole-1"


def open_ttf(path):
    from fontTools.ttLib import TTFont, TTCollection
    p, _, idx = path.partition("#")
    return TTCollection(p, lazy=True).fonts[int(idx or 0)] if p.lower().endswith(".ttc") else TTFont(p, lazy=True)


def ttf_component_order(f):
    """(slots of a 3-component glyph, slots of a 2-component glyph): the position permutation under which no component
    glyph serves two slots or two jamo, per font (NanumGothic, Gulim: initial, medial, final; Un Batang: I, T, V)."""
    import itertools
    cm, g = f.getBestCmap(), f["glyf"]
    best = {}
    for n in (3, 2):
        res = {}
        for perm in itertools.permutations(range(3), n):
            if n == 2 and 2 in perm:
                continue
            owner, clash = {}, 0
            for cp in range(0xAC00, 0xD7A4):
                if cp not in cm or not g[cm[cp]].isComposite():
                    continue
                m = cp - 0xAC00
                js = (m // 588, (m // 28) % 21, m % 28)
                cs = g[cm[cp]].components
                if len(cs) != n or (n == 3) != (js[2] > 0):
                    continue
                for pos, c in enumerate(cs):
                    if owner.setdefault(c.glyphName, (perm[pos], js[perm[pos]])) != (perm[pos], js[perm[pos]]):
                        clash += 1
                        break
            res[perm] = clash
        best[n] = (min(res, key=res.get), res)
    return best[3][0], best[2][0], {str(k): v for k, v in best[3][1].items()}


def ttf_validity(f):
    """The syllables whose composites can carry labels, and the checks that let them (from the research recipe)."""
    cm, g = f.getBestCmap(), f["glyf"]
    order3, order2, clashes = ttf_component_order(f)
    order = {n: i for i, n in enumerate(f.getGlyphOrder())}
    hm = f["hmtx"]
    syl, rep = [], dict(present=0, composite=0, whole_drawn=0, bad_count=0, nested=0, offset_or_transform=0,
                        slot_jamo_clash=0, lsb_ne_xmin=0, contour_mismatch=0)
    owner, seen = {}, set()
    for cp in range(0xAC00, 0xD7A4):
        if cp not in cm:
            continue
        rep["present"] += 1
        gl = g[cm[cp]]
        if not gl.isComposite():
            rep["whole_drawn"] += 1
            continue
        n = cp - 0xAC00
        js = (n // 588, (n // 28) % 21, n % 28)
        comps = gl.components
        if len(comps) != (3 if js[2] else 2):
            rep["bad_count"] += 1
            continue
        if any(g[c.glyphName].isComposite() for c in comps):
            rep["nested"] += 1
            continue
        if any(c.x or c.y or hasattr(c, "transform") for c in comps):
            rep["offset_or_transform"] += 1          # allowed (FreeType applies them); counted
        slots = order3 if js[2] else order2
        clash = False
        for k, c in zip(slots, comps):
            if owner.setdefault(c.glyphName, (k, js[k])) != (k, js[k]):
                clash = True
            if c.glyphName not in seen:
                seen.add(c.glyphName)
                rep["lsb_ne_xmin"] += hm[c.glyphName][1] != getattr(g[c.glyphName], "xMin", 0)
        if clash:
            rep["slot_jamo_clash"] += 1
            continue
        rep["composite"] += 1
        syl.append((cp, js, order[cm[cp]], [order[c.glyphName] for c in comps],
                    [max(g[c.glyphName].numberOfContours, 0) for c in comps], list(slots)))
    rep["component_glyphs"] = len(seen)
    rep["component_order"] = "".join("IMF"[k] for k in order3)
    rep["order_clashes"] = clashes
    return syl, rep


class TTFRaster:
    """FreeType outline rasteriser on a pp x 2 canvas, origin at (pad, pad), baseline at row pp * 2 - pad."""

    def __init__(self, pp):
        import freetype as ft
        from freetype.raw import FT_Outline_New, FT_Outline_Done, FT_Outline_Get_Bitmap, FT_Outline, FT_Bitmap
        self.ft, self.outline_api = ft, (FT_Outline_New, FT_Outline_Done, FT_Outline_Get_Bitmap, FT_Outline, FT_Bitmap)
        self.pp, self.W, self.pad = pp, pp * 2, pp // 2

    def draw(self, pts, tags, ends, flags, gray):
        import ctypes
        import numpy as n
        import freetype as ft
        FT_Outline_New, FT_Outline_Done, FT_Outline_Get_Bitmap, FT_Outline, FT_Bitmap = self.outline_api
        W = self.W
        if not len(pts):
            return n.zeros((W, W), n.uint8)
        o = FT_Outline()
        FT_Outline_New(ft.get_handle(), len(pts), len(ends), ctypes.byref(o))
        for k, (x, y) in enumerate(pts):
            o.points[k].x = int(x) + self.pad * 64
            o.points[k].y = int(y) + self.pad * 64
            o.tags[k] = tags[k]
        for k, e in enumerate(ends):
            o.contours[k] = e
        o.flags = flags
        bm = FT_Bitmap()
        pitch = W if gray else (W + 7) // 8
        buf = (ctypes.c_ubyte * (pitch * W))()
        bm.rows, bm.width, bm.pitch, bm.num_grays = W, W, pitch, 256
        bm.buffer = ctypes.cast(buf, ctypes.POINTER(ctypes.c_ubyte))
        bm.pixel_mode = ft.FT_PIXEL_MODE_GRAY if gray else ft.FT_PIXEL_MODE_MONO
        FT_Outline_Get_Bitmap(ft.get_handle(), ctypes.byref(o), ctypes.byref(bm))
        arr = n.frombuffer(buf, n.uint8).reshape(W, pitch).copy()
        FT_Outline_Done(ft.get_handle(), ctypes.byref(o))
        return arr if gray else n.unpackbits(arr, axis=1)[:, :W]


def ttf_render(path, pp, mode, syl):
    """Split-whole labels of one (font, size, mode): pre (N,h,w), planes (N,3,h,w), jamo (N,3), cps, report."""
    import freetype as ft
    import numpy as n
    p, _, idx = path.partition("#")
    face = ft.Face(p, index=int(idx or 0))
    face.set_pixel_sizes(pp, pp)
    R = TTFRaster(pp)
    W = R.W
    flags = ft.FT_LOAD_NO_BITMAP | ft.FT_LOAD_NO_AUTOHINT | ft.FT_LOAD_TARGET_MONO
    if mode == "g":
        flags |= ft.FT_LOAD_NO_HINTING
    gray = mode == "g"
    N = len(syl)
    pre = n.zeros((N, W, W), n.uint8)
    planes = n.zeros((N, 3, W, W), n.uint8)
    keep = n.ones(N, bool)
    st = dict(contour_mismatch=0, orphan_px=0, orphan_syl=0, part_only_px=0, overlap_px=0, ink_px=0)
    for i, (cp, js, gid, cg, ncs, slots) in enumerate(syl):
        face.load_glyph(gid, flags)
        ol = face.glyph.outline
        pts, tags, ends, of = list(ol.points), list(ol.tags), list(ol.contours), ol.flags
        if len(ends) != sum(ncs):
            st["contour_mismatch"] += 1
            keep[i] = False
            continue
        whole = R.draw(pts, tags, ends, of, gray)
        won = (whole >= 128) if gray else whole.astype(bool)
        parts, cov, ci = [], [], 0
        for nc in ncs:
            p0 = ends[ci - 1] + 1 if ci else 0
            p1 = ends[ci + nc - 1] + 1 if nc else p0
            a = R.draw(pts[p0:p1], tags[p0:p1], [e - p0 for e in ends[ci:ci + nc]], of, gray)
            ci += nc
            cov.append(a)
            parts.append((a >= 128) if gray else a.astype(bool))
        back = n.argsort(slots)                 # component position of each slot
        parts, cov = n.array(parts)[back], n.array(cov)[back]
        u = parts.any(axis=0)
        st["part_only_px"] += int((u & ~won).sum())
        orp = won & ~u
        lab = parts & won
        if orp.any():
            am = cov.astype(n.int32).argmax(axis=0)
            for k in range(len(parts)):
                lab[k] |= orp & (am == k)
            st["orphan_syl"] += 1
            st["orphan_px"] += int(orp.sum())
        st["overlap_px"] += int((lab.sum(axis=0) > 1).sum())
        st["ink_px"] += int(won.sum())
        pre[i] = won
        planes[i, :len(parts)] = lab
    pre, planes = pre[keep], planes[keep]
    syl = [s for s, k in zip(syl, keep) if k]
    # crop to the pp x pp cell mkfont.py lays out: baseline at pp - pp // 6, origin at the left edge, then the smallest
    # shift that keeps all ink in; ink wider or taller than the cell keeps the larger extent (reported)
    ys = n.nonzero(pre.any(axis=(0, 2)))[0]
    xs = n.nonzero(pre.any(axis=(0, 1)))[0]
    base_row = W - R.pad
    y0, x0 = base_row - (pp - pp // 6), R.pad
    h = max(pp, ys[-1] - ys[0] + 1) if len(ys) else pp
    w = max(pp, xs[-1] - xs[0] + 1) if len(xs) else pp
    if len(ys) and ys[0] < y0:
        y0 = ys[0]
    elif len(ys) and ys[-1] >= y0 + h:
        y0 = ys[-1] - h + 1
    if len(xs) and xs[0] < x0:
        x0 = xs[0]
    elif len(xs) and xs[-1] >= x0 + w:
        x0 = xs[-1] - w + 1
    pre = pre[:, y0:y0 + h, x0:x0 + w]
    planes = planes[:, :, y0:y0 + h, x0:x0 + w]
    ink = max(st["ink_px"], 1)
    rep = dict(pp=pp, mode=mode, syllables=len(syl), cell=[int(w), int(h)],
               orphan_px_share=st["orphan_px"] / ink, part_only_px_share=st["part_only_px"] / ink,
               overlap_px_share=st["overlap_px"] / ink, orphan_syllables=st["orphan_syl"] / max(len(syl), 1),
               contour_mismatch=st["contour_mismatch"])
    return dict(cps=n.array([s[0] for s in syl], n.int32), jamo=n.array([s[1] for s in syl], n.int8),
                pre=pre, planes=planes), rep


def load_ttf(path, note, sizes):
    """Composite TrueType source. path: the font file, `#n` for a face of a collection. note: `key=value` pairs
    separated by semicolons (commas inside a value are kept):
    sel=all|ks|nonks (default all), modes=m|g|mg (default mg), sizes=9,12,24 (default: --sizes), max_orphan=0.02,
    cap=N (the most syllables kept per size and mode, evenly spaced, default 2350). --cache keeps each render in
    DIR as npz so a fold retrains without rendering again."""
    opts = dict(kv.split("=", 1) for kv in note.replace(" ", "").split(";") if "=" in kv)
    sel = opts.get("sel", "all")
    modes = opts.get("modes", "mg")
    want = [int(x) for x in opts["sizes"].split(",")] if "sizes" in opts else sizes
    max_orphan = float(opts.get("max_orphan", 0.02))
    cap = int(opts.get("cap", 2350))
    if not want:
        raise ValueError(f"{path}: a ttf source needs --sizes or sizes= in its note")
    plan = [(pp, mode) for pp in want for mode in modes]
    cached = [ttf_cache_path(path, pp, mode, sel, cap) for pp, mode in plan]
    if TTF_CACHE and all(c and os.path.exists(c) for c in cached):
        return _ttf_from_cache(cached, max_orphan, path)          # a machine without the fonts trains from labels
    doc = open_ttf(path)
    syl, rep = ttf_validity(doc)
    ks = set(ks2350_cps())
    if sel == "ks":
        syl = [s for s in syl if s[0] in ks]
    elif sel == "nonks":
        syl = [s for s in syl if s[0] not in ks]
    if not syl:
        raise ValueError(f"{path}: no composite syllable ({rep})")
    if cap and len(syl) > cap:                     # evenly spaced, so the KS and the other syllables both stay
        keep = sorted({round(i * (len(syl) - 1) / (cap - 1)) for i in range(cap)})
        syl = [syl[i] for i in keep]
    out = []
    for (pp, mode), cpath in zip(plan, cached):
        if cpath and os.path.exists(cpath):
            d, meta = _ttf_read(cpath)
        else:
            d, meta = ttf_render(path, pp, mode, syl)
            meta.update(source_order=rep["component_order"], source_composite=rep["composite"], sel=sel,
                        source_sha256=sha256(path.partition("#")[0]),
                        source_bytes=os.path.getsize(path.partition("#")[0]))
            if cpath:                             # every render is cached, a dropped one too, so the cache is complete
                np.savez_compressed(cpath, cps=d["cps"], jamo=d["jamo"], pre=d["pre"], planes=d["planes"],
                                    meta=np.array(json.dumps(meta)))
        if meta["orphan_px_share"] + meta["part_only_px_share"] > max_orphan:
            print(f"{path} {pp}{mode}: {meta['orphan_px_share'] + meta['part_only_px_share']:.3f} of the ink "
                  f"decided by rule, dropped", flush=True)
            continue
        out.append((f"{pp}{mode}", d["pre"], d["planes"], d["jamo"].astype(np.int64),
                    np.ones(len(d["pre"]), bool)))
    if not out:
        raise ValueError(f"{path}: every size/mode dropped")
    return out


def _ttf_read(cpath):
    z = np.load(cpath, allow_pickle=False)
    return dict(cps=z["cps"], jamo=z["jamo"], pre=z["pre"], planes=z["planes"]), json.loads(str(z["meta"]))


def _ttf_from_cache(cpaths, max_orphan, path):
    out = []
    for cpath in cpaths:
        d, meta = _ttf_read(cpath)
        if meta["orphan_px_share"] + meta["part_only_px_share"] > max_orphan:
            continue
        out.append((f"{meta['pp']}{meta['mode']}", d["pre"], d["planes"], d["jamo"].astype(np.int64),
                    np.ones(len(d["pre"]), bool)))
    if not out:
        raise ValueError(f"{path}: every size/mode dropped")
    return out


def ttf_cache_path(path, pp, mode, sel, cap):
    if not TTF_CACHE:
        return None
    # the key is the font's path string, not its bytes: a machine without the fonts still finds the cache
    key = hashlib.sha256(f"{TTF_RECIPE}|{path}|{pp}|{mode}|{sel}|{cap}".encode())
    stem = os.path.basename(path.partition("#")[0]).replace(" ", "_")
    return os.path.join(TTF_CACHE, f"{os.path.splitext(stem)[0]}-{key.hexdigest()[:16]}.npz")


def ks2350_cps():
    return [0xAC00 + s for s in ks2350()]


SOURCES = {"svf": load_svf, "npz": load_npz, "ttf": load_ttf}


def read_manifest(path):
    out = []
    for line in open(path, encoding="utf-8"):
        if not line.strip() or line.startswith("#"):
            continue
        f = line.rstrip("\n").split("\t")
        f += [""] * (7 - len(f))
        name, kind, p, group, weight, licence, note = f[:7]
        out.append(dict(name=name, kind=kind, path=os.path.expanduser(p), group=group, weight=float(weight or 1),
                        licence=licence, note=note))
    return out


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def source_file_id(path, kind, note, sizes):
    """(sha256, bytes) of a source file; for a ttf source whose file is absent locally, the hash its renders carry."""
    p = path.partition("#")[0]
    if os.path.exists(p):
        return sha256(p), os.path.getsize(p)
    opts = dict(kv.split("=", 1) for kv in note.replace(" ", "").split(";") if "=" in kv)
    want = [int(x) for x in opts["sizes"].split(",")] if "sizes" in opts else sizes
    for pp in want:
        for mode in opts.get("modes", "mg"):
            c = ttf_cache_path(path, pp, mode, opts.get("sel", "all"), int(opts.get("cap", 2350)))
            if c and os.path.exists(c):
                meta = _ttf_read(c)[1]
                return meta["source_sha256"], meta["source_bytes"]
    raise ValueError(f"{path}: not found and no cached render names its hash")


# ---- model (torch) ------------------------------------------------------------------------------------------------

def make_model(base, cdim, cond, stages=4, ppem=False, coord=False):
    import torch.nn as nn
    import torch
    import torch.nn.functional as F

    def block(cin, cout):
        return nn.Sequential(nn.Conv2d(cin, cout, 3, padding=1), nn.BatchNorm2d(cout), nn.ReLU(inplace=True),
                             nn.Conv2d(cout, cout, 3, padding=1), nn.BatchNorm2d(cout), nn.ReLU(inplace=True))

    class UNet(nn.Module):
        def __init__(self):
            super().__init__()
            self.cond, self.stages, self.ppem, self.coord = cond, stages, ppem, coord
            cin = 1 + (2 if coord else 0) + (cdim if cond else 0)
            if cond:
                self.eL, self.eV, self.eT = nn.Embedding(19, cdim), nn.Embedding(21, cdim), nn.Embedding(28, cdim)
                self.bott = nn.Linear(cdim, base << (stages - 1))
                if ppem:
                    self.eP = nn.Embedding(40, cdim)
            self.enc = nn.ModuleList()
            for i in range(1, stages):
                o = base << (i - 1)
                self.enc.append(block(cin, o))
                cin = o
            self.b = block(cin, base << (stages - 1))
            self.dec = nn.ModuleList()
            for i in range(stages - 1, 0, -1):
                self.dec.append(block(2 * (base << (i - 1)), base << (i - 1)))
            self.up = nn.ModuleList([nn.ConvTranspose2d(base << i, base << (i - 1), 2, 2)
                                     for i in range(stages - 1, 0, -1)])
            self.out = nn.Conv2d(base, 3, 1)

        def forward(self, x, lvt, ppem_ids=None):
            S0 = x.shape[2]                               # the input's own side; the output is cropped back to it
            need = 1 << (self.stages - 1)                 # the deepest pool needs a multiple of 2^(stages-1)
            if S0 % need:
                pad = need - S0 % need
                x = F.pad(x, (0, pad, 0, pad))
            S = x.shape[2]                                # the padded side the layers see
            if self.coord:
                g = torch.linspace(-1, 1, S, device=x.device)
                gy, gx = torch.meshgrid(g, g, indexing="ij")
                x = torch.cat([x, gy[None, None].expand(x.shape[0], 1, S, S),
                               gx[None, None].expand(x.shape[0], 1, S, S)], 1)
            if self.cond:
                c = self.eL(lvt[:, 0]) + self.eV(lvt[:, 1]) + self.eT(lvt[:, 2])
                if self.ppem:
                    c = c + self.eP(torch.clamp(ppem_ids, 0, 39))
                x = torch.cat([x, c[:, :, None, None].expand(-1, -1, x.shape[2], x.shape[3])], 1)
            skips = []
            for blk in self.enc:
                x = blk(x)
                skips.append(x)
                x = F.max_pool2d(x, 2)
            b = self.b(x)
            if self.cond:
                b = b + self.bott(c)[:, :, None, None]
            for u, blk, skip in zip(self.up, self.dec, reversed(skips)):
                y = u(b)
                if y.shape[2:] != skip.shape[2:]:          # an odd canvas side: the skip loses the pooled row/column
                    skip = skip[:, :, :y.shape[2], :y.shape[3]]
                b = blk(torch.cat([y, skip], 1))
            return self.out(b)[:, :, :S0, :S0]
    return UNet()


def export(model, base, cdim, cond, path, extra, dtype=np.float16):
    """Fold BatchNorm into the convolutions and write the jamonet-1 weights (fp16; float32 for the parity check)."""
    import torch
    sd = {}
    m = model.eval()
    stages = m.stages
    names = [f"e{i}" for i in range(1, stages)] + ["b"] + [f"d{i}" for i in range(stages - 1, 0, -1)]
    for name in names:
        seq = {"b": m.b}.get(name, None)
        if seq is None:
            if name.startswith("e"):
                seq = m.enc[int(name[1:]) - 1]
            else:
                seq = m.dec[stages - 1 - int(name[1:])]
        for i, (ci, bi) in enumerate(((0, 1), (3, 4))):
            conv, bn = seq[ci], seq[bi]
            s = bn.weight / torch.sqrt(bn.running_var + bn.eps)
            sd[f"{name}.{i}.w"] = (conv.weight * s[:, None, None, None]).detach().cpu().numpy()
            sd[f"{name}.{i}.b"] = ((conv.bias - bn.running_mean) * s + bn.bias).detach().cpu().numpy()
    for i, layer in enumerate(m.up):
        name = f"u{stages - 1 - i}"
        sd[f"{name}.w"] = layer.weight.detach().cpu().numpy()
        sd[f"{name}.b"] = layer.bias.detach().cpu().numpy()
    sd["out.w"] = m.out.weight.detach().cpu().numpy()
    sd["out.b"] = m.out.bias.detach().cpu().numpy()
    if cond:
        for name in ("eL", "eV", "eT"):
            sd[name] = getattr(m, name).weight.detach().cpu().numpy()
        sd["bott.w"] = m.bott.weight.detach().cpu().numpy()
        sd["bott.b"] = m.bott.bias.detach().cpu().numpy()
        if m.ppem:
            sd["eP"] = m.eP.weight.detach().cpu().numpy()
    meta = dict(format="jamonet-1", base=base, cdim=cdim, cond=cond, canvas=32, stages=stages,
                ppem=bool(m.ppem), coord=bool(m.coord), **extra)
    np.savez_compressed(path, meta=np.array(json.dumps(meta)), **{k: v.astype(dtype) for k, v in sd.items()})


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--holdout", nargs="*", default=[])
    ap.add_argument("--eval", nargs="*", default=[])
    ap.add_argument("--base", type=int, default=32)
    ap.add_argument("--cdim", type=int, default=16)
    ap.add_argument("--no-cond", action="store_true")
    ap.add_argument("--stages", type=int, default=4, help="U-Net stages: 4 is e1 e2 e3 b (the shipped one)")
    ap.add_argument("--ppem", action="store_true", help="condition on the source cell height (px) as well")
    ap.add_argument("--coord", action="store_true", help="two extra input channels: normalised x and y")
    ap.add_argument("--epochs", type=int, default=20)
    ap.add_argument("--batch", type=int, default=128)
    ap.add_argument("--lr", type=float, default=2e-3)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--sizes", default="", help="pixel sizes for sources that render (passed to the loaders)")
    ap.add_argument("--cache", default="", help="DIR of rendered label npz, so retraining needs no fonts")
    ap.add_argument("--mix-faces", type=int, default=1,
                    help="faces per batch: the batch is built from this many faces of the same canvas side and scale "
                         "(batch // N rows each; 1 = one face per batch, the v1 sampler). One face per batch with "
                         "BatchNorm under-fits sparse pixel faces (research/e1 report 5)")
    ap.add_argument("--lineage-frac", type=float, default=1.0,
                    help="keep this fraction of the whole groups (lineages), seeded; the learning curve")
    a = ap.parse_args()
    import torch
    import torch.nn.functional as F
    torch.manual_seed(a.seed)
    np.random.seed(a.seed)
    global TTF_CACHE
    TTF_CACHE = os.path.expanduser(a.cache) or None
    if TTF_CACHE:
        os.makedirs(TTF_CACHE, exist_ok=True)
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    sizes = [int(x) for x in a.sizes.split(",") if x]
    os.makedirs(a.out, exist_ok=True)
    t0 = time.time()
    srcs = read_manifest(a.manifest)
    if a.lineage_frac < 1.0:                     # whole lineages only: no face of a kept lineage is split
        names = sorted({s["group"] for s in srcs if s["group"] not in a.holdout})
        rng0 = np.random.default_rng(a.seed + 977)
        keep = {names[i] for i in np.nonzero(rng0.random(len(names)) < a.lineage_frac)[0]}
        srcs = [s for s in srcs if s["group"] in a.holdout or s["group"] in keep]
        print(f"lineages: {len(keep)} of {len(names)} kept", flush=True)
    groups, prov = [], []
    evalsets = {}
    for s in srcs:
        use = s["group"] not in a.holdout
        want_eval = s["group"] in a.eval
        if not use and not want_eval:
            continue
        parts = SOURCES[s["kind"]](s["path"], s["note"], sizes)
        n_syl = 0
        for part in parts:
            label, pre, planes, jamo, mask = (part if len(part) == 5 else ("",) + tuple(part))
            pre, planes, jamo = pre[mask], planes[mask], jamo[mask]
            n_syl += len(pre)
            if want_eval:
                evalsets.setdefault(s["group"], []).append((s["name"] + label, pre, planes, jamo))
            if use:
                # the canvas holds 0 / 1 only: kept as uint8 (a training sample is 4 KB, not 16 KB)
                x, geom = jamonet.to_canvas(pre.astype(np.float32))
                y, _ = jamonet.to_canvas(planes.astype(np.float32))
                groups.append(dict(name=s["name"], k=geom[0], x=torch.from_numpy((x[:, None] > 0).astype(np.uint8)),
                                   y=torch.from_numpy((y > 0).astype(np.uint8)), lvt=torch.from_numpy(jamo),
                                   ppem=torch.full((len(pre),), int(pre.shape[1]), dtype=torch.long),
                                   w=s["weight"]))
        if use:
            sha, nbytes = source_file_id(s["path"], s["kind"], s["note"], sizes)
            prov.append(dict(name=s["name"], kind=s["kind"], file=os.path.basename(s["path"]), sha256=sha,
                             bytes=nbytes, group=s["group"], weight=s["weight"],
                             licence=s["licence"], note=s["note"], syllables=n_syl))
    model = make_model(a.base, a.cdim, not a.no_cond, a.stages, a.ppem, a.coord).to(dev)
    opt = torch.optim.AdamW(model.parameters(), lr=a.lr, weight_decay=1e-4)
    total = sum(len(g["x"]) for g in groups)
    per_epoch = max(1, total // a.batch)
    sched = torch.optim.lr_scheduler.OneCycleLR(opt, a.lr, total_steps=a.epochs * per_epoch)
    probs = np.array([len(g["x"]) * g["w"] for g in groups], float)
    probs /= probs.sum()
    if dev == "cuda":
        torch.cuda.reset_peak_memory_stats()
    losses = []
    mixed_batches = 0                            # batches that held more than one face
    for ep in range(a.epochs):
        model.train()
        tot = 0.0
        for _ in range(per_epoch):
            g = groups[np.random.choice(len(groups), p=probs)]
            gs = [g]
            if a.mix_faces > 1:
                # more faces of the same canvas side and scale, drawn like the first (by rows x weight); a face that
                # is alone on its canvas keeps a one-face batch. Up to 8 tries per extra slot.
                for _ in range(8 * (a.mix_faces - 1)):
                    if len(gs) >= a.mix_faces:
                        break
                    g2 = groups[np.random.choice(len(groups), p=probs)]
                    if g2["x"].shape[2:] == g["x"].shape[2:] and g2["k"] == g["k"]:
                        gs.append(g2)
            mixed_batches += len(gs) > 1
            per = a.batch // len(gs)
            sel = [(h, torch.randint(0, len(h["x"]), (per if i < len(gs) - 1 else a.batch - per * (len(gs) - 1),)))
                   for i, h in enumerate(gs)]
            xb = torch.cat([h["x"][ix] for h, ix in sel]).float()
            yb = torch.cat([h["y"][ix] for h, ix in sel]).float()
            dy, dx = (np.random.randint(-1, 2, 2) * g["k"]).tolist()
            xb, yb = torch.roll(xb, (dy, dx), (2, 3)), torch.roll(yb, (dy, dx), (2, 3))
            xb, yb = xb.to(dev), yb.to(dev)
            lv = torch.cat([h["lvt"][ix] for h, ix in sel]).to(dev)
            pp = torch.cat([h["ppem"][ix] for h, ix in sel]).to(dev)
            logit = model(xb, lv, pp)
            m = (xb > 0).expand_as(logit).float()
            loss = (F.binary_cross_entropy_with_logits(logit, yb, reduction="none") * m).sum() / m.sum()
            opt.zero_grad()
            loss.backward()
            opt.step()
            sched.step()
            tot += loss.item()
        losses.append(round(tot / per_epoch, 5))
        print(f"epoch {ep + 1}/{a.epochs} loss {losses[-1]}", flush=True)
    train_s = time.time() - t0
    wpath = os.path.join(a.out, "jamohybrid.npz")
    export(model, a.base, a.cdim, not a.no_cond, wpath,
           dict(seed=a.seed, epochs=a.epochs, holdout=a.holdout, trained=time.strftime("%Y-%m-%d")))
    # parity: the numpy forward pass of the exported weights against torch, on a training sample (always) and the eval
    # sets; once with the float32 export (the numpy code itself) and once with the fp16 file (the shipped rounding).
    model.eval()
    # full float32 on the GPU for the comparison (TF32 convolutions round to 10-bit mantissas)
    torch.backends.cudnn.allow_tf32 = False
    torch.backends.cuda.matmul.allow_tf32 = False
    p32 = os.path.join(a.out, "parity-fp32.npz")
    export(model, a.base, a.cdim, not a.no_cond, p32, {}, np.float32)
    net, net32 = jamonet.Model(wpath), jamonet.Model(p32)
    os.remove(p32)
    rng = np.random.default_rng(a.seed)
    sample = []
    for g in groups:
        idx = rng.choice(len(g["x"]), min(64, len(g["x"])), replace=False)
        sample.append((g["x"][idx].numpy()[:, 0], g["lvt"][idx].numpy(), g["ppem"][idx].numpy()))
    parity = dict(syllables=0, ink_pixels=0, max_prob_diff_fp32=0.0, max_prob_diff_fp16=0.0, label_flips_fp16=0)
    for xs, lv, pe in sample:
        with torch.no_grad():
            tprob = torch.sigmoid(model(torch.from_numpy(xs[:, None].astype(np.float32)).to(dev),
                                        torch.from_numpy(lv).to(dev),
                                        torch.from_numpy(pe).to(dev))).cpu().numpy()
        for key, nt in (("fp32", net32), ("fp16", net)):
            nprob = 1 / (1 + np.exp(-np.clip(nt.forward(xs[:, None].astype(np.float32), lv, pe), -60, 60)))
            ink = (xs > 0)[:, None].repeat(3, 1)
            parity[f"max_prob_diff_{key}"] = max(parity[f"max_prob_diff_{key}"], float(np.abs(nprob - tprob)[ink].max()))
            if key == "fp16":
                parity["label_flips_fp16"] += int(((nprob > 0.5) != (tprob > 0.5))[ink].sum())
                parity["ink_pixels"] += int(ink.sum())
        parity["syllables"] += len(xs)
    res = {}
    worst = 0.0
    for gname, items in evalsets.items():
        rows = []
        for name, pre, planes, jamo in items:
            prob, prop = jamonet.predict(net, pre, jamo)
            with torch.no_grad():
                x, geom = jamonet.to_canvas(pre[:256].astype(np.float32))
                tl = model(torch.from_numpy(x[:, None]).to(dev), torch.from_numpy(jamo[:256]).to(dev),
                           torch.full((min(256, len(pre)),), int(pre.shape[1]), dtype=torch.long, device=dev))
                tp = jamonet.from_canvas(torch.sigmoid(tl).cpu().numpy(), pre.shape[1], pre.shape[2], geom)
            worst = max(worst, float(np.abs(tp - prob[:256]).max()))
            ink = pre.astype(bool)
            ok = ((prop.astype(bool) == planes.astype(bool)).all(axis=1) & ink).sum() / ink.sum()
            exact = int(((prop.astype(bool) & ink[:, None]) == planes.astype(bool)).all(axis=(1, 2, 3)).sum())
            rows.append(dict(face=name, syllables=len(pre), label_acc=round(float(ok), 4), exact=exact))
        res[gname] = rows
        print(gname, rows, flush=True)
    info = dict(sources=prov, holdout=a.holdout, seed=a.seed, epochs=a.epochs, base=a.base, cdim=a.cdim,
                cond=not a.no_cond, stages=a.stages, ppem=bool(a.ppem), coord=bool(a.coord),
                lineage_frac=a.lineage_frac, mix_faces=a.mix_faces,
                mixed_batch_share=round(mixed_batches / (a.epochs * per_epoch), 4), params=int(sum(p.numel() for p in model.parameters())), train_seconds=round(train_s, 1),
                device=torch.cuda.get_device_name(0) if dev == "cuda" else "cpu",
                gpu_peak_mib=round(torch.cuda.max_memory_allocated() / 2 ** 20) if dev == "cuda" else None,
                loss=losses, numpy_check=dict(training_sample=parity, eval_max_abs_prob_diff=worst),
                folded_params=net.params, weights_sha256=sha256(wpath),
                weights_bytes=os.path.getsize(wpath), argv=sys.argv[1:],
                command="python3 tools/train_jamohybrid.py " + " ".join(sys.argv[1:]))
    json.dump(info, open(os.path.join(a.out, "provenance.json"), "w"), indent=1)
    json.dump(res, open(os.path.join(a.out, "eval.json"), "w"), indent=1)
    print("done", a.out, info["params"], "params", info["train_seconds"], "s, parity", parity, flush=True)


if __name__ == "__main__":
    main()
