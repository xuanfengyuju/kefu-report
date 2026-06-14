# 客服对话信息提取 Schema

> 设计目标：为客服主管周报提供全面的对话分析数据
> 覆盖维度：业务分析 | 解决分析 | 情绪分析 | 效率分析 | 客服绩效

---

## 完整字段体系

### 一、基础信息

| 字段 | 类型 | 必填 | 定义 | 取值范围 |
|------|------|------|------|----------|
| `conversation_id` | string | 是 | 对话唯一标识 | 全局唯一 ID |
| `channel` | string | 是 | 对话渠道 | `"在线"`, `"电话"`, `"邮件"`, `"微信"`, `"App内"`, `"其他"` |
| `agent_name` | string | 否 | 接待客服姓名 | 客服真实姓名，转人工后为最终接待客服；若为机器人，值为 `"system"` |
| `timestamp` | string | 是 | 对话开始时间 | ISO 8601 格式，如 `"2026-06-01T09:30:00+08:00"` |

### 二、业务维度（"用户问了什么"）

| 字段 | 类型 | 必填 | 定义 | 取值范围 |
|------|------|------|------|----------|
| `issue_summary` | string | 是 | 用户核心问题的一句话摘要 | 简洁的主动句，如"收到的商品破损要求退款" |
| `issue_category` | string | 是 | 问题一级分类 | 见下方"分类体系" |
| `issue_subcategory` | string | 否 | 问题二级分类 | 见下方"分类体系" |
| `products_involved` | array[string] | 否 | 涉及的商品/服务名称 | 如 `["iPhone 15 手机壳", "钢化膜"]` |
| `order_id` | string | 否 | 关联订单号 | 文本，如包含则提取 |

#### 分类体系

| 一级分类 | 二级分类 | 典型场景 |
|---------|---------|---------|
| `商品问题` | `破损` | 收到商品破损、变形 |
| `商品问题` | `错发/漏发` | 发错商品、少发配件 |
| `商品问题` | `质量缺陷` | 功能故障、外观瑕疵、使用异常 |
| `商品问题` | `与描述不符` | 颜色/尺寸/功能与页面不一致 |
| `物流配送` | `配送延迟` | 超时未到、物流信息不更新 |
| `物流配送` | `配送异常` | 丢件、送错地址、无人签收 |
| `物流配送` | `配送咨询` | 查询物流进度、修改地址 |
| `退换货` | `退货申请` | 要求退货 |
| `退换货` | `换货申请` | 要求换货 |
| `退换货` | `退款咨询` | 查询退款进度 |
| `退换货` | `退款纠纷` | 对退款金额/方式不满 |
| `账户问题` | `登录问题` | 无法登录、账号异常 |
| `账户问题` | `信息修改` | 修改手机号/地址等 |
| `账户问题` | `优惠券/积分` | 优惠券使用、积分查询 |
| `产品咨询` | `售前咨询` | 购买前咨询规格/价格 |
| `产品咨询` | `使用指导` | 如何使用、安装、设置 |
| `投诉` | `服务态度` | 投诉客服态度 |
| `投诉` | `售后不满` | 对售后处理不满 |
| `其他` | `其他` | 无法归类的诉求 |

### 三、解决维度（"有没有解决"）

| 字段 | 类型 | 必填 | 定义 | 取值范围 |
|------|------|------|------|----------|
| `is_resolved` | boolean | 是 | 对话结束时问题是否已解决 | `true`, `false` |
| `resolve_status` | string | 是 | 解决状态细分 | `"已解决"`: 当场解决<br>`"处理中"`: 已给出方案等待执行<br>`"升级中"`: 需转交其他部门<br>`"未解决"`: 用户对方案不满或客服无法处理 |
| `resolution_detail` | string | 否 | 最终处理方式描述 | 如"退款 99 元，商品无需寄回" |
| `resolution_action` | string | 否 | 处理动作类型 | `"退款"`, `"换货"`, `"补发"`, `"补偿优惠券"`, `"维修"`, `"退货退款"`, `"解释说明"`, `"升级处理"`, `"无处理"` |
| `refund_amount` | number | 否 | 退款金额（元） | `null` 或正数，无退款则为 `null` |
| `escalation_required` | boolean | 否 | 是否需要升级处理 | `true` 表示需要转交主管/其他部门 |
| `escalation_to` | string | 否 | 升级对象 | 如 `"技术部门"`, `"仓库"`, `"主管"` |
| `is_escalated` | boolean | 否 | 是否已执行升级 | `true`, `false` |

### 四、情绪维度（"用户情绪怎么样"）

