# -*- coding: utf-8 -*-
"""捣蛋鬼 × 失味食堂 配对页 · 自测（58 条断言，回归用）
用法：  python 02_测试/run_pairtest.py
流程：  读《05_配对_失味食堂/失味食堂×捣蛋鬼.html》→ 注入 rAF 垫片 / 报错收集 / 断言
        → 写同目录 _pairtest_tmp.html → 本机 Edge / Chrome 无头 --dump-dom 跑（虚拟时钟约 26s）
        → 解析 #pairtest-result → 打印结果 → 删除临时页
退出码：0 全通过；1 有 FAIL / 异常；2 找不到浏览器或没拿到结果

覆盖：
  - 画面：400×244 像素画布、pixelated 最近邻放大、无 WebP 内嵌（原生重绘，不糊）
  - 行动：和厨师同一路网走（walk 时 alt=0 / 地面），热气球与喷射背包都是飞行模式（air、alt>0）
  - 撒糖：6 颗 × 7 种糖果，落在厨师必经之路；先落地停留，厨师走过捡到才变成「赠糖」并 +1 好感
  - 做菜：赠糖进 raw（from=捣蛋鬼, price=0），可做安眠牛奶 / 快乐布丁
  - 飞行：热气球本周 4 次 / 冷却 42 步；喷射背包冷却 3 步；skip 跨周后额度重置
  - 夜间：22:00–06:00 夜闯小屋开派对（摸去小屋 → 钻进屋里开派对 → 吵醒她并掷报警概率）
    报警概率 = 20% + 好感差 + 被折腾记录 + 连闯次数 + 安全感差（中立≥45% / 冷淡≥75% / 敌视 100%）
    每场：好感 −10、心情 −6、她家不安值 +8（逐日恢复 10）、记 6 步；掷中 → 报警 + 喷射背包逃跑
  - 面板 / 暂停恢复 / 无页面错误
"""
import html
import io
import os
import re
import subprocess
import sys
import urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = os.path.join(ROOT, "05_配对_失味食堂", "失味食堂×捣蛋鬼.html")
TMP = os.path.join(os.path.dirname(SRC), "_pairtest_tmp.html")
BROWSERS = [
    os.environ.get("BROWSER", ""),
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
]

s = io.open(SRC, encoding="utf-8").read()
assert "<meta charset=utf-8>" in s, "unexpected page head"
head_inject = (
    '<script>window.requestAnimationFrame=function(cb){return setTimeout(function(){cb(performance.now());},16);};'
    'window.__errs=[];window.addEventListener("error",function(e){window.__errs.push((e.error&&e.error.stack)||e.message);});</script>'
)
s = s.replace("<meta charset=utf-8>", "<meta charset=utf-8>" + head_inject, 1)

