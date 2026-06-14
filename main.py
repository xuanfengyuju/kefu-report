#!/usr/bin/env python3
"""
客服对话信息提取工具 — 基于 DeepSeek LLM，自动生成结构化周报。

可以从任意目录运行，支持完整路径和相对路径：

  python main.py --input my_data.json --report
  python main.py --input my_data.json --output output/results.json --report
"""

import argparse
import sys
import os
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)

from core.utils import load_conversations, save_json
from core.models import ConversationRecord
from core.llm_extractor import extract_single


def resolve_path(path):
    if os.path.exists(path):
        return path
    alt = os.path.join(BASE_DIR, path)
    if os.path.exists(alt):
        return alt
    return path


def extract_all(conversations, api_key=None, model=None, api_base=None):
    results = []
    for i, conv in enumerate(conversations):
        cid = conv.get("conversation_id", "unknown")
        print(f"  [{i+1}/{len(conversations)}] Processing {cid}...", flush=True)
        try:
            record = extract_single(conv, api_key=api_key, model=model, api_base=api_base)
            results.append(record)
            print(f"    -> {record.issue_category} | 情绪:{record.user_sentiment} | {'Y' if record.is_resolved else 'N'}", flush=True)
        except Exception as e:
            print(f"  [ERROR] {cid}: {e}", flush=True)
            results.append(ConversationRecord(
                conversation_id=cid,
                channel=conv.get("channel", "在线"),
                issue_summary=f"[提取失败] {str(e)}",
            ))
    return results


def generate_report(results):
    total = len(results)
    resolved = sum(1 for r in results if r.is_resolved)
    unresolved = total - resolved
    complaints = sum(1 for r in results if r.is_complaint)
    followups = sum(1 for r in results if r.needs_followup)
    high_priority = sum(1 for r in results if r.priority == "high")

    from collections import Counter
    cat_counter = Counter(r.issue_category for r in results)
    sentiment_counter = Counter(r.user_sentiment for r in results)

    agent_records = [r for r in results if r.agent_name]
    agent_stats = {}
    for r in agent_records:
        name = r.agent_name or "unknown"
        if name not in agent_stats:
            agent_stats[name] = {"total": 0, "resolved": 0, "empathy_good": 0}
        agent_stats[name]["total"] += 1
        if r.is_resolved:
            agent_stats[name]["resolved"] += 1
        if r.agent_empathy_score == "good":
            agent_stats[name]["empathy_good"] += 1

    lines = []
    lines.append("=" * 60)
    lines.append("  客服对话周报 - DeepSeek LLM 提取结果")
    lines.append(f"  生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    lines.append("=" * 60)
    lines.append("")
    lines.append("[整体概览]")
    lines.append(f"  总对话数:         {total}")
    if total:
        lines.append(f"  已解决:           {resolved} ({resolved/total*100:.1f}%)")
    else:
        lines.append("  已解决:           0")
    lines.append(f"  未解决:           {unresolved}")
    lines.append(f"  投诉:             {complaints}")
    lines.append(f"  需跟进:           {followups}")
    lines.append(f"  高优先级:         {high_priority}")
    lines.append("")
    lines.append("[问题分类分布]")
    for cat, count in cat_counter.most_common():
        pct = count / total * 100 if total else 0
        lines.append(f"  {cat}: {count} ({pct:.1f}%)")
    lines.append("")
    lines.append("[用户情绪分布]")
    for sent, count in sentiment_counter.most_common():
        pct = count / total * 100 if total else 0
        lines.append(f"  {sent}: {count} ({pct:.1f}%)")
    lines.append("")
    lines.append("[客服绩效概览]")
    for name, stats in sorted(agent_stats.items()):
        rr = stats["resolved"] / stats["total"] * 100 if stats["total"] else 0
        er = stats["empathy_good"] / stats["total"] * 100 if stats["total"] else 0
        lines.append(f"  {name}: 处理{stats['total']}条 | 解决率{rr:.0f}% | 共情评分{er:.0f}%")

    if followups:
        lines.append("")
        lines.append("[需跟进对话]")
        for r in results:
            if r.needs_followup and r.followup_reason:
                lines.append(f"  - {r.conversation_id}: {r.followup_reason}")

    if high_priority:
        lines.append("")
        lines.append("[高优先级对话]")
        for r in results:
            if r.priority == "high":
                lines.append(f"  - {r.conversation_id}: {r.issue_summary}")

    lines.append("")
    lines.append("=" * 60)
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(
        description="客服对话信息提取工具 - 基于 DeepSeek LLM，自动生成周报"
    )
    parser.add_argument("--input", "-i", required=True,
                        help="输入 JSON 文件路径（支持相对路径和绝对路径）")
    parser.add_argument("--output", "-o",
                        default=os.path.join(BASE_DIR, "output", "extracted_results.json"),
                        help="输出 JSON 路径")
    parser.add_argument("--api_key",
                        help="DeepSeek API 密钥（或设置 LLM_API_KEY 环境变量）")
    parser.add_argument("--api_base",
                        help="API 地址（默认 https://api.deepseek.com）")
    parser.add_argument("--model", default="deepseek-chat",
                        help="模型名（默认 deepseek-chat）")
    parser.add_argument("--report", action="store_true",
                        help="同时输出可读的文本周报")

    args = parser.parse_args()

    input_path = resolve_path(args.input)
    if not os.path.exists(input_path):
        print(f"错误：找不到文件 '{args.input}'")
        sys.exit(1)

    print(f"加载对话数据: {input_path}")
    conversations = load_conversations(input_path)
    print(f"  共 {len(conversations)} 条对话")

    print(f"\n开始提取...")
    results = extract_all(
        conversations,
        api_key=args.api_key,
        model=args.model,
        api_base=args.api_base,
    )

    result_dicts = [r.to_dict() for r in results]
    os.makedirs(os.path.dirname(args.output) or ".", exist_ok=True)
    save_json(result_dicts, args.output)
    print(f"\n提取完成! 结果已保存至: {args.output}")

    if args.report:
        report = generate_report(results)
        report_path = args.output.replace(".json", "_report.txt")
        with open(report_path, "w", encoding="utf-8") as f:
            f.write(report)
        print(f"报告已保存至: {report_path}")
        print("\n" + report)

    total = len(results)
    resolved = sum(1 for r in results if r.is_resolved)
    pct = resolved / total * 100 if total else 0
    print(f"\n统计摘要: {total}条 | 已解决 {resolved}/{total} ({pct:.0f}%)")


if __name__ == "__main__":
    main()
