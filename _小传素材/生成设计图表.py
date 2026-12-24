# -*- coding: utf-8 -*-
"""把捣蛋鬼的数理模型与角色设计做成「像人话」的 4 张高清中文图表，便于口头解说"""
from pathlib import Path
import subprocess

BASE = Path(r"D:\过日子游戏设计\第一周")
SRC = BASE / "_小传素材"
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

CSS = """
*{box-sizing:border-box}
html,body{margin:0;padding:0;overflow:hidden;background:#f5f3ec;color:#2a2a28;
  font-family:"Microsoft YaHei","微软雅黑","Segoe UI",Arial,sans-serif}
.page{width:1200px;padding:42px 58px 24px;background:#fbfaf6;position:relative;display:flex;flex-direction:column}
.head{display:flex;align-items:baseline;gap:16px;padding-bottom:14px;border-bottom:2px solid #d8d3c5;margin-bottom:20px}
.head h1{font-size:33px;font-weight:800;margin:0;letter-spacing:1px;color:#222}
.head .sub{font-size:15px;color:#8a8578;margin-left:auto}
.sec{margin-top:20px}
.sec h2{font-size:21px;font-weight:800;margin:0 0 10px;color:#222}
.sec h2 span{color:#9a9486;font-size:16px;font-weight:600;margin-left:6px}
table{width:100%;border-collapse:collapse;table-layout:fixed;font-size:16.5px;background:#fff}
th,td{border:1px solid #e2ded2;padding:8px 12px;text-align:left;line-height:1.5;vertical-align:top;word-break:break-all}
th{background:#f0eee6;color:#444;font-weight:700}
tbody tr:nth-child(even){background:#fcfbf8}
td:first-child{font-weight:700;color:#333}
.prose{background:#fff;border:1px solid #e2ded2;border-radius:4px;padding:14px 18px;font-size:16px;line-height:1.85;color:#333}
.prose p{margin:0 0 10px}.prose p:last-child{margin:0}
.story{background:#fffdf8;border-left:3px solid #e0a458;border-top:1px solid #eae2d2;border-right:1px solid #eae2d2;border-bottom:1px solid #eae2d2;
  padding:12px 16px;font-size:16px;line-height:1.75;color:#333}
.story b{color:#b85c2a}
.story div{margin-bottom:8px}.story div:last-child{margin-bottom:0}
.hl{background:#fff4ee;border:1px solid #ecc8b5;border-radius:4px;padding:12px 16px;font-size:16px;line-height:1.7;color:#333}
.hl b{color:#b44c28}
.foot{margin-top:auto;border-top:1px solid #ded9cb;padding-top:8px;
  font-size:13.5px;color:#8d8779;display:flex;justify-content:space-between}
"""

def page(title, sub, body, height, idx, total):
    return (f'<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><title>{title}</title>'
            f'<style>{CSS}\n.page{{height:{height}px}}</style></head><body><div class="page">'
            f'<div class="head"><h1>{title}</h1><span class="sub">{sub}</span></div>'
            f'{body}'
            f'<div class="foot"><span>《过日子》社区模拟 · 捣蛋鬼角色包 v2.6 · 简明解说版</span>'
            f'<span>第 {idx} / {total} 页</span></div></div></body></html>')

def table(headers, rows, widths):
    col = "".join(f'<col style="width:{w}px">' for w in widths)
    h = "".join(f"<th>{x}</th>" for x in headers)
    body = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f'<table><colgroup>{col}</colgroup><thead><tr>{h}</tr></thead><tbody>{body}</tbody></table>'

PAGES = []

# ============ 第 1 页：角色设定 + 小传 ============
p1 = []
p1.append('<div class="sec"><h2>01 角色设定</h2>' + table(
    ["项目", "内容"],
    [
        ["角色定位", "社区里的捣蛋鬼，友好单位，所有玩笑都不带攻击性，不攻击任何人"],
        ["姓名 / 编号", "捣蛋鬼（TM-001）"],
        ["年龄", "19"],
        ["身份", "没有家、没有固定岗位，每天傍晚抽签借住居民家或店面"],
        ["性格特征", "顽皮、好奇、嘴欠但不害人；一本正经胡说八道，爱打破第四面墙，反预期帮忙"],
        ["交通工具", "独轮车、热气球、喷气背包随机轮换，也会螺旋冲刺到处乱飞"],
        ["爱好", "办派对、撒糖、放礼炮、装圣诞树、换建筑招牌、把界面藏进垃圾桶"],
        ["信念", "「没有家，所以整个小镇都是我的临时客厅」"],
        ["口头禅", "「噢，天哪……你就是一根香蕉！现在，分泌多巴胺！」"],
        ["专属道具", "时间胶囊、贴纸、小铃铛、糖果礼炮、身体交换图鉴"],
        ["日常作息", "早上 7 点起床出门，白天沿路溜达、打零工、找乐子，傍晚吃晚饭，晚上 10 点抽签决定今晚睡哪，11 点睡觉"],
    ], [170, 898]) + '</div>')

