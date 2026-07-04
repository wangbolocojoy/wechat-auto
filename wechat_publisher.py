#!/usr/bin/env python3
"""
📢 公众号自动发文系统 v2
内容策略引擎 → AI生成 → 微信发布
每天不同选题、不同格式、不同角度
"""

import os
import sys
import json
import time
import random
import logging
import requests
from datetime import datetime, timedelta
from pathlib import Path

# 引入内容策略
from content_strategy import PROMPTS, get_topic_for_date, build_prompt

# ============================================
# 配置
# ============================================
CONFIG_FILE = Path(os.path.join(os.path.dirname(__file__), "config.json"))

def load_config():
    if not CONFIG_FILE.exists():
        return {
            "WECHAT_APPID": os.environ.get("WECHAT_APPID", ""),
            "WECHAT_APPSECRET": os.environ.get("WECHAT_APPSECRET", ""),
            "AI_API_KEY": os.environ.get("AI_API_KEY", ""),
            "AI_API_URL": os.environ.get("AI_API_URL", "https://api.deepseek.com/chat/completions"),
            "AI_MODEL": os.environ.get("AI_MODEL", "deepseek-chat"),
            "PUBLISH_HOUR": int(os.environ.get("PUBLISH_HOUR", "9")),
            "PUBLISH_MINUTE": int(os.environ.get("PUBLISH_MINUTE", "0")),
            "ALTERNATE_DAYS": True,
        }
    return json.loads(CONFIG_FILE.read_text())

CONFIG = load_config()

# ============================================
# 日志
# ============================================
log_dir = Path(os.path.dirname(__file__))
log_file = log_dir / "publish.log"
history_file = log_dir / "publish_history.json"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(str(log_file), encoding="utf-8"),
        logging.StreamHandler(sys.stdout),
    ],
)
logger = logging.getLogger(__name__)


def load_history():
    """加载发布历史，避免重复选题"""
    if history_file.exists():
        try:
            return json.loads(history_file.read_text())
        except:
            return {"articles": []}
    return {"articles": []}


def save_history(entry):
    """保存发布记录"""
    history = load_history()
    history["articles"].append(entry)
    # 只保留最近50条
    if len(history["articles"]) > 50:
        history["articles"] = history["articles"][-50:]
    history_file.write_text(json.dumps(history, ensure_ascii=False, indent=2))


def get_recent_angles(history, topic, count=3):
    """获取最近用过的角度，避免重复"""
    recent = [a["angle"] for a in history["articles"]
              if a.get("topic") == topic]
    return recent[-count:]


# ============================================
# 1. AI 生成文章 (多样化版本)
# ============================================

