![The 2026 AI Engineer field guide](IMG/cover.png)

Two years ago, "AI engineer" mostly meant "person who can call the OpenAI API". In late 2026 it means something much bigger. You design context, build retrieval that actually finds things, write agents that call tools safely, and deploy them on AWS or Azure. You also trace every step and prove with evals that this week's change didn't break last week's users.

This guide is the map I wish I'd had. It goes layer by layer, with diagrams, working code, and stories from projects I've shipped: a voice flood-alert hotline, an observable tax-filing agent, and a Kaggle model I fine-tuned on free GPUs. It covers:

- **Foundations:** tokens, context, tool calling, structured output, reasoning models, cost math
- **Context and RAG:** context engineering, hybrid search, reranking, measuring retrieval
- **Agents:** the loop, when *not* to build one, memory, multi-agent patterns
- **LangGraph:** state graphs, checkpoints, human-in-the-loop, with code
- **AWS Strands Agents:** model-driven agents, MCP tools, swarms and graphs, with code
- **Protocols:** MCP (now stateless) and A2A
- **Platforms:** Amazon Bedrock AgentCore and Microsoft Foundry, side by side
- **Observability:** OpenTelemetry, LangSmith and Langfuse, with code
- **Evals:** datasets, LLM-as-judge, trajectory evals, CI gates
- **Security:** prompt injection, least privilege, policy engines, human approval
- **Production:** cost, latency, reliability, fine-tuning
- **A 90-day plan** with six portfolio projects

> **A note on dates.** This space moves monthly. Everything here was checked against official docs and changelogs in December 2026. Where versions matter, I link the changelog instead of quoting a number that will be stale by February.

---

## The map: seven layers

