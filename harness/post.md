![Stop writing agent loops. Learn the harness.](IMG/cover.png)

Every AI agent I built in 2025 started the same way: a 40-line loop that called the model, ran a tool, and fed the result back. Every one of them then grew to thousands of lines. Not because the *AI* got harder, but because of everything around it: step limits, budgets, broken tool calls, context overflow, sessions, approvals, tracing.

In 2026 that "everything around it" became a product category: the **agent harness**. AWS, Anthropic, LangChain and Microsoft now each ship one, and they look strikingly alike. This post explains:

- what a harness is, and what it does that your loop doesn't;
- the hard problem underneath it all, context management;
- the five harnesses worth knowing, with real code for each;
- how to choose one, or decide you don't need one;
- what your job becomes when you stop writing loops.

> This is a companion to my [2026 AI Engineer Field Guide](https://dev.to/sridhar_s_dfc5fa7b6b295f9/the-2026-ai-engineer-field-guide-rag-agents-langgraph-strands-mcp-agentcore-foundry-5522). Everything here was checked against each vendor's official docs in December 2026. Harnesses change fast, so pin your versions.

---

## Model + harness = agent

![Model + harness = agent](IMG/anatomy.png)

A model on its own only turns text into more text. To *do* things, something has to sit around it and handle the rest:

1. **Run the loop:** call the model, execute the tools it asks for, send the results back, repeat until done.
2. **Provide tools:** files, shell, web search, code execution, MCP servers and your own functions.
3. **Manage the context window**, so a 200-step task doesn't overflow or forget its goal.
4. **Remember:** resume a conversation (sessions) and carry facts between conversations (memory).
5. **Plan:** keep a todo list, split work across subagents.
6. **Ask permission** before risky actions, and let you hook into every tool call.
7. **Record everything** as traces.

That surrounding system is the **harness**. People often talk about agents as if the model *is* the agent. In practice, two products built on the same model can behave completely differently, because their harnesses differ. Claude Code is a good example: much of what makes it good at coding lives in its harness, and Anthropic packaged that harness as the **Claude Agent SDK**.

---

## The loop you've probably written

Here is the honest minimum, using the Anthropic Messages API (any provider looks similar):

```python
import json
import anthropic

client = anthropic.Anthropic()
TOOLS = [{
    "name": "get_booking",
    "description": "Look up a booking by id (format BK-1234).",
    "input_schema": {"type": "object",
                     "properties": {"booking_id": {"type": "string"}},
                     "required": ["booking_id"]},
}]

def run_tool(name: str, args: dict) -> dict:
    if name == "get_booking":
        return {"id": args["booking_id"], "status": "cancelled_by_airline"}
    raise ValueError(f"unknown tool {name}")

messages = [{"role": "user", "content": "What happened to BK-1042?"}]
for step in range(8):                                   # guard 1: max steps
    resp = client.messages.create(model="claude-sonnet-5-5", max_tokens=1024,
                                  tools=TOOLS, messages=messages)
    messages.append({"role": "assistant", "content": resp.content})
    if resp.stop_reason != "tool_use":
        break                                           # the model is done
    results = []
    for block in resp.content:
        if block.type == "tool_use":
            try:
                out = run_tool(block.name, block.input)
                results.append({"type": "tool_result", "tool_use_id": block.id,
                                "content": json.dumps(out)})
            except Exception as e:                      # guard 2: errors go back to the model
                results.append({"type": "tool_result", "tool_use_id": block.id,
                                "content": str(e), "is_error": True})
    messages.append({"role": "user", "content": results})

print(resp.content[0].text)
```

It works. Then real users arrive, and the list grows:

![The hand-rolled loop vs the harness](IMG/buildvs.png)

> **Story: what my hand-built loop needed.** My tax agent, **ITR Desk**, uses exactly this kind of loop, written by hand. By the time it was demo-ready, the "simple loop" had picked up:
> - streaming;
> - a hard limit of 8 turns;
> - a cost budget;
> - a strict validator for tool arguments;
> - a detector for when the model wrote a tool call as plain text instead of calling the tool;
> - tracing spans for every model and tool call;
> - metrics and a run log.
>
> The validator earned its place on the very first real run. The model called `compare_regimes` with 6 required fields missing, the validator sent a clear error back, and the model fixed the call on retry. None of that code was "AI". All of it was necessary. **That's the code a harness gives you.**

---

## The hard part: keeping long tasks inside the window

![Keeping a long task inside the context window](IMG/context.png)

If a harness did only one thing for you, it should be this. Every tool result is appended to the conversation, and every turn re-sends the whole conversation. A coding or research agent making hundreds of tool calls will:

- **cost more every turn**, because you pay for the growing history again and again;
- **get slower**, because there are more tokens to process;
- **eventually overflow** the window and crash, or quietly lose track of its goal.

Harnesses combine five techniques:

1. **Cache** the stable prefix (system prompt and tool schemas) so it's cheap to resend.
2. **Offload** bulky tool results (a 3,000-line file, a big JSON response) out of the window, leaving a short stub behind.
3. **Retrieve on demand:** keep the full result in an archive, so the agent can fetch it back if it turns out to matter.
4. **Summarise** older turns once a token threshold is reached.
5. **Isolate** side quests in subagents, which use their own context and return only their answer.

These techniques measurably help. The Strands team's [write-up of their harness's context engine](https://strandsagents.com/blog/jit-context-retrieval/) reports **46% fewer input tokens and zero context-overflow crashes** on a long-horizon coding benchmark, and about a third lower cost. Those are vendor numbers on one benchmark, but the direction matches every long agent run I've traced.

---

## Five harnesses, one idea

![Five harnesses, one idea](IMG/landscape.png)

### 1. Strands harness (AWS, open source)

[Strands Agents](https://strandsagents.com) is AWS's open-source agent SDK. The **Strands harness** is a ready-made agent on top of it, with benchmarked, overridable defaults. It includes:
- shell and file tools, and web access;
- context management with caching and offloading;
- sessions, and separate long-term memory;
- a built-in subagent, Agent Skills, and an optional checklist for planning.

```python
# pip install strands-harness
from strands_harness import create_harness

agent = create_harness()
agent("Read the failing test in tests/test_parser.py, find the bug in parser.py and fix it.")
```

**Sessions** (resuming a conversation) and **long-term memory** (facts that outlive conversations) are deliberately separate:

```python
agent = create_harness(session={"id": "refactor-parser"})   # state is saved under ./.agent/sessions
```

Memory is distilled into files, searched before each turn, and the best matches are added to the context. One caveat from the docs: sessions are designed around one live writer per conversation.

### 2. Amazon Bedrock AgentCore harness (AWS managed)

The [AgentCore harness](https://aws.amazon.com/about-aws/whats-new/2026/06/amazon-bedrock-agentcore-harness-generally-available/) became **generally available on June 17, 2026**. It's the managed version: instead of writing the loop, you **declare the model, tools, skills and instructions in configuration**, and AWS runs it on AgentCore. Built in are:
- filesystem and shell;
- memory across sessions and skills, including an AWS-curated catalog;
- web browsing;
- a gateway that enforces your security policy;
- identity and observability.

Two details matter for architects:

- **It has an exit door.** One CLI command exports the harness to Strands-based code on the same AgentCore compute and primitives, for when configuration isn't enough.
- **It converged with open source.** AWS has since added the Strands harness defaults, built-in tools and lifecycle hooks to the managed harness, so the managed and open-source versions are converging.

### 3. Claude Agent SDK (Anthropic)

The [Claude Agent SDK](https://code.claude.com/docs/en/agent-sdk/overview) is the harness that powers Claude Code, packaged for your own agents. It includes:
- built-in tools to read, write and edit files, run bash, and search the web;
- subagents;
- automatic context management, with a `PreCompact` hook so you can act before compaction;
- sessions you can resume or fork;
- MCP servers, including in-process ones you define in Python.

```python
# pip install claude-agent-sdk
import asyncio
from claude_agent_sdk import query, ClaudeAgentOptions, ResultMessage

async def main():
    async for message in query(
        prompt="Find and fix the failing test in tests/",
        options=ClaudeAgentOptions(
            allowed_tools=["Read", "Glob", "Grep", "Edit", "Bash"],
            permission_mode="acceptEdits",       # edits auto-approved; other risky actions still ask
        ),
    ):
        if isinstance(message, ResultMessage):
            print(message.result)

asyncio.run(main())
```

Its strength is **control**:
- **Permission modes:** for example `default`, `acceptEdits`, and `plan` (plan without acting).
- **Tool allow/deny lists**, plus a `can_use_tool` callback for custom decisions.
- **Hooks** such as `PreToolUse` and `PostToolUse` that run your code around every tool call. Use these for audit logs, blocking dangerous commands, or redacting secrets.

The trade-off: it runs Claude models only.

### 4. Deep Agents (LangChain, open source)

[Deep Agents](https://docs.langchain.com/oss/python/deepagents/overview) is LangChain's harness. It's built on LangGraph, so you get its durability and streaming, and it works with any chat model:

```python
# pip install deepagents
from deepagents import create_deep_agent

def get_weather(city: str) -> str:
    """Get the weather for a city."""
    return f"It's always sunny in {city}!"

agent = create_deep_agent(
    model="anthropic:claude-sonnet-5",
    tools=[get_weather],
    system_prompt="You are a helpful assistant",
)
agent.invoke({"messages": [{"role": "user", "content": "what is the weather in sf"}]})
```

Its built-ins include:
- filesystem tools (`ls`, `read_file`, `write_file`, `edit_file`, `glob`, `grep`; `execute` only in sandboxes);
- subagents through a `task` tool, and summarisation with context offloading;
- memory loaded from an `AGENTS.md` file;
- human-in-the-loop approvals via `interrupt_on`;
- tracing in LangSmith.

Planning with a `write_todos` tool is **opt-in** in recent versions.

### 5. Microsoft Agent Framework harness

[Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/) (the unification of Semantic Kernel and AutoGen) ships a harness agent for **.NET and Python**:

```python
import asyncio
from agent_framework import create_harness_agent
from agent_framework.openai import OpenAIChatClient

async def main():
    agent = create_harness_agent(client=OpenAIChatClient(model="gpt-4o"))
    session = agent.create_session()
    response = await agent.run("Plan and draft a migration checklist for our API v2.", session=session)
    print(response)

asyncio.run(main())
```

Several features are **on by default**: todo tracking, plan and execute modes, file-based memory, tool approval, OpenTelemetry tracing and web search. Compaction turns on when you set token limits or a strategy. File access, shell tools, background agents and looping are **opt-in**, and some are still marked experimental. The natural home is Foundry Hosted Agents on Azure, with Entra identity.

---

## Which harness, or none?

![Which harness, or none?](IMG/choose.png)

The most important box is the first one. **A harness is for open-ended work**, where the agent must decide what to do next: fix this bug, research this question, sort out this customer's booking. If your task is a known sequence (extract → validate → file), a harness adds cost, latency and unpredictability for nothing. Use a plain workflow or a LangGraph graph.

After that, choose by **where the agent runs and what it touches**, not by leaderboard numbers:

| If you… | Start with |
|---|---|
| want AWS to run it, with IAM, gateway policy, no servers | AgentCore harness |
| want open source, any model, run anywhere | Strands harness |
| already use LangGraph and LangSmith | Deep Agents |
| live in .NET, Azure and Microsoft 365 | Agent Framework harness |
| want Claude Code's exact behaviour for coding or computer work | Claude Agent SDK |

---

## Your job when you stop writing loops

A harness removes the plumbing. It doesn't remove the engineering, it moves it. Your work becomes **harness engineering**:

**1. Tools are your real product.** The harness decides *when* to call tools. You decide *what they can do*. Write narrow, well-described tools that return helpful errors, are idempotent, and use least-privilege credentials. A great harness with vague tools is still a bad agent.

**2. Instructions and skills carry your domain.** Package domain know-how as **skills** (instructions plus scripts the agent loads when relevant) instead of one giant system prompt.

**3. Policies live outside the model.** Decide which tools need approval, which are never allowed, and enforce that in hooks, permission modes or a gateway policy engine. Don't rely on the prompt. Harness defaults often include powerful tools like shell and file write; **sandbox them** before production.

**4. Evals decide your defaults.** Every harness says "defaults are overridable". Only an eval tells you *which* defaults hurt your task. Run the same eval set through two harnesses, or two configurations, and compare:
- success rate;
- steps per task;
- tokens and cost per task;
- p95 latency;
- how often it asked for approval.

**5. Observe everything.** Every harness above can emit OpenTelemetry. Send it to LangSmith, Langfuse or your cloud's tracing, and **read real traces weekly**. Harnesses are opinionated, and traces are how you find out what they decided on your behalf: which result got offloaded, when it compacted, why it spawned a subagent.

**6. Pin versions and re-run evals on upgrade.** A harness update can change the system prompt, the tools or the compaction thresholds underneath you. Treat a harness upgrade like a model upgrade.

---

## Pitfalls I'd watch for

- **Autonomy has a cost.** Open-ended loops can spend real money on a confused task. Set budgets and step limits even when the harness has defaults.
- **Memory can learn the wrong thing.** Long-term memory that distills "facts" from conversations can store a mistake and repeat it confidently. Make memory inspectable, and give users a way to correct it.
- **Hidden prompts.** Read the harness's default system prompt and tool descriptions once. You'll understand its behaviour far better, and you'll know what you're overriding.
- **Lock-in is mostly about tools.** Keep tools as **MCP servers** and traces in **OpenTelemetry**, and moving between harnesses becomes a weekend job instead of a rewrite.

---

## The takeaway

Build one agent loop by hand, once. It's the best way to understand what an agent actually is. Then stop. In 2026 the loop, the context engine, sessions, memory and approvals are infrastructure, the same way nobody writes their own HTTP server or ORM any more.

The engineering that's left is the part that was always yours: **the right tools, the right policies, and evals that prove it works.**

If you've moved from a hand-rolled loop to a harness, or back, tell me in the comments what broke first. 🛠️
