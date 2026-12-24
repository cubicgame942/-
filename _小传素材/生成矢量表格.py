# -*- coding: utf-8 -*-
"""生成 5 页 SVG 矢量表格：无限放大不糊、文字可选中复制，全中文「像人话」解说版"""
from pathlib import Path
import subprocess, html, re

BASE = Path(r"D:\过日子游戏设计\第一周")
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
W, LEFT, RIGHT = 1200, 58, 58
CW = W - LEFT - RIGHT  # 1084

BG = "#fbfaf6"
LINE = "#e2ded2"
HEAD = "#f0eee6"
ALT = "#fcfbf8"
INK = "#2a2a28"
BOLD = "#1f1f1d"
MUTED = "#8d8779"

def esc(s):
    return html.escape(s, quote=False)

def char_w(ch, fs):
    if ch == " ":
        return fs * 0.30
    if ord(ch) > 0x2E7F:
        return fs
    if ch in ".,:;!|/()[]-+*":
        return fs * 0.38
    return fs * 0.56

def parse_runs(text):
    """把 **加粗** 标记转成 [(text, bold), ...]"""
    out = []
    for part in re.split(r"(\*\*[^*]+\*\*)", text):
        if not part:
            continue
        if part.startswith("**") and part.endswith("**"):
            out.append((part[2:-2], True))
        else:
            out.append((part, False))
    return out

def wrap_runs(text, max_w, fs):
    """按字符宽度换行，保留加粗属性"""
    lines, cur, cur_w = [], [], 0.0
    for chunk, bold in parse_runs(text):
        for ch in chunk:
            w = char_w(ch, fs)
            if cur_w + w > max_w and cur:
                lines.append(cur)
                cur, cur_w = [], 0.0
            cur.append((ch, bold))
            cur_w += w
    if cur:
        lines.append(cur)
    return lines or [[("", False)]]

def text_el(x, y, runs, fs, anchor="start"):
    parts = []
    for t, b in runs:
        if not t:
            continue
        fw = ' font-weight="700"' if b else ""
        parts.append(f'<tspan{fw}>{esc(t)}</tspan>')
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{fs}" '
            f'fill="{INK}" text-anchor="{anchor}">{"".join(parts)}</text>')

def draw_wrapped(x, y, text, max_w, fs, lh, fill=INK, weight="400"):
    """返回 SVG 字符串与结束 y"""
    out = []
    for line in wrap_runs(text, max_w, fs):
        runs = "".join(
            f'<tspan font-weight="{"700" if b else weight}">{esc(t)}</tspan>'
            for t, b in line if t
        )
        out.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{fs}" fill="{fill}">{runs}</text>')
        y += lh
    return "\n".join(out), y

