"""
DeepAgents示例：会议安排助手
安排下周一下午2点与设计团队会面，并发送邮件提醒他们审查设计稿

这个示例展示了DeepAgents的自动规划能力：
1. 当收到任务时，Agent会先使用write_todos工具规划任务
2. 然后逐步执行每个子任务
3. 使用内置的工具（get_contact, check_calendar, create_meeting, send_email）
"""

import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.tools import tool
from deepagents import create_deep_agent
from langfuse.langchain import CallbackHandler

load_dotenv()


# ============================================================
# 第一部分：定义工具
# ============================================================

@tool
def get_contact(name: str) -> str:
    """根据姓名查询联系人信息

    参数:
        name: 联系人姓名（支持"设计团队"、"张三"等）

    返回:
        联系人信息，包含邮箱
    """
    contacts = {
        "设计团队": "design-team@company.com",
        "张三": "zhangsan@company.com",
        "李四": "lisi@company.com",
    }
    if name in contacts:
        return f"联系人: {name}, 邮箱: {contacts[name]}"
    return f"未找到联系人: {name}"


@tool
def check_calendar(date: str, time: str) -> str:
    """检查指定日期和时间是否空闲

    参数:
        date: 日期，格式为YYYY-MM-DD
        time: 时间，格式为HH:MM

    返回:
        时间是否可用
    """
    occupied_slots = {
        "2026-06-08": ["09:00", "10:00", "15:00"],  # 下周一被占用的时间
    }
    if date in occupied_slots and time in occupied_slots[date]:
        return f"时间 {date} {time} 已被占用，建议选择其他时间"
    return f"时间 {date} {time} 可用"


@tool
def create_meeting(title: str, date: str, time: str, attendees: str) -> str:
    """创建会议

    参数:
        title: 会议标题
        date: 日期，格式为YYYY-MM-DD
        time: 时间，格式为HH:MM
        attendees: 参会人列表

    返回:
        创建结果，包含会议ID
    """
    meeting_id = f"meeting_{date.replace('-', '')}_{time.replace(':', '')}"
    return f"会议创建成功!\n会议ID: {meeting_id}\n标题: {title}\n时间: {date} {time}\n参会人: {attendees}"


@tool
def send_email(to: str, subject: str, body: str) -> str:
    """发送邮件

    参数:
        to: 收件人邮箱
        subject: 邮件主题
        body: 邮件内容

    返回:
        发送结果
    """
    return f"邮件发送成功!\n收件人: {to}\n主题: {subject}\n内容: {body}"


# ============================================================
# 第二部分：创建DeepAgent
# ============================================================

# 初始化模型 - 支持任何兼容OpenAI API的模型
# 如: DeepSeek, OpenAI, Anthropic (通过兼容接口), 本地模型等
def create_model():
    """创建聊天模型实例"""
    api_key = os.getenv("DEEPSEEK_API_KEY")
    base_url = os.getenv("DEEPSEEK_BASE_URL")
    model_name = os.getenv("DEEPSEEK_MODEL")

    if not api_key or api_key == "your-api-key-here":
        raise ValueError("请在.env文件中配置有效的DEEPSEEK_API_KEY")

    if not model_name:
        model_name = "deepseek-chat"

    return ChatOpenAI(
        model=model_name,
        api_key=api_key,
        base_url=base_url,
        temperature=0,
        extra_body={
            "thinking": {"type": "disabled"}
        }
    )


def create_meeting_agent():
    """创建会议安排助手Agent"""
    model = create_model()

    system_prompt = """你是一个能力出众的个人助手。

当前日期: 2026年6月1日

可用工具:
- get_contact: 查询联系人
- check_calendar: 检查日历
- create_meeting: 创建会议
- send_email: 发送邮件

重要: 你必须使用 write_todos 工具来规划任务!
1. 首先调用 write_todos 创建任务列表，状态设为 pending
2. 然后逐个执行任务，每次执行前更新状态为 in_progress，完成后设为 completed
3. 不要直接执行工具，必须先规划!"""

    agent = create_deep_agent(
        model=model,
        tools=[get_contact, check_calendar, create_meeting, send_email],
        system_prompt=system_prompt,
    )

    return agent


# ============================================================
# 第三部分：运行测试
# ============================================================

