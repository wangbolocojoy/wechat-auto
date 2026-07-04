#!/usr/bin/env python3
"""
🎯 公众号内容策略引擎 v3
选题规划 · 多样化生成 · 格式化排版
App 功能基于真实项目信息
"""

import random
import string
from datetime import datetime

PROMPTS = {
    # ============================================================
    # 上班了老板 — iOS 进销存管家
    # ============================================================
    "boss": {
        "name": "上班了老板",
        "app_name_en": "Boss on Duty",
        "url": "https://aicd.fun/boss/",
        "app_store": "App Store 搜索「上班了老板」",
        "app_store_url": "https://apps.apple.com/cn/app/id6777254740",
        "tagline": "iOS 进销存管家，小微商户的收银台+账本",
        "features": [
            "商品管理：分类管理、拍照上架、库存追踪、双列展示",
            "快捷收银：加购结算、一键下单、已收款/未收款状态",
            "订单管理：全部/已收款/未收款筛选、订单详情追溯",
            "营业统计：日/周/月/年营收趋势、畅销排行、客单价分析",
            "老板模式：盈利总览、本周营收/总订单/利润概览",
            "库存分析：库存价值分布、水位预警、缺货积压预警",
            "商品分析：畅销排行、销量与利润双维度对比",
            "利润分析：成本三层拆解（进货/临时/固定）、单品利润",
            "经营日报：每日自动汇总、收入/支出/利润明细",
            "设置管理：分类编辑、CSV导出、数据备份恢复",
        ],
        "scenes": [
            "开小超市、便利店、文具店，每天要管几十上百种商品的老板",
            "做餐饮小吃、进货出货频繁，月底算不清利润的小店主",
            "刚从个体户转型、想用手机替代手工记账的创业者",
            "开了分店、需要远程看各店营业数据的管理者",
            "做批发零售、SKU上百种、需要库存预警的商户",
        ],
        "angles": [
            "新手开店必备工具",
            "库存管理技巧",
            "利润分析干货",
            "经营数据解读",
            "小微商户生存指南",
            "收银对账效率提升",
            "实体店数字化",
            "成本控制方法",
            "创业开店避坑",
            "免费工具推荐",
        ],
        "formats": ["listicle", "tutorial", "story", "comparison", "insight", "qa", "mistake", "checklist"],
        "title_templates": [
            ["开店{year}年总结的{n}个店铺管理核心技巧",
             "小微老板必看：{n}个让你少亏钱的经营习惯",
             "对比了{n}款进销存App，最后留下了这一款"],
            ["手把手教你用手机管好小店库存",
             "从零开始看懂经营数据：{name}实操教程",
             "经营日报怎么看？{n}步读懂你的店铺数据"],
            ["从记账本到App，我的小店管理进化史",
             "开店{n}个月，我终于扔掉了对账单",
             "朋友问我用什么管店，我推荐了这个免费工具"],
            ["Excel记账 vs 进销存App，哪个更适合小店",
             "免费进销存App横评：为什么我选了{name}"],
            ["202{year_end}年小店经营趋势，{n}个变化你要知道",
             "为什么你的店不赚钱？数据告诉你真相"],
            ["库存对不上的{n}个原因你中了几个",
             "开店踩过的{n}个大坑，一个App帮我全解决了"],
            ["新手开店最常问的{n}个问题，一次说清楚"],
            ["开店必备清单：从办证到管店一篇说清楚",
             "每天打烊前做这{n}件事，店会越来越赚钱"],
        ],
    },

    # ============================================================
    # 样片大师 — 摄影师作品展示工具
    # ============================================================
    "adphoto": {
        "name": "样片大师",
        "app_name_en": "AdPhoto",
        "url": "https://aicd.fun/adphoto/",
        "app_store": "App Store 搜索「样片大师」",
        "app_store_url": "https://apps.apple.com/cn/app/id6757520346",
        "tagline": "摄影师的样片管理 & 全屏展示工具",
        "features": [
            "样片管理：添加编辑管理摄影作品，分类组织样片",
            "全屏展示：Siri语音唤醒，翻页/折纸/棱镜多种过渡动画",
            "图片标签：照片上加图标+文字标签，按主题分类筛选",
            "价目表：14种精美卡片风格，套餐/单品自由定价",
            "时段问候：自动切换问候语与摄影语录卡片",
            "海报生成：一键生成高清作品展示海报",
            "广告语：顶部/底部自定义广告文案，传递品牌信息",
            "二维码展示：主次双二维码，扫码联系+蓝牙近场传输",
            "多风格模板：人像/街拍等风格，按风格筛选样片",
        ],
        "scenes": [
            "摄影师给客户看样片，翻相册太low、想专业展示作品",
            "婚纱摄影工作室需要高大上地向客户展示成品",
            "个人摄影师想做一个能扫码分享的作品集",
            "摄影门店想用iPad全屏轮播展示样片吸引顾客",
            "儿童摄影/宠物摄影需要用精美展示打动客户下单",
        ],
        "angles": [
            "摄影师获客技巧",
            "作品展示方法",
            "摄影工作室经营",
            "AI工具提升效率",
            "实体店引流",
            "客户沟通技巧",
            "摄影行业趋势",
            "免费工具推荐",
            "个人品牌打造",
            "线上获客渠道",
        ],
        "formats": ["listicle", "tutorial", "story", "comparison", "insight", "qa", "mistake", "checklist"],
        "title_templates": [
            ["摄影师必看：提升成单率的{n}个作品展示技巧",
             "客户到店怎么展示作品？{n}种方式对比",
             "用了{n}款展示工具，摄影师首选这一款"],
            ["手把手教你用iPad专业展示摄影作品",
             "Siri语音唤醒展示作品，客户进门就被震惊",
             "10分钟搭建你的摄影师作品集App"],
            ["从翻相册到全屏展示，我的摄影工作室升级之路",
             "靠一个App，我的摄影工作室成单率提升了",
             "客户说：你们家的展示方式太专业了"],
            ["iPad相册 vs 专业展示App，客户体验差多少",
             "免费摄影师展示工具横评：样片大师为什么是最佳选择"],
            ["202{year_end}年摄影行业趋势：数字化展示正在取代传统相册",
             "为什么越来越多的摄影师用iPad展示作品"],
            ["摄影师展示作品最常犯的{n}个错误",
             "花了几千块做画册，不如一个免费展示App"],
            ["摄影师做作品集最常问的{n}个问题"],
            ["摄影工作室必备工具清单：从拍摄到展示全覆盖",
             "客户到店前必做的{n}项准备，提升专业感"],
        ],
    },
}


