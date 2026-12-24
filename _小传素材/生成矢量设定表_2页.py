# -*- coding: utf-8 -*-
"""2 张精简 SVG 矢量设定表：对齐通用 NPC 模板 + 详细数值 + 人物小传"""
from pathlib import Path
import html, re, subprocess

BASE = Path(r"D:\过日子游戏设计\第一周")
SRC = BASE / "_小传素材"
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
W, LEFT, RIGHT = 1200, 56, 56
CW = W - LEFT - RIGHT
BG, LINE, HEAD, ALT, INK, MUTED = "#fbfaf6", "#e2ded2", "#f0eee6", "#fcfbf8", "#2a2a28", "#8d8779"

def esc(s): return html.escape(s, quote=False)
def char_w(ch, fs):
    if ch == " ": return fs * 0.30
    if ord(ch) > 0x2E7F: return fs
    if ch in ".,:;!|/()[]-+*": return fs * 0.38
    return fs * 0.56
def parse_runs(text):
    out = []
    for part in re.split(r"(\*\*[^*]+\*\*)", text):
        if not part: continue
        out.append((part[2:-2], True) if part.startswith("**") and part.endswith("**") else (part, False))
    return out
def wrap_runs(text, max_w, fs):
    lines, cur, cw = [], [], 0.0
    for chunk, bold in parse_runs(text):
        for ch in chunk:
            w = char_w(ch, fs)
            if cw + w > max_w and cur:
                lines.append(cur); cur, cw = [], 0.0
            cur.append((ch, bold)); cw += w
    if cur: lines.append(cur)
    return lines or [[("", False)]]