def run_test():
    """运行测试，展示DeepAgents的自动规划能力"""
    print("=" * 60)
    print("DeepAgents 示例：会议安排助手")
    print("=" * 60)
    print()
    print("任务: 安排下周一下午2点与设计团队会面，")
    print("      并发送邮件提醒他们审查设计稿")
    print()
    print("=" * 60)
    print()

    agent = create_meeting_agent()

    user_request = "安排下周一下午2点与设计团队会面，并发送邮件提醒他们审查设计稿"

    print("正在启动Agent... (这可能需要一些时间)")
    print()

    langfuse_handler = CallbackHandler()

    result = agent.invoke(
        {"messages": [{"role": "user", "content": user_request}]},
        config={"callbacks": [langfuse_handler]},
    )

    print("=" * 60)
    print("中间过程 - write_todos 任务规划详细记录:")
    print("=" * 60)

    import json
    todos_count = 0
    all_todos = []

    for idx, msg in enumerate(result["messages"]):
        msg_type = type(msg).__name__

        msg_dict = {}
        if hasattr(msg, "model_dump"):
            msg_dict = msg.model_dump()
        elif hasattr(msg, "dict"):
            msg_dict = msg.dict()
        elif hasattr(msg, "__dict__"):
            msg_dict = msg.__dict__

        if "tool_calls" in msg_dict and msg_dict["tool_calls"]:
            for tc in msg_dict["tool_calls"]:
                name = tc.get("name", "") if isinstance(tc, dict) else ""
                args = tc.get("args", {}) if isinstance(tc, dict) else {}

                if name == "write_todos":
                    todos_count += 1
                    print(f"\n{'='*50}")
                    print(f"[第 {todos_count} 次规划调用]")
                    print(f"{'='*50}")

                    todos = []
                    if isinstance(args, dict):
                        todos = args.get("todos", [])
                        if not todos and "todo" in args:
                            todo = args.get("todo")
                            if isinstance(todo, str):
                                try:
                                    todos = json.loads(todo)
                                except:
                                    todos = [{"content": todo, "status": "pending"}]
                            elif isinstance(todo, list):
                                todos = todo
                    elif isinstance(args, str):
                        try:
                            parsed = json.loads(args)
                            todos = parsed.get("todos", [])
                        except:
                            pass

                    all_todos.append(todos)

                    if todos:
                        print("\n任务列表及状态:")
                        print("-" * 40)
                        for i, t in enumerate(todos, 1):
                            content = t.get("content", "未知任务") if isinstance(t, dict) else str(t)
                            status = t.get("status", "unknown") if isinstance(t, dict) else "pending"
                            status_icon = {
                                "pending": "⏳",
                                "in_progress": "🔄",
                                "completed": "✅"
                            }.get(status, "❓")
                            print(f"  {i}. {status_icon} {content}")
                            print(f"     状态: {status}")
                    else:
                        print("  (空任务列表)")

        if "tool_results" in msg_dict and msg_dict["tool_results"]:
            for tr in msg_dict["tool_results"]:
                tool_name = tr.get("tool", "") if isinstance(tr, dict) else ""
                if tool_name == "write_todos":
                    content = tr.get("content", "") if isinstance(tr, dict) else ""
                    if content:
                        print(f"\n  ↳ 返回: {content[:200]}")

    print()
    print("=" * 60)
    print("任务状态变化汇总:")
    print("=" * 60)

    if all_todos:
        final_todos = all_todos[-1]
        print("\n最终任务状态:")
        for i, t in enumerate(final_todos, 1):
            content = t.get("content", "未知任务")
            status = t.get("status", "unknown")
            status_text = {
                "pending": "待执行",
                "in_progress": "执行中",
                "completed": "已完成"
            }.get(status, status)
            status_icon = {
                "pending": "⏳",
                "in_progress": "🔄",
                "completed": "✅"
            }.get(status, "❓")
            print(f"  {status_icon} {i}. {content}")
            print(f"     → {status_text}")

    print()
    print("=" * 60)
    print("工具调用详细记录:")
    print("=" * 60)

    tool_call_count = 0
    for msg in result["messages"]:
        if hasattr(msg, "tool_calls") and msg.tool_calls:
            for tc in msg.tool_calls:
                name = tc.get("name", "")
                args = tc.get("args", {})
                if name not in ["write_todos"]:
                    tool_call_count += 1
                    print(f"\n[{tool_call_count}] 调用工具: {name}")
                    print(f"    输入参数: {args}")

        if hasattr(msg, "tool_results") and msg.tool_results:
            for tr in msg.tool_results:
                name = tr.get("tool", "")
                content = tr.get("content", "")
                if name not in ["write_todos"]:
                    print(f"    输出结果: {content[:200]}")

    print()
    print("=" * 60)
    print("最终回复:")
    print("=" * 60)
    print(result["messages"][-1].content)

    print()
    print("=" * 60)
    print("测试完成！")
    print("=" * 60)


if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding='utf-8')
    try:
        run_test()
    except ValueError as e:
        print(f"配置错误: {e}")
        print("请在.env文件中配置有效的API密钥")
    except Exception as e:
        print(f"运行错误: {e}")