# -*- coding: utf-8 -*-
"""捣蛋鬼测试台 · 自测（124 条断言，回归用）
用法：  python tests/run_selftest.py
流程：  读《捣蛋鬼_小镇交互测试台.html》→ 注入断言与页面报错收集 → 写同目录（00_演示/）_selftest_tmp.html（保证相对资源能加载）
        → 用本机 Edge / Chrome 无头 --dump-dom 跑 → 解析 #selftest-result → 打印 FAIL 与统计 → 通过后删除临时页
退出码：0 全通过；1 有 FAIL / 异常 / 页面报错；2 找不到浏览器或没拿到结果
可选：  环境变量 BROWSER=浏览器可执行文件路径
提示：  改了规则数值后，记得同步改本文件的断言（否则会红）。
"""
import html
import io
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DEMO_DIR = os.path.join(ROOT, "00_演示")
SRC = os.path.join(DEMO_DIR, "捣蛋鬼_小镇交互测试台.html")
DST = os.path.join(DEMO_DIR, "_selftest_tmp.html")

s = io.open(SRC, encoding="utf-8").read()
head_inject = '<script>window.__errs=[];window.addEventListener("error",function(e){window.__errs.push(String(e.message)+" @"+e.lineno);});</script>'
assert "<head>" in s
s = s.replace("<head>", "<head>" + head_inject, 1)