class Page:
    def __init__(self, title, sub, idx, total):
        self.parts = []
        self.y = 42
        self.title = title
        self.sub = sub
        self.idx = idx
        self.total = total
        # 页眉
        self.parts.append(f'<rect x="{LEFT}" y="28" width="{CW}" height="3" fill="#d8d3c5"/>')
        self.parts.append(f'<text x="{LEFT}" y="72" font-size="33" font-weight="800" fill="#222">{esc(title)}</text>')
        self.parts.append(f'<text x="{W-RIGHT}" y="70" font-size="15" fill="{MUTED}" text-anchor="end">{esc(sub)}</text>')
        self.y = 96

    def sec(self, num_title, note=""):
        self.y += 14
        self.parts.append(f'<text x="{LEFT}" y="{self.y}" font-size="21" font-weight="800" fill="#222">{esc(num_title)}</text>')
        if note:
            nw = sum(char_w(c, 15.5) for c in note)
            self.parts.append(f'<text x="{LEFT+len(num_title)*21+8:.1f}" y="{self.y}" font-size="15.5" fill="#9a9486">{esc(note)}</text>')
        self.y += 14
        return self

    def table(self, headers, rows, widths, fs=16.5, lh=25, pad=10):
        xs = [LEFT]
        for w in widths:
            xs.append(xs[-1] + w)
        # 表头
        hh = 38
        self.parts.append(f'<rect x="{LEFT}" y="{self.y}" width="{CW}" height="{hh}" fill="{HEAD}" stroke="{LINE}" stroke-width="1"/>')
        for i, h in enumerate(headers):
            self.parts.append(text_el(xs[i] + pad, self.y + 25, [(h, True)], fs))
        for x in xs[1:-1]:
            self.parts.append(f'<line x1="{x}" y1="{self.y}" x2="{x}" y2="{self.y+hh}" stroke="{LINE}" stroke-width="1"/>')
        self.y += hh
        for ri, row in enumerate(rows):
            wrapped = [wrap_runs(str(c), widths[i] - 2 * pad, fs) for i, c in enumerate(row)]
            rh = max(len(w) for w in wrapped) * lh + 2 * pad - 4
            if ri % 2 == 1:
                self.parts.append(f'<rect x="{LEFT}" y="{self.y}" width="{CW}" height="{rh}" fill="{ALT}"/>')
            self.parts.append(f'<rect x="{LEFT}" y="{self.y}" width="{CW}" height="{rh}" fill="none" stroke="{LINE}" stroke-width="1"/>')
            for x in xs[1:-1]:
                self.parts.append(f'<line x1="{x}" y1="{self.y}" x2="{x}" y2="{self.y+rh}" stroke="{LINE}" stroke-width="1"/>')
            for i, wlines in enumerate(wrapped):
                ty = self.y + pad + 17
                for line in wlines:
                    runs = "".join(
                        f'<tspan font-weight="{"700" if (b or i == 0 and len(widths) == 2) else "400"}">{esc(t)}</tspan>'
                        for t, b in line if t
                    )
                    self.parts.append(f'<text x="{xs[i]+pad:.1f}" y="{ty:.1f}" font-size="{fs}" fill="{INK}">{runs}</text>')
                    ty += lh
            self.y += rh
        self.y += 10
        return self

    def prose(self, paragraphs, fs=16.5, lh=29, pad=14):
        blocks = []
        for p in paragraphs:
            s, _ = draw_wrapped(LEFT + pad, 0, p, CW - 2 * pad, fs, lh)
            blocks.append(s)
        # 估算高度
        total_lines = sum(len(wrap_runs(p, CW - 2 * pad, fs)) for p in paragraphs)
        h = total_lines * lh + len(paragraphs) * 8 + 2 * pad - 8
        self.parts.append(f'<rect x="{LEFT}" y="{self.y}" width="{CW}" height="{h}" fill="#fff" stroke="{LINE}" stroke-width="1" rx="4"/>')
        ty = self.y + pad + 18
        for p in paragraphs:
            s, ty = draw_wrapped(LEFT + pad, ty, p, CW - 2 * pad, fs, lh)
            self.parts.append(s)
            ty += 8
        self.y += h + 10
        return self

    def story(self, items, fs=16, lh=26, pad=12):
        total_lines = sum(len(wrap_runs(t, CW - 2 * pad - 12, fs)) for t in items)
        h = total_lines * lh + len(items) * 8 + 2 * pad - 4
        self.parts.append(f'<rect x="{LEFT}" y="{self.y}" width="{CW}" height="{h}" fill="#fffdf8" stroke="#eae2d2" stroke-width="1" rx="4"/>')
        self.parts.append(f'<rect x="{LEFT}" y="{self.y}" width="3" height="{h}" fill="#e0a458"/>')
        ty = self.y + pad + 17
        for t in items:
            s, ty = draw_wrapped(LEFT + pad + 10, ty, t, CW - 2 * pad - 12, fs, lh)
            self.parts.append(s)
            ty += 8
        self.y += h + 10
        return self

    def hl(self, text, fs=16.5, lh=27, pad=13):
        lines = wrap_runs(text, CW - 2 * pad, fs)
        h = len(lines) * lh + 2 * pad - 4
        self.parts.append(f'<rect x="{LEFT}" y="{self.y}" width="{CW}" height="{h}" fill="#fff4ee" stroke="#ecc8b5" stroke-width="1" rx="4"/>')
        ty = self.y + pad + 17
        s, _ = draw_wrapped(LEFT + pad, ty, text, CW - 2 * pad, fs, lh)
        self.parts.append(s)
        self.y += h + 10
        return self

    def render(self):
        H = self.y + 52
        fy = H - 24
        self.parts.append(f'<line x1="{LEFT}" y1="{fy-14}" x2="{W-RIGHT}" y2="{fy-14}" stroke="#ded9cb" stroke-width="1"/>')
        self.parts.append(f'<text x="{LEFT}" y="{fy}" font-size="13.5" fill="{MUTED}">《过日子》社区模拟 · 捣蛋鬼角色包 v2.6 · 简明解说版（矢量）</text>')
        self.parts.append(f'<text x="{W-RIGHT}" y="{fy}" font-size="13.5" fill="{MUTED}" text-anchor="end">第 {self.idx} / {self.total} 页</text>')
        body = "\n".join(self.parts)
        return (f'<?xml version="1.0" encoding="UTF-8"?>\n'
                f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
                f'<rect width="{W}" height="{H}" fill="{BG}"/>'
                f'<g font-family="Microsoft YaHei, 微软雅黑, Segoe UI, sans-serif">{body}</g></svg>')