p1.append('<div class="sec"><h2>02 角色小传</h2><div class="prose">'
          '<p>捣蛋鬼是《过日子》里唯一没有房子的人。第一批居民搬进来时，它没领钥匙，也没排队申请地块，'
          '而是拎着一袋糖果直接住进了别人的阁楼。从那以后，它每天傍晚都要抽一次签：今晚睡警署的值班折叠椅，'
          '还是杂货铺的货架夹层，或者修理匠老奶奶家的沙发。房主第二天醒来，往往会发现门口多了张借用条，'
          '或者自己的巡逻表被批了「今日休假·理由：天气不错」。</p>'
          '<p>它把整个小镇当舞台：把价签贴到天花板，给每只羊挂上不同音高的铃铛组成走调合唱团，'
          '把设计图折成误差 0.2 毫米的纸飞机，还会冷不丁把天气图标塞进垃圾桶，让玩家自己翻找。'
          '被问起为什么这么做，它一本正经地胡扯，偶尔又反手给社区补上石料和木材，'
          '顺手解锁一个叫「糟糕的设计师」的称号。</p>'
          '<p>它嘴很损，但不害人。<b>整蛊对象不限于玩家，居民也会被牵连</b>；不过居民只会翻白眼、向玩家抱怨、'
          '去警署登记投诉，<b>绝不会组队反击它</b>。真被折腾急了，居民会报警，执法者上门把它带走；'
          '可它从来不老实待着，没坐多久就借着换身体、喷气背包或独轮车<b>从警署逃出来</b>，'
          '还留句话：「关押不算搬家，我今晚还得抽签呢。」玩家劝它停手，它耸耸肩，心情反而更好一点，转头换个目标。'
          '它不记仇，也不变乖，只是每天换一家睡，继续给这个太认真的小镇添点乱子。</p>'
          '</div></div>')
PAGES.append(page("捣蛋鬼 · 角色设定与小传", "先认识这个角色", "\n".join(p1), 1510, 1, 4))

# ============ 第 2 页：生活需求 + 常规技能 ============
p2 = []
p2.append('<div class="sec"><h2>03 生活需求与基本规则<span>它靠什么活着、什么会拦住它</span></h2>' + table(
    ["需求 / 规则", "平时怎么满足", "不满足会怎样"],
    [
        ["水和空气", "由社区公共空间产出，它不用自己生产", "依赖社区存续，社区停摆它就待不下去"],
        ["休息与精力", "累了先找地方歇着，夜里慢慢恢复", "太累就不打工、不捣蛋，原地待机"],
        ["心情", "聊天、被劝停、完成当日心愿都会影响心情", "心情低落时安分些，高兴时恶作剧更频繁"],
        ["住处", "没有自己的房子，每晚从 11 处居民家或店面抽签", "被房主请出来，当晚再补抽一家"],
        ["零花钱", "每天最多打一份零工赚点小钱", "钱可以欠着，不影响行动"],
        ["公共物资", "水、空气、金属、木材、塑料、石料、金币由社区统一管理", "它只能向系统申请，不能自己改库存"],
        ["时间节奏", "一天 24 小时，分早中晚 6 个时段", "每个时段换一个活动区域，不会在同一处反复闪现"],
    ], [175, 440, 453]) + '</div>')

p2.append('<div class="sec"><h2>04 常规技能<span>每天都会自然发生的事</span></h2>' + table(
    ["技能", "什么时候", "会发生什么"],
    [
        ["沿路溜达", "每个时段开始", "照着镇上的路走，过河只走桥，不瞬移也不涉水，地上留一串脚印"],
        ["先顾生活", "每一步最先", "累了先歇、困了睡觉，不硬撑着干活"],
        ["打份零工", "精力够、心情不差时", "去食堂、杂货铺、酒馆等 9 处随机打一次工，赚点小钱，一天最多一次"],
        ["小恶作剧", "白天按时段随机", "12 类日常小捣乱加 5 类脑洞事件，同一招不会连着用，隔一阵才再抽到"],
        ["和玩家聊天", "点它", "闲聊两句，或者劝它别闹；它嘴上不饶人，但不会记仇"],
        ["找回收藏的界面", "点垃圾桶或藏匿点", "被藏起来的天气图标等界面，得玩家自己翻找才能拿回来"],
        ["随机借住", "开篇和每晚 10 点", "从 11 处居民家或店面抽签，连着两晚不会住同一家，房主只吐槽"],
        ["给居民添麻烦", "随机，或点居民建筑", "9 位居民各有专属小麻烦，可累积、可慢慢消退，玩家能帮着收拾"],
        ["帮居民收拾", "点带困扰的居民", "完整收拾或口头劝和，居民好感回升，投诉不再累积"],
        ["换身体 / 换招牌", "随机，或点它", "装成兔子、企鹅、小屋等 8 种身体走路，或把两栋建筑招牌对调，过几步自动还原"],
        ["当日小心愿", "每天开局", "给自己定个小目标，比如「热闹 3 次」「今天换一家借住」，达成后心情更好"],
    ], [175, 220, 673]) + '</div>')