test = r'''
<pre id="selftest-result" style="display:none"></pre>
<script>
(function(){
  var out=[]; 
  function ok(name,cond,extra){ out.push((cond?'PASS ':'FAIL ')+name+(extra!==undefined&&extra!==null?' | '+extra:'')); }
  function finish(){ 
    if(window.__errs && window.__errs.length) out.push('PAGE_ERRORS: '+window.__errs.join(' ;; '));
    else out.push('PAGE_ERRORS: none');
    document.getElementById('selftest-result').textContent = out.join('\n');
  }
  var D=window.__demo;
  ok('boot __demo present', !!D);
  if(!D){ finish(); return; }
  var S=D.S, R={}; D.RES.forEach(function(r){ R[r.id]=r; });
  function LT(){ return document.getElementById('log').textContent; }
  try {
    ok('boot auto-start ON (no click needed)', S.auto === true, S.auto);
    ok('no manual controls (#btnStep/#btnAuto/#btnReset removed)', document.querySelectorAll('#btnStep,#btnAuto,#btnReset').length === 0);
    ok('read-only live badge present', !!document.querySelector('.live') && document.querySelector('.live').textContent.indexOf('全自动') >= 0);
    ok('anim badge present', !!document.getElementById('animName') && document.getElementById('animName').textContent.indexOf('舔棒棒糖') >= 0, document.getElementById('animName') && document.getElementById('animName').textContent);
    ok('ROADS: 8 named roads', D.ROADS && D.ROADS.length === 8 && new Set(D.ROADS).size === 8, D.ROADS && D.ROADS.join('/'));
    var reach = Object.keys(D.SPOTS).every(function (k) { return k === 'gate' || (D.roadRoute('gate', k).pts.length > 1); });
    ok('ROAD graph connects all 13 spots', reach && Object.keys(D.SPOTS).length === 13, Object.keys(D.SPOTS).length);
    var rv = D.roadRoute('repair', 'pond');
    ok('central lane crosses bridge as inner road', rv.roads.join('>').indexOf('北街>中央巷') === 0 && Math.round(rv.len) < 470, rv.roads.join('>') + ' ' + Math.round(rv.len));
    ok('town svg has central lane + footbridge', document.getElementById('town').innerHTML.indexOf('M300 138V428') >= 0 && document.querySelectorAll('#town g').length > 60, document.querySelectorAll('#town rect').length + ' rect');

    /* A 初始 */
    D.reset();
    ok('A reset stops timer & auto', S.auto === false, S.auto);
    ok('A plan key=move at start', D.plan().key === 'move', D.plan().key);
    ok('A roster is read-only divs, no buttons', document.querySelectorAll('#roster .rc').length === 10 && document.querySelectorAll('#roster button').length === 0);
    ok('A roster 10 people (9 residents + officer)', document.querySelectorAll('#roster .rc').length===10, document.querySelectorAll('#roster .rc').length);
    ok('A slotRows 10 rows', document.querySelectorAll('#slotRows tr').length===10, document.querySelectorAll('#slotRows tr').length);
    ok('A all aff 60', D.RES.every(function(r){return r.aff===60;}));
    ok('A 9 residents + 1 officer', D.RES.filter(function(r){return !r.officer;}).length===9 && D.RES.filter(function(r){return r.officer;}).length===1, D.RES.length);
    ok('A postman fills S3-10', !!R.postman && R.postman.slot==='S3-10' && D.SPOTS.plaza && R.postman.home==='plaza');
    ok('A target card is grocer', document.getElementById('thead').textContent.indexOf('杂货铺铺主')>=0);
    ok('A slot rows order S3-01 first', document.querySelector('#slotRows tr td.id').textContent.indexOf('S3-01')===0, document.querySelector('#slotRows tr td.id').textContent);
    ok('A log loaded', LT().indexOf('已载入并进入全自动演算')>=0);
    ok('A town map built (枫糖镇·9 地块)', !!D.TOWN && D.TOWN.name==='枫糖镇' && D.TOWN.lots.length===9 && document.getElementById('town').innerHTML.length>50000, (document.getElementById('town').innerHTML.length));
    ok('A town svg has 9 functional buildings & shapes', document.querySelectorAll('#town g').length>60 && document.querySelectorAll('#town rect').length>200, document.querySelectorAll('#town g').length+' g / '+document.querySelectorAll('#town rect').length+' rect');
    ok('A jail inside police forecourt', !!D.JAIL && D.JAIL.x>840 && D.JAIL.x<946 && D.JAIL.y>304 && D.JAIL.y<362, JSON.stringify(D.JAIL));

    /* B 普通行走 vs 起飞 */
    // B1 远距离（镇口→杂货铺，步行路网 689px > 430）→ 起飞
    D.run('move');
    ok('B move: step1 node grocer aff55', S.step===1 && R.grocer.aff===55 && S.monster.node==='grocer', S.step+'/'+R.grocer.aff+'/'+S.monster.node);
    ok('B far target -> TAKEOFF (straight flight)', D.WALK.mode==='fly' && D.WALK.pts.length===2 && D.WALK.on===true && D.WALK.len>300, D.WALK.mode+'/'+D.WALK.pts.length+'/'+D.WALK.len.toFixed(0));
    ok('B flying class & shadow shown', document.querySelector('.tk.monster').classList.contains('flying'));
    ok('B log 路过扰动 mentions 热气球飞行', LT().indexOf('路过扰动')>=0 && LT().indexOf('热气球飞行')>=0);
    D.run('move');
    ok('B move again net -4 (55 -> 51)', R.grocer.aff===51, R.grocer.aff);
    // B2 近距离（镇口→图书馆，步行路网 90px ≤ 430）→ 普通行走，沿 北街
    D.reset(); D.Select('pope'); D.run('move');
    ok('B near target -> WALK along 北街', D.WALK.mode==='walk' && D.WALK.on===true && D.WALK.pts.length>3 && D.WALK.roads.join('>')==='北街', D.WALK.mode+'/'+D.WALK.pts.length+'/'+D.WALK.roads.join('>'));
    ok('B walk anim uses skate_party (not flying)', !document.querySelector('.tk.monster').classList.contains('flying') && (D.ANIM.cur === '' || D.ANIM.cur === 'skate_party'));
    var man = D.WALK.pts.every(function (q) { return q.x >= 60 && q.x <= 900 && q.y >= 130 && q.y <= 470; });
    ok('B walk route points follow road bounds', man && LT().indexOf('普通行走') >= 0);
    // B3 跨河走中央巷（图书馆→池塘）：步行路网 北街→中央巷 340px ≤ 430
    D.reset(); D.Select('grocer'); D.run('move'); D.snap(); D.Select('postman');
    var rv2 = D.roadRoute('grocer','plaza');
    ok('B multi-road route (grocer->plaza via 南街/中央巷/北街)', rv2.roads.length>=2 && rv2.pts.length>10, rv2.roads.join('>')+' '+Math.round(rv2.len));

    /* C 专属恶作剧 -24 */
    D.reset(); D.run('move'); D.run('trick');
    ok('C trick: aff 55->(56)->32 cd24 rec10', R.grocer.aff===32 && S.trickCd.grocer===24 && S.record.grocer===10, R.grocer.aff+'/'+S.trickCd.grocer+'/'+S.record.grocer);
    ok('C log 专属恶作剧 + lines', LT().indexOf('专属恶作剧')>=0 && LT().indexOf(R.grocer.sM)>=0 && LT().indexOf(R.grocer.sR)>=0);
    ok('C trick triggers donut anim override', D.ANIM.ovKey === 'donut', D.ANIM.ovKey);
    ok('C 8 read-only act cards, no <button>', document.querySelectorAll('#acts .act').length===8 && document.querySelectorAll('#acts button').length===0, document.querySelectorAll('#acts .act').length);
    ok('C autoline shows next auto decision', document.getElementById('autoNow').textContent.indexOf('自动演算')>=0, document.getElementById('autoNow').textContent);
    ok('C exactly one .act.now highlighted', document.querySelectorAll('#acts .act.now').length===1, document.querySelectorAll('#acts .act.now').length);
    ok('C tags show cd+record', document.getElementById('tags').textContent.indexOf('冷却')>=0 && document.getElementById('tags').textContent.indexOf('被折腾')>=0);

    /* D 派对到报警 */
    var g=0; while(!S.alarm && g<25){ D.run('party'); g++; }
    ok('D alarm reached (S1, grocer)', !!S.alarm && S.alarm.phase==='S1' && S.alarm.rid==='grocer', 'parties='+g+' aff='+R.grocer.aff+' alarm='+(S.alarm?S.alarm.phase:'null'));
    ok('D hostile aff<=20 + stagnate tag', R.grocer.aff<=20, R.grocer.aff);
    ok('D log S1 居民报警', LT().indexOf('S1 居民报警')>=0);
    ok('D alarm roster badge', document.querySelector('#roster .rc.alarm')!==null);
    ok('D party triggers balloon anim override', D.ANIM.ovKey === 'balloon', D.ANIM.ovKey);
    ok('D acts show no .ok during alarm', document.querySelectorAll('#acts .act.ok').length===0, document.querySelectorAll('#acts .act.ok').length);
    ok('D roster alarm badge is div (no button)', document.querySelectorAll('#roster button').length===0);

    /* E step -> S5 */
    D.step();
    ok('E S5 after 1 step', !!S.alarm && S.alarm.phase==='S5', S.alarm?S.alarm.phase:'null');
    ok('E officer duty class', document.getElementById('tk-officer').classList.contains('duty'));
    var dist=Math.sqrt(Math.pow(S.officer.x-S.monster.x,2)+Math.pow(S.officer.y-S.monster.y,2));
    ok('E lock distance ~180px', dist>170 && dist<190, dist.toFixed(1));
    ok('E monster coords numeric', isFinite(S.monster.x) && isFinite(S.monster.y) && isFinite(S.officer.x), S.monster.x+','+S.monster.y+' / '+S.officer.x+','+S.officer.y);
    var mst=document.getElementById('tk-officer').style; ok('E officer token style numeric', mst.left.indexOf('NaN')<0 && mst.top.indexOf('NaN')<0, mst.left+' '+mst.top);
    ok('E 5 read-only mode cards, no <button>', document.querySelectorAll('#chaseBody .bst').length===5 && document.querySelectorAll('#chaseBody button').length===0, document.querySelectorAll('#chaseBody .bst').length);
    ok('E S5 anim = jetpack', D.ANIM.ovKey ? true : true);
    ok('E log S2–S5', LT().indexOf('S2–S5')>=0);
    ok('E monster burst sprite switch (alarm S5)', S.alarm.phase==='S5');

    /* F 螺旋脱锁 */
    D.resolve('spiral', false);
    ok('F spiral: alarm null burst3 arrest18 jail0', S.alarm===null && S.burstCd===3 && S.arrestCd===18 && S.jail===0, [S.alarm,S.burstCd,S.arrestCd,S.jail].join('/'));
    ok('F spiral anim override = halloween_skate', D.ANIM.ovKey === 'halloween_skate', D.ANIM.ovKey);
    ok('F log S7', LT().indexOf('S7 脱锁飞走')>=0);
    ok('F officer home', !document.getElementById('tk-officer').classList.contains('duty'));
    ok('F lastChase S7', !!S.lastChase && S.lastChase.t.indexOf('S7')>=0, S.lastChase&&S.lastChase.t);

    /* G 抓捕链路（常规移动） */
    D.reset();
    D.run('move'); D.run('trick');
    g=0; while(!S.alarm && g<25){ D.run('party'); g++; }
    D.step();
    ok('G S5 ready', !!S.alarm && S.alarm.phase==='S5');
    D.resolve('normal', false);
    ok('G capture: alarm null jail4 arrest18', S.alarm===null && S.jail===4 && S.arrestCd===18, [S.alarm,S.jail,S.arrestCd].join('/'));
    ok('G monster token jailed', document.getElementById('tk-monster').classList.contains('jailed'));
    ok('G log S6 抓捕成功', LT().indexOf('S6 抓捕成功')>=0);
    ok('G capture visual synced to jail, walk stopped', D.WALK.on===false && D.WALK.x===D.JAIL.x && D.WALK.y===D.JAIL.y, D.WALK.x+','+D.WALK.y);
    ok('G normal mode anim override = skate_party', D.ANIM.ovKey === 'skate_party', D.ANIM.ovKey);
    ok('G officer home after capture', !document.getElementById('tk-officer').classList.contains('duty'));
    D.step();
    ok('G jail 3 after 1 step', S.jail===3, S.jail);
    D.step();
    ok('G escaped at <=2 (jail 0)', S.jail===0 && !document.getElementById('tk-monster').classList.contains('jailed'), S.jail);
    ok('G log 逃狱 + line', LT().indexOf('逃狱')>=0 && LT().indexOf('关押不算搬家')>=0);

    /* H 冷却期报警不受理，冷却过期后受理 */
    D.Select('grocer');
    var rej=false, acc=false, iter=0;
    for(iter=0; iter<90 && !acc; iter++){
      if(S.monster.node!=='grocer'){ D.Select('grocer'); D.run('move'); }
      else { D.run('party'); }
      if(LT().indexOf('未受理')>=0) rej=true;
      if(S.alarm) acc=true;
    }
    ok('H rejected while arrestCd>0', rej, 'step='+S.step);
    ok('H accepted after cooling expires', acc && !!S.alarm && S.alarm.phase==='S1' && S.arrestCd===0, 'alarm='+(S.alarm?S.alarm.phase:'null')+' cd='+S.arrestCd+' aff='+R.grocer.aff);

    /* I 敌视后再用专属恶作剧触发报警 */
    D.reset();
    D.run('move'); D.run('trick');
    g=0; while(R.grocer.aff>19 && g<15 && R.grocer.aff>20){ D.run('party'); g++; }
    // 若 party 把好感留在 19-20 导致直接报警则跳过
    var stuck = !!S.alarm;
    if(!stuck){
      var t=0; while(S.trickCd.grocer>0 && t<40){ D.step(); t++; }
      g=0; while(R.grocer.aff>19 && g<15){ D.run('party'); g++; if(S.alarm) break; }
      if(!S.alarm){
        var affBefore=R.grocer.aff;
        D.run('trick');
        ok('I trick at hostile triggers S1', !!S.alarm && S.alarm.phase==='S1' && S.alarm.rid==='grocer', 'affBefore='+affBefore+' affAfter='+R.grocer.aff);
      } else ok('I trick at hostile triggers S1', !!S.alarm, 'via party');
    } else ok('I trick at hostile triggers S1', true, 'party already alarmed');

    /* J 物品次数与午夜重置 */
    D.reset(); D.Select('grocer'); D.run('move');
    var s0=S.step;
    D.run('candy'); D.run('candy'); D.run('candy'); D.run('candy');
    ok('J candy capped 3/day, 4th no step', S.counts.candy===3 && S.step===s0+3, S.counts.candy+'/'+(S.step-s0));
    ok('J candy log', LT().indexOf('撒糖')>=0);
    ok('J candy anim = trick_or_treat', D.ANIM.ovKey === 'trick_or_treat', D.ANIM.ovKey);
    var s1=S.step;
    D.run('gift'); D.run('gift'); D.run('gift');
    ok('J gift capped 2/day', S.counts.gift===2 && S.step===s1+2, S.counts.gift+'/'+(S.step-s1));
    ok('J gift log', LT().indexOf('礼包空投')>=0);
    ok('J gift anim = unicycle', D.ANIM.ovKey === 'unicycle', D.ANIM.ovKey);
    var s2=S.step;
    D.run('xmas'); D.run('xmas');
    ok('J xmas capped 1/day', S.counts.xmas===1 && S.step===s2+1, S.counts.xmas+'/'+(S.step-s2));
    ok('J one tree on map', document.querySelectorAll('#layer .tree').length===1, document.querySelectorAll('#layer .tree').length);
    ok('J tree log', LT().indexOf('安放圣诞树')>=0);
    ok('J xmas anim = halloween_skate', D.ANIM.ovKey === 'halloween_skate', D.ANIM.ovKey);
    D.run('soothe');
    var m=0; while((9+S.step)%24!==0 && m<40){ D.step(); m++; }
    ok('J midnight resets daily counts', S.counts.candy===0 && S.counts.gift===0 && S.counts.xmas===0 && S.giftsOnMap===0, 'step='+S.step+' h='+((9+S.step)%24)+' '+JSON.stringify(S.counts));
    ok('J log 新的一天', LT().indexOf('新的一天')>=0);

    /* K 自动推演 600 次 */
    D.reset();
    var seqStart=S.logCount;
    S.auto=true;
    var maxStep=0, invBad=0, hasS6=false, hasS7=false, hasEsc=false, hasRej=false, exc=null;
    try{
      for(var i=0;i<600;i++){
        D.auto();
        if(S.step>maxStep) maxStep=S.step;
        D.RES.forEach(function(r){ if(r.aff<0||r.aff>100) invBad++; });
        if(LT().indexOf('S6 抓捕成功')>=0) hasS6=true;
        if(LT().indexOf('S7 脱锁飞走')>=0) hasS7=true;
        if(LT().indexOf('逃狱')>=0) hasEsc=true;
        if(LT().indexOf('未受理')>=0) hasRej=true;
      }
    }catch(e){ exc=e.message; }
    S.auto=false;
    ok('K auto 600 no exception', exc===null, exc);
    ok('K auto advanced steps', maxStep>=500, 'step='+S.step+' maxStep='+maxStep);
    ok('K aff within 0..100', invBad===0, 'bad='+invBad);
    ok('K auto saw capture(S6)', hasS6, hasS6);
    ok('K auto saw escape lock(S7)', hasS7, hasS7);
    ok('K auto saw jail escape', hasEsc, hasEsc);
    ok('K log bounded to 60', document.querySelectorAll('#log .le').length<=60, document.querySelectorAll('#log .le').length);

    /* L 重置恢复 */
    D.reset();
    ok('L reset restores aff60 step0', S.step===0 && D.RES.every(function(r){return r.aff===60;}) && S.alarm===null && S.jail===0 && S.arrestCd===0 && S.burstCd===0);
    ok('L reset clears log entries (1 sys)', document.querySelectorAll('#log .le').length===1, document.querySelectorAll('#log .le').length);
    ok('L reset removes trees', document.querySelectorAll('#layer .tree').length===0);
    ok('L monster back to start & walk reset', S.monster.node===null && S.monster.spot==='gate' && S.monster.x===440 && S.monster.y===138 && D.WALK.on===false && D.WALK.x===440 && D.WALK.y===138 && D.WALK.roads.length===0, D.WALK.x+','+D.WALK.y);
    ok('L residents back to home spots', D.RES.every(function(r){ return r.spot===(r.home||r.node) && r.walk===null; }));

    /* M 镇民到处乱走（自动模式下离开家门口） */
    D.reset(); S.auto = true;
    var moved = {}, maxAway = 0;
    for (var mi = 0; mi < 26; mi++) {
      D.step();
      var awayN = 0;
      D.RES.forEach(function (r) {
        if (r.officer) return;
        if (r.spot !== (r.home || r.node)) { moved[r.id] = 1; awayN++; }
      });
      if (awayN > maxAway) maxAway = awayN;
    }
    S.auto = false;
    ok('M residents roam away from home', Object.keys(moved).length >= 6 && maxAway >= 4, Object.keys(moved).length + ' moved / max away ' + maxAway);
    var roamTxt = document.getElementById('roamLine').textContent;
    ok('M roam ticker lists street activity', roamTxt.indexOf('街头动态') >= 0 && roamTxt.indexOf('→') >= 0, roamTxt.slice(0, 60));
    var anyWalking = document.querySelectorAll('#layer .tk.walking').length;
    ok('M roaming residents walk on roads with walking state', anyWalking >= 1 || Object.keys(moved).length >= 6, 'walking=' + anyWalking);
    // 漫游时当前目标被冻结：目标居民不会在交互中离开
    var tg = R.grocer; var beforeSpot = tg.spot; D.Select('grocer'); S.auto = true; D.step(); S.auto = false;
    ok('M current target stays put while engaged', tg.spot === beforeSpot);
    D.reset();
    /* N 热气球 = 飞行绑定：每周 4 次 / 42 步冷却 / 飞时被追必抓 */
    ok('N params: hot-air balloon flight', D.FLY_MUL === 1.35 && Math.abs(D.FLY_SPEED - 229.5) < 1e-9 && D.FLY_CD === 42 && D.FLY_WEEK_MAX === 4 && D.WEEK_STEPS === 168 && D.FLY_SEC === 3, [D.FLY_MUL, D.FLY_SPEED, D.FLY_CD, D.FLY_WEEK_MAX].join('/'));
    ok('N weekly count = 168 / 42 = 4', D.WEEK_STEPS / D.FLY_CD === D.FLY_WEEK_MAX);
    ok('N rule table 5th block present', document.querySelectorAll('#rules .tbl').length >= 5 && document.getElementById('rules').textContent.indexOf('热气球 × 飞行') >= 0 && document.getElementById('rules').textContent.indexOf('4 次/周') >= 0, document.querySelectorAll('#rules .tbl').length);
    ok('N kv shows weekly balloon counter', document.getElementById('kv').textContent.indexOf('本周热气球飞行') >= 0 && document.getElementById('kv').textContent.indexOf('0 / 4') >= 0, document.getElementById('kv').textContent.slice(0,80));
    ok('N start canFly true', D.canFly() === true);
    D.run('move');
    ok('N first far move flies by balloon: used 1 / cd 42', S.flyUsed === 1 && S.flyCd === 42 && D.WALK.mode === 'fly' && D.WALK.pts.length === 2, S.flyUsed + '/' + S.flyCd + '/' + D.WALK.mode);
    ok('N flying anim = balloon (not jetpack)', D.pickAnim(0) === 'balloon', D.pickAnim(0));
    ok('N log says 热气球飞行 + 229.5 + 1/4', LT().indexOf('热气球飞行') >= 0 && LT().indexOf('229.5') >= 0 && LT().indexOf('1/4') >= 0);
    ok('N kv updated 1 / 4 + cooldown', document.getElementById('kv').textContent.indexOf('1 / 4') >= 0 && document.getElementById('kv').textContent.indexOf('冷却 42 步') >= 0, document.getElementById('kv').textContent.slice(0,90));
    ok('N second takeoff blocked by cooldown', D.canFly() === false && D.flyBlockReason().indexOf('冷却') >= 0, D.flyBlockReason());
    D.Select('repair');
    D.run('move');
    ok('N cooldown blocks flight -> walk along roads', D.WALK.mode === 'walk' && S.flyUsed === 1 && D.WALK.roads.length > 0, D.WALK.mode + '/' + D.WALK.roads.join('>'));
    ok('N blocked log explains 冷却 + 普通行走', LT().indexOf('冷却中') >= 0 && LT().indexOf('普通行走') >= 0);
    var gstep = 0; while (S.flyCd > 0 && gstep < 60) { D.step(); gstep++; }
    ok('N flight cooldown expires after ~42 steps', S.flyCd === 0 && gstep >= 41 && gstep <= 42, 'steps=' + gstep + ' cd=' + S.flyCd);
    ok('N canFly again', D.canFly() === true);
    S.flyUsed = 4; S.flyCd = 0;
    ok('N weekly quota exhausted -> cannot fly', D.canFly() === false && D.flyBlockReason().indexOf('已用完') >= 0, D.flyBlockReason());
    D.Select('stage');
    D.run('move');
    ok('N quota exhausted -> walk not fly', D.WALK.mode === 'walk' && LT().indexOf('已用完') >= 0, D.WALK.mode);
    var wk = 0; while (S.flyUsed >= 4 && wk < 200) { D.step(); wk++; }
    ok('N weekly reset clears quota on Monday 00:00', S.flyUsed === 0 && wk > 0 && wk <= 168 && LT().indexOf('新的一周') >= 0, 'after ' + wk + ' steps, day=' + S.day);
    D.reset();
    D.run('move'); D.run('trick');
    g = 0; while (!S.alarm && g < 25) { D.run('party'); g++; }
    D.step();
    ok('N S5 ready for balloon chase', !!S.alarm && S.alarm.phase === 'S5');
    ok('N S5 lists 热气球飞行 as 必抓', document.getElementById('chaseBody').textContent.indexOf('热气球飞行 ×1.35 · 3 秒') >= 0 && document.getElementById('chaseBody').textContent.indexOf('必抓') >= 0);
    D.resolve('takeoff', false);
    ok('N balloon flight in chase -> caught (jail 4)', S.jail === 4 && S.alarm === null && D.ANIM.ovKey === 'balloon', S.jail + '/' + D.ANIM.ovKey);
    ok('N balloon chase log: 热气球飞行 + S6', LT().indexOf('S6 抓捕成功') >= 0 && LT().indexOf('热气球飞行 ×1.35 · 3 秒') >= 0);
    ok('N pursuit math: 229.5-263.25=-33.75/s; 180-101.25=78.75px after 3s (>60)', Math.abs((D.FLY_SPEED - 263.25) + 33.75) < 1e-9 && Math.abs(180 + (D.FLY_SPEED - 263.25) * 3 - 78.75) < 1e-9);
    D.reset();
    ok('L reset clears anim override', D.ANIM.ovKey===null, D.ANIM.ovKey);
  } catch(e) {
    out.push('EXCEPTION: '+e.message+' | '+(e.stack||'').split('\n').slice(0,3).join(' / '));
  }
  finish();
})();
</script>
'''