PAGES = []

# ============ 第 1 页 ============
p = Page("捣蛋鬼 · 角色设定与小传", "先认识这个角色", 1, 5)
p.sec("01 角色设定").table(["项目", "内容"], [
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
], [170, 914])
p.sec("02 角色小传").prose([
    "捣蛋鬼是《过日子》里唯一没有房子的人。第一批居民搬进来时，它没领钥匙，也没排队申请地块，而是拎着一袋糖果直接住进了别人的阁楼。从那以后，它每天傍晚都要抽一次签：今晚睡警署的值班折叠椅，还是杂货铺的货架夹层，或者修理匠老奶奶家的沙发。房主第二天醒来，往往会发现门口多了张借用条，或者自己的巡逻表被批了「今日休假·理由：天气不错」。",
    "它把整个小镇当舞台：把价签贴到天花板，给每只羊挂上不同音高的铃铛组成走调合唱团，把设计图折成误差 0.2 毫米的纸飞机，还会冷不丁把天气图标塞进垃圾桶，让玩家自己翻找。被问起为什么这么做，它一本正经地胡扯，偶尔又反手给社区补上石料和木材，顺手解锁一个叫「糟糕的设计师」的称号。",
    "**它嘴很损，但不害人。整蛊对象不限于玩家，居民也会被牵连；不过居民只会翻白眼、向玩家抱怨、去警署登记投诉，绝不会组队反击它。**真被折腾急了，居民会**报警**，执法者上门把它带走；可它从来不老实待着，没坐多久就借着换身体、喷气背包或独轮车**从警署逃出来**，还留句话：「关押不算搬家，我今晚还得抽签呢。」玩家劝它停手，它耸耸肩，心情反而更好一点，转头换个目标。它不记仇，也不变乖，只是每天换一家睡，继续给这个太认真的小镇添点乱子。",
])
PAGES.append(p.render())