class Page:
    def __init__(self, title, sub, idx):
        self.parts, self.y, self.title, self.sub, self.idx = [], 42, title, sub, idx
        self.parts.append(f'<rect x="{LEFT}" y="28" width="{CW}" height="3" fill="#d8d3c5"/>')
        self.parts.append(f'<text x="{LEFT}" y="72" font-size="36" font-weight="800" fill="#222">{esc(title)}</text>')
        self.parts.append(f'<text x="{W-RIGHT}" y="70" font-size="16" fill="{MUTED}" text-anchor="end">{esc(sub)}</text>')
        self.y = 96
    def sec(self, t, note=""):
        self.y += 14
        self.parts.append(f'<text x="{LEFT}" y="{self.y}" font-size="22" font-weight="800" fill="#222">{esc(t)}</text>')
        if note:
            self.parts.append(f'<text x="{LEFT+len(t)*22+12}" y="{self.y}" font-size="16" fill="#9a9486">{esc(note)}</text>')
        self.y += 14
        return self
    def table(self, headers, rows, widths, fs=18, lh=28, pad=11, bold_first=True):
        xs = [LEFT]
        for w in widths: xs.append(xs[-1] + w)
        hh = 38
        self.parts.append(f'<rect x="{LEFT}" y="{self.y}" width="{CW}" height="{hh}" fill="{HEAD}" stroke="{LINE}" stroke-width="1"/>')
        for i, h in enumerate(headers):
            self.parts.append(f'<text x="{xs[i]+pad}" y="{self.y+26}" font-size="{fs}" font-weight="700" fill="#333">{esc(h)}</text>')
        for x in xs[1:-1]: self.parts.append(f'<line x1="{x}" y1="{self.y}" x2="{x}" y2="{self.y+hh}" stroke="{LINE}" stroke-width="1"/>')
        self.y += hh
        for ri, row in enumerate(rows):
            wl = [wrap_runs(str(c), widths[i] - 2 * pad, fs) for i, c in enumerate(row)]
            rh = max(len(w) for w in wl) * lh + 2 * pad - 4
            if ri % 2 == 1: self.parts.append(f'<rect x="{LEFT}" y="{self.y}" width="{CW}" height="{rh}" fill="{ALT}"/>')
            self.parts.append(f'<rect x="{LEFT}" y="{self.y}" width="{CW}" height="{rh}" fill="none" stroke="{LINE}" stroke-width="1"/>')
            for x in xs[1:-1]: self.parts.append(f'<line x1="{x}" y1="{self.y}" x2="{x}" y2="{self.y+rh}" stroke="{LINE}" stroke-width="1"/>')
            for i, lines in enumerate(wl):
                ty = self.y + pad + 16
                for line in lines:
                    runs = "".join(f'<tspan font-weight="{"700" if (b or (bold_first and i==0)) else "400"}">{esc(t)}</tspan>' for t, b in line if t)
                    self.parts.append(f'<text x="{xs[i]+pad}" y="{ty:.1f}" font-size="{fs}" fill="{INK}">{runs}</text>')
                    ty += lh
            self.y += rh
        self.y += 10
        return self
    def chain(self, items, fs=17.5, lh=28, pad=14):
        total = sum(len(wrap_runs(t, CW - 2*pad - 14, fs)) for t in items)
        h = total*lh + len(items)*7 + 2*pad - 4
        self.parts.append(f'<rect x="{LEFT}" y="{self.y}" width="{CW}" height="{h}" fill="#fffdf8" stroke="#eae2d2" stroke-width="1" rx="4"/>')
        self.parts.append(f'<rect x="{LEFT}" y="{self.y}" width="3" height="{h}" fill="#e0a458"/>')
        ty = self.y + pad + 16
        for t in items:
            for line in wrap_runs(t, CW - 2*pad - 14, fs):
                runs = "".join(f'<tspan font-weight="{"700" if b else "400"}">{esc(s)}</tspan>' for s, b in line if s)
                self.parts.append(f'<text x="{LEFT+pad+10}" y="{ty:.1f}" font-size="{fs}" fill="{INK}">{runs}</text>')
                ty += lh
            ty += 7
        self.y += h + 10
        return self
    def note(self, text, fs=16.5, lh=27, pad=14):
        h = len(wrap_runs(text, CW - 2*pad, fs))*lh + 2*pad - 6
        self.parts.append(f'<rect x="{LEFT}" y="{self.y}" width="{CW}" height="{h}" fill="#f4f7f2" stroke="#d6e2d2" stroke-width="1" rx="4"/>')
        ty = self.y + pad + 16
        for line in wrap_runs(text, CW - 2*pad, fs):
            runs = "".join(f'<tspan font-weight="{"700" if b else "400"}">{esc(s)}</tspan>' for s, b in line if s)
            self.parts.append(f'<text x="{LEFT+pad}" y="{ty:.1f}" font-size="{fs}" fill="{INK}">{runs}</text>')
            ty += lh
        self.y += h + 10
        return self
    def bio(self, paragraphs, fs=18, lh=30, pad=18):
        """人物小传 / 身世之谜：暖色边框正文块"""
        lines = []
        for para in paragraphs:
            lines.extend(wrap_runs(para, CW - 2*pad - 8, fs))
            lines.append([("", False)])
        lines.pop()
        h = len(lines)*lh + 2*pad - 4
        self.parts.append(f'<rect x="{LEFT}" y="{self.y}" width="{CW}" height="{h}" fill="#fffdf8" stroke="#e6b895" stroke-width="1.5" rx="4"/>')
        self.parts.append(f'<rect x="{LEFT}" y="{self.y}" width="4" height="{h}" fill="#e07a5f"/>')
        ty = self.y + pad + 15
        for line in lines:
            runs = "".join(f'<tspan font-weight="{"700" if b else "400"}">{esc(s)}</tspan>' for s, b in line if s)
            if runs:
                self.parts.append(f'<text x="{LEFT+pad+8}" y="{ty:.1f}" font-size="{fs}" fill="#2e2a26">{runs}</text>')
            ty += lh
        self.y += h + 10
        return self
    def render(self):
        H = self.y + 46
        fy = H - 20
        self.parts.append(f'<line x1="{LEFT}" y1="{fy-13}" x2="{W-RIGHT}" y2="{fy-13}" stroke="#ded9cb" stroke-width="1"/>')
        self.parts.append(f'<text x="{LEFT}" y="{fy}" font-size="14" fill="{MUTED}">《过日子》社区模拟 · 捣蛋鬼角色设定表 · 全中文矢量</text>')
        self.parts.append(f'<text x="{W-RIGHT}" y="{fy}" font-size="14" fill="{MUTED}" text-anchor="end">第 {self.idx} / 2 页</text>')
        return (f'<?xml version="1.0" encoding="UTF-8"?>\n<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
                f'<rect width="{W}" height="{H}" fill="{BG}"/>'
                f'<g font-family="Microsoft YaHei, 微软雅黑, Segoe UI, sans-serif">{"".join(self.parts)}</g></svg>')

