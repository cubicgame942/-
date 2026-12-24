# -*- coding: utf-8 -*-
"""把抠好的主体 + 散件合成 8 套 16 帧循环动画（透明底）。
输出：frames/<id>/f00..15.png（480×480）、sheets/<id>_sheet.png（4×4）、animations.json
"""
import os, json, math, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from rig import Rig

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PARTS = os.path.join(BASE, "parts")
FRAMES = os.path.join(BASE, "frames")
SHEETS = os.path.join(BASE, "sheets")
os.makedirs(FRAMES, exist_ok=True)
os.makedirs(SHEETS, exist_ok=True)

meta = json.load(open(os.path.join(PARTS, "parts_meta.json"), encoding="utf8"))
W = 480
SS = 2            # 超采样倍数
CW = W * SS
N = 16
TAU = math.pi * 2

_cut_cache, _prop_cache = {}, {}


def cut(key):
    if key not in _cut_cache:
        _cut_cache[key] = Image.open(os.path.join(PARTS, meta["parts"][key]["file"])).convert("RGBA")
    return _cut_cache[key]


def prop(fn):
    if fn not in _prop_cache:
        _prop_cache[fn] = Image.open(os.path.join(PARTS, fn)).convert("RGBA")
    return _prop_cache[fn]


def props_of(group, amin=700, amax=9000, limit=8):
    cand = []
    for p in meta["props"]:
        if p["group"] != group or not (amin <= p["area"] <= amax):
            continue
        r, g, b = p["rgb"]
        # 只保留亮粉 / 亮黄 / 彩带碎片，滤掉抠图残留的暗橄榄边
        if r > 230 and (g < 135 or g > 175) and b > 35:
            cand.append(p)
    cand.sort(key=lambda p: -p["area"])
    if len(cand) > limit:
        step = len(cand) / limit
        cand = [cand[int(i * step)] for i in range(limit)]
    return cand


def comp(canvas, im, cx, cy):
    """把 im 贴到 canvas 的 (cx,cy) 中心，自动裁剪越界部分。"""
    x, y = int(round(cx - im.width / 2)), int(round(cy - im.height / 2))
    x0, y0 = max(0, -x), max(0, -y)
    x1, y1 = min(im.width, canvas.width - x), min(im.height, canvas.height - y)
    if x1 <= x0 or y1 <= y0:
        return
    if (x0, y0, x1, y1) != (0, 0, im.width, im.height):
        im = im.crop((x0, y0, x1, y1))
    canvas.alpha_composite(im, (x + x0, y + y0))


def place(canvas, im, cx, cy, scale=1.0, rot=0.0, sx=1.0, sy=1.0, alpha=1.0):
    nw, nh = max(1, int(round(im.width * scale * sx))), max(1, int(round(im.height * scale * sy)))
    if (nw, nh) != im.size:
        im = im.resize((nw, nh), Image.LANCZOS)
    if abs(rot) > 0.05:
        im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    if alpha < 0.999:
        a = im.getchannel("A").point(lambda v: int(v * alpha))
        im = im.copy()
        im.putalpha(a)
    comp(canvas, im, cx, cy)


def make_shadow(canvas, cx, cy, rx, ry, alpha=46):
    sh = Image.new("RGBA", (CW, CW), (0, 0, 0, 0))
    d = ImageDraw.Draw(sh)
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(20, 14, 46, alpha))
    sh = sh.filter(ImageFilter.GaussianBlur(9 * SS))
    canvas.alpha_composite(sh)


