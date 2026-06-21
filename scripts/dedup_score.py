#!/usr/bin/env python3
"""
微信公众号搜索结果去重 + 日期过滤 + 相关性评分

用法:
  python3 dedup_score.py <json_files_glob> [--start YYYY] [--end YYYY] [--exclude "来源1,来源2"]

示例:
  python3 dedup_score.py "/tmp/wechat_v5_*.json" --start 2024 --end 2025 --exclude "知行晓政,某公众号"
  python3 dedup_score.py "/tmp/wechat_*.json" --start 2024

输出: 打印排序后的候选文章列表 + 保存到 /tmp/wechat_scored.json
"""

import argparse
import glob
import json
import os
import re
import sys


def extract_articles(filepath):
    """从搜索结果JSON中提取文章列表"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        # 兼容多种JSON结构
        if isinstance(data, dict):
            articles = data.get('articles', [])
        elif isinstance(data, list):
            articles = data
        else:
            articles = []
        return articles
    except Exception as e:
        print(f"  [WARN] 读取 {filepath} 失败: {e}", file=sys.stderr)
        return []


def parse_date(date_str):
    """从日期字符串中提取年份, 返回int或None"""
    if not date_str:
        return None
    match = re.search(r'(20\d{2})', str(date_str))
    if match:
        return int(match.group(1))
    return None


def score_article(article, positive_keywords, negative_keywords, exclude_sources):
    """根据关键词权重对文章评分"""
    title = article.get('title', '')
    source = article.get('source', '')
    summary = article.get('summary', '')
    text = f"{title} {source} {summary}"

    # 排除来源
    for ex in exclude_sources:
        if ex in source:
            return -999, 'excluded'

    score = 0
    reasons = []

    for kw, weight in positive_keywords.items():
        if kw in text:
            score += weight
            reasons.append(f"+{weight}({kw})")

    for kw, weight in negative_keywords.items():
        if kw in text:
            score += weight  # weight为负数
            reasons.append(f"{weight}({kw})")

    return score, '; '.join(reasons)


def main():
    parser = argparse.ArgumentParser(description='微信公众号搜索结果去重评分')
    parser.add_argument('files', help='JSON文件glob模式, 如 "/tmp/wechat_*.json"')
    parser.add_argument('--start', type=int, default=None, help='起始年份 (如 2024)')
    parser.add_argument('--end', type=int, default=None, help='结束年份 (如 2025)')
    parser.add_argument('--exclude', default='', help='排除的来源, 逗号分隔')
    parser.add_argument('--output', default='/tmp/wechat_scored.json', help='输出文件路径')
    args = parser.parse_args()

    # 默认关键词权重 (可按需调整)
    positive_keywords = {
        # 大厂/互联网公司
        '字节': 35, '跳动': 35, '腾讯': 35, '阿里': 35, '美团': 35,
        '百度': 35, '网易': 35, '小米': 35, '华为': 35, '快手': 35,
        '京东': 35, '滴滴': 35, '小红书': 35, 'B站': 35, 'b站': 35,
        '携程': 35, '字节跳动': 35, '蚂蚁': 35, '菜鸟': 35, '唯品会': 35,
        '得物': 35, '飞猪': 35, '搜狐': 35, '联想': 35, 'SHEIN': 35,
        '希音': 35, '叮咚': 35, '金山': 35, '金蝶': 35, '贝壳': 35,
        '去哪儿': 35, '抖音': 35, '飞书': 35, '大厂': 30, '互联网': 25,
        '科技': 10, '科技公司': 20,
        # 活动相关
        '活动': 8, '游园': 12, '游园会': 15, '市集': 12, '灯谜': 10,
        '创意': 10, '策划': 8, '玩法': 10, '互动': 8, '体验': 6,
        'DIY': 8, '手作': 8, '非遗': 10, '国潮': 8, '沉浸': 10,
        # 员工相关
        '员工': 3, '福利': 3, '关怀': 3,
    }
    negative_keywords = {
        '方案': -5, '模板': -10, '策划案': -10, '招聘': -25, '物业': -20,
        '小区': -20, '业主': -25, '楼盘': -25, '购房': -25, '中考': -25,
        '高考': -25, '放假安排': -15, '调休': -15,
    }

    exclude_sources = [s.strip() for s in args.exclude.split(',') if s.strip()]

    # 收集所有文件
    files = sorted(glob.glob(args.files))
    if not files:
        print(f"未找到匹配文件: {args.files}", file=sys.stderr)
        sys.exit(1)

    print(f"扫描 {len(files)} 个文件...", file=sys.stderr)

    # 去重 + 收集
    seen_titles = set()
    all_articles = []

    for f in files:
        articles = extract_articles(f)
        for a in articles:
            title = a.get('title', '').strip()
            if not title or title in seen_titles:
                continue
            seen_titles.add(title)
            all_articles.append(a)

    print(f"去重后共 {len(all_articles)} 篇文章", file=sys.stderr)

    # 日期过滤
    if args.start or args.end:
        filtered = []
        for a in all_articles:
            year = parse_date(a.get('datetime', ''))
            if year is None:
                continue  # 无日期的跳过
            if args.start and year < args.start:
                continue
            if args.end and year > args.end:
                continue
            filtered.append(a)
        print(f"日期过滤后 {len(filtered)} 篇", file=sys.stderr)
        all_articles = filtered

    # 评分排序
    scored = []
    for a in all_articles:
        score, reasons = score_article(a, positive_keywords, negative_keywords, exclude_sources)
        if score <= -999:
            continue
        scored.append({
            'title': a.get('title', ''),
            'source': a.get('source', ''),
            'date': a.get('datetime', '')[:10] if a.get('datetime') else '',
            'url': a.get('url', ''),
            'url_resolved': a.get('url_resolved', False),
            'summary': a.get('summary', '')[:200],
            'score': score,
            'reasons': reasons,
        })

    scored.sort(key=lambda x: x['score'], reverse=True)

    # 输出
    print(f"\n共 {len(scored)} 篇候选文章 (按相关性排序):\n")
    for i, s in enumerate(scored):
        print(f"[{i+1}] (score={s['score']}) {s['title'][:80]}")
        print(f"    来源={s['source']} | 日期={s['date']} | URL已解析={s['url_resolved']}")
        print(f"    评分原因: {s['reasons']}")
        print(f"    摘要: {s['summary'][:120]}")
        print(f"    URL: {s['url'][:100]}")
        print()

    # 保存结果
    with open(args.output, 'w', encoding='utf-8') as f:
        json.dump(scored, f, ensure_ascii=False, indent=2)
    print(f"结果已保存到 {args.output}", file=sys.stderr)


if __name__ == '__main__':
    main()