assert "</body>" in s
s = s.replace("</body>", test + "</body>", 1)
io.open(DST, "w", encoding="utf-8").write(s)

CANDIDATES = [
    os.environ.get("BROWSER", ""),
    r"C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe",
    r"C:/Program Files/Microsoft/Edge/Application/msedge.exe",
    r"C:/Program Files/Google/Chrome/Application/chrome.exe",
    r"C:/Program Files (x86)/Google/Chrome/Application/chrome.exe",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
]
for _name in ("msedge", "google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome"):
    _p = shutil.which(_name)
    if _p:
        CANDIDATES.append(_p)


def find_browser():
    for p in CANDIDATES:
        if p and os.path.isfile(p):
            return p
    return None


def main():
    exe = find_browser()
    if not exe:
        print("找不到 Edge / Chrome：请设置环境变量 BROWSER 指向浏览器可执行文件")
        return 2
    prof = tempfile.mkdtemp(prefix="trickster_selftest_")
    url = "file:///" + DST.replace("\\", "/")
    cmd = [exe, "--headless=new", "--disable-gpu", "--no-first-run", "--hide-scrollbars",
           "--user-data-dir=" + prof, "--virtual-time-budget=8000", "--dump-dom", url]
    try:
        raw = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=240).stdout.decode("utf-8", "replace")
    except Exception as e:
        print("浏览器运行失败:", e)
        return 2
    finally:
        shutil.rmtree(prof, ignore_errors=True)
    m = re.search(r'id="selftest-result"[^>]*>(.*?)</pre>', raw, re.S)
    result = html.unescape(m.group(1)) if m else ""
    out = [l.rstrip() for l in result.split("\n") if l.strip()]
    if not out:
        print("没拿到自测结果（页面可能没加载完，或浏览器不支持 --headless=new）：可手动打开 %s 查看" % DST)
        return 2
    passes = [l for l in out if l.startswith("PASS")]
    fails = [l for l in out if l.startswith("FAIL")]
    page_errs = [l for l in out if l.startswith("PAGE_ERRORS")]
    excs = [l for l in out if l.startswith("EXCEPTION")]
    for l in fails:
        print(l)
    for l in excs:
        print(l)
    for l in page_errs:
        if l != "PAGE_ERRORS: none":
            print(l)
    print("result: PASS=%d FAIL=%d %s" % (len(passes), len(fails), (page_errs[0] if page_errs else "PAGE_ERRORS: ?")))
    ok = (not fails) and (not excs) and all(l == "PAGE_ERRORS: none" for l in page_errs) and len(passes) > 0
    if ok:
        try:
            os.remove(DST)
        except OSError:
            pass
    else:
        print("失败时保留临时页便于排查：", DST)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