# 每个动画的配置 -----------------------------------------------------------------
ANIMS = [
    dict(id="skate_party", name="滑板·礼炮巡游", cut="cut_02_skate", h=392, fps=12,
         bob=7, bob_n=2, rot=2.6, rot_n=2, shake=0, squash=0, shadow=(96, 15),
         parts=dict(group="cut_02_skate", n=9, rmin=150, rmax=205, speed=0.55, size=(0.30, 0.5)),
         tag="移动 · 待机", note="滑板待机位：上下轻颠 + 左右压板；左手压板、右手举礼花，眨一次眼、瞳孔左右扫、咧嘴笑开。",
         arm=(5, 6, 2, 0.0, 1.2), blink={11: 0.55, 12: 0.08, 13: 0.5}, look=(0.20, 0.08), mouth=(0.05, 0.15, 2, 0.4)),
    dict(id="halloween_skate", name="万圣夜·月光滑板", cut="cut_03_halo_skate", h=390, fps=12,
         bob=9, bob_n=2, rot=3.0, rot_n=2, shake=0, squash=0, shadow=(92, 14),
         parts=dict(group="cut_03_halo_skate", n=8, rmin=165, rmax=215, speed=-0.45, size=(0.32, 0.55)),
         tag="移动 · 夜行", note="月亮光环被拆掉后只留角色与滑板，星星反向绕行；双手交替摆动，单眼左右瞟，适合夜间巡逻位。",
         arm=(6, 5, 2, 0.6, 0.0), blink={5: 0.5, 6: 0.08, 7: 0.55}, look=(0.22, 0.10), mouth=(0.05, 0.14, 2, 1.4)),
    dict(id="balloon", name="热气球·升空摇摆", cut="cut_04_balloon", h=430, fps=12,
         bob=9, bob_n=1, rot=2.2, rot_n=1, shake=0, squash=0, shadow=(70, 10),
         parts=dict(group="cut_04_balloon", n=8, rmin=175, rmax=220, speed=0.5, size=(0.26, 0.42)),
         tag="滞空 · 缓慢", note="整只热气球 1 个周期缓慢摇摆；双手扶篮沿轻抬，眨眼 + 瞳孔下望，阴影缩小表现离地高度。",
         arm=(3, 3, 1, 0.0, 3.14), blink={9: 0.55, 10: 0.08, 11: 0.5}, look=(0.14, 0.12), mouth=(0.04, 0.12, 2, 0.9)),
    dict(id="jetpack", name="喷气背包·冲刺", cut="cut_05_jetpack", h=400, fps=14,
         bob=0, bob_n=2, rot=-3.5, rot_n=4, rot_amp=1.3, shake=5, squash=0, shadow=None,
         parts=dict(group="cut_05_jetpack", n=10, rmin=165, rmax=215, speed=0.9, size=(0.26, 0.42)),
         tag="爆发 · 追逐", note="前倾 3.5° + 高频抖动；两臂高举高频扑腾、火焰独立伸缩、瞳孔高频左右瞟，是追逐状态的核心帧。",
         arm=(8, 9, 4, 0.0, 2.2), blink={3: 0.6, 4: 0.1, 5: 0.6}, look=(0.10, 0.05), mouth=(0.06, 0.20, 4, 0.0)),
    dict(id="trick_or_treat", name="万圣讨糖·蹦跳", cut="cut_06_candy", h=398, fps=12,
         bob=8, bob_n=2, rot=2.4, rot_n=2, shake=0, squash=0, shadow=(95, 15),
         parts=dict(group="cut_06_candy", n=8, rmin=155, rmax=205, speed=0.5, size=(0.28, 0.46)),
         tag="社交 · 敲门", note="提南瓜桶蹦跳，糖果碎片绕身；右手招手、左手提桶晃，张嘴讨糖（嘴张合幅度最大），配套“给 NPC 糖”的互动。",
         arm=(5, 11, 2, 0.9, 0.0), blink={12: 0.5, 13: 0.08, 14: 0.5}, look=(0.20, 0.08), mouth=(0.05, 0.22, 2, 0.0)),
    dict(id="unicycle", name="独轮车·摇摆平衡", cut="cut_07_unicycle", h=408, fps=12,
         bob=5, bob_n=2, rot=5.0, rot_n=1, shake=0, squash=0, shadow=(58, 12),
         parts=dict(group="cut_07_unicycle", n=7, rmin=170, rmax=215, speed=-0.5, size=(0.26, 0.42)),
         tag="移动 · 平衡", note="绕轮轴左右找平衡，幅度 ±5°；双臂一上一下反向找平衡，眼球左右跟着看，是“慢速巡游”循环。",
         arm=(8, 8, 1, 0.0, 3.14), blink={7: 0.55, 8: 0.08, 9: 0.5}, look=(0.22, 0.08), mouth=(0.04, 0.13, 1, 0.5)),
    dict(id="donut", name="甜甜圈·蹦床弹跳", cut="cut_08_donut", h=400, fps=12,
         bob=11, bob_n=2, rot=1.6, rot_n=2, shake=0, squash=0.055, shadow=None,
         parts=dict(group="cut_08_donut", n=7, rmin=160, rmax=205, speed=0.6, size=(0.30, 0.48)),
         tag="整蛊 · 弹跳", note="整只甜甜圈做挤压-拉伸弹跳（squash 5.5%），角色两臂张开随弹跳上下、眨眼、瞳孔上下看，星星碎屑打转。",
         arm=(5, 5, 2, 0.0, 3.14), blink={10: 0.55, 11: 0.08, 12: 0.5}, look=(0.18, 0.12), mouth=(0.05, 0.16, 2, 0.2), kind="donut"),
    dict(id="lollipop", name="舔棒棒糖·滑行", cut="cut_09_lollipop", h=392, fps=12,
         bob=6, bob_n=2, rot=2.2, rot_n=2, shake=0, squash=0, shadow=(94, 15),
         parts=dict(group="cut_09_lollipop", n=8, rmin=160, rmax=210, speed=-0.55, size=(0.28, 0.46)),
         tag="休闲 · 待机", note="边舔糖边滑板：左手举棒棒糖轻晃、右手摆动，舔糖时嘴一开一合，星星慢慢绕圈；用作“空闲/无动作”默认循环。",
         arm=(6, 5, 2, 0.9, 0.0), blink={14: 0.5, 15: 0.08, 0: 0.55}, look=(0.20, 0.08), mouth=(0.05, 0.18, 2, 0.0)),
]

