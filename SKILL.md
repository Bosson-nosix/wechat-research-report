---
name: wechat-research-report
description: >
  微信公众号主题调研报告生成。从微信公众号搜索特定主题的文章，去重筛选、
  按相关性评分排序、提炼创意亮点、生成结构化调研报告并发布到腾讯文档。
  适用场景：(1) 搜索公众号文章做主题调研 (2) 企业活动/节日策划参考调研
  (3) 行业创意玩法汇总 (4) 竞品活动分析。
  触发词：公众号调研、微信文章搜索、活动创意调研、节日活动策划参考、
  主题调研报告、公众号搜索汇总。
---

# 微信公众号主题调研报告

从微信公众号搜索特定主题文章 → 去重筛选评分 → 提炼创意亮点 → 生成报告 → 发布腾讯文档。

## 工作流程

### 1. 需求确认

向用户确认:
- 调研主题 (如: 中秋节员工活动、年会策划、团建创意)
- 时间范围 (如: 2024-2025)
- 排除来源 (如用户自家公司公众号)
- 目标篇数 (建议30-50篇)
- 公司/行业偏好 (如: 大厂、互联网、年轻品牌)

### 2. 分批搜索

使用 wechat-article-search skill 的搜索脚本进行多轮搜索。

**关键要点**:
- 每轮3-4个搜索词并行执行
- 短词优于长词，不加年份（年份留给后续过滤）
- 公司名+主题组合比泛化关键词精准
- 累计5-8轮搜索，覆盖不同角度

详细搜索策略和关键词模板见 [references/search-strategy.md](references/search-strategy.md)。

### 3. 去重 + 评分

搜索完成后运行去重评分脚本:

```bash
python3 scripts/dedup_score.py "/tmp/wechat_batch_*.json" \
  --start 2024 --end 2025 \
  --exclude "排除的来源名" \
  --output /tmp/wechat_scored.json
```

脚本自动完成:
- 跨文件按标题去重
- 按年份范围过滤
- 按关键词权重评分 (大厂+35, 活动词+8~15, 员工+3, 负面词-10~-25)
- 排除指定来源

**评分权重可按调研主题调整**。直接编辑 `scripts/dedup_score.py` 中的 `positive_keywords` 和 `negative_keywords` 字典。

### 4. 内容提取

对评分靠前的文章用 WebFetch 抓取正文:
- prompt 中明确要求提取: 具体公司案例、活动玩法描述、创意亮点
- 搜狗搜索URL需用 `-r` 参数解析为真实URL; 解析失败时用 WebSearch 降级
- 搜狗被验证码封锁时, 降级方案见 [references/search-strategy.md](references/search-strategy.md)

### 5. 提炼 + 评级

将抓取到的内容按创新程度分四级:

| 级别 | 标准 |
|------|------|
| S级 ⭐⭐⭐⭐⭐ | 颠覆性创新，前所未见的玩法或深度IP融合 |
| A级 ⭐⭐⭐⭐ | 高创意，有明确记忆点 |
| B级 ⭐⭐⭐ | 有亮点，值得参考 |
| C级 ⭐⭐ | 常规玩法，仅做列表参考 |

每条包含: 公司/来源、核心创意一句话、活动亮点分点描述、亮点提炼、原文链接。

### 6. 生成报告

生成 Markdown 格式报告，结构:

```markdown
# {主题}调研报告

> 调研说明: 时间范围、筛选标准、评级标准

## S级 —— 颠覆性创新
### S1. {公司名} · {活动名}
**来源**: {平台} · {日期}
**原文链接**: {URL}
**核心创意**: {一句话}
**活动亮点**: 分点描述
**亮点提炼**: {为什么S级}

## A级 —— 高创意
...

## 趋势总结
| 趋势 | 代表案例 | 核心逻辑 |

## 文章链接汇总
| 序号 | 公司 | 来源 | 链接 |
```

报告同时保存为本地 .md 文件和腾讯文档。

### 7. 发布腾讯文档

使用 `mcp__tencent-docs__create_smartcanvas_by_mdx` 一步创建:

```
DeferExecuteTool(
  toolName="mcp__tencent-docs__create_smartcanvas_by_mdx",
  params={
    "title": "报告标题",
    "mdx": "<完整Markdown内容>",
    "content_format": "markdown"
  }
)
```

详细发布指南见 [references/publish-tencent-docs.md](references/publish-tencent-docs.md)。

## 常见问题

### 搜狗微信搜索返回0结果

搜狗对商业关键词限流严重。降级方案:
1. 用 WebSearch 搜索 `site:mp.weixin.qq.com` + 关键词
2. 用 WebFetch 直接访问搜狗搜索页
3. 搜索企业官网/百家号/搜狐号上的活动回顾文章

### 搜索脚本无法解析真实URL

`-r` 参数依赖搜狗跳转解析,反爬严重时成功率约30%。未解析的文章URL为搜狗中间页,仍可点击访问但不够直接。可批量用 WebFetch 尝试解析。

### 腾讯文档内容过长

实测20KB+内容可一次创建成功。如内容超长(50KB+),考虑分段创建或精简内容。

## 依赖

- **wechat-article-search skill**: skill_2053083784548929536 (搜索脚本)
- **Python 3**: 运行去重评分脚本
- **Node.js**: 运行搜索脚本 (通过 wechat-article-search skill)
- **腾讯文档 connector**: 已连接 (用于发布)
