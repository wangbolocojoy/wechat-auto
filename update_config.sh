#!/bin/bash
# ============================================
# ⚙️ 配置更新脚本
# 用法: bash update_config.sh
# ============================================

CFG_FILE="$(cd "$(dirname "$0")" && pwd)/config.json"

echo "=== ⚙️ 公众号自动发文 - 配置向导 ==="
echo ""

read -p "微信AppID: " WECHAT_APPID
read -p "微信AppSecret: " WECHAT_APPSECRET
read -p "AI API Key (DeepSeek/OpenAI): " AI_API_KEY
read -p "AI模型 (默认 deepseek-chat): " AI_MODEL
AI_MODEL=${AI_MODEL:-deepseek-chat}

cat > "$CFG_FILE" << EOF
{
    "WECHAT_APPID": "$WECHAT_APPID",
    "WECHAT_APPSECRET": "$WECHAT_APPSECRET",
    "AI_API_KEY": "$AI_API_KEY",
    "AI_MODEL": "$AI_MODEL",
    "PUBLISH_HOUR": 9,
    "PUBLISH_MINUTE": 0,
    "ALTERNATE_DAYS": true,
    "TOPIC_SWITCH": "auto"
}
EOF

echo ""
echo "✅ 配置已保存到 $CFG_FILE"
echo "运行 python3 wechat_publisher.py 测试"
