# -*- coding: utf-8 -*-
"""把 5 张姿势图拆成透明底部件：主体抠图 + 火焰 + 散落小道具。"""
from PIL import Image, ImageFilter
import numpy as np, os, json
from collections import deque

SRC = os.path.join(os.path.dirname(__file__), "..", "..", "捣蛋鬼_姿势图鉴", "assets")
OUT = os.path.join(os.path.dirname(__file__), "..", "parts")
os.makedirs(OUT, exist_ok=True)


def bg_mask(kind, rgb):
    r, g, b = rgb[..., 0].astype(np.int16), rgb[..., 1].astype(np.int16), rgb[..., 2].astype(np.int16)
    mn = rgb.min(axis=2).astype(np.int16)
    mx = rgb.max(axis=2).astype(np.int16)
    if kind == "white":
        base = (mn > 178) & ((mx - mn) < 60)
        halo = (r > 220) & (g > 198) & (b > 128) & (r - b >= 14) & (r - b < 120) & (g - b >= 6)
        return base | halo
    if kind == "sky":
        return (mn > 215) | ((b > 225) & (g > 175) & (r < 210))
    if kind == "purple":
        return (b > 55) & (r > g + 5) & (b > r + 20)
    if kind == "cream":
        return (r > 238) & (g > 210) & (b > 190) & ((r - b) < 55)
    if kind == "cream":
        return (r > 238) & (g > 210) & (b > 190) & ((r - b) < 55)
    raise ValueError(kind)


def flood_border(cand):
    reach = np.zeros_like(cand)
    reach[0] = cand[0]; reach[-1] = cand[-1]; reach[:, 0] = cand[:, 0]; reach[:, -1] = cand[:, -1]
    while True:
        new = reach.copy()
        new[1:] |= reach[:-1]; new[:-1] |= reach[1:]
        new[:, 1:] |= reach[:, :-1]; new[:, :-1] |= reach[:, 1:]
        new &= cand
        if (new == reach).all():
            return reach
        reach = new


def strip_from_outside(mask, bad):
    """把与透明区域连通的 bad 像素从 mask 中剔除（残留底晕 / 地面阴影）。"""
    passable = mask & bad
    if not passable.any():
        return mask
    inv = ~mask
    nb = np.zeros_like(mask)
    nb[1:] |= inv[:-1]; nb[:-1] |= inv[1:]; nb[:, 1:] |= inv[:, :-1]; nb[:, :-1] |= inv[:, 1:]
    grown = passable & nb
    while True:
        new = grown.copy()
        new[1:] |= grown[:-1]; new[:-1] |= grown[1:]
        new[:, 1:] |= grown[:, :-1]; new[:, :-1] |= grown[:, 1:]
        new &= passable
        if (new == grown).all():
            break
        grown = new
    return mask & ~grown


def flood_seeds(cand, seeds):
    reach = np.zeros_like(cand)
    h, w = cand.shape
    for y, x in seeds:
        if 0 <= y < h and 0 <= x < w and cand[y, x]:
            reach[y, x] = True
    while True:
        new = reach.copy()
        new[1:] |= reach[:-1]; new[:-1] |= reach[1:]
        new[:, 1:] |= reach[:, :-1]; new[:, :-1] |= reach[:, 1:]
        new &= cand
        if (new == reach).all():
            return reach
        reach = new


def label_half(fg):
    h, w = fg.shape
    small = fg[: h // 2 * 2, : w // 2 * 2].reshape(h // 2, 2, w // 2, 2).mean(axis=(1, 3)) > 0.5
    sh, sw = small.shape
    lab = np.zeros((sh, sw), dtype=np.int32)
    stats = []
    cur = 0
    for y in range(sh):
        row = small[y]
        for x in range(sw):
            if not row[x] or lab[y, x]:
                continue
            cur += 1
            q = deque([(y, x)])
            lab[y, x] = cur
            area = 0; minx = maxx = x; miny = maxy = y
            while q:
                cy, cx = q.popleft(); area += 1
                if cx < minx: minx = cx
                if cx > maxx: maxx = cx
                if cy < miny: miny = cy
                if cy > maxy: maxy = cy
                for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
                    if 0 <= ny < sh and 0 <= nx < sw and small[ny, nx] and not lab[ny, nx]:
                        lab[ny, nx] = cur; q.append((ny, nx))
            stats.append({"id": cur, "area": area * 4, "bbox": [minx * 2, miny * 2, maxx * 2 + 2, maxy * 2 + 2]})
    return lab, stats


def smooth_alpha(mask, blur=0.7, erode=True):
    a = Image.fromarray((mask.astype(np.uint8) * 255), "L")
    if erode:
        a = a.filter(ImageFilter.MinFilter(3))
    a = a.filter(ImageFilter.GaussianBlur(blur))
    return a


def save_rgba(rgb, alpha, box, path):
    x0, y0, x1, y1 = box
    a = np.asarray(alpha)[y0:y1, x0:x1]
    out = np.dstack([rgb[y0:y1, x0:x1], a]).astype(np.uint8)
    Image.fromarray(out, "RGBA").save(path, optimize=True)


CONF = [
    ("pose_02_skate_confetti.png", "white", "cut_02_skate", True),
    ("pose_03_halloween_skate.png", "purple", "cut_03_halo_skate", True),
    ("pose_04_hot_balloon.png", "sky", "cut_04_balloon", True),
    ("pose_05_jetpack.png", "white", "cut_05_jetpack", True),
    ("pose_06_halloween_candy.png", "white", "cut_06_candy", True),
    ("pose_07_unicycle.png", "white", "cut_07_unicycle", True),
    ("pose_08_donut.png", "cream", "cut_08_donut", True),
    ("pose_09_lollipop.png", "white", "cut_09_lollipop", True),
]

meta = {"parts": {}, "props": [], "flames": []}
for fn, kind, name, want_props in CONF:
    im = Image.open(os.path.join(SRC, fn)).convert("RGB")
    rgb = np.asarray(im)
    h, w, _ = rgb.shape
    r, g, b = rgb[..., 0].astype(np.int16), rgb[..., 1].astype(np.int16), rgb[..., 2].astype(np.int16)
    cand = bg_mask(kind, rgb)
    reach = flood_border(cand)
    fg = ~reach
    lab, stats = label_half(fg)
    main_stat = max(stats, key=lambda s: s["area"])
    lab_full = np.repeat(np.repeat(lab, 2, axis=0), 2, axis=1)
    main_mask = fg & (lab_full == main_stat["id"])
    m_img = Image.fromarray((main_mask.astype(np.uint8) * 255), "L").filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.MinFilter(3))
    main_mask = np.asarray(m_img) > 127
    # 二次清理：残留淡黄底晕 / 地面阴影
    if kind in ("white", "cream"):
        halo = (r > 222) & (g > 200) & (b > 135) & (r - b >= 14)
        main_mask = strip_from_outside(main_mask, halo)
    if kind == "white":
        shadow = (r > 235) & (g > 160) & (g < 222) & (b > 180) & (b < 235) & ((r - g) > 38)
        main_mask = strip_from_outside(main_mask, shadow)
    if name == "cut_08_donut":
        beige = (r > 225) & (g > 185) & (g < 232) & (b > 150) & (b < 215) & ((r - g) > 14) & ((g - b) > 12)
        orange = (r > 235) & (g > 110) & (g < 200) & (b < 112)
        main_mask = strip_from_outside(main_mask, beige | orange)
        warm2 = (r > 190) & (g > 90) & (g < 205) & (b < 135) & (r > g + 25)
        main_mask = strip_from_outside(main_mask, warm2)
        hole_cand = main_mask & (bg_mask("cream", rgb) | beige)
        hole = flood_seeds(hole_cand, [(768, 520), (600, 560), (700, 520), (660, 1040), (640, 930), (540, 650)])
        main_mask = main_mask & ~hole
    if name == "cut_05_jetpack":
        warm = (r > 222) & (g > 85) & (g < 238) & (b < 135)
        main_mask = strip_from_outside(main_mask, warm)
    if name == "cut_03_halo_skate":
        purple = bg_mask("purple", rgb)
        moon = (r > 238) & (g > 208) & (b > 100) & (b < 172) & ((g - b) > 55)
        main_mask = strip_from_outside(main_mask, purple | moon)
    # 清理残渣：只保留最大连通域
    lab2, stats2 = label_half(main_mask)
    if len(stats2) > 1:
        keep = max(stats2, key=lambda k: k["area"])["id"]
        lf2 = np.repeat(np.repeat(lab2, 2, axis=0), 2, axis=1)
        main_mask = main_mask & (lf2 == keep)
    alpha = smooth_alpha(main_mask, 0.7, erode=True)
    ys, xs = np.where(main_mask)
    bx0, bx1, by0, by1 = max(xs.min() - 8, 0), min(xs.max() + 9, w), max(ys.min() - 8, 0), min(ys.max() + 9, h)
    out_name = name + ".png"
    save_rgba(rgb, alpha, (bx0, by0, bx1, by1), os.path.join(OUT, out_name))
    meta["parts"][name] = {"file": out_name, "w": int(bx1 - bx0), "h": int(by1 - by0), "src_box": [int(bx0), int(by0), int(bx1), int(by1)]}
    idx = 0
    if want_props:
        for s in sorted(stats, key=lambda s: -s["area"]):
            if s["id"] == main_stat["id"]:
                continue
            x0, y0, x1, y1 = s["bbox"]
            if s["area"] < 600 or s["area"] > w * h * 0.04:
                continue
            if x0 <= 2 or y0 <= 2 or x1 >= w - 2 or y1 >= h - 2:
                continue
            pm = fg & (lab_full == s["id"])
            if pm.sum() < 300:
                continue
            pa = smooth_alpha(pm, 0.6, erode=False)
            pad = 6
            box = (max(x0 - pad, 0), max(y0 - pad, 0), min(x1 + pad + 1, w), min(y1 + pad + 1, h))
            idx += 1
            pfile = f"{name}_prop{idx:02d}.png"
            save_rgba(rgb, pa, box, os.path.join(OUT, pfile))
            crop = rgb[box[1]:box[3]:3, box[0]:box[2]:3, ][pm[box[1]:box[3]:3, box[0]:box[2]:3]]
            dom = crop.mean(axis=0) if len(crop) else np.array([0, 0, 0])
            meta["props"].append({"file": pfile, "w": int(box[2] - box[0]), "h": int(box[3] - box[1]),
                                  "group": name, "area": int(s["area"]), "rgb": [int(x) for x in dom]})
    print(name, "saved", (int(bx1 - bx0), int(by1 - by0)), "src_box", meta["parts"][name]["src_box"], "props", idx)

# 05 喷气火焰：暖色连通域，单独拆成可抖动的部件
im5 = Image.open(os.path.join(SRC, "pose_05_jetpack.png")).convert("RGB")
rgb5 = np.asarray(im5)
h, w, _ = rgb5.shape
r, g, b = rgb5[..., 0].astype(np.int16), rgb5[..., 1].astype(np.int16), rgb5[..., 2].astype(np.int16)
warm = (r > 225) & (g > 90) & (g < 235) & (b < 130)
lab, stats = label_half(warm)
lab_full = np.repeat(np.repeat(lab, 2, axis=0), 2, axis=1)
fidx = 0
for s in sorted(stats, key=lambda s: -s["area"]):
    if s["area"] < 20000:
        continue
    fm = warm & (lab_full == s["id"])
    ys, xs = np.where(fm)
    box = (max(xs.min() - 4, 0), max(ys.min() - 4, 0), min(xs.max() + 5, w), min(ys.max() + 5, h))
    m_img = Image.fromarray((fm.astype(np.uint8) * 255), "L").filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.MinFilter(3))
    fa = smooth_alpha(np.asarray(m_img) > 127, 0.7, erode=False)
    fidx += 1
    fname = f"flame_05_{chr(96 + fidx)}.png"
    save_rgba(rgb5, fa, box, os.path.join(OUT, fname))
    meta["flames"].append({"file": fname, "w": int(box[2] - box[0]), "h": int(box[3] - box[1]), "src_box": [int(x) for x in box]})
    print("flame", fname, "box", box)

with open(os.path.join(OUT, "parts_meta.json"), "w", encoding="utf8") as f:
    json.dump(meta, f, ensure_ascii=False, indent=1)
print("total props", len(meta["props"]), "flames", len(meta["flames"]))