# ============ 第 2 页 ============
p = Page("捣蛋鬼 · 生活需求与常规技能", "它每天怎么过", 2, 5)
p.sec("03 生活需求与基本规则", "它靠什么活着、什么会拦住它").table(
    ["需求 / 规则", "平时怎么满足", "不满足会怎样"], [
    ["水和空气", "由社区公共空间产出，它不用自己生产", "依赖社区存续，社区停摆它就待不下去"],
    ["休息与精力", "累了先找地方歇着，夜里慢慢恢复", "太累就不打工、不捣蛋，原地待机"],
    ["心情", "聊天、被劝停、完成当日心愿都会影响心情", "心情低落时安分些，高兴时恶作剧更频繁"],
    ["住处", "没有自己的房子，每晚从 11 处居民家或店面抽签", "被房主请出来，当晚再补抽一家"],
    ["零花钱", "每天最多打一份零工赚点小钱", "钱可以欠着，不影响行动"],
    ["公共物资", "水、空气、金属、木材、塑料、石料、金币由社区统一管理", "它只能向系统申请，不能自己改库存"],
    ["时间节奏", "一天 24 小时，分早中晚 6 个时段", "每个时段换一个活动区域，不会在同一处反复闪现"],
], [175, 450, 459])
p.sec("04 常规技能", "每天都会自然发生的事").table(
    ["技能", "什么时候", "会发生什么"], [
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
], [175, 230, 679])
p.sec("05 它怎么运转", "一句话讲清数理模型").prose([
    "每一步都是：**先顾生活 → 再打零工 → 再挑一件恶作剧 → 系统统一记账**。捣蛋鬼只提出「我想做什么」，由系统核对资源、体力和冷却后再执行，画面动画只负责表现。所以加速游戏不会凭空多产物资，换动画也不会改规则，暂停时可以逐帧检查任一时刻的状态。"
])
PAGES.append(p.render())

# ============ 第 3 页 ============
p = Page("捣蛋鬼 · 特殊技能与事件举例", "可以现场解说的桥段", 3, 5)
p.sec("06 特殊技能", "不那么日常、带点「机制」的玩法").table(
    ["技能", "什么时候", "会发生什么"], [
    ["藏起界面", "心情好、冷却结束", "偷偷藏一个不重要的界面按钮（如天气图标），底层功能照常运行；导出、上传、暂停、步进等关键按钮永远不会被藏"],
    ["路口摆摊", "技能触发", "在路口支起临时早餐摊挡路，过一阵收摊，不会留下永久建筑"],
    ["自我调节", "机制怪特性", "可以给自己调一调状态，但只能小幅浮动，不能一下拉满或清零"],
    ["经营不善礼包", "社区石料和木材都短缺时", "先嘲讽两句，再给社区补上石料和木材，解锁「糟糕的设计师」称号"],
    ["居民报警与抓捕", "居民困扰攒高、或当天被折腾多次", "居民自己不动手，而是**向执法者报警**；执法者上门把它带走，关进警署一小会儿，只记台账、不伤人不封功能"],
    ["**警署逃狱**", "被关进警署后", "它从来不老实待着：借着换身体、喷气背包或独轮车**从警署溜走**，留一句冷幽默台词，回到镇上继续闹，逃狱次数记进台账"],
    ["角色变形", "中午时段", "给某位虚拟居民套上变形，玩家可在限定时间内辨认并阻止，超时会收到「律师函警告」"],
    ["开篇剧情", "游戏启动", "乱码登场 + 入住独白 + A/B/C 三个选项，不管选哪个结尾都送社区一份礼包"],
    ["借住梦境", "晚上借住时", "日志里做点无伤大雅的错位梦，玩家可选择陪它做完或把它叫醒，不弹窗打断"],
    ["小镇临时法庭", "某居民被折腾多次或很烦", "执法者挂出告示，玩家当陪审团三选一：写检查 / 换一家借住 / 无罪但记台账"],
    ["第四面墙吐槽", "暂停、调速、导出、导入时", "按默契档位冒一句吐槽，但绝不拦截或延迟玩家任何操作"],
    ["身体彩蛋与步态", "装上某个身体", "8 种身体各有专属小彩蛋和走路姿势，纯表现、可复原，不动任何模拟数值"],
], [175, 230, 679])
p.sec("07 讲给老师听的四个小故事").story([
    "**事件一 · 价签贴到天花板**　捣蛋鬼溜进杂货铺 → 把价签全贴到天花板，面粉和石料标签对调 → 铺主找不到价格，向玩家抱怨并登记投诉 → 玩家点铺主「帮它收拾」，揭下价签归位，困扰就消了。",
    "**事件二 · 天气图标不见了**　捣蛋鬼把天气图标塞进垃圾桶 → 玩家发现界面少了一块，但底层功能照常运行、不影响游玩 → 玩家点垃圾桶翻找，找回图标，捣蛋鬼心情变好，默契涨一点。",
    "**事件三 · 报警与逃狱**　杂货铺主和执法者被折腾了好几回 → 居民拨打报警，执法者上门把捣蛋鬼带进警署 → 没坐多久，它换上兔子身体蹬开栅栏、踩独轮车翻窗跑了，日志写「关押不算搬家」 → 回到镇上继续闹，逃狱次数被记进台账。",
    "**事件四 · 今晚睡哪儿**　傍晚抽签 → 抽中图书馆书架顶层 → 它沿路走过去，房主台账记下「借住过 N 晚」并贴了张吐槽条 → 第二天早上离开，当晚再抽，不会连住同一家。",
])
PAGES.append(p.render())

