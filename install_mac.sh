#!/bin/bash
# ============================================
# 🍎 Mac 本地定时任务安装脚本
# 用法: bash install_mac.sh
# ============================================

SCRIPT_DIR="/Users/wangbo/Allworkspace/wechat-auto"
PLIST_SRC="$SCRIPT_DIR/com.aicd.wechat-publisher.plist"
PLIST_DST="$HOME/Library/LaunchAgents/com.aicd.wechat-publisher.plist"

# 复制 plist
cp "$PLIST_SRC" "$PLIST_DST"

# 卸载旧的（如果有）
launchctl unload "$PLIST_DST" 2>/dev/null

# 加载新的
launchctl load "$PLIST_DST"

echo ""
echo "✅ Mac 本地定时任务已安装！"
echo ""
echo "📅 每天 8:30 自动运行"
echo "   → AI 生成文章"
echo "   → 创建微信草稿"
echo "   → 定时 9:00 发布"
echo ""
echo "📋 常用命令:"
echo "   查看状态: launchctl list | grep wechat"
echo "   查看日志: tail -f $SCRIPT_DIR/cron.log"
echo "   手动运行: cd $SCRIPT_DIR && python3 wechat_publisher.py"
echo "   卸载:    launchctl unload $PLIST_DST"
echo ""
echo "⚡ 立即测试运行一次:"
echo "   cd $SCRIPT_DIR && python3 wechat_publisher.py boss"