# ============================================
# 文章美化 & 微信兼容处理
# ============================================
def beautify_for_wechat(article, topic, uploaded_images):
    """将AI生成的文章转为微信兼容格式，插入图片和链接"""
    body = article["body"]
    title = article["title"]
    config = load_config()
    
    # 1. 如果没有<h2>，把长段落拆开
    if "<h2>" not in body:
        paragraphs = body.split("</p>")
        new_paras = []
        for p in paragraphs:
            p = p.strip()
            if not p:
                continue
            # 每3个段落插一个分隔
            new_paras.append(p + "</p>")
        body = "\n".join(new_paras)
    
    # 2. 在第一个<h2>后面插第一张截图
    if uploaded_images:
        # 取前2张
        img1 = uploaded_images[0] if len(uploaded_images) > 0 else None
        img2 = uploaded_images[1] if len(uploaded_images) > 1 else None
        
        if img1 and "<h2>" in body:
            parts = body.split("<h2>", 1)
            body = parts[0] + '<p style="text-align: center;">'
            body += '<img data-src="' + img1 + '" src="' + img1 + '" alt="截图" style="width: 100%; max-width: 400px; border-radius: 8px;" />'
            body += '</p>' + "<h2>" + parts[1]
        
        # 如果有第二张，在第二个<h2>后面插
        if img2:
            h2_count = body.count("<h2>")
            if h2_count >= 2:
                parts = body.split("<h2>", 2)
                body = parts[0] + "<h2>" + parts[1] + '<p style="text-align: center;">'
                body += '<img data-src="' + img2 + '" src="' + img2 + '" alt="截图" style="width: 100%; max-width: 400px; border-radius: 8px;" />'
                body += '</p>' + "<h2>" + parts[2]
    
    # 3. 替换纯文本链接为可点击链接
    from content_strategy import PROMPTS
    cfg = PROMPTS.get(topic, {})
    app_name = cfg.get("name", "")
    app_store_search = cfg.get("app_store", "")
    app_url = cfg.get("url", "")
    
    # 加可点击下载链接到文章末尾
    download_text = app_store_search or ("App Store 搜索「" + app_name + "」")
    link_html = '<p style="text-align: center; margin-top: 20px;">'
    link_html += '<span style="font-size: 14px; color: #666;"> App Store 搜索「</span>'
    link_html += '<br><span style="font-size: 12px; color: #999;">或直接访问 ' + app_url + "</span>"
    link_html += "</p>"

    # 替换正文中的纯文本URL为可点击链接
    if app_url and app_url.replace("https://", "") in body:
        body = body.replace(
            app_url.replace("https://", ""),
            app_url
        )
    
    # 4. 加底部CTA（微信兼容版）
    cta = '<p style="text-align: center; margin-top: 24px; padding: 16px; background: #f5f5f5; border-radius: 8px;">'
    cta += '<strong style="font-size: 16px;">📲 ' + app_name + '</strong><br>'
    cta += '<span style="font-size: 14px; color: #888;">' + cfg.get("tagline", "") + "</span><br><br>"
    cta += '<span style="font-size: 14px; color: #666;">👉 App Store 搜索「' + app_name + '」</span>'
    cta += "</p>"
    
    body += "\n" + cta
    
    article["body"] = body
    return article

