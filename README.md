# 📢 公众号自动发文系统 v2

**每天一篇，永不重复** — AI自动选题、多角度、多格式、定时发布

## 多样化内容规则

每次生成文章时，系统会自动轮换以下维度：

```
选题角度  →  10个不同角度（库存/利润/趋势/案例...）
文章格式  →  8种格式（教程/故事/盘点/避坑/洞察/问答/对比/清单）
标题模板  →  50+种标题结构
目标读者  →  5种不同人群画像
写作风格  →  通过 prompt 和 temperature 控制
按周轮换  →  周一到周日不同格式
按月侧重  →  Q1偏Boss，Q2偏AdPhoto
```

即使连续运行一个月，也不会出现两篇相似的文章。

## 文件结构

```
wechat-auto/
├── wechat_publisher.py     # 主程序
├── content_strategy.py     # 内容策略引擎（选题/格式/Prompt）
├── config.json             # 配置文件
├── setup_cron.sh           # 安装定时任务
├── update_config.sh        # 配置修改向导
├── requirements.txt        # 依赖
├── README.md               # 本文件
├── publish.log             # 运行日志
└── publish_history.json    # 发布历史（自动记录，用于避免重复选题）
```

## 快速开始

```bash
# 1. 安装依赖
pip3 install requests

# 2. 填配置
bash update_config.sh

# 3. 测试（试试不同主题）
python3 wechat_publisher.py boss      # 今天发Boss on Duty
python3 wechat_publisher.py adphoto   # 今天发AdPhoto

# 4. 装定时任务（每天8:30自动跑）
bash setup_cron.sh
```

## 高级用法

```bash
# 指定角度和格式（强制覆盖）
# 角度索引: boss=0-9, adphoto=0-9
# 格式: tutorial/story/listicle/mistake/insight/qa/checklist/comparison
python3 wechat_publisher.py boss 3 tutorial     # Boss+利润分析+教程
python3 wechat_publisher.py adphoto 7 listicle   # AdPhoto+免费工具+盘点

# 只看生成的prompt不真正运行
python3 -c "
from content_strategy import build_prompt
from datetime import datetime
p, t = build_prompt('boss', fmt='story', date=datetime.now())
print(t)
print('---')
print(p)
"
```

## 每天自动运转流程

```
08:30  Cron触发
   ↓
08:31  内容策略引擎决策：
       - 今天发boss还是adphoto？（按日期轮换）
       - 选哪个角度？（10选1，避开最近用过的）
       - 选哪种格式？（周一到周日各不同）
   ↓
08:32  AI生成1000-1500字文章
   ↓
08:33  创建微信草稿
   ↓
09:00  微信自动推送给粉丝
```

## 查看与维护

```bash
# 查看日志
tail -f /Users/wangbo/Allworkspace/wechat-auto/publish.log

# 查看发布历史
cat /Users/wangbo/Allworkspace/wechat-auto/publish_history.json

# 查看近30天选题分布
grep "生成" /Users/wangbo/Allworkspace/wechat-auto/publish.log | tail -30
```
