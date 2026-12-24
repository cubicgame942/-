# -*- coding: utf-8 -*-
"""表情 / 肢体 绑定：从抠好的主体里自动定位 眼睛、瞳孔、牙齿(嘴)，并生成可局部动画的图层。
供 render.py 逐帧调用：
  rig.build(cut_rgba) -> Rig
  rig.frame(t, frame_index, arm, eye, mouth) -> 变形后的 RGBA numpy 数组（cut 原始分辨率）
"""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from collections import deque

SS_ARMS = 1.0


# ---------------------------------------------------------------- 基础工具
def _blur(arr, r):
    """arr: 0..255 浮点数组；返回同尺寸的模糊结果（float32）。"""
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "L").filter(ImageFilter.GaussianBlur(r))
    return np.asarray(im).astype(np.float32)


def inpaint(rgba, mask, r=30):
    """多尺度扩散补洞：只取洞周围 ROI，把洞内填成与边界连续的平滑色（谐波插值）。"""
    if not mask.any():
        return rgba
    ys, xs = np.where(mask)
    H, W = mask.shape
    pad = 48
    y0, y1 = max(ys.min() - pad, 0), min(ys.max() + pad + 1, H)
    x0, x1 = max(xs.min() - pad, 0), min(xs.max() + pad + 1, W)
    m = mask[y0:y1, x0:x1]
    rm = (ys.max() - ys.min()) + (xs.max() - xs.min())
    work = rgba[y0:y1, x0:x1, :3].astype(np.float32)
    # 初值：洞内全部填成边界平均色
    ring = dilate(m, 6) & ~m
    if ring.any():
        mean = work[ring].mean(axis=0)
    else:
        mean = work[~m].mean(axis=0)
    work[m] = mean
    # 多尺度：从大半径到小半径反复扩散（每步把模糊值写回洞内，洞外保持原样）
    radii = [max(4, r), max(3, r * 0.55), max(2, r * 0.3), 3.0]
    for _ in range(2):
        for rr in radii:
            for c in range(3):
                b = _blur(work[..., c], rr) if False else None
            bl = np.asarray(Image.fromarray(np.clip(work, 0, 255).astype(np.uint8), "RGB")
                            .filter(ImageFilter.GaussianBlur(rr))).astype(np.float32)
            work[m] = bl[m]
    out = rgba.copy()
    out[y0:y1, x0:x1, :3][m] = np.clip(work[m], 0, 255).astype(np.uint8)
    return out


def label(mask):
    h, w = mask.shape
    lab = np.zeros((h, w), dtype=np.int32)
    stats = []
    cur = 0
    ys = np.where(mask.any(axis=1))[0]
    for y in ys:
        row = mask[y]
        for x in np.where(row & (lab[y] == 0))[0]:
            x = int(x)
            if lab[y, x]:
                continue
            cur += 1
            q = deque([(int(y), x)])
            lab[y, x] = cur
            area = 0
            x0 = x1 = x
            y0 = y1 = int(y)
            while q:
                cy, cx = q.popleft()
                area += 1
                if cx < x0: x0 = cx
                if cx > x1: x1 = cx
                if cy < y0: y0 = cy
                if cy > y1: y1 = cy
                for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
                    if 0 <= ny < h and 0 <= nx < w and mask[ny, nx] and not lab[ny, nx]:
                        lab[ny, nx] = cur
                        q.append((ny, nx))
            stats.append({"id": cur, "area": area, "bbox": [x0, y0, x1 + 1, y1 + 1],
                          "cx": (x0 + x1) / 2, "cy": (y0 + y1) / 2})
    return lab, stats


def dilate(mask, r):
    if r <= 0:
        return mask
    k = int(r) * 2 + 1
    im = Image.fromarray((mask.astype(np.uint8) * 255), "L").filter(ImageFilter.MaxFilter(k))
    return np.asarray(im) > 127