![Seven layers of an AI engineer's skill stack](IMG/skillmap.png)

Learn the stack bottom-up, but build projects top-down. Start from a user problem, then reach for the *lowest* layer that solves it. Half the agent projects I review would be better as a single well-prompted call, or a three-step workflow.

---

## 1. Foundations: what actually happens in a model call

![Anatomy of one model call](IMG/anatomy.png)

Every chatbot, RAG app and agent is a loop around one primitive: send tokens in, get tokens out. Get fluent in these six ideas and everything above them gets easier.

**Tokens and context windows.** Models read and write tokens (roughly ¾ of an English word). The context window is everything the model can see in one call: system prompt, tool definitions, retrieved documents, history and the new message. Frontier models now accept hundreds of thousands to over a million tokens. Even so, a *full* window is slower, costs more, and doesn't always give a better answer.

**Cost and latency are asymmetric.** Output tokens cost several times more than input tokens and dominate latency, because they're generated one at a time. If a feature is slow, look at how much the model *writes* before you look at how much it *reads*.

**Prompt caching.** Providers cache the stable prefix of your prompt (system prompt plus tools), so repeated calls with the same prefix are much cheaper and faster. The design rule is simple: **stable content first, volatile content last.** Don't put a timestamp at the top of your system prompt.

**Structured output.** Ask for JSON that matches a schema, then *validate it* (Pydantic, Zod) before your code trusts it. Most providers can constrain decoding to your schema; use that when it's available.

**Tool calling.** You describe tools as names plus JSON schemas. The model replies with a tool call, your code executes it, and you send the result back. That's all an "agent" is underneath.

**Reasoning models.** Modern models can "think" before answering, and you control how much via an effort level or thinking budget. More thinking helps on multi-step problems and costs latency. Tune it per task, not globally.

Here is the whole primitive, with no framework:

```python
from pydantic import BaseModel
import anthropic  # any provider SDK works the same way

class Ticket(BaseModel):
    intent: str          # "faq" | "booking" | "refund"
    urgency: int         # 1-5
    booking_id: str | None

client = anthropic.Anthropic()
resp = client.messages.create(
    model="claude-sonnet-5-5",
    max_tokens=300,
    system="Classify customer tickets for a travel company. Reply with JSON only.",
    messages=[{"role": "user", "content": "My flight BK-1042 got cancelled, I need a refund today!"}],
)
ticket = Ticket.model_validate_json(resp.content[0].text)   # fails loudly if the model drifts
print(ticket, resp.usage.input_tokens, resp.usage.output_tokens)
```

> **Story: the 60-word rule.** When I built **FloodLine**, a phone hotline that tells callers their flood risk in English, Hindi or Tamil, my first recorded demo of three calls ran over five minutes. The model wasn't slow; it was *chatty*, and on a phone line every sentence is seconds of listening. The biggest fix was shorter answers: one instruction ("under about 60 words per turn"), and a safety tool that returns three steps, with more only on request. With some script trimming, the demo came down to about two and a half minutes, and no model swap would have done that. Output length is a product decision, not just a cost line.

---

## 2. Context engineering and RAG

"Prompt engineering" became **context engineering**: deciding what goes into the window on every call. That covers instructions, examples, retrieved knowledge, memory, tool results and conversation history. Most quality problems are context problems.

A few rules that hold across models:

- **Be explicit about the job, the audience and the output format.** Models follow instructions literally. Tell them what you want, not just what to avoid.
- **Show, don't describe.** Two good examples beat a paragraph of adjectives.
- **Separate data from instructions.** Wrap documents in clear delimiters, and tell the model that text inside them is data, never instructions. This is also your first defence against prompt injection (§8).
- **Long context or RAG?** If the corpus is small and stable (under ~100 pages), try putting it all in a cached prompt first. It's simpler and often better. Use RAG when the corpus is large, changes often, or needs per-user access control.

### A RAG pipeline that works in production

![A production RAG pipeline](IMG/rag.png)

**Indexing (offline)**
1. **Load** with metadata: source URL, last-updated date, and access-control list (ACL). You will need the ACL to filter results per user.
2. **Chunk by structure, not by character count.** Split on headings and sections, 300–800 tokens per chunk, with small overlap.
3. **Enrich each chunk** with its document title and a one-line summary of where it sits ("Refund policy › Cancelled flights › Within 24 hours"). This "contextual header" fixes the classic problem where a chunk says "this fee" and nobody knows which fee.
4. **Index twice:** dense embeddings for meaning, and sparse BM25 for exact terms like error codes, SKUs and names. Embeddings alone miss `ERR_4012`.

**Query time**
1. **Rewrite the query.** Resolve pronouns from the conversation, and split multi-part questions.
2. **Hybrid search** (vector + BM25, merged with reciprocal rank fusion), filtered by the user's ACL. Take 30–50 candidates.
3. **Rerank** with a cross-encoder and keep the top 5–8. A reranker is the cheapest big win in RAG.
4. **Generate** from the context only, with citations to chunk ids, and permission to say "I don't know".
5. **Check:** do the cited chunks exist and support the claim? Log the whole thing as a trace.

**Measure retrieval separately from generation.** Build 50–100 questions with the chunk ids that answer them, and track **recall@k**. If the right chunk isn't in the top 8, no prompt will save you. Then score the answers for **faithfulness** (every claim supported by context) and **relevance**.

**When to go further:**
- **GraphRAG** builds an entity graph from your documents. It's worth it when questions are multi-hop ("which suppliers of our top-3 products had audit findings?").
- **Agentic RAG** gives the agent search as a tool, so it decides what to look up and when. It's worth it when one retrieval pass isn't enough.

---

## 3. Agents: the loop, and the ladder before it

![The agent loop, and the ladder before it](IMG/agentloop.png)

An agent is a model calling tools in a loop until it decides it's done. That flexibility is the point, and also the risk. Every step can go wrong, cost money, and take seconds.

So climb the ladder only as far as the task needs:

| Rung | Use when | Example |
|---|---|---|
| Single call | one input → one output | classify a ticket |
| Workflow | the steps are known in advance | extract → validate → file |
| Single agent | the *path* depends on what it finds | "sort out my cancelled booking" |
| Multi-agent | sub-tasks need different tools, prompts or context | research + booking + writing |

**Design rules for any agent:**

- **Tools are your API to the model. Design them like one.** Give them clear names, descriptions that say *when* to use them, typed parameters, and useful error messages ("booking not found; booking ids look like BK-1234"). A bad tool description causes more agent failures than a bad model.
- **Fewer, higher-level tools beat many tiny ones.** `change_flight(booking_id, new_date)` beats exposing five CRUD endpoints.
- **Always set guards:** maximum steps, a token budget, timeouts, a tool allow-list, and a clear "done" condition.
- **Memory has types.** *Short-term* is this conversation; summarise or trim it when it grows. *Long-term* holds facts and preferences across sessions. *Episodic* memory records what worked last time. Store memory deliberately; don't just append everything.

Now let's build one: first the explicit way with LangGraph, then the model-driven way with Strands.

---

## 4. LangGraph: agents as explicit state machines

![The support agent as a state graph](IMG/langgraph.png)

LangGraph (from the LangChain team; now 1.x and stable) models your application as a **graph**:

- **State** is a typed dict that flows through the graph.
- **Nodes** are functions that read state and return partial updates.
- **Edges**, which can be conditional, decide what runs next.

Its superpower is the **checkpointer**. State is saved after every step, keyed by a `thread_id`, and that gives you four things almost for free:

- **Human-in-the-loop:** `interrupt()` pauses the graph mid-run, and `Command(resume=...)` continues it, even days later on another server.
- **Durable execution:** a crash resumes from the last checkpoint instead of restarting.
- **Time travel:** replay or fork from any earlier step to debug.
- **Streaming** of tokens, node updates and custom events.

Here's the support agent from the diagram, condensed:

```python
from typing import Annotated, TypedDict, Literal
from pydantic import BaseModel
from langchain.chat_models import init_chat_model
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.checkpoint.memory import InMemorySaver   # use Postgres/Redis savers in production
from langgraph.types import interrupt, Command

class State(TypedDict):
    messages: Annotated[list, add_messages]   # reducer: append, don't overwrite
    intent: str
    refund_amount: float
    approved: bool

class Triage(BaseModel):
    intent: Literal["faq", "booking", "refund"]
    refund_amount: float = 0.0

llm = init_chat_model("anthropic:claude-sonnet-5-5")

def triage(state: State):
    t = llm.with_structured_output(Triage).invoke(state["messages"])
    return {"intent": t.intent, "refund_amount": t.refund_amount}

def refund_check(state: State):
    return {}  # apply your policy rules here (fare class, time since booking...)

def human_approval(state: State):
    # Pauses the run. The value is shown to a reviewer; the graph resumes with their answer.
    decision = interrupt({"question": f"Approve refund of ${state['refund_amount']:.2f}?"})
    return {"approved": decision == "approve"}

def respond(state: State):
    note = f"Write a short reply to the customer. Refund approved: {state.get('approved')}."
    reply = llm.invoke([("system", note)] + state["messages"])
    return {"messages": [reply]}

def route(state: State) -> str:
    return {"refund": "refund_check"}.get(state["intent"], "respond")  # faq/booking nodes omitted

g = StateGraph(State)
for name, fn in [("triage", triage), ("refund_check", refund_check),
                 ("human_approval", human_approval), ("respond", respond)]:
    g.add_node(name, fn)
g.add_edge(START, "triage")
g.add_conditional_edges("triage", route, ["refund_check", "respond"])
g.add_edge("refund_check", "human_approval")
g.add_edge("human_approval", "respond")
g.add_edge("respond", END)
graph = g.compile(checkpointer=InMemorySaver())

cfg = {"configurable": {"thread_id": "ticket-42"}}
graph.invoke({"messages": [("user", "Flight BK-1042 was cancelled, refund my $412 please")]}, cfg)
# ... the run is now paused at human_approval; a reviewer clicks "approve" in your UI ...
final = graph.invoke(Command(resume="approve"), cfg)
print(final["messages"][-1].content)
```

**What to learn next in LangGraph:**
- **Subgraphs**, to give each specialist its own state.
- **The prebuilt ReAct agent**, for the tool-calling nodes.
- **Streaming modes**, for token-level UI.
- **Production checkpointers** (Postgres).
- **Long-term memory stores**, which live across threads.

The [LangGraph docs](https://docs.langchain.com/oss/python/langgraph/overview) and [changelog](https://github.com/langchain-ai/langgraph/releases) are the source of truth.

**When to choose LangGraph:** you want explicit, auditable control flow, durable state, and human approval steps. This is common in regulated workflows, back-office automation and anything with money in it.

---

## 5. AWS Strands Agents: let the model drive

![Model-driven agents, four ways to combine them](IMG/strands.png)

[Strands Agents](https://strandsagents.com) is AWS's open-source agent SDK, available for Python, TypeScript and Rust. Where LangGraph asks *you* to draw the flow, Strands takes a **model-driven** approach: you provide a model, a system prompt and tools, and the model plans and loops. It's what AWS teams use internally, and it has grown fast through 2026. The [changelog](https://strandsagents.com/changelog/) shows near-weekly releases, plus a ready-made **Strands harness** and a **Strands Evals** library.

A complete agent is a few lines:

```python
from strands import Agent, tool

@tool
def get_booking(booking_id: str) -> dict:
    """Look up a booking by id (format BK-1234). Returns status, route and fare class."""
    return {"id": booking_id, "status": "cancelled_by_airline", "route": "BLR-DEL", "fare": "flex"}

@tool
def refund_quote(booking_id: str) -> dict:
    """Return the refundable amount for a booking, following fare rules."""
    return {"booking_id": booking_id, "refundable_usd": 412.00}

agent = Agent(
    system_prompt="You are a travel support agent. Use tools for facts; never guess amounts.",
    tools=[get_booking, refund_quote],
)   # defaults to a model on Amazon Bedrock; Anthropic, OpenAI, Ollama, LiteLLM etc. are pluggable

result = agent("BK-1042 was cancelled. How much can I get back?")
print(result)
```

The docstring and type hints *are* the tool schema. This is why the earlier advice about tool descriptions matters so much.

**MCP tools in one block.** Any Model Context Protocol server becomes a toolset:

```python
from mcp import stdio_client, StdioServerParameters
from strands import Agent
from strands.tools.mcp import MCPClient

docs = MCPClient(lambda: stdio_client(StdioServerParameters(
    command="uvx", args=["awslabs.aws-documentation-mcp-server@latest"])))

with docs:
    agent = Agent(tools=docs.list_tools_sync())
    agent("How do I give an AgentCore Runtime agent access to an S3 bucket?")
```

**Multi-agent patterns** (all built in):
- **Agents as tools:** an orchestrator calls specialist agents like functions. Start here; it's the easiest to trace and reason about.
- **Swarm:** peer agents hand off to each other with shared context.
- **Graph:** you define nodes and conditional edges, and agents run at the nodes.
- **Workflow:** a task graph with dependencies, run in parallel where possible.

Strands also speaks **A2A**, so your agent can call, or be called by, agents built on other frameworks. It also emits **OpenTelemetry** traces, which is how it plugs into Langfuse or LangSmith (§7).

### LangGraph or Strands?

| | LangGraph | Strands |
|---|---|---|
| Control flow | you draw it (explicit graph) | the model plans it (agent loop) |
| Best for | auditable workflows, approvals, long-running state | fast agent building, tool-heavy assistants, AWS-native apps |
| State and resume | first-class checkpoints, interrupts, time travel | sessions and session managers; interrupts supported |
| Deploy | anywhere; LangSmith deployment; AgentCore | anywhere; first-class on Bedrock AgentCore |

They aren't rivals in practice. I've seen teams use a LangGraph graph for the outer business process, with a Strands agent inside one node.

---

## 6. Protocols: MCP and A2A

![MCP connects agents to tools; A2A connects agents to agents](IMG/protocols.png)

**Model Context Protocol (MCP)** is the standard way to expose tools, resources and prompts to any agent. Write one MCP server for your internal API, and Claude, Strands, LangGraph, Foundry agents and IDEs can all use it. The [2026-07-28 revision](https://blog.modelcontextprotocol.io/posts/2026-07-28/) was the biggest change yet:

- **The core is now stateless.** The `initialize` handshake and the `Mcp-Session-Id` header are gone; every request carries what it needs. Servers can sit behind ordinary load balancers and scale like any HTTP API.
- **Server-initiated features were reworked.** Multi round-trip requests replace server-driven elicitation and sampling, and Roots, Sampling and Logging are deprecated.
- **Extensions framework:** long-running **Tasks** moved into an official extension.
- **Authorization was hardened**, and the old HTTP+SSE transport is deprecated with a one-year off-ramp.

If you built MCP servers in 2025, read the changelog before upgrading.

**Agent2Agent (A2A)** solves a different problem: agents built by different teams, on different frameworks and clouds, working together. Each agent publishes an **Agent Card** describing its skills, endpoint and auth. Other agents send it **tasks** and get back messages and **artifacts**. Agents stay opaque to each other, with no shared memory or tools. A2A has reached v1.0 and, per the [Linux Foundation](https://www.linuxfoundation.org/press/a2a-protocol-surpasses-150-organizations-lands-in-major-cloud-platforms-and-sees-enterprise-production-use-in-first-year), is supported by 150+ organisations and the major clouds.

The rule of thumb: **MCP for agent → tool, A2A for agent → agent.**

---

## 7. Platforms: AWS and Azure

![Where agents run: AWS and Azure, side by side](IMG/cloud.png)

Both clouds converged on the same pitch: *bring any framework, and we handle the undifferentiated heavy lifting.*

### AWS: Amazon Bedrock + Bedrock AgentCore

- **Amazon Bedrock** provides managed access to foundation models (Anthropic Claude, Amazon Nova, Llama, Mistral and others), plus **Knowledge Bases** (managed RAG) and **Guardrails** (content filters, PII, grounding checks).
- **Bedrock AgentCore** is the agent platform, a set of services you can adopt one at a time:
  - **Runtime:** serverless hosting for agents from any framework, with session isolation and support for long-running work.
  - **Memory:** short-term and long-term memory, including episodic memory of past experiences.
  - **Gateway:** turns your APIs and Lambda functions into MCP tools, with auth handled for you.
  - **Identity:** agent identities, plus OAuth to third-party services on the user's behalf. It works with your existing identity provider.
  - **Policy:** intercepts *every* tool call at the Gateway and checks it against rules written in **Cedar**, AWS's open-source policy language. This is the right place for "refunds over $500 need approval".
  - **Observability:** OpenTelemetry-based traces and metrics in CloudWatch.
  - **Evaluations:** built-in and custom evaluators to test agents and monitor them continuously.
  - **Code Interpreter** and **Browser:** sandboxed tools for running code and driving websites.

Deploying a Strands (or any) agent to AgentCore Runtime is a thin wrapper:

```python
from bedrock_agentcore.runtime import BedrockAgentCoreApp
from strands import Agent

app = BedrockAgentCoreApp()
agent = Agent(system_prompt="You are a travel support agent.")

@app.entrypoint
def invoke(payload):
    return {"result": str(agent(payload.get("prompt", "")))}

if __name__ == "__main__":
    app.run()   # locally this serves HTTP; the AgentCore starter toolkit packages and deploys it
```

### Azure: Microsoft Foundry + Agent Service

- **Microsoft Foundry** is Azure's AI platform: a large model catalog (OpenAI, Anthropic, Llama, Mistral, Phi and more), evaluations, and content safety, including prompt shields against injection.
- **Foundry Agent Service** hosts and runs agents with:
  - threads and memory;
  - built-in tools (Azure AI Search, code interpreter, web grounding) and MCP;
  - Entra-based identity, tracing, and the A2A tool.
- **Microsoft Agent Framework 1.0** is Microsoft's open-source agent SDK for **.NET and Python**. It [unifies Semantic Kernel and AutoGen](https://devblogs.microsoft.com/foundry/whats-new-in-microsoft-foundry-apr-2026/) into one SDK: single agents, multi-agent orchestration, and workflows. If your company is a .NET shop or deep in Microsoft 365 and Entra, this is the natural path.

### Choosing

- **Pick the cloud your data and identity already live in.** Agent quality depends on access to systems: SharePoint and Entra point to Azure; S3, DynamoDB and IAM point to AWS.
- **Keep your agent logic framework-portable** (LangGraph, Strands and Agent Framework all run outside their home cloud), and **standardise on MCP for tools and OpenTelemetry for traces.** Those two choices are what keep you un-locked.
- **Check preview vs GA in your region.** Both platforms ship monthly; their "what's new" pages are the truth.

---

## 8. Observability: LangSmith, Langfuse and OpenTelemetry

![What a good agent trace shows you](IMG/trace.png)

You cannot improve, debug or trust an agent you can't see. A trace records every model call, tool call and decision for one request, with inputs, outputs, tokens, cost and latency. **OpenTelemetry (OTel)** is now the common transport: its GenAI semantic conventions standardise span names and attributes, and Strands, LangGraph, AgentCore and Foundry all emit OTel.

### LangSmith

[LangSmith](https://docs.langchain.com/langsmith/home) is LangChain's platform for tracing, evaluation, prompt management and deployment. It's the smoothest path if you use LangGraph, but it traces anything:

```python
# export LANGSMITH_TRACING=true  LANGSMITH_API_KEY=...   (LangGraph/LangChain calls are traced automatically)
from langsmith import traceable, Client

@traceable(name="refund_quote")             # trace any plain function too
def refund_quote(booking_id: str) -> float:
    ...

# Offline eval: run the agent over a dataset and score it
client = Client()

def target(inputs: dict) -> dict:
    out = graph.invoke({"messages": [("user", inputs["question"])]},
                       {"configurable": {"thread_id": inputs["id"]}})
    return {"answer": out["messages"][-1].content}

def mentions_amount(outputs: dict, reference_outputs: dict) -> bool:
    return reference_outputs["amount"] in outputs["answer"]

client.evaluate(target, data="support-golden-set", evaluators=[mentions_amount],
                experiment_prefix="prompt-v7")
```

### Langfuse

[Langfuse](https://langfuse.com) is the leading **open-source** (MIT) alternative. It covers tracing, sessions, prompt management with versioning, datasets, LLM-as-judge and code evaluators, dashboards, and cost tracking. You can **self-host it for free** on every tier, which matters when traces contain customer data. ClickHouse acquired Langfuse in January 2026, and it stays [open source and self-hostable](https://langfuse.com/resources/engineering/clarifications).

```python
from langfuse import observe, get_client
from langfuse.langchain import CallbackHandler

@observe()                                   # any function becomes a trace/span
def answer(question: str) -> str:
    ...

# LangGraph: pass the callback handler
handler = CallbackHandler()
graph.invoke({"messages": [("user", "Refund BK-1042")]},
             {"configurable": {"thread_id": "t1"}, "callbacks": [handler]})
get_client().flush()                          # in short-lived scripts
```

Langfuse also accepts **OpenTelemetry directly**, so Strands traces go there with no Langfuse code at all:

```bash
export OTEL_EXPORTER_OTLP_ENDPOINT="https://cloud.langfuse.com/api/public/otel"   # or your self-hosted URL
export OTEL_EXPORTER_OTLP_HEADERS="Authorization=Basic $(echo -n "$LANGFUSE_PUBLIC_KEY:$LANGFUSE_SECRET_KEY" | base64)"
```

```python
from strands.telemetry import StrandsTelemetry
StrandsTelemetry().setup_otlp_exporter()     # every agent/tool/model span now goes to Langfuse
```

### Which one?

| | LangSmith | Langfuse |
|---|---|---|
| License | commercial SaaS (self-host on enterprise plans) | MIT open source; free self-hosting |
| Sweet spot | LangGraph/LangChain teams; eval UX; deployment | framework-agnostic teams; data-residency needs; OTel-first stacks |
| Evals | datasets, experiments, LLM-as-judge, pairwise, online | datasets, experiments, LLM-as-judge, code evaluators, online |
| Prompts | prompt hub and playground | versioned prompt management with labels |

Both are good. Pick one, instrument **on day one**, and attach these to every trace:
- user and session ids;
- prompt version and model name;
- git SHA;
- the user's feedback.

> **Story: what the traces showed.** For a DEV challenge I built **ITR Desk**, an agent that estimates Indian income-tax liability and recommends a return form, traced end to end with Sentry's agent tracing. It runs on an open-weight model on a laptop CPU. The very first real run had a broken tool call: the model called `compare_regimes` without 6 required fields. My eval suite never caught it, because it was intermittent. The trace showed it plainly, as a red `invalid_tool_input` span. The tool's validation error went back to the model, which repaired the call on retry. Two fixes came out of it: strict argument validation with *helpful* error messages, and a `--repeat` flag on the eval suite, because run-to-run variance is real. The traces also showed that 74% of all input tokens were the same system prompt and tool schemas re-sent every turn, all served from the prompt cache. Traces show you the *path*, not just the destination.

---

## 9. Evals: how professionals ship

![The eval flywheel](IMG/evals.png)

"It looked good when I tried it" isn't a release process. An **eval** is a repeatable test of AI behaviour: a dataset of cases, a target (your app), and scorers.

**Build the dataset from reality.** Start with 30–50 cases from real traces, support tickets, and everything users thumbed down. Add edge cases and adversarial prompts. Tag each case by scenario, so you can see *where* a change helped or hurt. Grow it every week, and turn every production bug into a new case.

**Score in layers, cheapest first:**
1. **Code checks:** valid JSON, required fields, the right tool called, the amount matches, no forbidden phrases.
2. **LLM-as-judge**, for fuzzy qualities (helpfulness, tone, groundedness). Use a clear rubric, ask for reasoning *before* the score, prefer binary or 1–3 scales over 1–10, and **calibrate**: hand-label ~50 cases and check that the judge agrees with you before trusting it.
3. **Human review** of a sample, especially for high-stakes flows.

**For agents, score the trajectory, not just the answer:**
- Did it call the right tools, in a sensible order?
- Did it loop?
- How many steps, tokens, seconds and dollars did it take?
- Did it refuse what it should have?

Two agents with the same final answer can differ 5× in cost.

In ITR Desk, I graded the agent against the deterministic tax engine instead of my own expectations. On one case I had *assumed* the old tax regime would win; the engine said the new regime's tax was ₹0, because the income fell under a rebate threshold. The model had answered correctly, and I renamed the case. **Grade against ground truth, not against what you think the answer is.**

**Gate in CI.** Run the eval suite on every pull request that touches prompts, tools, models or retrieval. Fail the build when a key score drops, or when cost per task rises beyond a threshold. Then run the same evaluators on a sample of production traces (*online evals*) to catch drift.

> **Story: a holdout you can trust.** I'm currently competing in a Kaggle competition about identifying which LLM wrote a passage. Leaderboard scores are noisy (two submissions can differ by ±0.01 by chance), so I never judge a change by one submission. I train on a large public pool of passages, keep the official labelled set *entirely* for validation (the model never trains on it, and I checked that the pool contains no near-copies of it), and only trust gains that show up there. Same lesson as product evals: **your eval set is only as good as its independence from what you tuned on.**

---

## 10. Security: assume the model will be fooled

![Defence in depth for agents](IMG/security.png)

**Prompt injection is the defining security problem of agents.** It can be *direct* (a user types "ignore your instructions…") or *indirect*, hidden in a web page, email, PDF or tool result the agent reads. No prompt reliably prevents it. Security has to come from **what the agent is able to do**, not what it's told.

Defence in depth:
1. **Input filters:** injection classifiers (Azure prompt shields, Bedrock Guardrails), PII redaction, and size limits. Useful, but not sufficient.
2. **Least-privilege tools:** narrow tools, credentials scoped to the *current user* (AgentCore Identity and Entra both do on-behalf-of flows), and read-only by default.
3. **A policy engine outside the model:** every tool call is checked against rules before it runs. AgentCore Policy does this with Cedar at the Gateway. You can also do it in your own tool layer.
4. **Human approval** for anything irreversible or external: payments, deletions, outbound emails. LangGraph's `interrupt()` makes this a few lines.
5. **Sandboxes** for code execution and browsing, with no secrets and egress allow-lists.
6. **Output checks and audit:** grounding checks, data-leak filters, and full traces retained.

Also read the [OWASP Top 10 for LLM Applications](https://genai.owasp.org/llm-top-10/), and watch the "lethal trifecta": an agent with **private data**, **exposure to untrusted content**, and **a way to send data out** can be turned into an exfiltration tool. Remove at least one of the three.

> **Story: don't let the model own the safety-critical sentence.** In FloodLine, if a caller says they are trapped or in danger, the very first thing they must hear is the emergency number. In testing, the model *usually* said it first. Sometimes, though, it led with a note about the demo's replay mode instead, and once that note was all it said. "Usually" isn't acceptable for that sentence. So the server now detects danger words itself and speaks the emergency line **before the model is even called**, then tells the model it has already been said. Deterministic code for the non-negotiable parts, the model for everything else.

---

## 11. Production: cost, latency, reliability and fine-tuning

**Cost**
- **Route by difficulty:** a small, fast model for triage and classification, and a frontier model only for hard reasoning. In the trace diagram above, triage costs $0.001 of a $0.031 request.
- **Cache aggressively:** prompt caching for stable prefixes, semantic caching for repeated questions, and plain HTTP caching for tool results.
- **Use batch APIs** for offline jobs (typically about half price).
- **Track cost per *task*, not per token.** That's the number your business understands.

**Latency**
- **Stream everything users see.**
- **Cut output tokens first:** concise instructions, structured outputs and fewer agent steps.
- **Parallelise independent tool calls.** Most models can request several at once.
- **Measure p95, not averages.** Agents have long tails.

**Reliability**
- **Wrap model calls:** retries with backoff, timeouts, and a fallback model or provider.
- **Make tools idempotent**, because agents retry: pass an idempotency key for anything that writes.
- **Version prompts like code.** Store them in git or a prompt manager, and link the version to every trace.
- **Degrade gracefully:** if retrieval is down, say so. Don't let the model improvise.

**Fine-tuning: later than you think.** Exhaust prompting, retrieval and tool design first. Fine-tune when you need a consistent *style or format* at scale, a smaller and cheaper model to match a bigger one on a narrow task (distillation), or a capability that prompting can't reach (classification at the level of subtle stylistic signals, for example).
- **LoRA/QLoRA** trains small adapter matrices instead of the whole model, so a single consumer or free cloud GPU is enough.
- **Preference tuning** (DPO and friends) shapes behaviour from good/bad pairs.

> **Story: fine-tuning on free GPUs.** For that Kaggle competition I'm training a LoRA adapter on an 8-billion-parameter open model, cut to its first 24 layers, on Kaggle's free twin-T4 GPUs. That's fp16, no paid compute, about 10.7 GB per GPU, and roughly 4.8 training rows per second. The lessons transfer directly:
> - Smoke-test for 15 minutes before committing 10 hours. Mine caught a library-version clash and a classifier head with 17 outputs instead of 18.
> - Save the best checkpoint by a holdout score, not the last one.
> - Budget time explicitly, because free sessions end hard.

---

## 12. The 90-day plan

![90 days, six projects, one portfolio](IMG/plan.png)

Each block ends with a project you can demo, a trace you can show, and an eval score you can defend. That's the portfolio hiring managers ask about.

1. **Days 1–14: foundations.** Call a model API directly, with no framework. Build a CLI that extracts invoices into validated JSON, with streaming, retries and a cost report per run.
2. **Days 15–28: RAG.** Build docs Q&A over a real corpus (your company handbook, or an open-source project's docs) with hybrid search, reranking and citations. Publish recall@k and faithfulness numbers.
3. **Days 29–42: LangGraph.** Build the support agent from §4, with a Postgres checkpointer, an approval step in a small UI, and streaming.
4. **Days 43–56: Strands and MCP.** Write your own MCP server for an API you use, connect a Strands agent to it, and try the agents-as-tools and swarm patterns. Call one agent from another over A2A.
5. **Days 57–70: observe and evaluate.** Instrument projects 2–4 with Langfuse (self-hosted, Docker) *and* LangSmith, and compare. Build a 50-case eval set, add LLM-as-judge with calibration, and gate pull requests in GitHub Actions.
6. **Days 71–90: ship it.** Deploy one agent to AgentCore Runtime (AWS) or Foundry Agent Service (Azure), with real identity, a policy rule, monitoring and a cost dashboard. Write it up as a blog post, because explaining it is half of learning it.

**Habits that compound:**
- Read the changelogs of the two or three tools you use, every two weeks.
- Keep a "failure diary" of every weird model behaviour; it becomes your eval set.
- Rebuild one project from scratch with a different framework. You'll learn what the framework was doing for you.

---

## Resources (official, current)

- **MCP:** [spec and 2026-07-28 changes](https://blog.modelcontextprotocol.io/posts/2026-07-28/) · **A2A:** [project](https://github.com/a2aproject/A2A)
- **LangGraph:** [docs](https://docs.langchain.com/oss/python/langgraph/overview) · **LangSmith:** [docs](https://docs.langchain.com/langsmith/home)
- **Langfuse:** [docs](https://langfuse.com/docs) · [self-hosting](https://langfuse.com/self-hosting)
- **Strands Agents:** [docs](https://strandsagents.com) · [changelog](https://strandsagents.com/changelog/)
- **Amazon Bedrock AgentCore:** [product page](https://aws.amazon.com/bedrock/agentcore/) · [Policy & Evaluations announcement](https://aws.amazon.com/about-aws/whats-new/2025/12/amazon-bedrock-agentcore-policy-evaluations-preview)
- **Microsoft Foundry:** [what's new](https://devblogs.microsoft.com/foundry/) · Microsoft Agent Framework on GitHub
- **Security:** [OWASP Top 10 for LLM Applications](https://genai.owasp.org/llm-top-10/)
- **OpenTelemetry:** [GenAI semantic conventions](https://opentelemetry.io/docs/specs/semconv/gen-ai/)

---

If this helped, tell me which layer you're stuck on in the comments. I'll write a deep-dive on whichever gets the most votes. Next up might be "evals that actually catch regressions", with a full GitHub Actions setup. 🚀
