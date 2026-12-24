# -*- coding: utf-8 -*-
"""生成《捣蛋鬼·角色姿势模组》网页：把 animations.json / parts_meta.json 内联进单页 HTML。"""
import os, json

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))      # 捣蛋鬼_循环动画
ROOT = os.path.dirname(BASE)                                             # 第一周
anim = json.load(open(os.path.join(BASE, "animations.json"), encoding="utf8"))
pmeta = json.load(open(os.path.join(BASE, "parts", "parts_meta.json"), encoding="utf8"))

GROUPS = [
    ("cut_02_skate", "滑板·礼炮巡游", "A1"),
    ("cut_03_halo_skate", "万圣夜·月光滑板", "A2"),
    ("cut_04_balloon", "热气球·升空", "A3"),
    ("cut_05_jetpack", "喷气背包·冲刺", "A4"),
    ("cut_06_candy", "万圣讨糖", "A5"),
    ("cut_07_unicycle", "独轮车", "A6"),
    ("cut_08_donut", "甜甜圈·弹跳", "A7"),
    ("cut_09_lollipop", "舔棒棒糖", "A8"),
]

parts = []
for key, label, code in GROUPS:
    m = pmeta["parts"][key]
    parts.append(dict(file="parts/" + m["file"], group=code, label=label, kind="主体", num="", w=m["w"], h=m["h"]))
for f in pmeta["flames"]:
    parts.append(dict(file="parts/" + f["file"], group="A4", label="喷气背包·冲刺", kind="火焰", num=f["file"].split("_")[-1].replace(".png", ""), w=f["w"], h=f["h"]))
SKIP = {f"cut_03_halo_skate_prop{n:02d}.png" for n in (9, 10, 16, 20, 21)}  # 抠图残留的暗黄碎块，不上架
for p in pmeta["props"]:
    if p["file"] in SKIP:
        continue
    code = next(c for k, _, c in GROUPS if k == p["group"])
    label = next(l for k, l, c in GROUPS if k == p["group"])
    num = p["file"].split("_prop")[-1].replace(".png", "")
    parts.append(dict(file="parts/" + p["file"], group=code, label=label, kind="散件", num=num, w=p["w"], h=p["h"]))

DATA = dict(anims=anim["anims"], parts=parts, groups=[dict(code=c, label=l) for _, l, c in GROUPS])

