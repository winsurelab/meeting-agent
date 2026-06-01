# DeepAgents Meeting Scheduling Assistant

A hands-on tutorial showcasing DeepAgents' core capabilities — **auto task planning (write_todos)** and **automatic tool orchestration**.

## Scenario

A single user prompt triggers a complete multi-step task:

> Schedule a meeting with the design team next Monday at 2 PM, and send them an email reminder to review the design draft.

The Agent automatically breaks it down into: look up contact → check calendar → create meeting → send email, then executes each step autonomously.

## Project Structure

```
deepagents-test/
├── .env                          # API keys & Langfuse config
├── meeting_agent.py              # Main script (simplified prompt + detailed logging + Langfuse)
├── pyproject.toml                # uv project config
├── README.md                     # Chinese documentation
└── README_EN.md                  # English documentation
```

## How to Run

```bash
uv run python meeting_agent.py
```

Configuration goes in `.env`:

```
DEEPSEEK_API_KEY=your-api-key
DEEPSEEK_BASE_URL=https://api.deepseek.com
DEEPSEEK_MODEL=deepseek-chat

LANGFUSE_SECRET_KEY=...
LANGFUSE_PUBLIC_KEY=...
LANGFUSE_BASE_URL=...
```

## Core Concepts

### 1. Auto Task Planning (write_todos)

When the Agent receives a complex task, it uses `write_todos` to decompose it into subtasks, each flowing through `pending → in_progress → completed`:

```
1st call (init)     2nd call (progress)   3rd call (wrapping)    4th call (done)
🔄 Look up contact   ✅ Look up contact    ✅ Look up contact     ✅ Look up contact
⏳ Check calendar    ✅ Check calendar     ✅ Check calendar      ✅ Check calendar
⏳ Create meeting    🔄 Create meeting     ✅ Create meeting      ✅ Create meeting
⏳ Send email        ⏳ Send email         🔄 Send email          ✅ Send email
```

### 2. Tool Definition

Four functions decorated with `@tool`, each describing **what** it does, not how:

- **get_contact**: Look up contact information
- **check_calendar**: Check calendar availability
- **create_meeting**: Create a meeting
- **send_email**: Send an email

### 3. Prompt Design Lessons

| Approach | write_todos Behavior |
|----------|---------------------|
| Detailed steps (hardcoded) | Rigid, follows script blindly |
| Minimal (tools only) | Skips planning, executes directly ❌ |
| Simplified + instruction | Plans autonomously, best result ✅ |

**Lesson**: Give direction, not a route. The prompt should clearly ask the Agent to "plan first, execute later", but let write_todos decide the specific steps.

### 4. Observability (Langfuse)

Langfuse is integrated via callbacks. Each Agent run generates a complete trace with model inputs/outputs, tool calls, and execution times.

## Dependencies

- deepagents
- langchain-openai
- python-dotenv
- langfuse
