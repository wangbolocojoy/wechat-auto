#!/usr/bin/env python3
"""
📝 批量创建微信草稿
读取 articles_for_draft.json，将每篇文章创建为微信草稿
"""

import os, sys, json, time, requests, tempfile
from pathlib import Path

BASE_DIR = Path(os.path.dirname(__file__))
CONFIG_FILE = BASE_DIR / "config.json"
ARTICLES_FILE = BASE_DIR / "articles_for_draft.json"

# 从环境变量或 config.json 读取微信配置
WECHAT_APPID = os.environ.get("WECHAT_APPID") or ""
WECHAT_APPSECRET = os.environ.get("WECHAT_APPSECRET") or ""

if not WECHAT_APPID and CONFIG_FILE.exists():
    cfg = json.loads(CONFIG_FILE.read_text())
    WECHAT_APPID = cfg.get("WECHAT_APPID", "")
    WECHAT_APPSECRET = cfg.get("WECHAT_APPSECRET", "")


ICON_URLS = {
    "boss": "https://aicd.fun/boss/images/icon-boss.png",
    "adphoto": "https://aicd.fun/images/icon-adphoto.png",
}


def get_access_token():
    url = "https://api.weixin.qq.com/cgi-bin/token"
    params = {"grant_type": "client_credential", "appid": WECHAT_APPID, "secret": WECHAT_APPSECRET}
    resp = requests.get(url, params=params, timeout=10)
    data = resp.json()
    if "access_token" not in data:
        raise Exception(f"获取token失败: {data}")
    return data["access_token"]


def download_icon(topic):
    """下载远程图标到临时文件"""
    url = ICON_URLS.get(topic)
    if not url:
        return None
    resp = requests.get(url, timeout=15)
    if resp.status_code != 200:
        print(f"  ⚠️ 下载图标失败: {url}")
        return None
    ext = os.path.splitext(url)[1] or ".png"
    tmp = tempfile.NamedTemporaryFile(suffix=ext, delete=False)
    tmp.write(resp.content)
    tmp.close()
    print(f"  ✅ 图标已下载: {url}")
    return tmp.name


def upload_thumb(token, topic):
    """上传封面图到微信素材库"""
    icon_path = download_icon(topic)
    if not icon_path or not os.path.exists(icon_path):
        print("  ⚠️ 无封面图，跳过")
        return ""
    url = f"https://api.weixin.qq.com/cgi-bin/material/add_material?access_token={token}&type=thumb"
    with open(icon_path, "rb") as f:
        resp = requests.post(url, files={"media": f}, timeout=15)
    os.unlink(icon_path)  # cleanup
    data = resp.json()
    if "media_id" in data:
        print(f"  ✅ 封面上传成功: {data['media_id']}")
        return data["media_id"]
    print(f"  ⚠️ 封面上传失败: {data}")
    return ""


def create_draft(token, article, thumb_media_id):
    """创建微信草稿"""
    url = f"https://api.weixin.qq.com/cgi-bin/draft/add?access_token={token}"
    body = {
        "articles": [{
            "title": article["title"],
            "author": "AICD Studio",
            "digest": article.get("summary", article["title"])[:60],
            "content": article["body"],
            "thumb_media_id": thumb_media_id,
            "content_source_url": "https://aicd.fun/",
            "need_open_comment": 0,
            "only_fans_can_comment": 0,
        }]
    }
    resp = requests.post(url, json=body, timeout=15)
    data = resp.json()
    if data.get("errcode", 0) != 0:
        raise Exception(f"创建草稿失败: {data}")
    draft_id = data.get("media_id")
    print(f"  ✅ 草稿创建成功! media_id={draft_id}")
    return draft_id


def main():
    print("=" * 60)
    print("📝 批量创建微信草稿")
    print("=" * 60)

    if not ARTICLES_FILE.exists():
        print(f"❌ {ARTICLES_FILE} 不存在！")
        sys.exit(1)

    if not WECHAT_APPID or not WECHAT_APPSECRET:
        print("❌ 微信配置未设置！")
        print("   请设置 WECHAT_APPID 和 WECHAT_APPSECRET 环境变量，")
        print("   或确保 config.json 中包含这两个字段")
        sys.exit(1)

    articles = json.loads(ARTICLES_FILE.read_text())
    print(f"📄 共 {len(articles)} 篇文章\n")

    print("🔑 获取 access_token...")
    token = get_access_token()
    print("✅ token 获取成功\n")

    results = {"boss": [], "adphoto": []}

    for topic in ["boss", "adphoto"]:
        print(f"\n{'='*50}")
        print(f"📂 {topic.upper()} ({'上班了老板' if topic=='boss' else '样片大师'})")

        topic_articles = [a for a in articles if a["topic"] == topic]
        if not topic_articles:
            print("  ⚠️ 无文章")
            continue

        # 上传封面
        print("  📸 上传封面...")
        thumb_id = upload_thumb(token, topic)

        # 创建草稿
        for art in topic_articles:
            print(f"\n  📝 创建草稿: {art['title'][:40]}...")
            try:
                create_draft(token, art, thumb_id)
                results[topic].append(art["title"])
                time.sleep(1.5)  # 避免频率限制
            except Exception as e:
                print(f"  ❌ {e}")
                time.sleep(3)

    print("\n" + "=" * 60)
    print("📋 创建结果")
    for topic, titles in results.items():
        label = "上班了老板" if topic == "boss" else "样片大师"
        print(f"\n  {label} ({topic}):")
        if titles:
            for t in titles:
                print(f"    ✅ {t}")
        else:
            print("    ⚠️ 无成功创建的草稿")
    print("\n💡 请登录 mp.weixin.qq.com → 草稿箱 查看和发布")
    print("=" * 60)


if __name__ == "__main__":
    main()
