"""
数据模型定义 — 提取 Schema 的完整字段体系。
"""

from dataclasses import dataclass, field, asdict
from typing import Optional


@dataclass
class ConversationRecord:
    """一条对话的提取结果，对应 SCHEMA.md 中的完整字段体系。"""

    # ── 基础信息 ──
    conversation_id: str
    channel: str                      # "在线" | "电话" | "邮件" | "微信" | "App内" | "其他"
    agent_name: Optional[str] = None  # 客服姓名，机器人对话为 "system"
    timestamp: Optional[str] = None   # ISO 8601

    # ── 业务维度 ──
    issue_summary: str = ""
    issue_category: str = "其他"
    issue_subcategory: Optional[str] = None
    products_involved: list[str] = field(default_factory=list)
    order_id: Optional[str] = None

    # ── 解决维度 ──
    is_resolved: bool = False
    resolve_status: str = "未解决"     # "已解决" | "处理中" | "升级中" | "未解决"
    resolution_detail: Optional[str] = None
    resolution_action: Optional[str] = None  # "退款" | "换货" | "补发" | "补偿优惠券" | "维修" | "退货退款" | "解释说明" | "升级处理" | "无处理"
    refund_amount: Optional[float] = None
    escalation_required: bool = False
    escalation_to: Optional[str] = None
    is_escalated: bool = False

    # ── 情绪维度 ──
    user_sentiment: str = "neutral"    # "positive" | "neutral" | "negative" | "angry"
    sentiment_trend: Optional[str] = None   # "improved" | "worsened" | "stable_positive" | "stable_neutral" | "stable_negative" | "fluctuated"
    initial_sentiment: Optional[str] = None
    final_sentiment: Optional[str] = None
    is_complaint: bool = False
    user_satisfaction: str = "unknown"

    # ── 效率维度 ──
    turn_count: int = 0
    agent_message_count: int = 0
    user_message_count: int = 0
    first_response_time_sec: Optional[int] = None
    total_duration_min: Optional[int] = None

    # ── 标签与跟进 ──
    tags: list[str] = field(default_factory=list)
    needs_followup: bool = False
    priority: str = "low"              # "high" | "medium" | "low"
    followup_reason: Optional[str] = None

    # ── 客服表现 ──
    agent_empathy_score: str = "unknown"   # "good" | "adequate" | "poor" | "unknown"
    agent_efficiency: str = "unknown"      # "quick" | "moderate" | "slow" | "unknown"
    handling_issues: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return asdict(self)


# ── 分类体系常量 ──

ISSUE_CATEGORIES = {
    "商品问题": ["破损", "错发/漏发", "质量缺陷", "与描述不符"],
    "物流配送": ["配送延迟", "配送异常", "配送咨询"],
    "退换货": ["退货申请", "换货申请", "退款咨询", "退款纠纷"],
    "账户问题": ["登录问题", "信息修改", "优惠券/积分"],
    "产品咨询": ["售前咨询", "使用指导"],
    "投诉": ["服务态度", "售后不满"],
    "其他": ["其他"],
}

CHANNELS = ["在线", "电话", "邮件", "微信", "App内", "其他"]

SENTIMENT_VALUES = ["positive", "neutral", "negative", "angry"]

SENTIMENT_TREND_VALUES = [
    "improved", "worsened",
    "stable_positive", "stable_neutral", "stable_negative",
    "fluctuated",
]

RESOLVE_STATUS_VALUES = ["已解决", "处理中", "升级中", "未解决"]

RESOLUTION_ACTIONS = [
    "退款", "换货", "补发", "补偿优惠券",
    "维修", "退货退款", "解释说明", "升级处理", "无处理",
]

PRIORITY_VALUES = ["high", "medium", "low"]

AGENT_EMPATHY_VALUES = ["good", "adequate", "poor", "unknown"]
AGENT_EFFICIENCY_VALUES = ["quick", "moderate", "slow", "unknown"]

TAG_VALUES = [
    "需要跟进", "高优先级", "投诉", "情绪激化",
    "转人工", "多诉求", "话题切换", "有附件",
    "信息缺失", "退款相关", "承诺跟进",
]