# ============ 第 4 页：好感度 ============
p = Page("捣蛋鬼 · 好感度与分档故事对话", "数字怎么涨、不同数字说什么", 4, 5)
p.sec("08 好感度数值（0–100，两本账）").table(
    ["账本", "初值", "怎么涨、怎么落", "它管什么"], [
    ["玩家侧 · 整蛊默契", "40", "闲聊 +2、专属化解 +3、帮居民收拾 +2、完成心愿 +5、劝停不扣；每天向 40 回落 1", "只代表「玩家被它盯上、当成观众」的熟悉度，越高解锁越损的台词与专属彩蛋，不是变乖度、也不是结伙度"],
    ["居民侧 · NPC 好感", "30", "被折腾 −1、高好感吐槽 +1、主动搭话 +2、帮它收拾 +3；下限 20", "只代表居民跟它打交道的熟悉度，越高越愿意讲冷幽默来回并向玩家告状，绝不与它结伙"],
], [200, 70, 390, 424])
p.sec("09 不同好感度，触发不同故事对话").table(
    ["玩家默契", "档位", "会触发的对话与桥段"], [
    ["0–29", "生人", "刚认识，客套两句：「你好。我是这里的常住闹腾单位，请勿恐慌。」「我只是路过，顺手让路牌偏转了三度。」"],
    ["30–59", "熟脸", "开始认脸、互相嘴欠：「你这个小镇要是再乱一点，我就更有灵感了。」「经费这么少，幸好我自带道具。」"],
    ["60–84", "重点照顾", "解锁专属 meta 桥段：「你点暂停的时候，我其实还站在原地，挺尴尬的」「4 倍速也抓不到我，说明问题不在速度」「天气图标放回去了，顺手把日结算说明藏进 3 号垃圾桶」"],
    ["85–100", "头号观众", "解锁压轴彩蛋：「别导出我的 JSON 了，上回我被塞进一个叫 student-A 的文件夹，连窗都没有」「全班角色包合并的时候，我只认你一个观众，别人看热闹，我给你一个人留彩蛋」"],
], [130, 130, 824])
p.sec("10 居民侧分档对话", "好感高了也不是同伙").table(
    ["NPC 好感", "档位", "会发生什么"], [
    ["0–29", "陌生", "首遇反应：「又是你」「价签又反了」，只是登记、抱怨"],
    ["30–59", "常碰面", "熟面孔式吐槽：「我进货时多买了一卷胶带，专门给你」「我把工具箱焊死了，你猜怎么着」"],
    ["60–84", "老熟人", "每时段最多一轮 2–4 句来回冷幽默：捣蛋鬼起头损一句 → 居民冷脸回怼并向玩家告状 → 捣蛋鬼歪理收尾，写入日志与地图气泡"],
    ["85–100", "懒得计较", "不再叠加新困扰，剩下的事直接交给执法者处理或报警；依旧绝不结伙反击"],
], [130, 140, 814])
p.hl("**一句话给老师讲清好感度：**它是 0–100 的熟悉度数值，分四档解锁不同台词和小故事；玩家侧越熟它越损，居民侧越熟越会吐槽告状，两边都不会变成战斗或结伙关系。")
PAGES.append(p.render())