HARNESS = r'''<pre id="pairtest-result" style="display:none"></pre>
<script>
(function(){
  var out = [], T = window.__ysTest, samples = {};
  function ok(n, c, x){ out.push((c ? 'PASS ' : 'FAIL ') + n + (x !== undefined && x !== null ? ' | ' + x : '')); }
  function finish(){
    ok('no page errors', window.__errs.length === 0, window.__errs.join(' ;; '));
    ok('no runtime errors (__ysErr)', !window.__ysErr, window.__ysErr || 'none');
    document.getElementById('pairtest-result').textContent = out.join('\n');
  }
  if (!T) { out.push('FAIL __ysTest missing'); finish(); return; }
  var YS = T.YS;
  var snap = {};
  function take(name){
    var g = 0, a = 0;
    YS.candies.forEach(function(c){ if (c.state === 'ground') g++; else a++; });
    snap[name] = {
      tick: tick, h: h, day: day, mode: YS.mode, anim: YS.anim, alt: YS.alt,
      aff: YS.aff, picked: YS.pickedTotal, candy: YS.candy, candies: YS.candies.length,
      ground: g, air: a, flyUsed: YS.flyUsed, flyCd: YS.flyCd,
      sugar: raw.filter(function(z){ return z.a === '糖'; }).length,
      sugarFromImp: raw.filter(function(z){ return z.a === '糖' && z.from === '捣蛋鬼' && z.price === 0; }).length,
      rawLen: raw.length, away: YS.away, visible: YS.visible, on: YS.on
    };
  }

  // ---- 首帧检查（等 init 执行） ----
  setTimeout(function(){
    var cv = document.getElementById('ysLayer');
    ok('boot: overlay canvas exists', !!cv && cv.width === 400 && cv.height === 244, cv ? cv.width + 'x' + cv.height : 'none');
    ok('boot: overlay pixelated (not blurry)', !!cv && getComputedStyle(cv).imageRendering === 'pixelated', cv && getComputedStyle(cv).imageRendering);
    ok('boot: panel #ysPanel present', !!document.getElementById('ysPanel') && document.getElementById('ysPanel').textContent.indexOf('捣蛋鬼') >= 0);
    ok('boot: no embedded webp sheets (redrawn as pixel art)', document.querySelectorAll('img[src^="data:image/webp"]').length === 0);
    ok('boot: start visible + ground + idle at 杂货摊前', YS.visible && YS.mode === 'ground' && YS.anim === 'idle' && YS.x === 324 && YS.y === 190, [YS.x, YS.y, YS.mode, YS.anim].join('/'));
    ok('boot: aff 60, no raw sugar', YS.aff === 60 && raw.filter(function(z){ return z.a === '糖'; }).length === 0, YS.aff + '/' + raw.filter(function(z){ return z.a === '糖'; }).length);
    ok('v5 params: FLY_MIN 80 / FLY_SEC 3 / FLY_CD 42 / FLY_WEEK_MAX 4 / 6 candies', T.FLY_MIN === 80 && T.FLY_SEC === 3 && T.FLY_CD === 42 && T.FLY_WEEK_MAX === 4 && T.CANDY_PER_SCATTER === 6, [T.FLY_MIN, T.FLY_SEC, T.FLY_CD, T.FLY_WEEK_MAX, T.CANDY_PER_SCATTER].join('/'));
    ok('candy types: 7 kinds of candies', T.CANDY_TYPES.length === 7 && new Set(T.CANDY_TYPES.map(function(c){ return c.name; })).size === 7, T.CANDY_TYPES.map(function(c){ return c.name; }).join('、'));
    ok('recipes using 糖 exist (安眠牛奶 / 快乐布丁)', recipes[6].a.indexOf('糖') >= 0 && recipes[7].a.indexOf('糖') >= 0 && recipes[6].n === '安眠牛奶' && recipes[7].n === '快乐布丁', recipes[6].n + ',' + recipes[7].n);
    ok('route graph connects all roam nodes', ['home','forest','sheep','river','kitchen','r80','r120','r170','r220','r274','r320'].every(function(k){ var r = T.routeKeys('grocery', k); return r && r.pts.length >= 2; }));
    ok('far-route threshold: grocery→r120 >= FLY_MIN', T.routeKeys('grocery', 'r120').len >= T.FLY_MIN, Math.round(T.routeKeys('grocery', 'r120').len));
    // ---- 夜间参数 / 报警概率公式（纯函数） ----
    var P = T.nightAlarmProb;
    ok('night: isNight 22/0/5 true, 6/21 false', T.isNight(22) && T.isNight(0) && T.isNight(5) && !T.isNight(6) && !T.isNight(21));
    ok('night: baseline alarm prob 20% (好感60 / 记录0 / 首场 / 安全感80)', Math.abs(P(60, 0, 0, 80) - 0.20) < 1e-9, P(60, 0, 0, 80));
    ok('night: prob rises when 好感 lower (50 → 30%; 中立 floor 45% at 45)', P(50, 0, 0, 80) > P(60, 0, 0, 80) && Math.abs(P(45, 0, 0, 80) - 0.45) < 1e-9, P(50, 0, 0, 80) + '/' + P(45, 0, 0, 80));
    ok('night: tier floors 中立45% / 冷淡75% / 敌视100%', P(55, 0, 0, 80) === 0.45 && P(35, 0, 0, 80) >= 0.75 && P(20, 0, 0, 80) === 1, [P(55, 0, 0, 80), P(35, 0, 0, 80), P(20, 0, 0, 80)].join('/'));
    ok('night: prob rises with 被折腾记录', P(60, 5, 0, 80) > P(60, 0, 0, 80), P(60, 5, 0, 80));
    ok('night: prob rises with 同一晚连闯 (第2场)', P(45, 0, 1, 80) > P(45, 0, 0, 80), P(45, 0, 1, 80));
    ok('night: prob rises when 安全感 lower', P(60, 0, 0, 20) > P(60, 0, 0, 80), P(60, 0, 0, 20));
    ok('night: constants 每晚3场 / 每场3.2秒', T.NIGHT_PARTY_MAX === 3 && T.NIGHT_PARTY_MS === 3200);
    ok('night: prob rises with 她家不安值 (unrest)', P(60, 0, 0, 80, 24) > P(60, 0, 0, 80, 0), P(60, 0, 0, 80, 24) + ' vs ' + P(60, 0, 0, 80, 0));
  }, 90);

  // ---- 每 20ms 采样一次状态（证明走 / 飞 / 糖落地 / 飞行高度） ----
  var lastPicked = 0;
  samples = { walkGround: 0, balloonAir: 0, jetAir: 0, jetEscape: 0, restCandy: 0, airCandy: 0, scatterAct: 0, trickAct: 0, tauntAct: 0, nightBalloon: 0 };
  var iv = setInterval(function(){
    try {
      var t = performance.now();
      if (YS.anim === 'walk' && YS.mode === 'ground' && YS.alt === 0) samples.walkGround++;
      if (YS.flight && YS.flight.kind === 'balloon' && YS.mode === 'air' && YS.alt > 3) samples.balloonAir++;
      if (YS.flight && YS.flight.kind === 'jetpack' && YS.mode === 'air' && YS.alt > 3) { samples.jetAir++; if (YS.flight.opts && YS.flight.opts.escape) samples.jetEscape++; }
      if (YS.candies.some(function(c){ return c.state === 'ground'; })) samples.restCandy++;
      if (YS.candies.some(function(c){ return c.state === 'air' && c.t0 <= t; })) samples.airCandy++;
      if (YS.act && YS.act.type === 'scatter') samples.scatterAct++;
      if (YS.act && YS.act.type === 'trick') samples.trickAct++;
      if (YS.act && YS.act.type === 'taunt') samples.tauntAct++;
      if (YS.flight && YS.flight.kind === 'balloon' && T.isNight(h)) samples.nightBalloon++;
      if (YS.pickedTotal > lastPicked) {
        if (YS.aff > 100 || YS.aff < 0) out.push('FAIL aff out of range on pickup');
        if (!raw.some(function(z){ return z.a === '糖' && z.from === '捣蛋鬼'; })) out.push('FAIL pickup without 捣蛋鬼 sugar in raw');
        lastPicked = YS.pickedTotal;
      }
    } catch(e) { out.push('FAIL sampler error: ' + e.message); }
  }, 20);

  // ---- 2.5s：第一次撒糖已落地并被捡走 ----
  setTimeout(function(){
    take('t2500');
    var s = snap.t2500;
    ok('t~2.5s: scatter fired (1/3)', s.candy === 1, 'candy=' + s.candy);
    ok('t~2.5s: candies landed on route then picked', s.picked >= 1 && samples.restCandy > 0, 'picked=' + s.picked + ' restSamples=' + samples.restCandy);
    ok('t~2.5s: sugar in inventory equals picked', s.sugar === s.picked && s.sugarFromImp === s.picked, 'sugar=' + s.sugar + '/' + s.sugarFromImp + ' picked=' + s.picked);
    ok('t~2.5s: 好感 only rises from picks (60 + picked)', s.aff === 60 + s.picked, 'aff=' + s.aff + ' picked=' + s.picked);
    ok('t~2.5s: candy air samples seen (arc toss)', samples.airCandy > 0, 'airSamples=' + samples.airCandy);
    ok('t~2.5s: scatter anim played', samples.scatterAct > 0, 'scatterSamples=' + samples.scatterAct);
  }, 2500);

  // ---- 5.6s：热气球飞行模式 ----
  setTimeout(function(){
    take('t5600');
    var s = snap.t5600;
    ok('t~5.6s: balloon flight seen in air (alt>3)', samples.balloonAir > 0, 'balloonAirSamples=' + samples.balloonAir);
    ok('t~5.6s: balloon quota used 1 / cooldown set', s.flyUsed === 1 && s.flyCd >= 36 && s.flyCd <= 42, 'used=' + s.flyUsed + ' cd=' + s.flyCd);
    ok('t~5.6s: log mentions 热气球起飞', YS.logs.some(function(l){ return l.s.indexOf('热气球起飞') >= 0; }));
  }, 5600);

  // ---- 22.5s：第二轮撒糖 / 恶作剧 / 喷射背包 / 暂停恢复 / 跨周 ----
  setTimeout(function(){
    take('t22500');
    var s = snap.t22500;
    ok('22.5s: second scatter fired (2/3)', s.candy >= 2, 'candy=' + s.candy);
    ok('22.5s: candies picked again (>=10 total)', s.picked >= 10, 'picked=' + s.picked);
    ok('22.5s: sugar += picked (all picked candies are 糖)', s.sugarFromImp >= 10 && s.aff > 20, 'sugar=' + s.sugar + ' fromImp=' + s.sugarFromImp + ' aff=' + s.aff);
    ok('22.5s: walking on ground seen', samples.walkGround > 0, 'walkSamples=' + samples.walkGround);
    ok('22.5s: trick anim seen', samples.trickAct > 0, 'trickSamples=' + samples.trickAct);
    ok('22.5s: jetpack flight seen (飞行模式)', samples.jetAir > 0, 'jetAirSamples=' + samples.jetAir);
    ok('22.5s: candy rest-on-road samples > 0', samples.restCandy > 0, 'restSamples=' + samples.restCandy);
    ok('22.5s: hot-air balloon + jetpack both bound to 飞行模式 (alt>0, mode=air)', samples.balloonAir > 0 && samples.jetAir > 0);
    ok('22.5s: no errors so far', window.__errs.length === 0 && !window.__ysErr, (window.__ysErr || 'ok'));
    var panel = document.getElementById('ysPanel').textContent;
    ok('panel: shows 路上糖果 / 已捡 / 热气球 / 喷射背包', panel.indexOf('路上糖果') >= 0 && panel.indexOf('已捡') >= 0 && panel.indexOf('热气球') >= 0 && panel.indexOf('喷射背包') >= 0);
    ok('panel: status shows 地面/飞行', YS.visible && (T.statusText().indexOf('地面') >= 0 || T.statusText().indexOf('飞行') >= 0), T.statusText());

    window.YSP_toggle();
    ok('toggle pause: visitor hidden, on=false', YS.on === false && YS.visible === false && YS.flight === null);
    window.YSP_toggle();
    ok('toggle resume: visible at 杂货摊前, on=true', YS.on === true && YS.visible === true && YS.mode === 'ground' && YS.node === 'grocery');

    if (typeof skip === 'function') {
      skip(170);
      setTimeout(function(){
        ok('skip(170): day jumped into week 2 & quota reset 0/4', Math.floor((day - 1) / 7) >= 1 && YS.flyUsed === 0, 'day=' + day + ' flyUsed=' + YS.flyUsed + ' flyCd=' + YS.flyCd);
        ok('skip(170): cooldowns cleared', YS.flyCd === 0 && YS.jetCd === 0 && YS.trickCd === 0, YS.flyCd + '/' + YS.jetCd + '/' + YS.trickCd);

        // ---- 夜间：22:00 后夜闯小屋开派对 ----
        YS.trickCd = 0; YS.flyCd = 0; YS.jetCd = 0; YS.away = 0; YS.visible = true; YS.flight = null; YS.walk = null; YS.act = null; YS.raid = null;
        var nb = { aff: YS.aff, record: YS.record, mood: v[2], safety: v[4], loss: (typeof loss === 'number' ? loss : null) };
        var ns = { go: 0, inside: 0, hidden: 0 };
        var niv = setInterval(function(){
          if (YS.raid && YS.raid.phase === 'go') ns.go++;
          if (YS.raid && YS.raid.phase === 'inside') { ns.inside++; if (!YS.visible) ns.hidden++; }
        }, 20);
        run = true;
        skip((22 - h + 24) % 24);
        run = true;
        setTimeout(function(){
          try { clearInterval(niv); } catch (e) {}
          var ln = YS.lastNight;
          ok('night: 22:00 tick starts night raid (go→inside→party)', !!ln && ns.go > 0 && ns.inside > 0 && ns.hidden > 0 && YS.nightParty >= 1, 'go=' + ns.go + ' inside=' + ns.inside + ' hidden=' + ns.hidden + ' party=' + YS.nightParty);
          ok('night: no hot-air balloon at night', !T.canBalloon() && samples.nightBalloon === 0, 'can=' + T.canBalloon() + ' samples=' + samples.nightBalloon);
          ok('night: logs mention 夜闯 / 报警概率', YS.logs.some(function(l){ return l.s.indexOf('夜闯') >= 0; }) && YS.logs.some(function(l){ return l.s.indexOf('报警概率') >= 0; }));
          ok('night: panel shows 夜闯小屋开派对 + 报警概率', document.getElementById('ysPanel').textContent.indexOf('夜闯小屋开派对') >= 0 && document.getElementById('ysPanel').textContent.indexOf('报警概率') >= 0);
          if (ln) {
            ok('night: verdict = roll < p (consistency)', ln.alarm === (ln.roll < ln.p), 'p=' + ln.p + ' roll=' + ln.roll + ' alarm=' + ln.alarm);
            ok('night: 好感 −10 per party', YS.aff === nb.aff - 10 * YS.nightParty, 'aff=' + YS.aff + ' np=' + YS.nightParty);
            ok('night: 不安 +8 per party (unrest)', YS.unrest === 8 * YS.nightParty, 'unrest=' + YS.unrest + ' np=' + YS.nightParty);
            if (ln.alarm) ok('night: alarm → 警灯 / 喷射背包逃跑 / away', !!YS.siren || YS.away > 0 || (YS.flight && YS.flight.opts && YS.flight.opts.escape) || YS.arrestCd > 0, 'away=' + YS.away + ' flight=' + (YS.flight ? YS.flight.kind : '-') + ' arrestCd=' + YS.arrestCd);
            else ok('night: no alarm → imp stays visible (roams on)', YS.visible === true, 'visible=' + YS.visible);
          } else {
            ok('night: lastNight record present', false, 'no party resolved');
          }
          // ---- 确定性分支：强制结算一场屋内派对 ----
          YS.flight = null; YS.away = 0; YS.walk = null; YS.act = null; YS.visible = false;
          YS.aff = 60; YS.record = 0; YS.unrest = 0; v[2] = 50;
          var np0 = YS.nightParty;
          YS.raid = { phase: 'inside', t0: 0, acc: 0, accN: 0, accB: 0 };
          T.finishNightParty(performance.now(), 0.99);
          ok('forced no-alarm: verdict false, aff −10, record +6, back at 小屋门口', YS.lastNight.alarm === false && YS.aff === 50 && YS.record === 6 && YS.visible === true && YS.node === 'home' && YS.nightParty === np0 + 1, 'aff=' + YS.aff + ' rec=' + YS.record + ' vis=' + YS.visible + ' node=' + YS.node);
          ok('forced no-alarm: 心情 −6 & 不安 +8', v[2] === 44 && YS.unrest === 8, 'mood=' + v[2] + ' unrest=' + YS.unrest);
          // 敌视 → 概率 100%，掷 50% 也必报警
          YS.raid = { phase: 'inside', t0: 0, acc: 0, accN: 0, accB: 0 };
          YS.aff = 15; YS.record = 0; YS.jetCd = 0; YS.flight = null; YS.visible = false; YS.unrest = 8; v[2] = 50;
          T.finishNightParty(performance.now(), 0.5);
          ok('forced alarm (敌视): p=100%, verdict true, aff −10 → 5, 心情 −6, 不安 +8', YS.lastNight.p === 1 && YS.lastNight.alarm === true && YS.aff === 5 && v[2] === 44 && YS.unrest === 16, 'p=' + YS.lastNight.p + ' aff=' + YS.aff + ' mood=' + v[2] + ' unrest=' + YS.unrest);
          ok('forced alarm: 警灯亮 + arrestCd 18 + 喷射背包起飞逃跑', !!YS.siren && YS.arrestCd === 18 && !!YS.flight && YS.flight.kind === 'jetpack' && !!(YS.flight.opts && YS.flight.opts.escape), 'siren=' + !!YS.siren + ' cd=' + YS.arrestCd + ' flight=' + (YS.flight ? YS.flight.kind + ':' + !!(YS.flight.opts && YS.flight.opts.escape) : '-'));
          clearInterval(iv);
          finish();
        }, 10800);
      }, 450);
    } else {
      clearInterval(iv);
      finish();
    }
  }, 22500);
})();
</script></html>'''

