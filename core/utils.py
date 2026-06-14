"""
Shared utilities: conversation loading, text processing.
"""

import json
import re
import os
from typing import Optional
from datetime import datetime


def load_conversations(path: str) -> list[dict]:
    """Load conversations from a JSON file and normalize to standard format."""
    if not os.path.exists(path):
        raise FileNotFoundError(f"File not found: {path}")

    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    if isinstance(data, dict):
        conversations = data.get("conversations", [])
    elif isinstance(data, list):
        conversations = data
    else:
        raise ValueError(f"Unexpected JSON structure in {path}")

    return [normalize_conversation(c) for c in conversations]


def normalize_conversation(conv: dict) -> dict:
    """Normalize a conversation dict to standard format.

    Handles: id/conversation_id, agent/agent_name,
    messages/dialogue/turns, and role values.
    """
    result = {}
    result["conversation_id"] = conv.get("conversation_id") or conv.get("id", "unknown")
    result["channel"] = conv.get("channel", "在线")
    result["agent_name"] = conv.get("agent_name") or conv.get("agent", None)
    result["timestamp"] = conv.get("timestamp") or conv.get("start_time", None)

    messages = conv.get("messages") or conv.get("dialogue") or conv.get("turns") or []
    normalized = []
    for msg in messages:
        role = msg.get("role", "")
        content = msg.get("content", "")
        if role.lower() in ("agent", "cs", "support", "service", "客服"):
            normalized_role = "客服"
        elif role.lower() in ("user", "客户", "customer"):
            normalized_role = "用户"
        else:
            normalized_role = role
        normalized.append({"role": normalized_role, "content": content})

    result["messages"] = normalized
    return result


def save_json(data, path: str):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def is_agent_marker(role: str) -> bool:
    return role.lower() in ("agent", "客服", "cs", "support", "service")


def is_user_marker(role: str) -> bool:
    return role.lower() in ("user", "用户", "customer")


def detect_attachment(content: str) -> bool:
    attachment_patterns = [
        r"\[已发送图片\]", r"\[图片\]", r"\[图片消息\]",
        r"\[附件\]", r"\[文件\]", r"\[image\]", r"\[file\]",
        r"\.(jpg|png|gif|pdf|zip|rar)", r"<image>",
    ]
    for pattern in attachment_patterns:
        if re.search(pattern, content, re.IGNORECASE):
            return True
    return False


def detect_transfer_to_human(messages: list[dict]) -> bool:
    transfer_keywords = [
        "转人工", "转接", "转交", "升级", "转给",
        "人工客服", "转专员", "转专家",
    ]
    for msg in messages:
        if any(kw in msg.get("content", "") for kw in transfer_keywords):
            return True
    return False


def detect_topic_switch(messages: list[dict]) -> bool:
    topics_found = set()
    topic_keywords = {
        "退款": "退款", "退货": "退换货", "换货": "换货",
        "破损": "质量问题", "坏了": "质量问题", "故障": "质量问题",
        "物流": "物流", "快递": "物流", "配送": "物流",
        "登录": "账户", "账号": "账户", "密码": "账户",
        "优惠券": "营销", "积分": "营销",
        "咨询": "咨询", "多少钱": "咨询", "规格": "咨询",
        "投诉": "投诉", "态度": "投诉",
    }
    for msg in messages:
        if is_user_marker(msg.get("role", "")):
            content = msg.get("content", "")
            for keyword, topic in topic_keywords.items():
                if keyword in content:
                    topics_found.add(topic)
    return len(topics_found) >= 3


def detect_missing_info(messages: list[dict]) -> bool:
    ask_patterns = [
        "请.*拍.*照片", "请.*提供.*订单", "订单号.*多少",
        "请.*发.*图片", "麻烦.*提供", "请问.*订单号",
        "能.*提供.*吗", "发.*照片.*看",
    ]
    provide_patterns = [
        r"订单号[是为：:]\s*\w+", r"照片.*已发", r"发了.*图片",
        r"\d{10,}",
    ]
    agent_asked = False
    user_provided = False
    for msg in messages:
        content = msg.get("content", "")
        role = msg.get("role", "")
        if is_agent_marker(role):
            if any(re.search(p, content) for p in ask_patterns):
                agent_asked = True
        elif is_user_marker(role):
            if any(re.search(p, content) for p in provide_patterns):
                user_provided = True
            if detect_attachment(content):
                user_provided = True
    return agent_asked and not user_provided
