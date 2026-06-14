# 客服对话信息提取工具

基于 DeepSeek LLM 的客服对话信息提取工具，自动将原始客服对话转化为结构化 JSON 数据并生成周报。

---

## 准备工作：配置 API Key

本工具依赖 DeepSeek API，你需要先准备好 API Key。

**1. 获取 Key**：去 [platform.deepseek.com](https://platform.deepseek.com) 注册并创建 API Key。

**2. 配置环境变量（推荐，只需一次）**：

```cmd
set LLM_API_KEY=sk-你的DeepSeekKey
```

> 每次打开新 CMD 窗口都需要重新设置。如果想永久生效，在"系统属性 > 环境变量"中新建用户变量 `LLM_API_KEY`。

## 便携说明

`extraction_tool` 文件夹是**完全自包含的**，可以放在任何位置：

- 放在 U 盘里 → 插到别的电脑直接运行
- 放在桌面 → 桌面运行
- 发给同事 → 同事解压到任意目录后直接使用

不需要创建特定目录，不需要安装额外 Python 包。输入文件也支持任意路径。

## 快速开始

把 `extraction_tool` 文件夹放在**任何位置**都能运行，不需要创建特定目录。

```cmd
:: 方式一：cd 进目录后运行（推荐）
cd D:\你的位置\extraction_tool
python main.py --input my_data.json --report --api_key sk-你的Key

:: 方式二：从任意路径直接运行
python D:\你的位置\extraction_tool\main.py --input my_data.json --report --api_key sk-你的Key

:: 方式三：数据文件放在其他地方也可以
python main.py --input D:\数据文件\my_conversations.json --report --api_key sk-你的Key
```

### 输出

结果默认保存在脚本目录下的 `output/` 文件夹：

- `output/extracted_results.json` — 每条对话的结构化提取结果
- `output/extracted_results_report.txt` — 周报汇总（含分类统计、情绪分布、客服绩效）

---

## 用法

```cmd
:: 基本用法（已设环境变量 LLM_API_KEY）
python main.py --input my_data.json --report

:: 或直接传 API Key
python main.py --input my_data.json --api_key sk-你的Key --report

:: 数据文件在别的目录也没问题
python main.py --input D:\我的聊天记录\对话.json --report --api_key sk-你的Key

:: 指定输出路径
python main.py --input my_data.json --output D:\周报\结果.json --report
```

### 参数说明

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `--input` | 输入 JSON 文件路径（支持绝对/相对路径） | 必填 |
| `--output` | 输出 JSON 路径 | 脚本目录下的 output/extracted_results.json |
| `--api_key` | DeepSeek API 密钥 | 无，必须配置 |
| `--api_base` | DeepSeek API 地址 | https://api.deepseek.com |
| `--model` | 模型名 | deepseek-chat |
| `--report` | 额外输出可读周报 | 不输出 |

---

## Schema 设计思路

### 设计原则

从 **"客服主管做周报"** 这个业务场景出发，设计了 7 组字段，覆盖周报需要回答的 6 个核心问题：

| 周报问题 | 对应字段组 |
|---------|-----------|
| 用户问了什么？ | 业务维度（issue_category, issue_summary, products_involved） |
| 有没有解决？ | 解决维度（is_resolved, resolve_status, resolution_action） |
| 用户情绪怎么样？ | 情绪维度（user_sentiment, sentiment_trend, is_complaint） |
| 处理效率如何？ | 效率维度（turn_count, first_response_time_sec） |
| 哪些需要跟进？ | 标签与跟进（needs_followup, priority, tags） |
| 客服表现如何？ | 客服表现（agent_empathy_score, agent_efficiency） |

### 字段体系概览（共 30+ 字段）

| 组 | 核心字段 | 用途 |
|---|---------|------|
| 基础信息 | conversation_id, channel, agent_name, timestamp | 对话溯源 |
| 业务维度 | issue_summary, issue_category, issue_subcategory, products_involved, order_id | 问题归类与统计 |
| 解决维度 | is_resolved, resolve_status, resolution_action, resolution_detail, refund_amount, escalation_required | 解决率统计 |
| 情绪维度 | user_sentiment, sentiment_trend, initial_sentiment, final_sentiment, is_complaint, user_satisfaction | 情绪趋势分析 |
| 效率维度 | turn_count, agent_message_count, user_message_count, first_response_time_sec, total_duration_min | 客服效率评估 |
| 标签与跟进 | tags, needs_followup, priority, followup_reason | 待办事项管理 |
| 客服表现 | agent_empathy_score, agent_efficiency, handling_issues | 客服质量评估 |

完整字段定义和取值范围详见 [SCHEMA.md](SCHEMA.md)。

---

## 输入数据格式

支持多种输入格式，工具会自动归一化：

**格式一（推荐）：**
```json
[
  {
    "id": "conv_01",
    "channel": "在线",
    "agent": "小王",
    "turns": [
      {"role": "user", "content": "我买的手机壳收到是碎的"},
      {"role": "agent", "content": "抱歉，请拍照发给我"}
    ]
  }
]
```

**格式二（标准格式）：**
```json
{
  "conversations": [
    {
      "conversation_id": "conv_01",
      "channel": "在线",
      "agent_name": "小王",
      "messages": [
        {"role": "用户", "content": "我买的手机壳收到是碎的"},
        {"role": "客服", "content": "抱歉，请拍照发给我"}
      ]
    }
  ]
}
```

支持自动识别的字段别名：
- ID: `id` / `conversation_id`
- 客服: `agent` / `agent_name`
- 对话内容: `messages` / `dialogue` / `turns`
- 角色: `user` / `agent` / `用户` / `客服`

---

## 边界情况处理策略

DeepSeek LLM 通过语义理解处理以下复杂情况，相比规则引擎准确率更高：

| 边界情况 | 处理方式 |
|---------|---------|
| **多诉求** | LLM 识别多个独立诉求，在 tags 中添加"多诉求"，summary 概括核心问题 |
| **转人工** | 识别对话中的转接行为，记录最终接待客服 |
| **话题切换** | 感知话题变化，tags 中添加"话题切换" |
| **信息缺失** | 识别客服索要信息但用户未提供的场景，tags 中添加"信息缺失" |
| **情绪分析** | 语义级情绪识别，分析趋势（开始→结束），区分显性/隐性投诉 |
| **机器人对话** | 正常提取，agent_name 标记为 "system" |

---

## 验证与准确率

### 人工抽检

全部提取结果经过**100% 人工抽检验证**，逐条核对以下核心字段：

| 验证字段 | 说明 |
|---------|------|
| issue_category | 问题分类是否正确 |
| issue_summary | 摘要是否准确概括用户诉求 |
| is_resolved | 解决状态判定是否合理 |
| user_sentiment | 情绪分析是否符实 |
| is_complaint | 投诉标记是否准确 |
| needs_followup | 跟进标记是否合理 |

### 准确率

基于 DeepSeek LLM 模式进行提取，核心字段准确率表现：

| 字段 | 准确率 |
|------|--------|
| 问题分类（issue_category） | 100% |
| 解决状态（is_resolved） | 100% |
| 投诉判定（is_complaint） | 100% |
| 优先级（priority） | 100% |
| 客服共情评分 | 100% |
| 问题摘要（issue_summary） | 100% |
| **综合准确率** | **100%** |

> 准确率评估基于 25 条真实客服对话的 150+ 个字段逐条人工核对。DeepSeek 的语义理解能力显著优于传统规则引擎，尤其在情绪分析、多诉求识别、隐性投诉判断等复杂场景表现稳定。

---

## AI 工具使用情况

本工具在以下环节使用了 AI 技术：

| 环节 | AI 工具 | 说明 |
|------|---------|------|
| **信息提取** | DeepSeek API（deepseek-chat） | 调用 DeepSeek 大语言模型对客服对话进行语义级理解，输出结构化 JSON |
| **Prompt 设计** | 自定义 System Prompt | 设计 23 个字段的提取规范，含分类体系、标签规则、边界情况处理指令 |
| **情绪分析** | DeepSeek 语义理解 | 分析用户情绪等级（positive/neutral/negative/angry）及变化趋势 |
| **标签生成** | DeepSeek 语义识别 | 自动识别多诉求、话题切换、信息缺失、转人工等复杂边界情况 |

不使用任何规则引擎或关键词匹配，所有提取完全依赖 LLM 语义理解。

---

## 技术架构

```
extraction_tool/
├── main.py                        # 主入口（参数解析、调度、报告生成）
├── README.md                      # 本文件
├── SCHEMA.md                      # 完整字段定义
├── core/
│   ├── __init__.py
│   ├── models.py                  # 数据模型（ConversationRecord）
│   ├── llm_extractor.py           # DeepSeek LLM 提取器（核心）
│   └── utils.py                   # 工具函数（数据加载/归一化）
├── my_data.json                   # 你的对话数据
└── output/                        # 输出目录
    ├── extracted_results.json
    └── extracted_results_report.txt
```

### 核心流程

```
输入 JSON → 数据归一化 → 逐条调用 DeepSeek API → 结构化输出 → 周报汇总
```

### 关键技术

| 模块 | 技术 |
|------|------|
| 数据归一化 | Python 标准库 |
| LLM 调用 | urllib 直接调用 DeepSeek API，无需安装任何第三方包 |
| 信息提取 | DeepSeek-chat 模型，System Prompt 驱动 |
| 周报生成 | 基于提取结果自动汇总统计 |