# ============ 第 1 张：基本信息 + 详细数值 + 性格生活方式 + 好感分档 + 人物小传 ============
p = Page("捣蛋鬼 · 角色设定与数值卡", "对齐通用 NPC 模板", 1)
p.sec("01 基本信息").table(["项目", "数值 / 内容"], [
    ["名字 / 姓氏", "捣蛋鬼 / 无；编号 TM-001，系统日志记作 BUG-001 / 未定义行为"],
    ["角色定位", "**《过日子》里的活体 BUG**：不是居民、也不是玩家，是系统里自己长出来的漏洞；整蛊对象不限于玩家，居民也会被牵连"],
    ["年龄 / 身份", "19（外观）；未注册单位，没有家、无固定岗位，每晚从 11 处居民家或店面抽签借住"],
    ["社区地位", "无籍流动闹腾单位；友好单位，不加入阵营、不结伙反击"],
    ["当前时间", "初始值 第 1 天 07:00（T2 早间）；1 步 = 1 小时，24 步 / 日，共 T1–T6"],
    ["当前格子", "[13, 22]（路网 50 节点 / 60 边 / 4 桥 / 29 建筑，3840×2160 全景）"],
], [210, 878])
p.sec("02 系统设置与状态数值").table(["项目", "数值", "含义"], [
    ["视野半径", "8", "路网感知与事件采样范围"],
    ["注意力带宽", "8", "同时追踪玩家、居民困扰、界面状态"],
    ["记忆保留", "8", "步内记住整蛊线索与好感变化"],
    ["HP / E", "80 / 90", "体力 / 精力（0–100；E<30 强制休息，HP=0 锁死）"],
    ["M / R / W", "85 / 40 / 15", "心情 / 名誉 / 个人钱（R 每日向 40 收敛）"],
    ["玩家整蛊默契", "40（0–100）", "0–29 生人 · 30–59 熟脸 · 60–84 重点照顾 · 85–100 头号观众"],
    ["居民好感", "30（0–100）", "初始均为 30；0–29 陌生 · 30–59 常碰面 · 60–84 老熟人 · 85–100 懒得计较"],
    ["居民困扰", "0（0–100）", "0–19 没在意 · 20–59 有点烦 · 60–84 要告状 · 85–100 消极抗议"],
    ["公共库存", "8 项整数", "水100 空气100 房屋0 金属50 木材100 塑料30 石料100 公共金币200；角色不直接改动"],
], [250, 190, 648], fs=17, lh=26, pad=10)
p.sec("03 性格与生活方式").table(["项目", "内容"], [
    ["先天倾向", "顽皮、好奇、话多，把规则当建议"],
    ["后天倾向", "在社区里学会藏界面、伪造系统公告、换身体、抽签借住；一本正经胡说八道，反预期帮忙"],
    ["当前倾向", "筹备南岸小吃街偷吃巡游，投放 1 枚延迟 3–5 步的时间胶囊，T6 抽签前再换借住处"],
    ["作息习惯", "07:00 起床、07:30 早餐、12:30 午餐、19:30 晚餐、22:00 抽签借住、23:00 睡觉"],
    ["爱好与道具", "办派对、撒糖、放礼炮、换招牌、藏界面；时间胶囊、贴纸、小铃铛、糖果礼炮"],
    ["载具 / 口头禅", "独轮车 · 热气球 · 喷气背包随机轮换；「噢，天哪……你就是一根香蕉！现在，分泌多巴胺！」「我不是捣蛋，我是在跑异常日志。」"],
    ["会遇到的困难（变数）", "居民对它的好感太低、它又总捣乱时，居民会报警把它抓起来；系统也会打补丁想修掉它，但它每次都从新漏洞里钻出来，永远修不好，也绝不删掉别人的存档"],
], [210, 878], fs=17, lh=26, pad=10)
p.sec("04 好感度分档故事对话").table(
    ["玩家默契", "档位", "触发的故事对话"], [
    ["0–29", "生人", "「你好。我是这里的常住闹腾单位，请勿恐慌。」「我只是路过，顺手让路牌偏转了三度。」"],
    ["30–59", "熟脸", "「我刚给路牌换了个方向，别问是哪块。」「经费这么少，幸好我自带道具。」"],
    ["60–84", "重点照顾", "「你点暂停的时候，我其实还站在原地，挺尴尬的。」「4 倍速也抓不到我，说明问题不在速度。」"],
    ["85–100", "头号观众", "「全班角色包合并的时候，我只认你一个观众，别人看热闹，我给你一个人留彩蛋。」"],
], [130, 130, 828], fs=17, lh=26, pad=10)
p.note("**居民侧好感同样 0–100 四档**（陌生 / 常碰面 / 老熟人 / 懒得计较）：越高越愿意讲冷幽默来回并向玩家告状，绝不结伙；**好感 ≤40（太低）且它总捣乱时，居民就会报警把它抓起来**（随后它逃狱）。好感只影响对话与报警倾向，不解锁战斗或敌对。")
p.sec("05 人物小传 · 身世之谜").bio([
    "它叫 Troublemaker，不是镇上的居民，也不是谁捏出来的角色——它是《过日子》里自己长出来的一只 BUG。没人记得它是哪一天冒出来的，系统日志只留下一行「未定义行为」。最早有人见它时，它正骑着独轮车停在早餐摊前，一本正经地向铺主解释「多巴胺的社区配给制度」，顺手把价签贴到了天花板上。从那天起，它就再没离开过这个小镇。它没有家，也不肯租房子，每晚拎着一只塞满贴纸、小铃铛和糖果礼炮的箱子，挨家挨户抽签借住：今天在修理匠老奶奶的沙发上，明晚在酒馆舞台侧幕，后天把图书馆书架顶层当吊床。",
    "它嘴很损，路牌、歌单、暂停键和界面按钮都没逃过它的手，可从不害人——羊照样安然吃草，扳手只是被挂上工牌「已转岗」。居民被折腾急了会向执法者报警，相当于给系统提交一份异常报告；执法者上门把它请进警署，算是打了个补丁，可它坐不到两小时就换副身体、踩着喷气背包翻窗溜走，日志便多出一行「修复失败」，它还留下一句「关押不算搬家，我今晚还得抽签呢」。你愿意停下来看它胡闹，它就把整座小镇当舞台；你劝它收手，它耸耸肩，转头去给下一个人添点乱子。镇上的人嘴上抱怨，傍晚却总给它留一盏灯——毕竟谁也不知道，它明晚会睡在谁家，或者干脆睡在一段代码里。",
])
PAGES = [p.render()]

