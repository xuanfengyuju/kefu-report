"""
LLM extractor — 调用 DeepSeek API 进行语义级信息提取。
纯 Python 标准库实现，无需额外安装依赖。
"""

import json
import re
import os
import urllib.request
import urllib.error
from typing import Optional

from .models import ConversationRecord

# ── 默认配置 ──
DEFAULT_API_BASE = "https://api.deepseek.com"
DEFAULT_MODEL = "deepseek-chat"

SYSTEM_PROMPT = """你是一个客服对话信息提取专家。请从客服对话中提取结构化信息。

输出必须是严格的 JSON 格式（不要 markdown 代码块），包含以下字段：

1. issue_summary: string — 用户核心问题的一句话总结
2. issue_category: string — 问题分类：商品问题 | 物流配送 | 退换货 | 账户问题 | 产品咨询 | 投诉 | 其他
3. issue_subcategory: string — 二级分类：破损 | 错发/漏发 | 质量缺陷 | 与描述不符 | 配送延迟 | 配送异常 | 配送咨询 | 退货申请 | 换货申请 | 退款咨询 | 退款纠纷 | 登录问题 | 信息修改 | 优惠券/积分 | 售前咨询 | 使用指导 | 服务态度 | 售后不满 | 其他
4. is_resolved: boolean — 对话结束时问题是否已解决
5. resolve_status: string — 已解决 | 处理中 | 升级中 | 未解决
6. resolution_action: string — 退款 | 换货 | 补发 | 补偿优惠券 | 维修 | 退货退款 | 解释说明 | 升级处理 | 无处理
7. resolution_detail: string — 处理方式详细描述
8. user_sentiment: string — positive | neutral | negative | angry
9. sentiment_trend: string — improved | worsened | stable_positive | stable_neutral | stable_negative | fluctuated
10. initial_sentiment: string — 对话开始时用户情绪
11. final_sentiment: string — 对话结束时用户情绪
12. is_complaint: boolean
13. user_satisfaction: string — satisfied | neutral | dissatisfied | unknown
14. needs_followup: boolean
15. priority: string — high | medium | low
16. followup_reason: string | null
17. tags: array[string]
18. products_involved: array[string]
19. order_id: string | null
20. refund_amount: number | null
21. agent_empathy_score: string — good | adequate | poor | unknown
22. agent_efficiency: string — quick | moderate | slow | unknown
23. handling_issues: array[string]

提取规则：
- 多诉求则 tags 加"多诉求"
- 话题切换则 tags 加"话题切换"
- 信息缺失则 tags 加"信息缺失"
- 有附件则 tags 加"有附件"
- 转人工则 tags 加"转人工"
- 承诺后续动作则 tags 加"承诺跟进"
- 涉及退款则 tags 加"退款相关"
- 情绪负面则 tags 加"情绪激化"
- 用户说的"谢谢/好的/可以"标记为"已解决"

只输出 JSON，不要其它文字。"""


def extract_single(
    conv: dict,
    api_key: Optional[str] = None,
    model: str = DEFAULT_MODEL,
    api_base: Optional[str] = None,
) -> "ConversationRecord":
    """调用 DeepSeek API 提取结构化信息。

    参数:
        conv: 标准化后的对话字典
        api_key: DeepSeek API 密钥（可通过 LLM_API_KEY 环境变量设置）
        model: 模型名（默认 deepseek-chat）
        api_base: API 地址（默认 https://api.deepseek.com）
    """
    api_key = api_key or os.environ.get("LLM_API_KEY")
    if not api_key:
        raise ValueError(
            "API key 未配置。请通过环境变量设置：\n"
            "  set LLM_API_KEY=sk-你的Key\n"
            "或通过命令行参数传入：\n"
            "  python main.py --input my_data.json --api_key sk-你的Key"
        )

    base_url = (api_base or os.environ.get("LLM_API_BASE") or DEFAULT_API_BASE).rstrip("/")

    messages = conv.get("messages") or conv.get("dialogue") or conv.get("turns") or []
    conv_id = conv.get("conversation_id", conv.get("id", "unknown"))

    dialogue_text = "客服对话:\n"
    for m in messages:
        role_label = "客服" if m.get("role", "").lower() in ("agent", "cs", "客服") else "用户"
        dialogue_text += f"{role_label}: {m.get('content', '')}\n"

    user_prompt = f"对话ID: {conv_id}\n\n{dialogue_text}\n\n请提取JSON："

    payload = json.dumps({
        "model": model,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        "temperature": 0.1,
        "max_tokens": 2000,
    }).encode()

    req = urllib.request.Request(
        f"{base_url}/chat/completions",
        data=payload,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
    )

    try:
        resp = urllib.request.urlopen(req, timeout=120)
    except urllib.error.HTTPError as e:
        body = e.read().decode()
        raise RuntimeError(f"API HTTP {e.code}: {body}") from e
    except urllib.error.URLError as e:
        raise RuntimeError(f"API connection failed: {e.reason}") from e

    result = json.loads(resp.read().decode())
    result_text = result["choices"][0]["message"]["content"]

    # Strip markdown fences
    result_text = re.sub(r"```json\s*", "", result_text)
    result_text = re.sub(r"```\s*", "", result_text)
    result_text = result_text.strip()

    data = json.loads(result_text)

    record = ConversationRecord(
        conversation_id=conv_id,
        channel=conv.get("channel", "在线"),
        agent_name=conv.get("agent_name", conv.get("agent", None)),
        timestamp=conv.get("timestamp", conv.get("start_time", None)),
    )

    for key, value in data.items():
        if hasattr(record, key):
            setattr(record, key, value)

    return record
