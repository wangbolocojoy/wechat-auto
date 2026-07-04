#!/usr/bin/env python3
"""
🎨 公众号文章美化引擎 v3
杂志级网页排版 + 微信兼容
"""

import re
import random
from datetime import datetime

SCREENSHOTS = {
    "boss": {
        "icon": "https://aicd.fun/boss/images/icon-boss.png",
        "accent": "#FF6B35",
        "images": [
            ("商品管理", "https://aicd.fun/boss/images/Shop-page.jpg"),
            ("快捷收银", "https://aicd.fun/boss/images/Shopping-Cart.jpg"),
            ("订单管理", "https://aicd.fun/boss/images/Order-List-Page.jpg"),
            ("营业统计", "https://aicd.fun/boss/images/Statistics-Page.jpg"),
            ("老板模式", "https://aicd.fun/boss/images/Boss-Mode.jpg"),
            ("库存分析", "https://aicd.fun/boss/images/Inventory-analysis.jpg"),
            ("商品分析", "https://aicd.fun/boss/images/Merchandise-Analysis.jpg"),
            ("利润分析", "https://aicd.fun/boss/images/Profit-analysis.jpg"),
            ("经营日报", "https://aicd.fun/boss/images/Daily-Operations-Report.jpg"),
        ],
    },
    "adphoto": {
        "icon": "https://aicd.fun/images/icon-adphoto.png",
        "accent": "#A78BFA",
        "images": [
            ("样片管理", "https://aicd.fun/images/screen-manage.jpg"),
            ("购物车", "https://aicd.fun/images/screen-cart.jpg"),
            ("经营日报", "https://aicd.fun/images/screen-daily.jpg"),
            ("库存分析", "https://aicd.fun/images/screen-inventory-analysis.jpg"),
            ("库存", "https://aicd.fun/images/screen-inventory.jpg"),
            ("订单管理", "https://aicd.fun/images/screen-orders.jpg"),
            ("商品管理", "https://aicd.fun/images/screen-product.jpg"),
            ("利润分析", "https://aicd.fun/images/screen-profit.jpg"),
            ("数据统计", "https://aicd.fun/images/screen-stats.jpg"),
        ],
    },
}


def css(page_accent):
    """生成完整的页面CSS"""
    return f"""
* {{ margin:0; padding:0; box-sizing:border-box; }}
body {{ font-family:-apple-system,'PingFang SC','Noto Sans SC','Microsoft YaHei',sans-serif; background:#f2f2f2; color:#333; }}

/* 顶部品牌栏 */
.h-bar {{ background:{page_accent}; padding:12px 0; text-align:center; position:sticky; top:0; z-index:100; }}
.h-bar a {{ color:#fff; text-decoration:none; font-size:13px; opacity:0.9; }}

/* 容器 */
.wrap {{ max-width:720px; margin:0 auto; }}

/* 封面 */
.cover {{ background:linear-gradient(135deg,{page_accent},{page_accent}dd); padding:50px 28px 34px; text-align:center; color:#fff; position:relative; overflow:hidden; }}
.cover::before {{ content:''; position:absolute; top:-50%; left:-30%; width:160%; height:160%; background:radial-gradient(circle,rgba(255,255,255,0.06) 0%,transparent 70%); }}
.cover img {{ width:68px; height:68px; border-radius:17px; margin:0 auto 14px; display:block; box-shadow:0 4px 16px rgba(0,0,0,0.12); position:relative; z-index:1; }}
.cover h1 {{ font-size:24px; font-weight:800; line-height:1.4; position:relative; z-index:1; }}
.cover .m {{ font-size:13px; opacity:0.75; margin-top:8px; position:relative; z-index:1; }}
.cover .t {{ display:inline-block; margin-top:10px; padding:4px 14px; background:rgba(255,255,255,0.18); border-radius:16px; font-size:12px; position:relative; z-index:1; }}

/* 正文 */
.c {{ padding:28px 24px 36px; background:#fff; }}
.c p {{ font-size:16px; line-height:1.9; margin-bottom:15px; color:#333; }}
.c strong {{ color:{page_accent}; font-weight:600; }}
.c h2 {{ font-size:19px; font-weight:700; margin:32px 0 14px; color:#1a1a1a; display:flex; align-items:center; gap:10px; }}
.c h2::after {{ content:''; flex:1; height:2px; background:linear-gradient(90deg,{page_accent}50,transparent); }}

/* 图片卡片 */
.c .ic {{ margin:18px 0; border-radius:14px; overflow:hidden; box-shadow:0 4px 18px rgba(0,0,0,0.06); }}
.c .ic img {{ width:100%; display:block; }}
.c .ic .cap {{ padding:8px 12px; font-size:12px; color:#999; background:#fafafa; text-align:center; }}

/* 功能网格 */
.c .fg {{ display:grid; grid-template-columns:1fr 1fr; gap:8px; margin:18px 0; }}
.c .fg .fi {{ background:#f8f9fa; border-radius:10px; padding:12px; border:1px solid #eee; }}
.c .fg .fi .fi-t {{ font-size:13px; font-weight:600; color:#333; }}

/* 高亮框 */
.c .hl {{ background:#f8f9fa; border-radius:10px; padding:16px; margin:18px 0; border-left:4px solid {page_accent}; }}
.c .hl p {{ font-size:14px; margin:0; color:#555; }}

/* 分点列表 */
.c .pl {{ margin:14px 0; list-style:none; counter-reset:pt; }}
.c .pl li {{ counter-increment:pt; padding:10px 0 10px 36px; position:relative; font-size:15px; line-height:1.6; border-bottom:1px solid #f0f0f0; }}
.c .pl li::before {{ content:counter(pt); position:absolute; left:0; top:9px; width:24px; height:24px; border-radius:50%; background:{page_accent}; color:#fff; font-size:12px; font-weight:700; display:flex; align-items:center; justify-content:center; }}
.c .pl li:last-child {{ border:none; }}

/* 画廊 */
.c .gl {{ display:grid; grid-template-columns:1fr 1fr; gap:10px; margin:18px 0; }}
.c .gl .gi {{ border-radius:10px; overflow:hidden; box-shadow:0 2px 8px rgba(0,0,0,0.05); }}
.c .gl .gi img {{ width:100%; display:block; }}
.c .gl .gi .gc {{ padding:5px 8px; font-size:11px; color:#999; background:#fafafa; text-align:center; }}

/* CTA */
.cta {{ background:linear-gradient(135deg,{page_accent},{page_accent}dd); padding:32px 20px; text-align:center; color:#fff; }}
.cta img {{ width:72px; height:72px; border-radius:18px; margin:0 auto 12px; display:block; box-shadow:0 4px 16px rgba(0,0,0,0.12); }}
.cta h3 {{ font-size:20px; font-weight:800; margin-bottom:4px; }}
.cta p {{ font-size:14px; opacity:0.85; margin-bottom:2px; }}
.cta .btn {{ display:inline-block; margin-top:14px; padding:11px 32px; border-radius:24px; background:#fff; color:{page_accent}; font-size:15px; font-weight:700; text-decoration:none; }}
.cta .sl {{ display:block; margin-top:8px; font-size:12px; opacity:0.65; color:#fff; }}

/* 页脚 */
.ft {{ background:#1a1a1a; color:#888; text-align:center; padding:20px; font-size:12px; }}
.ft a {{ color:{page_accent}; text-decoration:none; }}

/* 移动端 */
@media(max-width:600px){{ .cover{{ padding:38px 16px 28px; }} .cover h1{{ font-size:21px; }} .c{{ padding:20px 14px 28px; }} .c .fg{{ grid-template-columns:1fr; }} .c .gl{{ grid-template-columns:1fr; }} .c h2{{ font-size:17px; }} }}
"""