# ============ 第 5 页 ============
p = Page("捣蛋鬼 · 社会关系与解说要点", "关系、形象、一句话总结", 5, 5)
p.sec("11 它和镇上人的关系", "谁被牵连、谁来表示不满").table(
    ["对象", "它给它添什么麻烦", "对方怎么回应", "特殊互动"], [
    ["玩家", "藏界面、吐槽布局与经费、回应调试操作", "翻找、劝停、帮居民收拾", "整蛊默契分档，冷幽默来回对话"],
    ["执法者", "巡逻表批「今日休假」，哨子涂成静音款", "登记投诉、**接居民报警上门抓捕**、挂临时法庭告示", "开庭时当秩序方，绝不是同伙；它逃狱后继续记账"],
    ["杂货铺主", "价签贴到天花板，给资源起临时外号", "抱怨、向玩家告状，攒急了报警", "玩家帮收拾后好感回升"],
    ["修理匠老奶奶", "工具列队挂工牌，扳手写「已转岗」", "吐槽、把工具收回箱子", "家里是借住候选点之一"],
    ["牧羊人", "给每只羊挂不同音高铃铛，组成走调合唱团", "抱怨羊吵，不伤害羊", "羊圈外檐可借住"],
    ["教皇", "全书夹同一张书签「下次一定归类」", "冷脸回怼", "图书馆书架顶层可借住"],
    ["规划师", "设计图折成误差 0.2 毫米的合规纸飞机", "登记投诉", "工作室沙发可借住，也参与建筑换招牌"],
    ["机械维修师", "三号无人机改心形航线，准时送达但多绕三圈", "请求调整调度", "物流中转站货箱可借住"],
    ["音乐剧演员", "歌单末尾追加 47 首「安可」，话筒贴金箔", "吐槽", "酒馆舞台侧幕可借住"],
    ["游客", "地图盖红章「此处有捣蛋鬼出没（其实没有）」", "找执法者求助", "游客中心寄存处可借住"],
], [150, 360, 320, 254])
p.sec("12 关系小结与形象特点").table(
    ["类型", "涉及对象", "关系内容"], [
    ["日常摩擦", "全体居民", "轻度困扰、吐槽、投诉，绝不结伙反击"],
    ["报警与逃狱", "居民 → 执法者", "居民困扰攒高就报警，执法者上门抓进警署；它总会找机会逃出来，次数记台账"],
    ["被管理", "执法者", "摆摊被请去警署、临时法庭当被告"],
    ["玩家互动", "玩家", "被整蛊也被劝停，是它眼里的「头号观众」"],
    ["借住往来", "11 处房主", "借住、吐槽、台账记数，第二天各过各的"],
], [160, 200, 724])
p.prose([
    "**形象特点：**明快佩奇式平涂、浅色 Q 版圆脸短耳与腮红，自然侧视平涂步行、支撑相脚掌锁地，走路和位移连在一起，头顶顶着白底尖角气泡。会随机换身体和载具，配上慢昼夜、四季装扮、五大节日与南岸小吃街。"
])
p.sec("13 一句话总结与待确认项").hl(
    "**给老师的一句话：**它是一个没有家、每天换地方睡、爱搞无伤大雅恶作剧的友好角色——整蛊玩家也牵连居民，但居民只抱怨、报警，绝不自己动手反击；被抓进警署它还会逃狱。好感度按 0–100 分四档解锁不同故事对话，所有行为都先提交「行动申请」，由系统统一核对结算，不直接改公共库存，也不影响其他角色包。"
)
p.prose([
    "**上传前想请老师确认：**统一网页地址与上传入口、正式 JSON 字段名、统一资源目录最终名称与单位、公共视觉规范表、角色鉴权与同步方式。"
])
PAGES.append(p.render())

for i, svg in enumerate(PAGES, 1):
    out = BASE / f"捣蛋鬼矢量表格_第{i}页.svg"
    out.write_text(svg, encoding="utf-8")
    print(i, out.name, len(svg), "bytes")