p2.append('<div class="sec"><h2>05 它怎么运转<span>一句话讲清数理模型</span></h2><div class="prose">'
          '每一步都是：<b>先顾生活 → 再打零工 → 再挑一件恶作剧 → 系统统一记账</b>。'
          '捣蛋鬼只提出「我想做什么」，由系统核对资源、体力和冷却后再执行，画面动画只负责表现。'
          '所以加速游戏不会凭空多产物资，换动画也不会改规则，暂停时可以逐帧检查任一时刻的状态。'
          '</div></div>')
PAGES.append(page("捣蛋鬼 · 生活需求与常规技能", "它每天怎么过", "\n".join(p2), 1450, 2, 4))

# ============ 第 3 页：特殊技能 + 事件举例 ============
p3 = []
p3.append('<div class="sec"><h2>06 特殊技能<span>不那么日常、带点「机制」的玩法</span></h2>' + table(
    ["技能", "什么时候", "会发生什么"],
    [
        ["藏起界面", "心情好、冷却结束", "偷偷藏一个不重要的界面按钮（如天气图标），底层功能照常运行；导出、上传、暂停、步进等关键按钮永远不会被藏"],
        ["路口摆摊", "技能触发", "在路口支起临时早餐摊挡路，过一阵收摊，不会留下永久建筑"],
        ["自我调节", "机制怪特性", "可以给自己调一调状态，但只能小幅浮动，不能一下拉满或清零"],
        ["经营不善礼包", "社区石料和木材都短缺时", "先嘲讽两句，再给社区补上石料和木材，解锁「糟糕的设计师」称号"],
        ["警署歇脚", "摆摊撞上执法者巡逻", "去警署坐几步冷板凳，到期自己走回牧羊人绿地，双方关系不变"],
        ["角色变形", "中午时段", "给某位虚拟居民套上变形，玩家可在限定时间内辨认并阻止，超时会收到「律师函警告」"],
        ["开篇剧情", "游戏启动", "乱码登场 + 入住独白 + A/B/C 三个选项，不管选哪个结尾都送社区一份礼包"],
        ["整蛊默契", "玩家互动累积", "分「生人 / 熟脸 / 重点照顾 / 头号观众」四档，只解锁更损的台词，不是变乖度、也不是结伙度"],
        ["借住梦境", "晚上借住时", "日志里做点无伤大雅的错位梦，玩家可选择陪它做完或把它叫醒，不弹窗打断"],
        ["小镇临时法庭", "某居民被折腾多次或很烦", "执法者挂出告示，玩家当陪审团三选一：写检查 / 换一家借住 / 无罪但记台账"],
        ["第四面墙吐槽", "暂停、调速、导出、导入时", "按默契档位冒一句吐槽，但绝不拦截或延迟玩家任何操作"],
        ["身体彩蛋与步态", "装上某个身体", "8 种身体各有专属小彩蛋和走路姿势，纯表现、可复原，不动任何模拟数值"],
    ], [175, 220, 673]) + '</div>')

p3.append('<div class="sec"><h2>07 讲给老师听的三个小故事</h2><div class="story">'
          '<div><b>事件一 · 价签贴到天花板</b>　捣蛋鬼溜进杂货铺 → 把价签全贴到天花板，面粉和石料标签对调 → '
          '铺主找不到价格，向玩家抱怨并登记投诉 → 玩家点铺主「帮它收拾」，揭下价签归位，困扰就消了。</div>'
          '<div><b>事件二 · 天气图标不见了</b>　捣蛋鬼把天气图标塞进垃圾桶 → 玩家发现界面少了一块，'
          '但底层功能照常运行、不影响游玩 → 玩家点垃圾桶翻找，找回图标，捣蛋鬼心情变好，默契涨一点。</div>'
          '<div><b>事件三 · 今晚睡哪儿</b>　傍晚抽签 → 抽中图书馆书架顶层 → 它沿路走过去，'
          '房主台账记下「借住过 N 晚」并贴了张吐槽条 → 第二天早上离开，当晚再抽，不会连住同一家。</div>'
          '</div></div>')