def get_topic_for_date(year, month, day):
    """按月轮换主推内容，保证长期多样性"""
    d = datetime(year, month, day)
    quarter = (month - 1) // 3
    if quarter == 0:    # 1-3月
        return "boss" if day % 3 != 0 else "adphoto"
    elif quarter == 1:  # 4-6月
        return "adphoto" if day % 3 != 0 else "boss"
    else:
        return "boss" if day % 2 == 0 else "adphoto"


def get_article_format(days_since_start):
    """按周期轮换文章格式，7天一循环"""
    formats = ["tutorial", "story", "listicle", "mistake", "insight", "qa", "checklist"]
    return formats[days_since_start % 7]


def build_prompt(topic="boss", angle_idx=None, fmt=None, date=None):
    """构建完整的多样化 AI prompt"""
    cfg = PROMPTS[topic]
    date = date or datetime.now()
    day_of_year = date.timetuple().tm_yday
    day = date.day

    # 随机选择角度
    if angle_idx is None:
        angle_idx = day_of_year % len(cfg["angles"])
    angle = cfg["angles"][angle_idx]

    # 随机选择格式
    if fmt is None:
        fmt_idx = (day_of_year // 3) % len(cfg["formats"])
        fmt = cfg["formats"][fmt_idx]

    # 标题变量
    vars = {
        "name": cfg["name"],
        "topic": angle,
        "n": random.choice([3, 5, 7, 10]),
        "n2": random.choice([6, 7, 8, 9]),
        "year": str(date.year),
        "year_end": str(date.year)[-1],
        "day": day,
    }

    # 按格式找标题
    fmt_order = ["listicle", "tutorial", "story", "comparison", "insight", "mistake", "qa", "checklist"]
    fmt_idx_map = {name: i for i, name in enumerate(fmt_order)}
    group_idx = fmt_idx_map.get(fmt, 0)

    title_tpl = ""
    if group_idx < len(cfg["title_templates"]):
        group = cfg["title_templates"][group_idx]
        title_tpl = random.choice(group)
    else:
        # 回退：展平所有标题
        all_titles = [t for g in cfg["title_templates"] for t in g]
        title_tpl = random.choice(all_titles)

    # 填充标题变量
    try:
        title_text = string.Formatter().vformat(title_tpl, (), vars)
    except:
        title_text = title_tpl

    # 选择场景
    scene = random.choice(cfg["scenes"])

    # 挑选2个功能特征
    sample_features = random.sample(cfg["features"], min(3, len(cfg["features"])))
    features_text = "\n".join(f"  • {f}" for f in sample_features)

    # 不同格式的写作指令
    format_instructions = {
        "listicle": "盘点/清单型文章\n- 开头引入痛点，正文分点列出\n- 每点加一个小标题和200-300字说明\n- 结尾总结+行动号召",
        "tutorial": "教程/攻略型文章\n- 开头说明背景和效果\n- 正文分步骤教学（第1步/第2步/第3步）\n- 配合使用场景说明",
        "story": "故事/案例型文章\n- 用第一人称或第三人称讲故事\n- 冲突→解决方案→效果的叙事线\n- 轻松口语化，像朋友聊天",
        "comparison": "对比/评测型文章\n- 开篇说明为什么需要对比\n- 从价格/功能/易用性等维度对比\n- 给出明确推荐结论",
        "insight": "洞察/分析型文章\n- 从一个现象或数据切入\n- 引用行业趋势或数据支撑\n- 给出可操作建议",
        "qa": "问答/答疑型文章\n- 列出3-5个常见问题\n- 每个问题100-200字解答\n- 通俗易懂，不要专业术语",
        "mistake": "避坑/经验分享\n- 开头制造共鸣\n- 列出具体错误+为什么是坑+正确做法\n- 结尾总结核心教训",
        "checklist": "清单型文章\n- 说明清单的价值\n- 按流程或优先级列出事项\n- 每项附简短说明，适合收藏转发",
    }
    fmt_instruction = format_instructions.get(fmt, "正文800-1200字，口语化、接地气")

    # 构建完整 Prompt
    prompt = f"""你是一个微信公众号作者，擅长写实用、接地气的干货文章。

本次选题：**{angle}**
目标读者：{scene}

📌 文章格式：**{fmt}**
{fmt_instruction}

📌 标题参考：{title_text}
（你可以根据正文调整标题）

📌 需要自然植入的产品信息：
- App 名称：{cfg['name']}
- 定位：{cfg['tagline']}
- 以下功能中选2-3个在文中融入：
{features_text}
- 哪里下载：{cfg['app_store']} 或 {cfg['url']}

📌 写作要求：
1. 正文1000-1500字
2. 不要硬广，让产品作为"解决方案"自然出现
3. 开头要有钩子（提问/数据/场景）
4. 短段落（3-5行一段），适当加粗重点
5. 符合微信公众号排版规范

请直接输出：
【标题】
（标题）

【正文】
（正文内容，用HTML格式，p/h2/strong标签）

【摘要】
（15-30字摘要）
"""
    return prompt, title_text


if __name__ == "__main__":
    import sys
    topic = sys.argv[1] if len(sys.argv) > 1 else "boss"
    prompt, title = build_prompt(topic=topic)
    print(f"📌 选题角度: {PROMPTS[topic]['angles'][0]}")
    print(f"📌 标题: {title}")
    print("=" * 60)
    print(prompt)