ONLY = set(sys.argv[1:])
JSON_PATH = os.path.join(BASE, "animations.json")
if ONLY and os.path.exists(JSON_PATH):
    JSON = json.load(open(JSON_PATH, encoding="utf8"))
    JSON["anims"] = [a for a in JSON["anims"] if a["id"] not in ONLY]
else:
    JSON = {"frame": [W, W], "count": N, "sheet": [4, 4], "anims": []}

for ai, A in enumerate(ANIMS):
    if ONLY and A["id"] not in ONLY:
        continue
    c = cut(A["cut"])
    base_scale = A["h"] * SS / c.height
    # 取散件
    pd = A["parts"]
    pool = props_of(pd["group"])
    rng = random.Random(1000 + ai)
    plist = []
    for k in range(min(pd["n"], len(pool))):
        p = pool[k % len(pool)]
        plist.append(dict(fn=p["file"], angle=TAU * k / len(pool) + rng.uniform(-0.25, 0.25),
                          r=rng.uniform(pd["rmin"], pd["rmax"]) * SS,
                          scale=rng.uniform(*pd["size"]) * SS,
                          spin=rng.choice([-1, 1]) * rng.uniform(0.6, 1.3),
                          ph=rng.uniform(0, TAU), alpha=1.0))
    rig = Rig(np.asarray(cut(A["cut"])), kind=A.get("kind", "normal"))
    armL0, armR0, armN, phL, phR = A.get("arm", (0, 0, 1, 0.0, 0.0))
    lk = A.get("look", (0.2, 0.08))
    mA, mX, mN, mph = A.get("mouth", (0.05, 0.15, 2, 0.0))
    blink_map = A.get("blink", {})
    out_dir = os.path.join(FRAMES, A["id"])
    os.makedirs(out_dir, exist_ok=True)
    thumbs = []
    for i in range(N):
        t = i / N * TAU
        cv = Image.new("RGBA", (CW, CW), (0, 0, 0, 0))
        cx, cy = CW / 2, CW / 2

        bob = A["bob"] * math.sin(t * A["bob_n"])
        rot = A["rot"] * math.sin(t * A["rot_n"]) if A["rot_n"] > 1 else A["rot"] * math.sin(t)
        if "rot_amp" in A:
            rot = A["rot"] + A["rot_amp"] * math.sin(t * A["rot_n"])
        shx = A["shake"] * math.sin(t * A["rot_n"] + 0.7) if A["shake"] else 0
        shy = A["shake"] * math.cos(t * A["rot_n"]) if A["shake"] else 0

        # 角色本体：肢体 + 表情 绑定（在 cut 分辨率下变形）
        aL = armL0 * math.sin(t * armN + phL)
        aR = armR0 * math.sin(t * armN + phR)
        bk = blink_map.get(i, 1.0)
        pdx = rig.rx * lk[0] * math.sin(t)
        pdy = rig.ry * lk[1] * math.sin(t * 2 + 0.7)
        msy = 1 + mA * (0.5 + 0.5 * math.sin(t * mN + mph))
        msx = 1 + mX * (0.5 + 0.5 * math.sin(t * mN + mph))
        posed = Image.fromarray(rig.compose(blink=bk, pupil_dx=pdx, pupil_dy=pdy,
                                            mouth_sx=msx, mouth_sy=msy, armL=aL, armR=aR), "RGBA")

        # 背后的散件（先画一半，形成前后层次）
        half = len(plist) // 2
        for pi, P in enumerate(plist):
            if pi < half:
                continue
            a = P["angle"] + t * pd["speed"]
            px = cx + math.cos(a) * P["r"] * (1 + 0.08 * math.sin(t * 2 + P["ph"]))
            py = cy - 6 * SS + math.sin(a) * P["r"] * 0.72
            pr = P["spin"] * t * 1.2 + P["ph"]
            sc = P["scale"] * (1 + 0.12 * math.sin(t * 2 + P["ph"]))
            place(cv, prop(P["fn"]), px, py, sc, math.degrees(pr))

        if A["shadow"]:
            make_shadow(cv, cx, CW - 44 * SS, A["shadow"][0] * SS, A["shadow"][1] * SS)

        # 05 喷气火焰（贴在主体下方，位于主体之后）
        if A["id"] == "jetpack":
            src_box = meta["parts"][A["cut"]]["src_box"]
            scx, scy = (src_box[0] + src_box[2]) / 2, (src_box[1] + src_box[3]) / 2
            for fi, fl in enumerate(meta["flames"]):
                fimg = prop(fl["file"])
                fx0, fy0, fx1, fy1 = fl["src_box"]
                # 火焰相对主体中心的偏移，底边贴在原图对应位置
                lx = ((fx0 + fx1) / 2 - scx) * base_scale
                ly_bottom = (fy1 - scy) * base_scale
                fsc = base_scale
                pulse = 1 + 0.18 * math.sin(t * 4 + fi * 2.1) + 0.07 * math.sin(t * 8 + fi)
                f_w = fimg.width * fsc * (1 - 0.06 * math.sin(t * 4 + fi * 1.3))
                f_h = fimg.height * fsc * pulse
                fy = cy + ly_bottom - f_h / 2
                if f_h > 2:
                    fimg2 = fimg.resize((max(1, int(f_w)), int(f_h)), Image.LANCZOS)
                    comp(cv, fimg2, cx + lx, fy)

        sx, sy = 1.0, 1.0
        if A["squash"]:
            sy = 1 + A["squash"] * math.sin(t * A["bob_n"] + 0.6)
            sx = 1 - A["squash"] * 0.82 * math.sin(t * A["bob_n"] + 0.6)
        place(cv, posed, cx + shx, cy + bob + shy, base_scale, rot, sx=sx, sy=sy)

        # 前景散件
        for pi, P in enumerate(plist):
            if pi >= half:
                break
            a = P["angle"] + t * pd["speed"]
            px = cx + math.cos(a) * P["r"] * (1 + 0.08 * math.sin(t * 2 + P["ph"]))
            py = cy - 6 * SS + math.sin(a) * P["r"] * 0.72
            pr = P["spin"] * t * 1.2 + P["ph"]
            sc = P["scale"] * (1 + 0.12 * math.sin(t * 2 + P["ph"] + 1.2))
            place(cv, prop(P["fn"]), px, py, sc, math.degrees(pr))

        fr = cv.resize((W, W), Image.LANCZOS)
        fr.save(os.path.join(out_dir, f"f{i:02d}.png"), optimize=True)
        thumbs.append(fr)

    # 4×4 精灵图
    sheet = Image.new("RGBA", (W * 4, W * 4), (0, 0, 0, 0))
    for i, th in enumerate(thumbs):
        sheet.alpha_composite(th, ((i % 4) * W, (i // 4) * W))
    sheet.save(os.path.join(SHEETS, A["id"] + "_sheet.png"), optimize=True)

    JSON["anims"].append(dict(id=A["id"], name=A["name"], tag=A["tag"], note=A["note"], fps=A["fps"],
                              frames=N, cut=A["cut"], sheet=f"sheets/{A['id']}_sheet.png",
                              dir=f"frames/{A['id']}"))
    print("done", A["id"], len(plist), "props")

ORDER = [a["id"] for a in ANIMS]
JSON["anims"].sort(key=lambda a: ORDER.index(a["id"]))
JSON["fps_default"] = 12
with open(os.path.join(BASE, "animations.json"), "w", encoding="utf8") as f:
    json.dump(JSON, f, ensure_ascii=False, indent=1)
print("ALL DONE", len(JSON["anims"]))
