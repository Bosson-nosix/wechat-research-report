# wechat-research-report

> WorkBuddy Skill — 微信公众号主题调研报告生成

将「搜索公众号文章 → 去重筛选 → 评分排序 → 提炼创意 → 生成报告 → 发布腾讯文档」的完整工作流封装为可复用的标准化流程。

## 核心能力

- 🔍 **多关键词分批搜索** — 短词优于长词，5-8 轮覆盖
- 🧹 **自动去重 + 日期过滤** — 跨文件按标题去重，按年份筛选
- 📊 **关键词权重评分** — 大厂名 +35、活动词 +8~15、负面词 -10~-25
- 📝 **S/A/B/C 四级报告模板** — 按创新程度分级，每条附原文链接
- 📤 **一键发布腾讯文档** — `create_smartcanvas_by_mdx` 一步到位

## 文件结构

```
wechat-research-report/
├── SKILL.md                          # 主文件：7步工作流
├── scripts/
│   └── dedup_score.py                # 核心脚本：去重+过滤+评分
└── references/
    ├── search-strategy.md            # 搜索策略+降级方案
    └── publish-tencent-docs.md       # 发布指南
```

## 使用方式

在 WorkBuddy 中说：「公众号调研」「微信文章搜索」「活动创意调研」等触发词即可激活。

## 依赖

- [wechat-article-search](https://github.com/nosix/wechat-article-search) skill（搜索脚本）
- Python 3（运行 dedup_score.py）
- Node.js（运行搜索脚本）
- 腾讯文档 connector（发布报告）

## 经验沉淀

本 skill 从 2024-2025 年企业中秋员工活动调研实战中提炼，踩过的坑：

| 坑 | 解法 |
|----|------|
| 搜狗对商业词限流返回0 | 短词优于长词、不加年份、分批搜索 |
| 搜狗完全被验证码封锁 | WebSearch + WebFetch 三级降级 |
| 多轮搜索大量重复 | dedup_score.py 跨文件去重 |
| 飞书创建文档频繁报错 | 腾讯文档一步创建 |

## License

MIT