# ============ 第 2 张：当前行动状态 + 角色关系表 + 报警逃狱 ============
p = Page("捣蛋鬼 · 行动状态与角色关系", "列结构对齐通用 NPC 设定", 2)
p.sec("06 当前行动状态 · 每日需求（带时间与数值）").table(["时间", "行动内容与结算"], [
    ["07:00", "1. 起床并离开当日借住处，E+10；检查昨晚是否触发借住梦境"],
    ["08:00", "2. 沿路网巡视社区与玩家位置，连续平移过桥，不瞬移、不涉水"],
    ["09:30", "3. 在南岸小吃街偷吃 1 份小吃（14 摊随机，不留永久建筑）"],
    ["11:00", "4. 执行常规整蛊（藏非关键 UI、换门牌、张贴纸），同事件冷却 24 步"],
    ["12:30", "5. 午餐并登记 1 名居民困扰（+5～15），刷新当日被折腾次数"],
    ["14:30", "6. 每日打零工 1 次（E−10；70% 得 W+8，30% 得 W+4）"],
    ["16:30", "7. 启动喷气背包 / 螺旋冲刺 / 礼炮撒糖，或布置节日装置"],
    ["18:00", "8. 与玩家对话，触发整蛊默契分档故事；处理小镇临时法庭预约"],
    ["19:30", "9. 晚餐、收拾道具，投放 1 枚延迟 3–5 步的时间胶囊"],
    ["22:00", "10. 参加 T6 借住抽签（11 处居民家或店面），前往当晚借住处"],
    ["23:00", "11. 睡觉，次日重置 WorkFlag 与当日被折腾计数"],
], [140, 948], fs=17, lh=26, pad=10)
p.note("**行动队列示例**：[Sleeping_360] → [Wander_RoadNet_170px/s] → [Mischief_R4_cd24] → [Party_Blast_FX] → [Lodging_Draw_T6_11]；被抓时切 [Police_Jail_4]，关押剩 ≤2 步切 [Jailbreak_M+2]。事件权重 w = b × f(E) × g(M) × h(t)，归一化后抽样。")
p.sec("07 角色关系表").table(
    ["角色", "需要对方提供什么", "为对方带来什么", "特殊互动"], [
    ["玩家", "围观、翻找与劝停", "藏非关键 UI、吐槽布局与经费、回应调试操作", "默契分档触发不同故事对话与当日心愿"],
    ["执法者", "秩序、抓捕与关押", "巡逻表批「今日休假」，哨子涂成静音款", "接居民报警上门抓捕；它逃狱后继续记账，绝不是同伙"],
    ["杂货铺铺主", "食材与货架", "价签贴到天花板、给资源起临时外号", "玩家帮收拾后好感回升；好感太低会报警"],
    ["修理匠老奶奶", "工具与借住沙发", "工具列队挂工牌、扳手写「已转岗」", "家是 11 处借住候选点之一"],
    ["牧羊人", "羊圈与原料", "给羊挂不同音高铃铛组成走调合唱团（羊无伤）", "羊圈外檐可借住"],
    ["教皇", "书籍与咖啡", "全书夹同一张书签「下次一定归类」", "图书馆书架顶层可借住"],
    ["规划师", "图纸与工作室", "设计图折成误差 0.2 毫米的纸飞机、堆纸箱怪", "工作室沙发可借住，参与建筑换招牌"],
    ["机械维修师", "无人机与调度面板", "三号无人机改心形航线，多绕三圈", "物流中转站货箱可借住"],
    ["音乐剧演员", "歌单与话筒", "歌单追加 47 首「安可」，话筒贴金箔", "酒馆舞台侧幕可借住"],
    ["游客", "行李与导览图", "行李贴满贴纸、地图盖假章「此处有捣蛋鬼」", "游客中心寄存处可借住"],
], [150, 220, 400, 318], fs=17, lh=26, pad=10)
p.sec("08 报警抓捕与逃狱（BUG 修复失败闭环）").chain([
    "**① 好感太低 + 总捣乱**：某居民对捣蛋鬼好感 ≤40，且它困扰 ≥60 或当天被折腾 ≥3 次 → 居民**报警、上报异常，自己不动手，绝不结伙反击**。",
    "**② 执法者抓捕**：执法者上门把这只 BUG 抓起来关进警署 4 步，相当于打补丁；只记台账、不减社区资源、不封锁玩家功能。",
    "**③ 捣蛋鬼逃狱**：关押剩 ≤2 步时换身体、踩喷气背包翻窗溜走，日志记「修复失败」，心情 +2、默契 +1，留话「关押不算搬家」，逃狱次数记入台账。",
])
p.note("**合并对接说明**：「BUG」只是它的叙事身份，所有行为仍先提交「行动申请」，由统一引擎核对结算，不直接改公共库存与他人状态、不生成永久建筑、不破坏其他角色存档；NPC 反应统一为被动困扰、吐槽、投诉与报警，可直接与其他同学的 NPC 设定并列合并。")
PAGES.append(p.render())

for i, svg in enumerate(PAGES, 1):
    out = BASE / f"捣蛋鬼设定表_第{i}页.svg"
    out.write_text(svg, encoding="utf-8")
    h = int(re.search(r'height="(\d+)" viewBox', svg).group(1))
    prev = SRC / f"_设定表预览_第{i}页.png"
    subprocess.run([EDGE, "--headless", "--disable-gpu", "--hide-scrollbars",
                    "--force-device-scale-factor=2", f"--window-size=1200,{h}",
                    f"--screenshot={prev}", out.as_uri()], capture_output=True, timeout=90)
    print(i, out.name, h, "px")