def generate_article(topic=None, force_angle=None, force_format=None):
    """调用 AI API 生成多样化文章"""
    config = load_config()
    today = datetime.now()

    # 确定主题
    if topic is None:
        topic = get_topic_for_date(today.year, today.month, today.day)

    # 检查历史，避免重复角度
    history = load_history()
    recent_angles = get_recent_angles(history, topic, 3)
    used_angles = set(recent_angles)

    # 选择可用角度
    angles = PROMPTS[topic]["angles"]
    available_angles = [a for a in angles if a not in used_angles]
    # 如果所有角度都用过了，重置
    if not available_angles:
        available_angles = angles

    # 确定具体角度和格式
    angle_idx = force_angle if force_angle is not None else \
        random.choice(range(len(available_angles)))
    fmt = force_format

    # 构建 prompt
    prompt, suggested_title = build_prompt(
        topic=topic,
        angle_idx=angles.index(available_angles[angle_idx % len(angles)]),
        fmt=fmt,
        date=today,
    )

    ai_url = config.get("AI_API_URL", "https://api.deepseek.com/chat/completions")
    ai_key = config.get("AI_API_KEY", "")
    ai_model = config.get("AI_MODEL", "deepseek-chat")

    if not ai_key:
        logger.warning("⚠️ 未配置 AI API Key，使用备用文章")
        return fallback_article(topic)

    headers = {
        "Authorization": f"Bearer {ai_key}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": ai_model,
        "messages": [
            {"role": "system", "content": "你是一个专业的公众号作者，擅长写实用、接地气的干货文章。"},
            {"role": "user", "content": prompt},
        ],
        "temperature": 0.9,  # 提高创造性
        "max_tokens": 3500,
    }

    actual_angle = available_angles[angle_idx % len(available_angles)]
    logger.info(f"🤖 生成 {topic.upper()} → {actual_angle} → {fmt or 'auto'} 格式")
    logger.info(f"📄 标题参考: {suggested_title}")

    try:
        resp = requests.post(ai_url, headers=headers, json=payload, timeout=180)
        resp.raise_for_status()
        content = resp.json()["choices"][0]["message"]["content"]

        # 解析输出
        title = ""
        body = ""
        summary = ""

        for line in content.split("\n"):
            if line.startswith("【标题】"):
                title = line.replace("【标题】", "").strip()
            elif line.startswith("【摘要】"):
                summary = line.replace("【摘要】", "").strip()

        if "【正文】" in content:
            body_part = content.split("【正文】", 1)[1]
            if "【摘要】" in body_part:
                body = body_part.split("【摘要】")[0].strip()
            else:
                body = body_part.strip()

        if not title:
            title = suggested_title
        if not summary:
            summary = title[:30]
        
        # 微信API标题限制：最多10个中文字（30字节）
        max_title_bytes = 30
        while len(title.encode('utf-8')) > max_title_bytes:
            title = title[:-1]
        if len(title.encode('utf-8')) > max_title_bytes:
            title = title[:max_title_bytes // 3]

        # 记录
        record = {
            "date": today.strftime("%Y-%m-%d"),
            "topic": topic,
            "angle": actual_angle,
            "format": fmt or "auto",
            "title": title,
        }
        save_history(record)

        logger.info(f"✅ 文章生成成功: {title}")
        return {"title": title, "body": body, "summary": summary}

    except Exception as e:
        logger.error(f"❌ AI生成失败: {e}")
        return fallback_article(topic)


def fallback_article(topic="boss"):
    """AI 失败时的备用文章"""
    from content_strategy import PROMPTS
    import random

    cfg = PROMPTS[topic]
    scene = random.choice(cfg["scenes"])
    feat1, feat2 = random.sample(cfg["features"], 2)

    title_map = {
        "boss": "开店管店一个App就够了：免费进销存推荐",
        "adphoto": "摄影师都在用的免费作品展示App",
    }

    body = f"""<p>{scene}</p>
<p>推荐你试试<b>{cfg['name']}</b>——{cfg['tagline']}。</p>
<p>它能帮你：</p>
<p>✅ {feat1.split('：')[0]}：{feat1.split('：')[1] if '：' in feat1 else feat1}<br>
✅ {feat2.split('：')[0]}：{feat2.split('：')[1] if '：' in feat2 else feat2}</p>
<p>完全免费，{cfg['app_store']}</p>
<p>👉 <a href='{cfg['url']}'>{cfg['url']}</a></p>"""

    return {"title": title_map.get(topic, cfg["name"]), "body": body, "summary": f"免费{cfg['name']}推荐" }


# ============================================
# 2. 微信服务号 API
# ============================================
class WeChatOfficialAccount:
    def __init__(self, appid, secret):
        self.appid = appid
        self.secret = secret
        self.token = None
        self.token_expires = 0
        self.token_file = Path(os.path.join(os.path.dirname(__file__), ".wechat_token.json"))

    def _get_access_token(self):
        if self.token_file.exists():
            try:
                cached = json.loads(self.token_file.read_text())
                if cached["expires_at"] > time.time():
                    self.token = cached["token"]
                    return self.token
            except:
                pass

        url = "https://api.weixin.qq.com/cgi-bin/token"
        params = {
            "grant_type": "client_credential",
            "appid": self.appid,
            "secret": self.secret,
        }

        resp = requests.get(url, params=params, timeout=10)
        resp.raise_for_status()
        data = resp.json()

        if "access_token" not in data:
            raise Exception(f"获取token失败: {data}")

        self.token = data["access_token"]
        expires_at = time.time() + data.get("expires_in", 7200) - 300
        self.token_file.write_text(json.dumps({
            "token": self.token, "expires_at": expires_at,
        }, ensure_ascii=False))
        return self.token


    def _upload_content_image(self, image_path):
        """上传文章内嵌图片到微信CDN，返回可用的URL"""
        import os as _os
        if not _os.path.exists(image_path):
            logger.warning(f"⚠️ 内容图片不存在: {image_path}")
            return None
        token = self._get_access_token()
        url = "https://api.weixin.qq.com/cgi-bin/media/uploadimg?access_token=" + token
        with open(image_path, "rb") as f:
            filename = _os.path.basename(image_path)
            resp = requests.post(url, files={"media": (filename, f, "image/jpeg")}, timeout=30)
            data = resp.json()
        if data.get("errcode", 0) != 0:
            logger.warning(f"⚠️ 上传内容图片失败: {data}")
            return None
        img_url = data.get("url", "")
        logger.info(f"✅ 内容图片上传成功")
        return img_url

    def _upload_thumb(self, image_path, topic):
        """上传封面图到微信素材库，返回 thumb_media_id"""
        token = self._get_access_token()
        url = f"https://api.weixin.qq.com/cgi-bin/material/add_material?access_token={token}&type=thumb"
        
        abs_path = str(Path(os.path.dirname(__file__)) / image_path)
        if not os.path.exists(abs_path):
            logger.warning(f"⚠️ 封面图不存在: {abs_path}")
            return None
            
        with open(abs_path, "rb") as f:
            files = {"media": (image_path, f, "image/png")}
            resp = requests.post(url, files=files, timeout=30)
            data = resp.json()
        
        if data.get("errcode", 0) != 0:
            logger.warning(f"⚠️ 上传封面图失败: {data}")
            return None
        
        media_id = data.get("media_id")
        logger.info(f"✅ 封面图上传成功")
        
        return media_id

    def create_draft(self, article, thumb_media_id=None):
        token = self._get_access_token()
        url = f"https://api.weixin.qq.com/cgi-bin/draft/add?access_token={token}"

        payload = {
            "articles": [{
                "title": article["title"],
                "author": "AICD Studio",
                "digest": article.get("summary", ""),
                "content": article["body"],
                "thumb_media_id": thumb_media_id or article.get("thumb_media_id", ""),
                "content_source_url": article.get("source_url", ""),
                "need_open_comment": 1,
                "only_fans_can_comment": 0,
            }]
        }

        logger.info(f"📝 创建草稿: {article['title']}")
        resp = requests.post(url, data=json.dumps(payload, ensure_ascii=False).encode('utf-8'), headers={"Content-Type": "application/json; charset=utf-8"}, timeout=15)
        resp.raise_for_status()
        data = resp.json()

        if data.get("errcode", 0) != 0:
            raise Exception(f"创建草稿失败: {data}")

        draft_id = data.get("media_id")
        logger.info(f"✅ 草稿创建成功")
        return draft_id

    def publish_draft(self, draft_id, publish_time=None):
        token = self._get_access_token()
        url = f"https://api.weixin.qq.com/cgi-bin/draft/publish?access_token={token}"

        payload = {"draft_id": draft_id}
        if publish_time:
            payload["publish_time"] = int(publish_time)

        label = f"定时 {datetime.fromtimestamp(publish_time).strftime('%m-%d %H:%M')}" if publish_time else "立即"
        logger.info(f"🚀 发布 ({label})")

        resp = requests.post(url, data=json.dumps(payload, ensure_ascii=False).encode('utf-8'), headers={"Content-Type": "application/json; charset=utf-8"}, timeout=15)
        resp.raise_for_status()
        data = resp.json()

        if data.get("errcode", 0) != 0:
            raise Exception(f"发布失败: {data}")

        publish_id = data.get("publish_id")
        if publish_id:
            self._poll_publish_result(publish_id)
        return publish_id

    def _poll_publish_result(self, publish_id, max_retries=30):
        token = self._get_access_token()
        url = f"https://api.weixin.qq.com/cgi-bin/draft/get?access_token={token}"

        for i in range(max_retries):
            time.sleep(2)
            resp = requests.post(url, data=json.dumps({"publish_id": publish_id}, ensure_ascii=False), headers={"Content-Type": "application/json"}, timeout=10)
            data = resp.json()
            status = data.get("publish_status", -1)
            if status == 0:
                logger.info(f"✅ 发布成功！")
                return True
            elif status == 1:
                logger.info(f"⏳ 发布中 ({i+1}/{max_retries})")
            else:
                logger.error(f"❌ 发布失败: {data}")
                return False
        logger.warning("⚠️ 轮询超时")
        return False


# ============================================
# 3. 主流程
# ============================================
def run():
    logger.info("=" * 60)
    logger.info(f"📢 公众号自动发文 v2")
    logger.info(f"📅 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    # 命令行覆盖
    topic_override = os.environ.pop("TOPIC_OVERRIDE", None)
    angle_override = os.environ.pop("ANGLE_OVERRIDE", None)
    format_override = os.environ.pop("FORMAT_OVERRIDE", None)

    topic = topic_override or get_topic_for_date(
        datetime.now().year, datetime.now().month, datetime.now().day
    )
    logger.info(f"📌 今日主题: {topic.upper()}")

    # 生成文章
    article = generate_article(
        topic=topic,
        force_angle=int(angle_override) if angle_override else None,
        force_format=format_override,
    )
    if not article:
        return False

    # 发布到微信
    config = load_config()
    if not config.get("WECHAT_APPID") or not config.get("WECHAT_APPSECRET"):
        logger.warning("⚠️ 微信配置未填，跳过发布")
        logger.info(f"📄 文章标题: {article['title']}")
        logger.info(f"📄 内容预览: {article['body'][:200]}...")
        return True

    try:
        wechat = WeChatOfficialAccount(config["WECHAT_APPID"], config["WECHAT_APPSECRET"])
        thumb_id = wechat._upload_thumb(
            "icon-boss.png" if topic == "boss" else "icon-adphoto.png",
            topic
        )
        # 上传截图到微信CDN
        uploaded_urls = []
        img_dir = os.path.join(os.path.dirname(__file__), "images")
        if topic == "boss":
            img_paths = ["bossimages/IMG_2638.PNG", "bossimages/IMG_2629.PNG"]
        else:
            img_paths = ["yangpiandashiimages/IMG_0030.jpeg", "yangpiandashiimages/IMG_0044.jpeg"]
        for p in img_paths:
            full_path = os.path.join(img_dir, p)
            if os.path.exists(full_path):
                url = wechat._upload_content_image(full_path)
                if url:
                    uploaded_urls.append(url)
        
        # 美化文章（插入图片、链接、样式）
        article = beautify_for_wechat(article, topic, uploaded_urls)
        
        article["thumb_media_id"] = thumb_id or ""
        from content_strategy import PROMPTS
        article["source_url"] = PROMPTS.get(topic, {}).get("url", "")
        article["thumb_media_id"] = thumb_id or ""
        from content_strategy import PROMPTS
        article["source_url"] = PROMPTS.get(topic, {}).get("url", "")
        draft_id = wechat.create_draft(article, thumb_media_id=thumb_id)

        logger.info(f"✅ 草稿已创建！请登录 mp.weixin.qq.com 发布")
        logger.info(f"🔗 标题: {article['title']}")
        return True

    except Exception as e:
        logger.error(f"❌ 发布失败: {e}")
        return False


# ============================================
# 4. 入口
# ============================================
if __name__ == "__main__":
    # 支持命令行参数
    args = sys.argv[1:]
    if len(args) >= 1 and args[0] in ("boss", "adphoto"):
        os.environ["TOPIC_OVERRIDE"] = args[0]
    if len(args) >= 2:
        os.environ["ANGLE_OVERRIDE"] = args[1]
    if len(args) >= 3:
        os.environ["FORMAT_OVERRIDE"] = args[2]

    success = run()
    sys.exit(0 if success else 1)
