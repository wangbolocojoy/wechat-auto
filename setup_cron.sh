#!/bin/bash
# ============================================
# 📅 公众号自动发文 - 定时任务安装脚本
# 用法: bash setup_cron.sh
# ============================================

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PYTHON=$(which python3)
SCRIPT="$SCRIPT_DIR/wechat_publisher.py"
LOG_FILE="$SCRIPT_DIR/cron.log"

# 每天 8:30 运行（生成文章，然后定时到 9:00 发布）
CRON_LINE="30 8 * * * cd $SCRIPT_DIR && $PYTHON $SCRIPT >> $LOG_FILE 2>&1"

# 检查是否已存在
EXISTING=$(crontab -l 2>/dev/null | grep -F "$SCRIPT")
if [ -n "$EXISTING" ]; then
    echo "⚠️  定时任务已存在，跳过安装"
    echo "   当前: $EXISTING"
else
    (crontab -l 2>/dev/null; echo "$CRON_LINE") | crontab -
    echo "✅ 定时任务已安装！"
    echo "   每天 8:30 运行 → 9:00 自动发布"
fi

echo ""
echo "📋 当前定时任务:"
crontab -l 2>/dev/null | grep -v "^#"
echo ""
echo "🔍 查看日志: tail -f $LOG_FILE"
echo "📝 手动运行: cd $SCRIPT_DIR && $PYTHON $SCRIPT"
