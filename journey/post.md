![From my first ML notebook to AI agents that prove their work](IMG/cover2.png)

> **TL;DR.** I started with data science and machine learning in 2021, met ChatGPT in 2022 and spent 2023 learning the NLP underneath it. Today, with **4+ years in AI**, I build multi-agent AI systems for enterprises: document intelligence on Azure, a 21-agent platform for the Indian Army, an Accounts Payable platform that cut manual effort by 70%, and now agentic QA that has to *prove* its results. This is the whole story, with the numbers, the mistakes and the one question that changed how I build everything.

I'm **Sridhar Sukumar**, a Senior AI Automation Engineer from Hyderabad with **4+ years of experience in AI**: machine learning since 2021, LLMs since 2022, and production multi-agent systems since 2024. People often ask me how to "get into AI engineering". My honest answer is that I never jumped into it. Each stage of my career broke in a specific way, and fixing that break pulled me into the next one.

Here is the map, and then the story behind each stop.

![The map: seven stages from code and data to verifiable autonomy](IMG/timeline2.png)

---

## Chapter 1: Data science and my first ML models (2021 onward)

![2021: data science and my first ML models, late nights with notebooks](IMG/scene-2021-c.png)

My interest in AI did not start with large language models. It started in **2021 with data science**: Python, pandas, Django, MySQL, and a lot of spreadsheets.

During my engineering degree (B.E., Mahendra Institute of Technology, completed 2022) I started building small machine-learning projects: car-price prediction, credit-card fraud analysis and other predictive models. They were not glamorous, but they taught me the habits I still rely on every day:

- **Clean the data first.** Most of the work is preprocessing, feature engineering and exploratory analysis.
- **Measure against outcomes.** A model is only as good as its validation.
- **Software around the model matters.** Architecture, database design and error handling decide whether anyone can use it.

One of those projects, *Car Price Predictor Pro+*, won the **IT Vedant Coding Competition**. I also earned an **A+ rank in the TechGig Open Coding Challenge** and hold an **NCC A+ rank** (discipline transfers).

![Before LLMs: reliable data, clear workflows, measured predictions](IMG/foundations2.png)

I then did a **Master's in Data & Software Engineering** (83%) and joined Itvedant as a **Data Analyst Intern** (Sep 2023 – Aug 2024). My first "real" system was an **Intern Management System** for more than 50 interns: Django, MySQL, automated reporting, analytics dashboards and ML-based predictions. It improved operational efficiency by **30%**. I also built supervised models for oil-and-gas project-outcome forecasting.

**What I learned:** useful software is mostly reliable data, clear workflows and careful error handling. The model is one component.

**The limit I hit:** ML models want clean tables. Real businesses run on PDFs, emails, scans and video.

---

## Chapter 2: ChatGPT (2022), NLP under the hood (2023) and RAG the hard way

![2022: the ChatGPT moment](IMG/scene-2022-c.png)

Then, at the end of **2022, ChatGPT arrived**. Like everyone, I was amazed: prompting, the OpenAI API, building little apps on top of it. But I kept asking *how* it actually worked.

So **2023 was my NLP year**. I went under the hood: tokenization, word embeddings, language modelling as **next-word prediction**, and how transformers generate text one token at a time. Once I understood that an LLM is predicting the most likely next token, not looking facts up, a lot of its behaviour (including hallucinations) finally made sense.

![2023: learning NLP under the hood, next-word prediction](IMG/scene-2023-c.png)

From there I went all in on building: OpenAI and Azure OpenAI APIs, LangChain, Hugging Face models, vector databases, and later fine-tuning with LoRA and PEFT. I took the **ChatGPT for Business** certification from OpenAI, **Build Chat Applications with OpenAI and LangChain**, and **RAG for Production with LangChain & LlamaIndex** (Intel / Activeloop).

At Acuvate I shipped **enterprise chatbots for airline, healthcare and retail** clients: prescription analysis and patient-history Q&A in healthcare, domain RAG pipelines, session memory and multi-turn conversations.

![ChatGPT made answers easy. RAG taught me to make them grounded](IMG/rag2.png)

The demo version of RAG takes an afternoon. The production version is a chain of engineering decisions:

| Stage | What I learned to care about |
|---|---|
| Ingestion | Keep metadata (source, page, document type, version). Without it, retrieval returns similar text from the *wrong* document. |
| Chunking | An invoice, a technical manual and a regulation should not be split the same way. |
| Retrieval | Hybrid (semantic + keyword) beats either alone; reranking fixes the top of the list. |
| Evaluation | Score retrieval and generation **separately** (Langfuse traces, RAGAS), or you never know which half failed. |