def wrap_full_page(topic, title, body_html, summary, app_name, tagline, page_accent):
    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title} | {app_name}</title>
<meta name="description" content="{summary[:60]}">
<style>{css(page_accent)}</style>
</head>
<body>

<div class="h-bar"><a href="https://aicd.fun/">← AICD Studio</a></div>

<div class="wrap">
  <div class="cover">
    <img src="{SCREENSHOTS[topic]['icon']}" alt="{app_name}">
    <h1>{title}</h1>
    <div class="m">{datetime.now().strftime('%Y年%m月%d日')} · {app_name}</div>
    <div class="t">{tagline}</div>
  </div>

  <div class="c">{body_html}</div>

  <div class="cta">
    <img src="{SCREENSHOTS[topic]['icon']}" alt="{app_name}">
    <h3>📲 免费下载 {app_name}</h3>
    <p>{tagline}</p>
    <a class="btn" href="https://aicd.fun/{'boss' if topic=='boss' else 'adphoto'}/">了解更多 →</a>
    <span class="sl">App Store 搜索「{app_name}」</span>
  </div>

  <div class="ft">© {datetime.now().year} <a href="https://aicd.fun/">AICD Studio</a></div>
</div>

</body>
</html>"""


def beautify_content(html_text, topic, app_name):
    """美化内容：包装图片、插入功能卡片"""
    accent = SCREENSHOTS[topic]["accent"]

    # h2 统一格式
    html_text = re.sub(r'<h2>(.*?)</h2>', r'<h2>\1</h2>', html_text)

    # img → 卡片包裹
    html_text = re.sub(r'<img src="(.*?)" alt="(.*?)">',
                       r'<div class="ic"><img src="\1" alt="\2"><div class="cap">▲ \2 · \1.split("/")[-1]</div></div>',
                       html_text)

    # 插入功能网格（第一个img后面）
    images = SCREENSHOTS[topic]["images"]
    picks = random.sample(images, min(4, len(images)))
    grid = '<div class="fg">' + ''.join(
        f'<div class="fi"><div class="fi-t">📌 {name}</div></div>' for name, _ in picks
    ) + '</div>'

    first_ic = html_text.find('class="ic"')
    if first_ic > 0:
        ic_end = html_text.find('</div>', first_ic) + 6
        html_text = html_text[:ic_end] + grid + html_text[ic_end:]

    return html_text


def build_wechat_body(article, topic, app_name):
    """微信兼容版正文"""
    body = beautify_content(article["body"], topic, app_name)
    return body


if __name__ == "__main__":
    from content_strategy import PROMPTS
    for t in ["boss", "adphoto"]:
        cfg = PROMPTS[t]
        body = """<p>测试内容</p><h2>功能一</h2><img src='https://aicd.fun/boss/images/Shop-page.jpg' alt='shop'><p>介绍文字</p><h2>功能二</h2><p>更多介绍</p>"""
        b = beautify_content(body, t, cfg["name"])
        h = wrap_full_page(t, "标题", b, "摘要", cfg["name"], cfg["tagline"], SCREENSHOTS[t]["accent"])
        with open(f"/tmp/test-{t}.html","w") as f: f.write(h)
        print(f"✅ /tmp/test-{t}.html")