HTML = r"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>捣蛋鬼 · 角色姿势模组 TM-001</title>
<style>
:root{
  --ink:#1D2A4A; --paper:#FFF6E4; --card:#FFFDF7;
  --blue:#2E9BEF; --cyan:#22B8CF; --pink:#F0508C; --yellow:#FFD23F;
  --purple:#7C5CFF; --orange:#FF8A3D; --muted:#6B7590;
  --bd:4px solid var(--ink);
}
*{box-sizing:border-box}
html,body{margin:0}
body{
  font-family:"PingFang SC","Microsoft YaHei","Noto Sans SC",system-ui,sans-serif;
  color:var(--ink); background:var(--paper);
  background-image:radial-gradient(rgba(29,42,74,.09) 1.2px, transparent 1.2px);
  background-size:22px 22px; line-height:1.6;
}
.wrap{max-width:1240px;margin:0 auto;padding:28px 22px 70px}
header{display:flex;flex-wrap:wrap;align-items:flex-end;gap:14px 20px;padding-bottom:18px;border-bottom:4px dashed var(--ink);margin-bottom:22px}
.badge{font-size:12px;font-weight:800;letter-spacing:.14em;padding:5px 12px;border-radius:99px;background:var(--blue);color:#fff;border:3px solid var(--ink)}
h1{font-size:clamp(30px,4.4vw,46px);margin:0;letter-spacing:.02em;line-height:1.1}
h1 small{font-size:.4em;font-weight:700;color:var(--muted);letter-spacing:.06em;margin-left:10px}
.sub{color:var(--muted);font-size:14px;margin-top:4px}
.palette{margin-left:auto;display:flex;gap:8px;align-items:center}
.sw{width:26px;height:26px;border-radius:50%;border:3px solid var(--ink)}
.statbar{display:flex;flex-wrap:wrap;gap:10px;margin:0 0 20px}
.stat{background:var(--card);border:3px solid var(--ink);border-radius:12px;padding:6px 13px;font-size:13px;font-weight:700;box-shadow:3px 3px 0 rgba(29,42,74,.85)}
.stat b{color:var(--pink);font-size:15px;margin-right:4px}

/* 播放台 */
.stage{display:grid;grid-template-columns:250px minmax(0,1fr) 290px;gap:18px;align-items:start}
@media(max-width:1080px){.stage{grid-template-columns:1fr}}
.panel{background:var(--card);border:var(--bd);border-radius:18px;padding:14px;box-shadow:5px 6px 0 rgba(29,42,74,.88)}
.panel h4{margin:0 0 10px;font-size:14px;letter-spacing:.05em}
.anim-list{display:flex;flex-direction:column;gap:8px}
.anim-btn{display:flex;align-items:center;gap:10px;border:3px solid var(--ink);background:#fff;border-radius:14px;padding:6px 8px;cursor:pointer;text-align:left;font-family:inherit;color:var(--ink);transition:transform .12s ease,background .12s ease}
.anim-btn:hover{transform:translate(-2px,-2px);box-shadow:3px 3px 0 rgba(29,42,74,.85)}
.anim-btn.on{background:var(--blue);color:#fff;box-shadow:3px 3px 0 rgba(29,42,74,.9)}
.anim-btn .thumb{width:52px;height:52px;border-radius:10px;border:2.5px solid var(--ink);background:#1E2036;flex:0 0 auto;overflow:hidden}
.anim-btn .thumb img{width:100%;height:100%;object-fit:contain;display:block}
.anim-btn .t{font-size:13.5px;font-weight:800;line-height:1.25}
.anim-btn .k{font-size:11px;font-weight:700;opacity:.72;letter-spacing:.04em}
.anim-btn.on .k{opacity:.95}

.screen-wrap{display:flex;flex-direction:column;gap:12px}
.screen{position:relative;border:var(--bd);border-radius:18px;overflow:hidden;box-shadow:6px 7px 0 rgba(29,42,74,.9);aspect-ratio:1/1;max-width:560px;width:100%;margin:0 auto;background:#1E2036}
.screen canvas{position:absolute;inset:0;width:100%;height:100%;display:block}
.screen .bgtag{position:absolute;top:12px;left:12px;font-size:11px;font-weight:800;letter-spacing:.1em;color:#fff;background:rgba(29,42,74,.72);border-radius:99px;padding:3px 10px;pointer-events:none}
.screen .fnum{position:absolute;top:12px;right:12px;font-size:12px;font-weight:900;background:var(--yellow);color:var(--ink);border:3px solid var(--ink);border-radius:10px;padding:1px 9px;pointer-events:none}
.bgbar{display:flex;gap:8px;align-items:center;justify-content:center;flex-wrap:wrap}
.bgbar span{font-size:12px;color:var(--muted);font-weight:700}
.bgb{border:3px solid var(--ink);border-radius:99px;padding:3px 12px;font-size:12px;font-weight:800;cursor:pointer;background:#fff;font-family:inherit;color:var(--ink)}
.bgb.on{background:var(--ink);color:#fff}

.ctrl{display:flex;flex-wrap:wrap;align-items:center;gap:10px 14px;justify-content:center}
.btn{border:3px solid var(--ink);border-radius:12px;background:#fff;font-family:inherit;font-weight:800;font-size:14px;color:var(--ink);padding:6px 14px;cursor:pointer;box-shadow:3px 3px 0 rgba(29,42,74,.85)}
.btn:hover{background:var(--yellow)}
.btn.main{background:var(--pink);color:#fff;min-width:104px}
.btn.main:hover{background:#e13f7c}
.btn:active{transform:translate(2px,2px);box-shadow:1px 1px 0 rgba(29,42,74,.85)}
.ctrl label{font-size:12.5px;font-weight:700;display:flex;align-items:center;gap:6px;color:var(--ink)}
.ctrl input[type=range]{accent-color:var(--pink);width:120px}
.fpsval{font-variant-numeric:tabular-nums;background:var(--yellow);border:2.5px solid var(--ink);border-radius:8px;padding:0 6px;font-size:12px;min-width:34px;text-align:center}
.scrub{width:100%;accent-color:var(--blue)}
.strip{display:grid;grid-template-columns:repeat(8,1fr);gap:6px}
.frame-btn{border:3px solid var(--ink);border-radius:10px;background:#fff;padding:0;cursor:pointer;overflow:hidden;position:relative;aspect-ratio:1/1}
.frame-btn img{width:100%;height:100%;object-fit:contain;display:block;background:#fff}
.frame-btn.on{border-color:var(--pink);box-shadow:0 0 0 2px var(--pink)}
.frame-btn i{position:absolute;left:2px;bottom:1px;font-style:normal;font-size:10px;font-weight:800;background:rgba(29,42,74,.72);color:#fff;border-radius:5px;padding:0 4px;line-height:1.5;font-variant-numeric:tabular-nums}

.info .name{font-size:19px;font-weight:900;margin:0 0 2px}
.info .tagrow{display:flex;gap:6px;flex-wrap:wrap;margin-bottom:8px}
.pill{font-size:11px;font-weight:800;letter-spacing:.04em;border:2.5px solid var(--ink);border-radius:99px;padding:1px 9px;background:var(--yellow)}
.pill.b{background:#DDF2FF}.pill.c{background:#FFE1EB}
.info p.note{font-size:13px;color:#3d4a68;margin:0 0 10px;line-height:1.65}
.facts{display:grid;grid-template-columns:1fr 1fr;gap:6px 8px;margin-bottom:12px}
.fact{border:2.5px dashed rgba(29,42,74,.35);border-radius:10px;padding:4px 8px;font-size:11px;color:var(--muted);font-weight:700}
.fact b{display:block;font-size:14px;color:var(--ink)}
.sheetbox{border:3px solid var(--ink);border-radius:12px;overflow:hidden;background:#1E2036;margin-bottom:8px}
.sheetbox img{display:block;width:100%;aspect-ratio:1/1;object-fit:contain}
.dlrow{display:flex;gap:8px;flex-wrap:wrap}
.dl{display:inline-flex;align-items:center;gap:6px;text-decoration:none;color:var(--ink);font-size:12.5px;font-weight:800;border:3px solid var(--ink);border-radius:11px;padding:4px 11px;background:#fff;box-shadow:3px 3px 0 rgba(29,42,74,.85)}
.dl:hover{background:var(--yellow)}
.dl.p{background:var(--ink);color:#fff}
.dl.p:hover{background:var(--blue)}

section{margin-top:46px}
h2{font-size:22px;margin:0 0 4px;display:flex;align-items:center;gap:10px}
h2 i{display:inline-block;width:14px;height:14px;border-radius:4px;background:var(--pink);border:3px solid var(--ink)}
.lead{color:var(--muted);font-size:14px;margin:0 0 16px}
.chips{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:14px}
.chip{font-size:12.5px;padding:4px 12px;border-radius:99px;border:2.5px solid var(--ink);background:#fff;font-weight:700;cursor:pointer;font-family:inherit;color:var(--ink)}
.chip.on{background:var(--ink);color:#fff}
.parts-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(104px,1fr));gap:10px}
.part{position:relative;border:3px solid var(--ink);border-radius:12px;background:#fff;overflow:hidden;text-decoration:none;color:var(--ink);display:block;transition:transform .12s ease}
.part:hover{transform:translate(-2px,-2px);box-shadow:4px 4px 0 rgba(29,42,74,.85)}
.part .box{aspect-ratio:1/1;display:grid;place-items:center;padding:6px;background:
  conic-gradient(#eef1f8 0 25%,#fff 0 50%,#eef1f8 0 75%,#fff 0) 0 0/16px 16px}
.part.dark .box{background:conic-gradient(#262a44 0 25%,#1E2036 0 50%,#262a44 0 75%,#1E2036 0) 0 0/16px 16px}
.part img{max-width:100%;max-height:100%;display:block}
.part .cap{font-size:10.5px;font-weight:800;padding:3px 4px;border-top:2.5px solid var(--ink);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;background:var(--card);text-align:center;letter-spacing:.02em}
.part .big{position:absolute;top:5px;left:5px;font-size:9px;font-weight:900;background:var(--yellow);border:2px solid var(--ink);border-radius:6px;padding:0 4px}

.duo{display:grid;grid-template-columns:1.05fr 1fr;gap:18px;align-items:start}
@media(max-width:900px){.duo{grid-template-columns:1fr}}
pre.code{margin:0;background:#1E2036;color:#E9EEFF;border:var(--bd);border-radius:16px;padding:14px 16px;font-size:12.5px;line-height:1.7;overflow:auto;box-shadow:5px 6px 0 rgba(29,42,74,.88);font-family:"JetBrains Mono","Cascadia Code",Consolas,monospace}
pre.code .c{color:#8b98c4}.code .k{color:#FFD23F}.code .s{color:#7FE3B0}.code .n{color:#FF9BC2}
table.t{width:100%;border-collapse:collapse;font-size:12.5px;background:var(--card);border:var(--bd);border-radius:14px;overflow:hidden;box-shadow:5px 6px 0 rgba(29,42,74,.88)}
.t th{background:var(--ink);color:#fff;font-size:11.5px;letter-spacing:.04em;padding:7px 8px;text-align:left;white-space:nowrap}
.t td{padding:6px 8px;border-top:2px dashed rgba(29,42,74,.22);vertical-align:top}
.t td b{white-space:nowrap}
.t tr:nth-child(even) td{background:#FFF9EC}
footer{margin-top:44px;font-size:12.5px;color:var(--muted);border-top:4px dashed var(--ink);padding-top:16px;display:flex;gap:16px;flex-wrap:wrap}
kbd{font-family:inherit;font-size:11px;font-weight:800;border:2px solid var(--ink);border-bottom-width:3px;border-radius:6px;padding:0 5px;background:#fff}
</style>
</head>
<body>
<div class="wrap">
<header>
  <span class="badge">捣蛋鬼 TM-001</span>
  <div>
    <h1>角色姿势模组 <small>POSE MODULES · 帧动画</small></h1>
    <div class="sub">8 套循环动作 · 16 帧/套 · 透明底 PNG · 手臂摆动 / 眨眼 / 眼球转动 / 嘴部张合 + 粒子与火焰，逐帧烘焙成可直接进游戏的帧动画</div>
  </div>
  <div class="palette" title="角色主色"><i class="sw" style="background:#2E9BEF"></i><i class="sw" style="background:#F0508C"></i><i class="sw" style="background:#FFD23F"></i><i class="sw" style="background:#7C5CFF"></i></div>
</header>

<div class="statbar">
  <div class="stat"><b>8</b>套循环动画</div>
  <div class="stat"><b>16</b>帧 / 套</div>
  <div class="stat"><b>128</b>张透明帧</div>
  <div class="stat"><b>480×480</b>单帧尺寸</div>
  <div class="stat"><b>12 fps</b>默认帧率（14 冲刺）</div>
  <div class="stat"><b>4×4</b>精灵图布局</div>
  <div class="stat"><b>手臂 ×2</b>局部位移摆动</div>
  <div class="stat"><b>眼 + 嘴</b>眨眼 / 眼球 / 开合</div>
  <div class="stat"><b>__NPARTS__</b>个可复用拆件</div>
</div>

<div class="stage">
  <!-- 左：动画清单 -->
  <div class="panel">
    <h4>动作清单 · 点选切换</h4>
    <div class="anim-list" id="animList"></div>
  </div>

  <!-- 中：舞台 -->
  <div class="screen-wrap">
    <div class="screen" id="screen">
      <canvas id="cv" width="960" height="960"></canvas>
      <div class="bgtag" id="bgtag">背景 · 深蓝舞台</div>
      <div class="fnum" id="fnum">00 / 16</div>
    </div>
    <div class="bgbar">
      <span>看褪底效果：</span>
      <button class="bgb on" data-bg="navy">深蓝</button>
      <button class="bgb" data-bg="cream">奶油</button>
      <button class="bgb" data-bg="town">小镇夜色</button>
      <button class="bgb" data-bg="check">透明格</button>
    </div>
    <div class="panel">
      <div class="ctrl">
        <button class="btn main" id="playBtn">⏸ 暂停</button>
        <button class="btn" id="prevBtn" title="上一帧 ←">◀ 上一帧</button>
        <button class="btn" id="nextBtn" title="下一帧 →">下一帧 ▶</button>
        <label>速度 <input type="range" id="fpsR" min="6" max="24" step="1" value="12"><span class="fpsval" id="fpsV">12</span> fps</label>
        <label><input type="checkbox" id="loopChk" checked> 循环</label>
      </div>
      <input type="range" class="scrub" id="scrub" min="0" max="15" step="1" value="0">
      <div class="strip" id="strip"></div>
    </div>
  </div>

  <!-- 右：当前动作信息 -->
  <div class="panel info">
    <div class="name" id="aName">—</div>
    <div class="tagrow" id="aTags"></div>
    <p class="note" id="aNote"></p>
    <div class="facts" id="aFacts"></div>
    <h4 style="margin-bottom:6px">精灵图 4×4（白色为透明）</h4>
    <div class="sheetbox"><img id="sheetImg" alt="spritesheet"></div>
    <div class="dlrow" id="dlrow"></div>
  </div>
</div>

<section>
  <h2><i></i>拆件库 <small style="font-size:13px;color:var(--muted);font-weight:600">从 8 张姿势图抠出来的透明部件，点任意一块可直接下载 PNG</small></h2>
  <p class="lead">主体按动作分组；彩色小碎片就是每套循环里绕身漂浮的粒子（星星 / 彩带 / 糖果），两团火焰专供喷气背包使用。</p>
  <div class="chips" id="pChips"></div>
  <div class="parts-grid" id="pGrid"></div>
</section>

<section>
  <h2><i></i>接进游戏</h2>
  <p class="lead">两种接法：直接用精灵图 + 帧号，或按 <code>frames/&lt;id&gt;/f00.png…f15.png</code> 逐帧贴图。帧与帧之间首尾相接，循环时不需要过渡帧。</p>
  <div class="duo">
    <pre class="code"><span class="c">// 方式 A：一张精灵图 + 帧号（Canvas / 任意引擎通用）</span>
<span class="k">const</span> sheet = <span class="k">new</span> Image();
sheet.src = <span class="s">'捣蛋鬼_循环动画/sheets/jetpack_sheet.png'</span>;
<span class="k">const</span> COLS = <span class="n">4</span>, CELL = <span class="n">480</span>, FRAMES = <span class="n">16</span>;
<span class="k">let</span> t = <span class="n">0</span>, frame = <span class="n">0</span>;              <span class="c">// 冲刺套 14fps</span>
<span class="k">function</span> update(dt){
  t += dt;
  <span class="k">while</span> (t &gt;= <span class="n">1</span>/<span class="n">14</span>) { t -= <span class="n">1</span>/<span class="n">14</span>; frame = (frame + <span class="n">1</span>) % FRAMES; }
}
<span class="k">function</span> draw(ctx, x, y){
  <span class="k">const</span> sx = (frame % COLS) * CELL, sy = ((frame / COLS) | <span class="n">0</span>) * CELL;
  ctx.drawImage(sheet, sx, sy, CELL, CELL, x, y, CELL, CELL);
}

<span class="c">// 方式 B：Godot 4 · AnimatedSprite2D</span>
<span class="c">// 将 frames/jetpack/ 下 f00~f15 拖进 SpriteFrames 新建动画</span>
<span class="c">// 名称 jetpack，FPS=14，Loop=On；状态机里按动作切 play()</span>

<span class="c">// 方式 C：逐帧 PNG（其它引擎 / 序列帧工具）</span>
<span class="c">// frames/jetpack/f00.png → f15.png，480×480 RGBA，原点在中心，脚底约在 y≈430</span></pre>
    <table class="t" id="animTable">
      <thead><tr><th>套</th><th>动作</th><th>帧率</th><th>循环时长</th><th>用在哪</th></tr></thead>
      <tbody></tbody>
    </table>
  </div>
</section>

<section>
  <h2><i></i>制作说明</h2>
  <p class="lead">为什么不直接拿 AI 图切网格：AI 出的是「一张完整插画」，角色与背景、道具粘连，直接切图会带着底噪。所以流程是 <b>抠主体 → 拆散件 → 程序逐帧重排</b>，每帧都是独立透明图层，边缘不会互相污染。</p>
  <div class="duo">
    <div class="panel">
      <h4>管线四步</h4>
      <ol style="margin:0;padding-left:20px;font-size:13px;line-height:1.9">
        <li><b>抠主体</b>：按每张图的底色类型（白 / 紫 / 天蓝 / 米色）泛洪去背景，只保留最大连通域，边缘羽化 0.7px。</li>
        <li><b>拆散件</b>：把不与主体相连的星星、彩带、糖果、火焰按连通域切出来，共 __NPARTS__ 件，记录尺寸与主色。</li>
        <li><b>表情与肢体绑定</b>：自动定位眼睛/瞳孔/牙齿——<b>手臂</b>用绕肩的局部位移场（双线性重采样，肩部权重 0、手掌最大）摆动；<b>眨眼</b>把眼睛图层纵向压扁并先补掉眼窝；<b>瞳孔</b>在眼白椭圆内平移；<b>嘴</b>以顶边为轴缩放张合。</li>
        <li><b>逐帧合成</b>：2× 超采样（960）画一帧再缩到 480；整体做正弦上下颠 / 摇摆 / 挤压拉伸，散件沿椭圆轨道反向绕行并自转，火焰独立伸缩。</li>
        <li><b>打包</b>：16 帧透明 PNG + 4×4 精灵图 + 本页预览与参数表。每一步都写回 <code>_build/render.py</code> 的配置，改数字就能重烘。</li>
      </ol>
    </div>
    <div class="panel">
      <h4>和设定表的对应</h4>
      <ul style="margin:0;padding-left:20px;font-size:13px;line-height:1.9">
        <li><b>滑板两套</b>（加分礼炮 / 万圣夜）对应「移动中」与「夜间巡逻」状态。</li>
        <li><b>喷气冲刺</b>是追逐状态的核心表现，建议 14fps 并在起步 0.3 秒内切到这一套。</li>
        <li><b>热气球 / 独轮车 / 甜甜圈</b>是滞空与招牌整蛊动作，节奏放慢，让居民「看到它来了」。</li>
        <li><b>讨糖与舔糖</b>是社交与空闲循环，可作为默认待机动画。</li>
      </ul>
    </div>
  </div>
</section>

<footer>
  <span>捣蛋鬼 TM-001 · 角色姿势模组 v1</span>
  <span>快捷键：<kbd>空格</kbd> 播放/暂停 · <kbd>←</kbd><kbd>→</kbd> 逐帧</span>
  <span>帧目录：捣蛋鬼_循环动画/frames/ · 精灵图：捣蛋鬼_循环动画/sheets/ · 部件：捣蛋鬼_循环动画/parts/</span>
</footer>
</div>

<script>
const DATA = __DATA__;
const BASE = '捣蛋鬼_循环动画/';
const FPS_DEFAULT = 12;

/* ---------- 预加载 ---------- */
const cache = {};       // id -> [Image x16]
let loaded = 0, total = DATA.anims.length * 16;
DATA.anims.forEach(a => {
  cache[a.id] = [];
  for (let i = 0; i < a.frames; i++){
    const im = new Image();
    im.onload = im.onerror = () => { loaded++; };
    im.src = BASE + a.dir + '/f' + String(i).padStart(2,'0') + '.png';
    cache[a.id].push(im);
  }
});

/* ---------- 状态 ---------- */
const S = { idx: 0, frame: 0, playing: true, fps: FPS_DEFAULT, loop: true, bg: 'navy', t: 0, last: performance.now() };
const cv = document.getElementById('cv');
const ctx = cv.getContext('2d');

/* ---------- 背景绘制 ---------- */
function paintBg(){
  const W = cv.width, H = cv.height;
  if (S.bg === 'navy'){ ctx.fillStyle = '#1E2036'; ctx.fillRect(0,0,W,H); }
  else if (S.bg === 'cream'){ ctx.fillStyle = '#FFF1D2'; ctx.fillRect(0,0,W,H);
    ctx.fillStyle = 'rgba(29,42,74,.07)';
    for (let y=18; y<H; y+=44) for (let x=18; x<W; x+=44){ ctx.beginPath(); ctx.arc(x,y,2.6,0,7); ctx.fill(); }
  }
  else if (S.bg === 'town'){
    const g = ctx.createLinearGradient(0,0,0,H); g.addColorStop(0,'#141A38'); g.addColorStop(.62,'#3B2E6E'); g.addColorStop(1,'#7A4F9E');
    ctx.fillStyle = g; ctx.fillRect(0,0,W,H);
    // 月亮
    ctx.fillStyle = '#FFE9A8'; ctx.beginPath(); ctx.arc(W*.82,H*.16,52,0,7); ctx.fill();
    ctx.fillStyle = '#2A2258'; ctx.beginPath(); ctx.arc(W*.82+26,H*.16-12,46,0,7); ctx.fill();
    // 星星
    let rnd = 7; const rand = () => (rnd = (rnd*16807)%2147483647) / 2147483647;
    ctx.fillStyle = 'rgba(255,255,255,.7)';
    for (let i=0;i<60;i++){ ctx.beginPath(); ctx.arc(rand()*W, rand()*H*.5, rand()*2+1, 0, 7); ctx.fill(); }
    // 远处房子剪影
    ctx.fillStyle = '#241C4E';
    const hs = [[0,.78,.18],[.16,.72,.14],[.32,.80,.2],[.5,.70,.12],[.64,.76,.22],[.84,.82,.16]];
    hs.forEach(([x,y,w])=>{ ctx.fillRect(W*x, H*y, W*w, H*(1-y)); });
    ctx.beginPath(); ctx.moveTo(W*0,H*.80); ctx.lineTo(W*.5,H*.66); ctx.lineTo(W,H*.80); ctx.lineTo(W,H); ctx.lineTo(0,H); ctx.closePath();
    ctx.fillStyle = '#1A1439'; ctx.fill();
    // 窗灯
    ctx.fillStyle = '#FFD23F';
    [[.05,.84],[.21,.80],[.36,.86],[.55,.80],[.69,.84],[.88,.88]].forEach(([x,y])=>{ ctx.fillRect(W*x, H*y, 16, 20); });
    // 地面
    ctx.fillStyle = '#150F30'; ctx.fillRect(0, H*.925, W, H*.075);
  }
  else { // checker
    const s = 40;
    for (let y=0; y<H; y+=s) for (let x=0; x<W; x+=s){
      ctx.fillStyle = ((x/s + y/s) % 2 === 0) ? '#2a2e4c' : '#232642';
      ctx.fillRect(x,y,s,s);
    }
  }
}

/* ---------- 绘制当前帧 ---------- */
function paint(){
  const a = DATA.anims[S.idx];
  paintBg();
  const im = cache[a.id][S.frame];
  if (im && im.complete && im.naturalWidth) ctx.drawImage(im, 0, 0, cv.width, cv.height);
  document.getElementById('fnum').textContent = String(S.frame).padStart(2,'0') + ' / ' + a.frames;
}

/* ---------- 主循环 ---------- */
function tick(now){
  const dt = Math.min(0.1, (now - S.last) / 1000); S.last = now;
  const a = DATA.anims[S.idx];
  if (S.playing){
    S.t += dt * S.fps;
    if (S.t >= 1){
      const step = Math.floor(S.t); S.t -= step;
      let nf = S.frame + step;
      if (nf >= a.frames){ if (S.loop) nf = nf % a.frames; else { nf = a.frames - 1; S.playing = false; syncPlayBtn(); } }
      if (nf !== S.frame){ S.frame = nf; syncFrameUI(); }
    }
  } else if (S.playing === false && S.loop === false && S.frame >= a.frames - 1 && S.t > 0){ S.t = 0; }
  paint();
  requestAnimationFrame(tick);
}

/* ---------- UI ---------- */
const el = id => document.getElementById(id);

function buildList(){
  const box = el('animList'); box.innerHTML = '';
  DATA.anims.forEach((a, i) => {
    const b = document.createElement('button');
    b.className = 'anim-btn' + (i === S.idx ? ' on' : '');
    b.innerHTML = '<span class="thumb"><img alt="" src="' + BASE + a.dir + '/f00.png"></span>' +
                  '<span><span class="t">' + a.name + '</span><br><span class="k">' + a.id.toUpperCase().replace('_',' · ') + ' · ' + a.fps + 'fps</span></span>';
    b.onclick = () => selectAnim(i);
    box.appendChild(b);
  });
}

function buildStrip(){
  const a = DATA.anims[S.idx];
  const st = el('strip'); st.innerHTML = '';
  for (let i = 0; i < a.frames; i++){
    const b = document.createElement('button');
    b.className = 'frame-btn' + (i === S.frame ? ' on' : '');
    b.innerHTML = '<img alt="f' + i + '" src="' + BASE + a.dir + '/f' + String(i).padStart(2,'0') + '.png"><i>' + String(i).padStart(2,'0') + '</i>';
    b.onclick = () => { S.frame = i; S.t = 0; S.playing = false; syncPlayBtn(); syncFrameUI(); };
    st.appendChild(b);
  }
  el('scrub').max = a.frames - 1;
}

function buildInfo(){
  const a = DATA.anims[S.idx];
  el('aName').textContent = a.name;
  el('aTags').innerHTML = a.tag.split(' · ').map((t, i) => '<span class="pill ' + (i ? 'b' : '') + '">' + t + '</span>').join('') +
                          '<span class="pill c">' + a.id + '</span>';
  el('aNote').textContent = a.note;
  const loopSec = (a.frames / a.fps).toFixed(2);
  el('aFacts').innerHTML =
    '<div class="fact">帧数<b>' + a.frames + ' 帧</b></div>' +
    '<div class="fact">默认帧率<b>' + a.fps + ' fps</b></div>' +
    '<div class="fact">循环时长<b>' + loopSec + ' 秒</b></div>' +
    '<div class="fact">单帧尺寸<b>480 × 480</b></div>';
  el('sheetImg').src = BASE + a.sheet;
  el('dlrow').innerHTML =
    '<a class="dl p" download href="' + BASE + a.sheet + '">↓ 精灵图 4×4</a>' +
    '<a class="dl" target="_blank" href="' + BASE + a.dir + '/f00.png">↓ 单帧 f00.png</a>' +
    '<a class="dl" target="_blank" href="' + BASE + a.dir + '/f15.png">↓ 单帧 f15.png</a>';
}

function syncFrameUI(){
  el('fnum').textContent = String(S.frame).padStart(2,'0') + ' / ' + DATA.anims[S.idx].frames;
  el('scrub').value = S.frame;
  const btns = el('strip').children;
  for (let i = 0; i < btns.length; i++) btns[i].classList.toggle('on', i === S.frame);
}

function syncPlayBtn(){
  el('playBtn').textContent = S.playing ? '⏸ 暂停' : '▶ 播放';
}

function selectAnim(i){
  S.idx = i; S.frame = 0; S.t = 0; S.playing = true;
  S.fps = DATA.anims[i].fps; el('fpsR').value = S.fps; el('fpsV').textContent = S.fps;
  el('loopChk').checked = S.loop = true;
  document.querySelectorAll('.anim-btn').forEach((b, k) => b.classList.toggle('on', k === i));
  buildStrip(); buildInfo(); syncFrameUI(); syncPlayBtn();
}

/* 控件 */
el('playBtn').onclick = () => { S.playing = !S.playing; S.t = 0; syncPlayBtn(); };
el('prevBtn').onclick = () => { S.playing = false; S.frame = (S.frame - 1 + 16) % 16; S.t = 0; syncPlayBtn(); syncFrameUI(); };
el('nextBtn').onclick = () => { S.playing = false; S.frame = (S.frame + 1) % 16; S.t = 0; syncPlayBtn(); syncFrameUI(); };
el('fpsR').oninput = e => { S.fps = +e.target.value; el('fpsV').textContent = S.fps; };
el('loopChk').onchange = e => { S.loop = e.target.checked; };
el('scrub').oninput = e => { S.playing = false; S.frame = +e.target.value; S.t = 0; syncPlayBtn(); syncFrameUI(); };
document.querySelectorAll('.bgb').forEach(b => b.onclick = () => {
  S.bg = b.dataset.bg;
  document.querySelectorAll('.bgb').forEach(x => x.classList.toggle('on', x === b));
  el('bgtag').textContent = '背景 · ' + ({navy:'深蓝舞台', cream:'奶油纸', town:'小镇夜色', check:'透明格'})[S.bg];
});
window.addEventListener('keydown', e => {
  if (e.code === 'Space'){ e.preventDefault(); el('playBtn').click(); }
  if (e.code === 'ArrowLeft'){ el('prevBtn').click(); }
  if (e.code === 'ArrowRight'){ el('nextBtn').click(); }
});

/* 表格 */
(function(){
  const tb = document.querySelector('#animTable tbody');
  DATA.anims.forEach((a, i) => {
    const tr = document.createElement('tr');
    tr.innerHTML = '<td><b>A' + (i+1) + '</b></td><td><b>' + a.name + '</b><br><span style="color:var(--muted);font-size:11.5px">' + a.tag + '</span></td>' +
                   '<td>' + a.fps + ' fps</td><td>' + (a.frames / a.fps).toFixed(2) + ' s</td><td style="color:#3d4a68">' + a.note + '</td>';
    tb.appendChild(tr);
  });
})();

/* 拆件库 */
let curGroup = 'ALL';
function buildParts(){
  const chips = el('pChips'); chips.innerHTML = '';
  const counts = {};
  DATA.parts.forEach(p => counts[p.group] = (counts[p.group] || 0) + 1);
  const mk = (code, label) => {
    const c = document.createElement('button');
    c.className = 'chip' + (curGroup === code ? ' on' : '');
    c.textContent = label; c.onclick = () => { curGroup = code; buildParts(); };
    chips.appendChild(c);
  };
  mk('ALL', '全部 ' + DATA.parts.length);
  DATA.groups.forEach(g => mk(g.code, g.code + ' ' + g.label + ' · ' + counts[g.code]));
  const grid = el('pGrid'); grid.innerHTML = '';
  DATA.parts.filter(p => curGroup === 'ALL' || p.group === curGroup).forEach(p => {
    const a = document.createElement('a');
    a.className = 'part' + (p.kind === '主体' || p.kind === '火焰' ? ' dark' : '');
    a.href = BASE + p.file; a.download = ''; a.title = p.file + ' · ' + p.w + '×' + p.h;
    const cap = p.kind === '主体' ? ('主体 · ' + p.group) : p.kind === '火焰' ? ('火焰 ' + p.num) : ('散件 ' + p.num);
    a.innerHTML = '<div class="box"><img loading="lazy" alt="" src="' + BASE + p.file + '"></div>' +
      '<span class="big">' + p.kind + '</span>' +
      '<div class="cap">' + cap + '</div>';
    grid.appendChild(a);
  });
}

/* 启动 */
buildList(); buildStrip(); buildInfo(); buildParts();
el('fpsR').value = DATA.anims[0].fps; el('fpsV').textContent = DATA.anims[0].fps; S.fps = DATA.anims[0].fps;
syncFrameUI(); requestAnimationFrame(tick);
</script>
</body>
</html>
"""

html = HTML.replace("__DATA__", json.dumps(DATA, ensure_ascii=False)).replace("__NPARTS__", str(len(parts)))
out = os.path.join(ROOT, "捣蛋鬼_角色姿势模组.html")
open(out, "w", encoding="utf8").write(html)
print("written", out, len(html), "parts", len(parts))