**The limit I hit:** a model can sound completely right without having the right evidence. And answers are not actions.

---

## Chapter 3: Garuda Yudhishthira, multimodal AI for the Indian Army (2024–2025)

![2024–25: defence AI, a 21-agent air-gapped system](IMG/scene-army-c.png)

The project that changed my scale was **Garuda Yudhishthira**, a sovereign agentic AI platform for the **Indian Army**, where I **led the architecture and development**. I'm describing only what is already public on my résumé; everything operational stays where it belongs.

![Garuda Yudhishthira: a 21-agent sovereign AI platform](IMG/garuda.png)

- **21 specialist agents** orchestrated with **LangGraph**: dynamic task decomposition and parallel execution.
- **Multimodal inputs:** video streams, classified documents and UAV reconnaissance data.
- **GPT-4 plus on-premise Ollama**, with **air-gapped RAG** on Pinecone and Chroma using hybrid retrieval tuned for low latency.
- **Deterministic fallback services** for mission-critical steps, because "the model was unsure" is not an acceptable outcome.

Instead of clean datasets, this system had to pull the right context out of many formats, under tight constraints. It taught me two things I now apply everywhere: **design for the failure path first**, and **never let a fluent answer stand in for evidence**.

---

## Chapter 4: Document intelligence and an agentic AP platform on Azure (2025–2026)

![2025–26: agentic Accounts Payable on Azure](IMG/scene-azure-c.png)

At Bradsol I moved from "AI features" to **owning a platform end to end**: an agentic **Accounts Payable and procurement automation** system, from architecture to production deployment.

![An agentic Accounts Payable platform I owned end to end](IMG/ap.png)

How it works:

1. **Email ingestion.** An Outlook poller runs every 5 minutes, classifies incoming mail and routes invoices (around 10+ per cycle) into the pipeline. Manual email triage disappeared.
2. **PDF extraction.** **Azure Document Intelligence** OCR feeds **GPT-4o** structured extraction for headers, line items, tax fields and supplier metadata: **92%+ accuracy** across images, tables and free text.
3. **Orchestration.** A **LangGraph supervisor–child agent** framework with reward-based task routing, running on **Celery + Redis** event-driven pipelines.
4. **Reconciliation.** 2-way (Invoice vs PO) and 3-way (Invoice vs PO vs GRN) matching with tolerance thresholds and anomaly flags.
5. **Human in the loop.** Confidence ≥ 90% is auto-approved; below 90% goes to a person. No silent guesses.
6. **ERP-ready output** with a full audit trail.

Around that core I built the product: a **Command Center** dashboard (volumes, auto-match rate, throughput, pipeline health), a **procurement intelligence** engine that turns free-text requests into structured purchase recommendations, a **benchmarking suite**, and an **AP Copilot** so finance teams can ask about live processing state in plain language. The SaaS layer added **RBAC, multi-tenant company/user/credit management and agent governance policies**, and **Langfuse + RAGAS** kept the agents observable.

The result: **70% less manual processing effort** across ingestion, extraction, reconciliation and ERP posting.

The same playbook carried over to **airline invoice automation**: a supervisor agent routing documents to specialist child agents per service category (bus, car, hotel, insurance, visa, miscellaneous and more), each with its own field mapping and validation rules, using Azure Blob Storage for the document lifecycle.

![Airline invoices: one supervisor, specialist child agents](IMG/airline.png)

**What I learned:** the hardest part of document intelligence is not extraction. It's deciding **what happens when the system is not sure**, and making that visible.

---

## How I work with clients: PoCs, demos and trust

![PoC → client demo → production](IMG/scene-demo-c.png)

Across these roles my job grew from "write the code" to **technical owner**: architecture decisions, proofs of concept, client demos, and the hardening that turns a demo into a platform. This is the loop I follow:

![PoC → demo → production: the loop that earns client trust](IMG/delivery.png)

A few rules I hold myself to:

- **Demo the failure path, not just the happy path.** Clients trust a system more when they can see exactly what gets escalated and why.
- **Traces on from day one.** If I can't show what the agent did, I can't defend it in a client meeting.
- **Report numbers with what they prove.** "92% extraction accuracy" and "70% less manual effort" measure different things; mixing them up is how trust is lost.
- **Build product, not just pipelines.** Dashboards, a copilot and a one-click workflow are why people actually *use* the AI instead of working around it.

---

## Chapter 5: The question that changed my direction

Agents can call APIs, read documents and orchestrate whole workflows. But while building them I kept running into the same uncomfortable truth:

> An agent can call the right API with the wrong arguments, retrieve an outdated document, misunderstand a business exception, or report success when the downstream step failed.

So the question became:

## *Who validates the AI agent?*

![Who validates the AI agent? Four outcome states](IMG/turn.png)

![2026: who validates the agent?](IMG/scene-validate-c.png)

I built an **Agentic QA Validation Platform**: an independent layer that checks artifacts produced by AI agents and developers (SQL scripts, rule migrations, document mappings, pull requests) against the actual requirements in Jira. It classifies the work, runs only the relevant **deterministic validators**, adds an **AI review that explains but never overrides** a deterministic failure, and releases results only through an **evidence gate**.

A binary pass/fail was not enough, so every result is one of four states: **PASS, FAIL, BLOCKED** (a missing prerequisite, not a product defect) or **REVIEW REQUIRED** (a human must decide).

My favourite lesson came from a small case: the validator found a **31-character** source value mapped into a **30-character** field. A real mismatch! But investigation showed it was a deliberate agent test, not a production defect. **Detecting an inconsistency is not proving a defect.** Context decides the outcome.

---

## Chapter 6: QA Scope Intelligence, agents that prove their work (2026)

In my current role (AI quality engineering for an enterprise Safety Data Sheet and regulatory-label product), every customer has their own SQL scripts, reports, templates, interfaces and labels. On every release, QA must prove all of them still work. That used to be **eleven manual handoffs**. I built **QA Scope Intelligence** to make it one selection: *client + release*.

![QA Scope Intelligence: eight governed stages](IMG/qascope.png)

- **11 configurable specialist agents and 7 governed tools**, each agent with least-privilege access. Agents are stored **as data**, not hard-coded, and every stage snapshots the configuration it used (174 stage executions recorded), so any past result is reproducible.
- **8 gated stages**: impact discovery, confirmation review, test generation, human test approval, execution, QA verification, evidence report and human sign-off.
- **Execution robots** that do real work: SQL validation, a web label-generator robot and a desktop robot, routed by object type.
- **Database safety**: interface tests run in rollback mode with **residue proof**, because rollback restores rows but not identity counters.
- **Autonomous operations**: blocked work is explained, watched and resumed automatically when safe.
- Built with **LangGraph + Langfuse** on an open-weight model behind a corporate gateway.

In a reference run against a real customer UAT environment: **278 cases, 262 PASS (94.2%), 14 REVIEW, 2 FAIL**. Both failures were genuine defects in the customer's own scripts, found through evidence. The 14 reviews were kept for human judgement instead of being quietly turned into passes.

![Every number answers: can someone else verify this without me?](IMG/evidence.png)

The part I'm proudest of is the **evidence chain**: 386 unique re-runnable SQL queries, a 301-page evidence dossier and a 388-page walkthrough, 44/44 Zephyr entries matched on read-back, and 161 files archived with SHA-256 checksums before the environment was decommissioned. Around it: 625 automated platform tests, 0 axe-core accessibility violations on 18 screens, 62/62 SQL Server regression cases and 27/29 translation cases verified.

I also built a **Regression AI Command Center** (Django, React, CrewAI) that keeps **confirmed facts** apart from **AI hypotheses** until verification connects them, and a governed coding workflow (the "Ralph Loop") with `AGENTS.md`, isolated worktrees and push gates. That's the shift from AI as a code generator to AI as a governed engineering assistant.

---

## The failures that taught me the most

| What happened | What I learned |
|---|---|
| A desktop test "failed login" | It was an inactive window. Inspect session, foreground window and process before retrying. |
| A test found a mismatch that wasn't a defect | A real mismatch inside a deliberate test is not a product bug. Context decides. |
| An agent couldn't prove an expected result | Ask for review. Never manufacture certainty. |
| Rollback "cleaned up" a test | Rows came back, identity counters didn't. Safe testing must account for both. |
| The suite passed but the pipeline failed | Every stage must report its own outcome. |
| The environment was about to be switched off | Results that vanish are not evidence. Archive with checksums. |

---

## Never stop learning: certifications and community

![Hyderabad: never stop learning](IMG/scene-learning-c.png)

I learn in public and in rooms full of people smarter than me.

![Certifications, workshops and community](IMG/learning3.png)

**Certifications:** Azure AI Apps and Agents Developer Associate (Microsoft) · Claude Network Partner (Anthropic) · LangChain & Vector Databases in Production (Intel) · Multi-Agent AI Systems (CrewAI) · ChatGPT for Business (OpenAI) · Build Chat Applications with OpenAI and LangChain (365 DataScience) · RAG for Production with LangChain & LlamaIndex (Intel / Activeloop) · Data Software Engineering (IBM).

**Events:** Microsoft Global Fabric Day 2026 (AI Foundry, observability) · Grafana & Friends Hyderabad 2026 (OpenTelemetry and agent accountability) · NVIDIA Nemotron 3 Super workshop at IIIT Hyderabad (MoE, vLLM, TensorRT-LLM) · DevDay IIITH (multi-agent systems with LangGraph and MCP) · Google Cloud AI community sessions · the Agentic Premier League Challenge, where I built an Election Intelligence Dashboard on Gemini / Vertex AI.

---

## Side quests: building in public

![Nights and weekends: building in public](IMG/scene-sidequests-c.png)

Evenings and weekends are for shipping small, real things across clouds and tools I don't use at work: AWS Strands and AgentCore, Sentry, Twilio, Hugging Face, Kaggle GPUs.

![Side quests](IMG/sidequests.png)

- **ITR Desk**: an Indian income-tax agent on an open-weight model, every model and tool call traced in Sentry. [Read it](https://dev.to/sridhar_s_dfc5fa7b6b295f9/we-climbed-everest-with-an-open-weight-tax-agent-and-sentry-traced-every-step-2jb)
- **Calm Summit**: a breathing game driven by live webcam vitals, consent first. [Read it](https://dev.to/sridhar_s_dfc5fa7b6b295f9/calm-summit-climb-a-mountain-with-nothing-but-your-breath-live-webcam-vitals-2i7m)
- **FloodLine**: a voice flood-risk hotline in English, Hindi and Tamil, backtested on 10 real Indian floods. [Code](https://github.com/radhirsh/floodline)
- **Practice Like You Play**: my NFL Big Data Bowl 2027 entry on Kaggle. [Writeup](https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/writeups/practice-like-you-play)
- **Name That LLM**: a Kaggle competition I'm working on now, fine-tuning Qwen3-8B with LoRA on free T4 GPUs.
- **Writing**: [The 2026 AI Engineer Field Guide](https://dev.to/sridhar_s_dfc5fa7b6b295f9/the-2026-ai-engineer-field-guide-rag-agents-langgraph-strands-mcp-agentcore-foundry-5522) and [Stop Writing Agent Loops: a guide to agent harnesses](https://dev.to/sridhar_s_dfc5fa7b6b295f9/stop-writing-agent-loops-a-practical-guide-to-agent-harnesses-strands-claude-agent-sdk-deep-bd5).

---

## What five years taught me

If you build agentic systems, this is the blueprint I'd hand you:

![My ten-step blueprint for agentic systems people can trust](IMG/blueprint.png)

1. **Start with the business outcome.** Define success before choosing a framework.
2. **Identify authoritative evidence**: the documents, databases and systems that define "correct".
3. **Separate deterministic and AI work.** AI for ambiguity; code for exact rules.
4. **Give each agent only the tools it needs.**
5. **Make workflow state explicit**: done, failed, retryable, waiting for approval.
6. **Preserve execution evidence**: inputs, configs, tool results, artifacts.
7. **Validate independently.** The component that did the work is never the only judge of it.
8. **Distinguish failure categories**: defect, automation failure, environment blocker, missing evidence, needs review.
9. **Make recovery safe**: bounded retries, idempotent operations, explicit stop conditions.
10. **No evidence, no "done".**

## If you're starting your own journey

- **Don't skip the boring foundations.** SQL, Python, data cleaning and error handling are what I use most, even in agent work.
- **Build one thing end to end** rather than ten tutorials. Ownership teaches what courses can't.
- **Put observability in from day one.** Langfuse, LangSmith, Sentry, whatever: if you can't see it, you can't fix it or defend it.
- **Learn to say "REVIEW".** The most professional thing an AI system (or an engineer) can do is admit uncertainty clearly.
- **Write about what you build.** It's the fastest way to find the gaps in your own understanding.

I no longer see an AI agent as the whole solution. It's one component of a larger system that has to understand the requirement, find the right evidence, act within its permissions, catch its own failures and leave enough behind for someone else to check its work.

The question I keep working on:

> **Can AI perform this task reliably, demonstrate that the result is correct, and explain what happened when it could not?**

Thanks for reading my story. If any chapter matches where you are right now, tell me in the comments: I'm happy to share what helped me at that stage. 🙌

*Customer names and internal environments in this post are generalised; every number is a reported measurement from the work described. The anime-style illustrations are hand-drawn SVG of me, made for this post.*
