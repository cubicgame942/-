# -*- coding: utf-8 -*-
"""单独重做 cut_08_donut：保留完整甜甜圈外轮廓（不再剥橙色/米色），只去背景与地面阴影。"""
import os, json
from PIL import Image, ImageFilter
import numpy as np
from collections import deque

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(BASE, "..", "捣蛋鬼_姿势图鉴", "assets", "pose_08_donut.png")
OUT = os.path.join(BASE, "parts")
META = os.path.join(OUT, "parts_meta.json")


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
            q = deque([(y, x)]); lab[y, x] = cur
            area = 0; minx = maxx = x; miny = maxy = y
            while q:
                cy, cx = q.popleft(); area += 1
                minx = min(minx, cx); maxx = max(maxx, cx); miny = min(miny, cy); maxy = max(maxy, cy)
                for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
                    if 0 <= ny < sh and 0 <= nx < sw and small[ny, nx] and not lab[ny, nx]:
                        lab[ny, nx] = cur; q.append((ny, nx))
            stats.append({"id": cur, "area": area * 4, "bbox": [minx * 2, miny * 2, maxx * 2 + 2, maxy * 2 + 2]})
    return lab, stats


im = Image.open(SRC).convert("RGB")
rgb = np.asarray(im)
h, w, _ = rgb.shape
r, g, b = rgb[..., 0].astype(np.int16), rgb[..., 1].astype(np.int16), rgb[..., 2].astype(np.int16)

# 背景 = 米色纸 + 底部暖橙山丘 + 甜甜圈下的椭圆阴影；颜色与甜甜圈本体（粉霜/黄圈/褐边）拉开
cream = (r > 236) & (g > 208) & (b > 182) & ((r - b) < 58)
hill = (r > 228) & (g > 140) & (g < 212) & (b < 130)
shadow = (r > 214) & (g > 168) & (g < 218) & (b > 130) & (b < 196) & ((r - g) > 18) & ((g - b) > 16) & ~((r > 240) & (g > 195) & (b < 120))
cand = cream | hill | shadow
reach = flood_border(cand)
fg = ~reach
lab, stats = label_half(fg)
main = max(stats, key=lambda s: s["area"])
lf = np.repeat(np.repeat(lab, 2, axis=0), 2, axis=1)
mask = fg & (lf == main["id"])
# 补洞：被甜甜圈包围的透明小缺口填回
inv = ~mask
reach2 = flood_border(inv)
mask = mask | (~reach2 & inv) if False else mask
mask[:, :140] = False  # 左侧地面阴影细条
# 只保留主体最大连通域，并轻度闭运算
m = Image.fromarray((mask.astype(np.uint8) * 255), "L").filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.MinFilter(3))
m = m.filter(ImageFilter.MinFilter(7)).filter(ImageFilter.MaxFilter(7))
mask = np.asarray(m) > 127
lab3, stats3 = label_half(mask)
keep = max(stats3, key=lambda s: s["area"])["id"]
lf3 = np.repeat(np.repeat(lab3, 2, axis=0), 2, axis=1)
mask = mask & (lf3 == keep)
a = Image.fromarray((mask.astype(np.uint8) * 255), "L").filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.7))
ys, xs = np.where(mask)
x0, x1 = max(xs.min() - 8, 0), min(xs.max() + 9, w)
y0, y1 = max(ys.min() - 8, 0), min(ys.max() + 9, h)
al = np.asarray(a)[y0:y1, x0:x1]
out = np.dstack([rgb[y0:y1, x0:x1], al]).astype(np.uint8)
Image.fromarray(out, "RGBA").save(os.path.join(OUT, "cut_08_donut.png"), optimize=True)
meta = json.load(open(META, encoding="utf8"))
meta["parts"]["cut_08_donut"].update({"w": int(x1 - x0), "h": int(y1 - y0), "src_box": [int(x0), int(y0), int(x1), int(y1)]})
json.dump(meta, open(META, "w", encoding="utf8"), ensure_ascii=False, indent=1)
print("cut_08_donut", x1 - x0, y1 - y0, [int(x0), int(y0), int(x1), int(y1)])