| 字段 | 类型 | 必填 | 定义 | 取值范围 |
|------|------|------|------|----------|
| `user_sentiment` | string | 是 | 用户整体情绪 | `"positive"` 积极<br>`"neutral"` 中性<br>`"negative"` 负面<br>`"angry"` 愤怒 |
| `sentiment_trend` | string | 否 | 情绪变化趋势（从开始到结束） | `"improved"` 好转<br>`"worsened"` 恶化<br>`"stable_positive"` 持续积极<br>`"stable_neutral"` 持续中性<br>`"stable_negative"` 持续负面<br>`"fluctuated"` 波动 |
| `initial_sentiment` | string | 否 | 对话开始时的情绪 | `"positive"`, `"neutral"`, `"negative"`, `"angry"` |
| `final_sentiment` | string | 否 | 对话结束时的情绪 | `"positive"`, `"neutral"`, `"negative"`, `"angry"` |
| `is_complaint` | boolean | 是 | 是否属于投诉（含隐性投诉） | `true`, `false` |
| `user_satisfaction` | string | 否 | 用户满意度（基于语气判断） | `"satisfied"`, `"neutral"`, `"dissatisfied"`, `"unknown"` |

### 五、效率维度

| 字段 | 类型 | 必填 | 定义 | 取值范围 |
|------|------|------|------|----------|
| `turn_count` | number | 是 | 对话总轮次（用户和客服各发一次为一轮） | 正整数 |
| `agent_message_count` | number | 否 | 客服发送消息数 | 正整数 |
| `user_message_count` | number | 否 | 用户发送消息数 | 正整数 |
| `first_response_time_sec` | number | 否 | 首次响应时长（秒），用户首条消息到客服首条回复 | 非负整数，含附件场景需考虑用户发图时间 |
| `total_duration_min` | number | 否 | 对话总时长（分钟） | 非负整数，从首条到最后一条 |

### 六、标签与跟进

| 字段 | 类型 | 必填 | 定义 | 取值范围 |
|------|------|------|------|----------|
| `tags` | array[string] | 否 | 自动标签列表 | 见下方"标签体系" |
| `needs_followup` | boolean | 是 | 是否需要人工跟进 | `true`: 对话结束时问题未闭环或承诺了后续<br>`false`: 对话已闭环 |
| `priority` | string | 否 | 优先级 | `"high"`: 投诉/愤怒/退款纠纷/需紧急处理<br>`"medium"`: 未解决但无情绪激化<br>`"low"`: 已解决或简单咨询 |
| `followup_reason` | string | 否 | 需跟进的具体原因 | 如"承诺48小时内补发，需确认发货" |

#### 标签体系

| 标签 | 触发条件 |
|------|---------|
| `"需要跟进"` | `needs_followup = true` |
| `"高优先级"` | `priority = "high"` |
| `"投诉"` | `is_complaint = true` |
| `"情绪激化"` | `user_sentiment = "angry"` |
| `"转人工"` | 对话中发生了从机器人到人工的转移 |
| `"多诉求"` | 用户在同一对话中提出多个独立问题 |
| `"话题切换"` | 对话过程中话题发生了明显变化 |
| `"有附件"` | 对话中包含图片/文件等附件 |
| `"信息缺失"` | 用户未提供必要信息（如订单号、照片等） |
| `"退款相关"` | 涉及退款处理 |
| `"承诺跟进"` | 客服承诺了后续动作 |

### 七、客服表现

| 字段 | 类型 | 必填 | 定义 | 取值范围 |
|------|------|------|------|----------|
| `agent_empathy_score` | string | 否 | 客服共情/安抚表现 | `"good"`: 主动道歉+安抚<br>`"adequate"`: 有礼貌但缺乏安抚<br>`"poor"`: 态度生硬或无共情<br>`"unknown"`: 无法判断 |
| `agent_efficiency` | string | 否 | 客服处理效率 | `"quick"`: 快速定位并解决<br>`"moderate"`: 正常处理节奏<br>`"slow"`: 回复间隔过长需催促<br>`"unknown"`: 无法判断 |
| `handling_issues` | array[string] | 否 | 处理中的问题点 | 如 `["没有主动道歉", "多次要求重复信息"]` |

---

## 示例输出

```json
{
  "conversation_id": "conv_20260601_001",
  "channel": "在线",
  "agent_name": "小王",
  "timestamp": "2026-06-01T09:30:00+08:00",

  "issue_summary": "收到手机壳破损，要求退款",
  "issue_category": "商品问题",
  "issue_subcategory": "破损",
  "products_involved": ["手机壳"],
  "order_id": "ORD20260501001",

  "is_resolved": true,
  "resolve_status": "已解决",
  "resolution_detail": "退款99元，运费商家承担，商品无需寄回",
  "resolution_action": "退款",
  "refund_amount": 99,
  "escalation_required": false,
  "escalation_to": null,
  "is_escalated": false,

  "user_sentiment": "neutral",
  "sentiment_trend": "improved",
  "initial_sentiment": "negative",
  "final_sentiment": "positive",
  "is_complaint": false,
  "user_satisfaction": "satisfied",

  "turn_count": 5,
  "agent_message_count": 3,
  "user_message_count": 2,
  "first_response_time_sec": 120,
  "total_duration_min": 15,

  "tags": ["退款相关"],
  "needs_followup": false,
  "priority": "low",
  "followup_reason": null,

  "agent_empathy_score": "good",
  "agent_efficiency": "quick",
  "handling_issues": []
}
```