s = s.rstrip()
assert s.endswith("</html>")
s = s[: -len("</html>")] + HARNESS
io.open(TMP, "w", encoding="utf-8", newline="\n").write(s)

browser = next((p for p in BROWSERS if p and os.path.exists(p)), None)
if not browser:
    print("找不到 Edge / Chrome，请设置环境变量 BROWSER 指向浏览器可执行文件")
    sys.exit(2)

url = "file:///" + urllib.parse.quote(TMP.replace("\\", "/"), safe=":/")
try:
    dom = subprocess.run(
        [browser, "--headless=new", "--disable-gpu", "--virtual-time-budget=35000", "--dump-dom", url],
        capture_output=True, timeout=200
    ).stdout.decode("utf-8", "ignore")
    m = re.search(r'<pre id="pairtest-result"[^>]*>(.*?)</pre>', dom, re.S)
    txt = html.unescape(m.group(1)) if m else "NO RESULT (dom len %d)" % len(dom)
    print(txt)
    fails = len(re.findall(r"^FAIL ", txt, re.M))
    passes = len(re.findall(r"^PASS ", txt, re.M))
    print("--- %d PASS / %d FAIL ---" % (passes, fails))
    sys.exit(0 if fails == 0 and passes > 0 else 1)
finally:
    if os.path.exists(TMP):
        os.remove(TMP)