# ---------------------------------------------------------------- Rig
class Rig:
    def __init__(self, rgba, kind="normal"):
        self.rgba = rgba
        self.h, self.w = rgba.shape[:2]
        r, g, b, al = [rgba[..., i].astype(np.int16) for i in range(4)]
        op = al > 200
        white = op & (r > 228) & (g > 228) & (b > 228)
        dark = op & (r < 96) & (g < 96) & (b < 110)
        self.r, self.g, self.b, self.al = r, g, b, al
        self.dark = dark
        labw, statsw = label(white)
        ws = [s for s in statsw if s["area"] > 1500]
        ws.sort(key=lambda s: -s["area"])
        eye = ws[0]
        self.eye_id = eye["id"]
        x0, y0, x1, y1 = eye["bbox"]
        self.ecx, self.ecy = (x0 + x1) / 2, (y0 + y1) / 2
        self.rx, self.ry = (x1 - x0) / 2, (y1 - y0) / 2
        self.eye_bbox = eye["bbox"]
        yy, xx = np.mgrid[0:self.h, 0:self.w]
        ell = ((xx - self.ecx) / (self.rx * 1.0)) ** 2 + ((yy - self.ecy) / (self.ry * 1.0)) ** 2 <= 1.0
        ell_in = ((xx - self.ecx) / (self.rx * 0.86)) ** 2 + ((yy - self.ecy) / (self.ry * 0.86)) ** 2 <= 1.0
        core = (white & (labw == eye["id"])) | (ell & (white | dark))
        # 眼白里的杂点（高光）算眼白；瞳孔 = 内椭圆里的深色
        self.eye_mask = dilate(core, 13)
        self.eye_ell = ell
        # 瞳孔：从内椭圆里的深色出发，在深色∩眼白椭圆内做有限步生长，完整包住瞳孔尖角而不吞掉整圈描边
        pm = dark & ell_in
        notwhite = ell & ~((r > 228) & (g > 228) & (b > 228))
        for _ in range(16):
            pm = pm | (dilate(pm, 1) & notwhite)
        self.pupil = pm
        # 眼白图层（去掉瞳孔→白色）
        wl = rgba.copy()
        wl[self.pupil, 0] = 250; wl[self.pupil, 1] = 250; wl[self.pupil, 2] = 250
        wl[..., 3] = np.where(self.eye_mask, 255, 0)
        self.eye_white_layer = wl
        # 瞳孔图层
        pl = rgba.copy()
        pl[..., 3] = np.where(self.pupil, 255, 0)
        self.pupil_layer = pl
        # 去掉眼睛的底图
        self.base_noeye = inpaint(rgba, self.eye_mask, 64)

        # ---- 嘴：眼下方的一排白色牙块
        teeth = []
        for s in ws[1:]:
            if not (1200 <= s["area"] <= 12000):
                continue
            if s["cy"] < self.ecy + self.ry * 0.55:
                continue
            if s["cy"] > self.ecy + self.ry * 3.4:
                continue
            if abs(s["cx"] - self.ecx) > self.rx * 1.6:
                continue
            teeth.append(s)
        self.has_mouth = len(teeth) > 0
        if self.has_mouth:
            mx0 = min(t["bbox"][0] for t in teeth) - 12
            my0 = min(t["bbox"][1] for t in teeth) - 10
            mx1 = max(t["bbox"][2] for t in teeth) + 12
            my1 = max(t["bbox"][3] for t in teeth) + 12
            mx0 = max(mx0, 0); my0 = max(my0, 0); mx1 = min(mx1, self.w); my1 = min(my1, self.h)
            self.mouth_rect = [mx0, my0, mx1, my1]
            mm = np.zeros((self.h, self.w), bool)
            mm[my0:my1, mx0:mx1] = True
            base = inpaint(self.base_noeye, mm, 110)
            self.base_nomouth = base
            self.mouth_patch = Image.fromarray(rgba[my0:my1, mx0:mx1]).copy()
            self.mcx = (mx0 + mx1) / 2
        else:
            self.base_nomouth = self.base_noeye
            self.mouth_patch = None

        # ---- 肢体摆动权值（左右两侧，竖向高斯带）
        if kind == "donut":
            blue = (b > r + 30) & (b > 120) & op
            cm = dilate(blue, 14)
            cm = np.asarray(Image.fromarray((cm.astype(np.uint8) * 255), "L")
                            .filter(ImageFilter.MinFilter(21)).filter(ImageFilter.MaxFilter(21))) > 127
            cm = dilate(cm, 6)
        else:
            cm = al > 120
        self._build_arm_weights(cm.astype(np.float32), yy, xx)

    def _build_arm_weights(self, cm, yy, xx):
        h, w = self.h, self.w
        half = w / 2.0
        dx = xx - half
        side = np.clip((np.abs(dx) / half - 0.30) / 0.58, 0, 1)
        side = side * side * (3 - 2 * side)
        ty = h * 0.55
        vy = np.exp(-((yy - ty) / (0.30 * h)) ** 2)
        wm = side * vy * cm
        # 平滑权值，避免出现硬边
        wim = Image.fromarray((wm * 255).astype(np.uint8), "L").filter(ImageFilter.GaussianBlur(6))
        wm = np.asarray(wim).astype(np.float32) / 255.0
        self.wL = np.where(dx < 0, wm, 0).astype(np.float32)
        self.wR = np.where(dx >= 0, wm, 0).astype(np.float32)
        self.pivotL = (half * 0.62, ty)
        self.pivotR = (half * 1.38, ty)
        ys, xs = np.where(wm > 0.004)
        if len(xs):
            self.arm_box = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
        else:
            self.arm_box = None

    # ------------------------------------------------------------ 帧合成
    def compose(self, blink=1.0, pupil_dx=0.0, pupil_dy=0.0, mouth_sx=1.0, mouth_sy=1.0,
                armL=0.0, armR=0.0):
        """返回 cut 分辨率下变形后的 RGBA (uint8)。角度单位：度。"""
        h, w = self.h, self.w
        img = Image.fromarray(self.base_nomouth.copy(), "RGBA")

        # --- 嘴：以顶边中点为锚做缩放
        if self.mouth_patch is not None:
            mx0, my0, mx1, my1 = self.mouth_rect
            pw, ph = self.mouth_patch.size
            nw, nh = max(1, int(round(pw * mouth_sx))), max(1, int(round(ph * mouth_sy)))
            mp = self.mouth_patch.resize((nw, nh), Image.LANCZOS)
            px = int(round(self.mcx - nw / 2))
            py = int(round(my0))
            img.alpha_composite(mp, (max(px, 0), max(py, 0)), (max(-px, 0), max(-py, 0)))

        # --- 眼：眼白 + 瞳孔偏移 + 眨眼压缩
        ex0, ey0, ex1, ey1 = self.eye_bbox
        pad = 26
        cx0, cy0 = max(ex0 - pad, 0), max(ey0 - pad, 0)
        cx1, cy1 = min(ex1 + pad, w), min(ey1 + pad, h)
        cw, ch = cx1 - cx0, cy1 - cy0
        eye = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        wl = Image.fromarray(self.eye_white_layer[cy0:cy1, cx0:cx1], "RGBA")
        eye.alpha_composite(wl)
        # 瞳孔：整体平移并裁在眼白椭圆内
        pl = Image.fromarray(self.pupil_layer[cy0:cy1, cx0:cx1], "RGBA")
        shifted = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        shifted.alpha_composite(pl, (int(round(pupil_dx)), int(round(pupil_dy))))
        pa = np.asarray(shifted).copy()
        ellc = self.eye_ell[cy0:cy1, cx0:cx1]
        pa[..., 3] = np.where(ellc, pa[..., 3], 0)
        eye.alpha_composite(Image.fromarray(pa, "RGBA"))
        if abs(blink - 1.0) > 0.01:
            # 以眼睛中心为锚，纵向压扁
            nch = max(2, int(round(ch * max(blink, 0.06))))
            eye = eye.resize((cw, nch), Image.LANCZOS)
            ey = int(round((cy0 + cy1) / 2 - nch / 2))
        else:
            ey = cy0
        img.alpha_composite(eye, (cx0, max(ey, 0)), (0, max(-ey, 0)))

        arr = np.asarray(img).astype(np.float32)  # H,W,4

        # --- 手臂：两侧绕肩的局部旋转（逆映射 + 双线性采样）
        if self.arm_box is not None and (abs(armL) > 0.05 or abs(armR) > 0.05):
            bx0, by0, bx1, by1 = self.arm_box
            Y, X = np.mgrid[by0:by1, bx0:bx1].astype(np.float32)
            srcX = X.copy(); srcY = Y.copy()
            for wmap, (px, py), deg in ((self.wL, self.pivotL, armL), (self.wR, self.pivotR, armR)):
                if abs(deg) < 0.05:
                    continue
                ww = wmap[by0:by1, bx0:bx1]
                a = np.radians(deg) * ww
                vx = X - px; vy = Y - py
                ca, sa = np.cos(a), np.sin(a)
                srcX += (ca - 1) * vx - sa * vy
                srcY += sa * vx + (ca - 1) * vy
            roi = arr[by0:by1, bx0:bx1]
            samp = _bilinear(arr, srcX, srcY)
            # 边缘外推：超出原图的部分保持原像素
            valid = (srcX >= 0) & (srcX <= w - 1) & (srcY >= 0) & (srcY <= h - 1)
            roi[..., :] = np.where(valid[..., None], samp, roi)
        return arr.astype(np.uint8)


def _bilinear(arr, sx, sy):
    h, w = arr.shape[:2]
    x0 = np.floor(sx).astype(np.int32); y0 = np.floor(sy).astype(np.int32)
    x0 = np.clip(x0, 0, w - 2); y0 = np.clip(y0, 0, h - 2)
    fx = np.clip(sx - x0, 0, 1)[..., None]; fy = np.clip(sy - y0, 0, 1)[..., None]
    a = arr[y0, x0]; b = arr[y0, x0 + 1]; c = arr[y0 + 1, x0]; d = arr[y0 + 1, x0 + 1]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy
