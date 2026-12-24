# -*- coding: utf-8 -*-
"""自动定位每个主体的 眼睛 / 瞳孔 / 嘴 区域，并做可视化检查。"""
import os, json
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from collections import deque

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PARTS = os.path.join(BASE, "parts")
PREV = os.path.join(BASE, "_preview")
meta = json.load(open(os.path.join(PARTS, "parts_meta.json"), encoding="utf8"))


def label(mask):
    h, w = mask.shape
    lab = np.zeros((h, w), dtype=np.int32)
    stats = []
    cur = 0
    for y in range(h):
        row = mask[y]
        if not row.any():
            continue
        for x in np.where(row & (lab[y] == 0))[0]:
            if lab[y, x]:
                continue
            cur += 1
            q = deque([(y, int(x))]); lab[y, x] = cur
            area = 0; x0 = x1 = int(x); y0 = y1 = y
            while q:
                cy, cx = q.popleft(); area += 1
                if cx < x0: x0 = cx
                if cx > x1: x1 = cx
                if cy < y0: y0 = cy
                if cy > y1: y1 = cy
                for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
                    if 0 <= ny < h and 0 <= nx < w and mask[ny, nx] and not lab[ny, nx]:
                        lab[ny, nx] = cur; q.append((ny, nx))
            stats.append({"id": cur, "area": area, "bbox": [x0, y0, x1, y1], "cx": (x0 + x1) / 2, "cy": (y0 + y1) / 2})
    return lab, stats


out = {}
for key, m in meta["parts"].items():
    if key == "cut_08_donut":
        pass
    im = Image.open(os.path.join(PARTS, m["file"])).convert("RGBA")
    a = np.asarray(im).astype(np.int16)
    r, g, b, al = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
    op = al > 200
    h, w = op.shape
    # 白：眼白 + 牙齿
    white = op & (r > 228) & (g > 228) & (b > 228)
    # 深色：瞳孔 / 口腔 / 描边
    dark = op & (r < 96) & (g < 96) & (b < 110)
    labw, statsw = label(white)
    cand = [s for s in statsw if s["area"] > 600]
    cand.sort(key=lambda s: -s["area"])
    print("==", key, im.size, "white comps:", [(s["id"], s["area"], [int(v) for v in s["bbox"]]) for s in cand[:8]])
    out[key] = {"size": [w, h], "white": [[s["id"], s["area"], [int(v) for v in s["bbox"]]] for s in cand[:8]]}

    # 可视化：白框=白块, 红十字=质心
    vis = Image.new("RGBA", (w, h), (30, 32, 54, 255))
    vis.alpha_composite(im, (0, 0))
    d = ImageDraw.Draw(vis)
    for s in cand[:8]:
        x0, y0, x1, y1 = s["bbox"]
        d.rectangle([x0, y0, x1, y1], outline=(255, 60, 60, 255), width=4)
        d.text((x0 + 4, y0 + 4), str(s["id"]), fill=(255, 255, 0, 255))
    vis.convert("RGB").save(os.path.join(PREV, "rig_" + key + ".png"))

json.dump(out, open(os.path.join(BASE, "_build", "white_probe.json"), "w", encoding="utf8"), ensure_ascii=False, indent=1)