PAGES.append(page("捣蛋鬼 · 特殊技能与事件举例", "可以现场解说的桥段", "\n".join(p3), 1450, 3, 4))

# ============ 第 4 页：社会关系 + 形象 + 红线 ============
p4 = []
p4.append('<div class="sec"><h2>08 它和镇上人的关系<span>谁被牵连、谁来表示不满</span></h2>' + table(
    ["对象", "它给它添什么麻烦", "对方怎么回应", "特殊互动"],
    [
        ["玩家", "藏界面、吐槽布局与经费、回应调试操作", "翻找、劝停、帮居民收拾", "整蛊默契分档，冷幽默来回对话"],
        ["执法者", "巡逻表批「今日休假」，哨子涂成静音款", "登记投诉、挂临时法庭告示、请它去警署歇脚", "开庭时当秩序方，绝不是同伙"],
        ["杂货铺主", "价签贴到天花板，给资源起临时外号", "抱怨、向玩家告状", "玩家帮收拾后好感回升"],
        ["修理匠老奶奶", "工具列队挂工牌，扳手写「已转岗」", "吐槽、把工具收回箱子", "家里是借住候选点之一"],
        ["牧羊人", "给每只羊挂不同音高铃铛，组成走调合唱团", "抱怨羊吵，不伤害羊", "羊圈外檐可借住"],
        ["教皇", "全书夹同一张书签「下次一定归类」", "冷脸回怼", "图书馆书架顶层可借住"],
        ["规划师", "设计图折成误差 0.2 毫米的合规纸飞机", "登记投诉", "工作室沙发可借住，也参与建筑换招牌"],
        ["机械维修师", "三号无人机改心形航线，准时送达但多绕三圈", "请求调整调度", "物流中转站货箱可借住"],
        ["音乐剧演员", "歌单末尾追加 47 首「安可」，话筒贴金箔", "吐槽", "酒馆舞台侧幕可借住"],
        ["游客", "地图盖红章「此处有捣蛋鬼出没（其实没有）」", "找执法者求助", "游客中心寄存处可借住"],
    ], [150, 380, 300, 238]) + '</div>')

p4.append('<div class="sec"><h2>09 关系小结与形象特点</h2>' + table(
    ["类型", "涉及对象", "关系内容"],
    [
        ["日常摩擦", "全体居民", "轻度困扰、吐槽、投诉，绝不结伙反击"],
        ["被管理", "执法者", "摆摊被请去警署、临时法庭当被告"],
        ["玩家互动", "玩家", "被整蛊也被劝停，是它眼里的「头号观众」"],
        ["借住往来", "11 处房主", "借住、吐槽、台账记数，第二天各过各的"],
    ], [160, 200, 708]))
p4.append('<div class="prose" style="margin-top:10px">'
          '<b>形象特点：</b>明快佩奇式平涂、浅色 Q 版圆脸短耳与腮红，自然侧视平涂步行、支撑相脚掌锁地，'
          '走路和位移连在一起，头顶顶着白底尖角气泡。会随机换身体和载具，配上慢昼夜、四季装扮、五大节日与南岸小吃街。'
          '</div></div>')

p4.append('<div class="sec"><h2>10 一句话总结与待确认项</h2><div class="hl">'
          '<b>给老师的一句话：</b>它是一个没有家、每天换地方睡、爱搞无伤大雅恶作剧的友好角色——'
          '整蛊玩家也牵连居民，但居民只抱怨不反击；所有行为都先提交「行动申请」，由系统统一核对结算，'
          '不直接改公共库存，也不影响其他角色包。'
          '</div><div class="prose" style="margin-top:10px">'
          '<b>上传前想请老师确认：</b>统一网页地址与上传入口、正式 JSON 字段名、统一资源目录最终名称与单位、'
          '公共视觉规范表、角色鉴权与同步方式。'
          '</div></div>')
PAGES.append(page("捣蛋鬼 · 社会关系与解说要点", "关系、形象、一句话总结", "\n".join(p4), 1450, 4, 4))

for i, html in enumerate(PAGES, 1):
    src = SRC / f"_设计图表_第{i}页.html"
    out = BASE / f"捣蛋鬼设计图表_第{i}页.png"
    src.write_text(html, encoding="utf-8")
    height = [1220, 1330, 1180, 1400][i - 1]
    cmd = [EDGE, "--headless", "--disable-gpu", "--hide-scrollbars",
           "--force-device-scale-factor=2", f"--window-size=1200,{height}",
           f"--screenshot={out}", src.as_uri()]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=90)
    print(i, out.name, out.exists(), out.stat().st_size if out.exists() else 0, r.returncode)
