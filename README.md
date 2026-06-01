[English](./README_EN.md)

# DeepAgents 会议安排助手示例

教学项目，展示 DeepAgents 的核心能力——**自动任务规划（write_todos）** 与 **工具自动编排**。

## 场景

用户一句话触发完整的多步任务：

> 安排下周一下午2点与设计团队会面，并发送邮件提醒他们审查设计稿。

Agent 自动拆解为：查联系人 → 查日历 → 创建会议 → 发邮件，自主推进并完成。

## 项目结构

```
deepagents-test/
├── .env                          # API密钥 & Langfuse 配置
├── meeting_agent.py              # 主程序（简化提示词 + 详细日志 + Langfuse）
├── pyproject.toml                # uv 项目配置
└── README.md
```

## 运行方式

```bash
uv run python meeting_agent.py
```

配置在 `.env` 中：

```
DEEPSEEK_API_KEY=你的密钥
DEEPSEEK_BASE_URL=https://api.deepseek.com
DEEPSEEK_MODEL=deepseek-chat

LANGFUSE_SECRET_KEY=...
LANGFUSE_PUBLIC_KEY=...
LANGFUSE_BASE_URL=...
```

## DeepAgents 核心概念

### 1. 自动任务规划（write_todos）

Agent 收到任务后，先用 `write_todos` 将任务分解为多个子任务，每个子任务有 `pending → in_progress → completed` 三种状态流转：

```
第1次调用（初始）    第2次调用（推进）    第3次调用（收尾）    第4次调用（完成）
🔄 查联系人           ✅ 查联系人           ✅ 查联系人           ✅ 查联系人
⏳ 查日历            ✅ 查日历              ✅ 查日历              ✅ 查日历
⏳ 创建会议           🔄 创建会议            ✅ 创建会议            ✅ 创建会议
⏳ 发邮件            ⏳ 发邮件              🔄 发邮件              ✅ 发邮件
```

### 2. 工具定义

四个 `@tool` 装饰器标注的函数，每个工具只描述"做什么"：

- **get_contact**: 查询联系人
- **check_calendar**: 检查日历空闲时间
- **create_meeting**: 创建会议
- **send_email**: 发送邮件

### 3. 提示词设计教训

| 方案 | write_todos 行为 |
|------|-----------------|
| 详细步骤（6步写死） | 按部就班，思路被框死 |
| 极简（只列工具） | 跳过规划，直接执行 ❌ |
| 简化 + 指令引导 | 自主规划，效果最佳 ✅ |

结论：**给方向，不给路线。** 提示词要明确要求"先规划后执行"，但具体步骤让 write_todos 自己决定。

### 4. 可观测性（Langfuse）

通过回调接入 Langfuse，每次 Agent 运行生成完整 trace，记录模型调用、工具输入/输出、执行耗时。

## 依赖

- deepagents
- langchain-openai
- python-dotenv
- langfuse
