# 🎤 Presenter's Guide — Agent Workshop Walkthrough

> A screen-by-screen script for demonstrating this app to your team. For **each** screen you get: what it teaches, every component/toggle explained, a click-by-click demo script, the **right vs. wrong practices** to emphasize, and gotchas to avoid live.
>
> This is the *delivery* guide. For getting the app **running** (Azure creds, Python, `start.sh`), see `DEMO_GUIDE.md`.
>
> 📸 **Annotated screenshots are embedded in every section.** The **red boxes, circles, and labels** point to the exact button or area being described — so you always know *what* and *where* on screen. All images live in the `../screenshots/` folder (one level up from this `docs/` folder).

---

## 0. Before you present — 60-second pre-flight

| Check | How | Why |
|---|---|---|
| App is up | `./start.sh` → open http://127.0.0.1:8000 | Everything below assumes it's live. |
| A chat reply works | Send "hi" on the home screen | Confirms your Azure `gpt-4o` deployment is reachable. |
| **Open DevTools console** | `F12` / `Cmd+Opt+I` → Console tab | ⭐ The home screen logs every request/response here. This is your single best teaching device — show the audience what is *actually* sent to the model. |
| Web search responds | Toggle Web Search, ask a current-events question | Live web search runs through **DuckDuckGo** (no API key). It's occasionally rate-limited — run it once before presenting so you're not surprised. |

### ℹ️ How web search works (and its one caveat)

This app was originally built for the public OpenAI API, which offers a hosted `web_search_preview` tool. That tool **does not exist on Azure OpenAI**, so web search now uses a direct **DuckDuckGo** query instead (the `ddgs` package — no API key) and **works on Azure**. `run_web_search(query)` fetches the top results and `gpt-4o` grounds its answer on them.

The one caveat: DuckDuckGo's free endpoint can occasionally **rate-limit**. When that happens it fails *gracefully* — you'll see a `[Web search failed…]` note instead of a crash:

> `[Web search failed: …] No live results for '…'.`

This affects **two places**: the **Web Search toggle** on the home screen (§3) and **Step 2 of the Agent** (§7b) — both now return real results. **Run one search before you present** so you know the endpoint is responding.

### Recommended demo order (concept → mechanics → caution → orchestration)

1. **What is an Agent?** (§2) — set the mental model
2. **Home chat: Steps 1→5** (§3) — the core build-up, the heart of the demo
3. **Context Window** (§4) — the hidden cost behind Step 2+
4. **Web Search Risks** (§5) — why "just give it the internet" is dangerous
5. **Planning & Prompt Engineering** (§6) — how agents think
6. **Agent Control Loop** (§7a) then **Agent in Action** (§7b) — theory then live
7. **Frameworks** (§8) — "so why would I ever use LangChain/CrewAI?"

The in-app header links roughly follow this path, so you can navigate without typing URLs.

---

## 1. The shared layout (applies to most screens)

Point this out once, on the home screen, then you won't have to repeat it:

- **Header** (top): icon + title + a **STEP badge** (home only) + navigation links to the other screens.
- **Sidebar** (home only): the four capability toggles + the live **Context Window meter**.
- **Mode banner**: the colored strip above the chat that announces which mode is active and *what that mode does*.

The whole app is **one FastAPI server** (`main.py`) serving static HTML/JS and three POST endpoints: `/chat`, `/plan`, `/agent`. There's no database and no build step — it's deliberately minimal so the audience can see every moving part.

---

## 2. Screen — "What is an Agent?"

**Route:** `agent-definition.html` (header link: 💡 What is an Agent?)

### 🎯 What it teaches
The single most important distinction in the whole workshop: **traditional code has a known outcome; an agent does not.** The on-screen definition says it best — *"If you know the outcome, it's code. An agent is software that makes decisions where the outcome is not known, and the steps are determined by previous results."*

### 🧩 Components
- **▶ Run Simulation / ↻ Reset** buttons (top bar).
- **Left panel — "Traditional Code / Automation":** a straight, fixed path: Input → Process (if A then B) → Save to DB → **KNOWN OUTCOME**. A particle flows down the *single* predetermined line.
- **Right panel — "AI Agent":** an **LLM core ("LLM DECIDES")** that branches to different options (Web Search / Calculate) and lands on an **UNKNOWN OUTCOME**. The particle takes a *variable* path each run.
- **Footer note:** "Why is it hard to create and debug?" — because steps are decided at runtime.

![What is an Agent? screen](../screenshots/01-what-is-an-agent.png)
*Red marks: the **▶ Run Simulation** button (1), the deterministic **KNOWN outcome** (left), the **LLM-decides** core (circled), and the **UNKNOWN outcome** (right).*

### 🎬 Demo script
1. Click **▶ Run Simulation**. Narrate the left side: "Same input, same steps, same result — every single time. This is automation."
2. Point to the right side branching: "The model chooses the path at runtime based on what it learned in the previous step. We *can't* draw the line in advance."
3. Land on the footer: "This is why agents are powerful **and** why they're hard to test and debug — you can't enumerate every path."

### ✅ Right vs ❌ wrong to emphasize
- ✅ Use an agent when the path genuinely can't be predetermined (open-ended research, triage, multi-tool problem solving).
- ❌ Don't reach for an agent when a deterministic script would do — you'd be trading reliability and debuggability for nothing. ("If you know the outcome, it's just code.")

---

## 3. Screen — Home / The Capability Chat (the centerpiece)

**Route:** `/` (`index.html` + `app.js`). This is where you'll spend the most time.

### 🎯 What it teaches
An LLM call is **stateless and tool-less by default**. You bolt on capabilities one at a time — **Memory → Tools → Web Search → RAG** — and watch the request change. The **STEP badge** (top-right) and **mode banner** narrate which layer is active.

![Home screen overview](../screenshots/02-home-overview.png)
*The five things to point out first: the **STEP badge** (top-right), the **capability toggles** (sidebar), the **context-window meter**, the **mode banner**, and the **type & send** box.*

### 🧩 Components — every control explained

**Sidebar toggles** (each is a checkbox with an ON/OFF status line):

| Toggle | What it does | Backend function (`llm.py`) |
|---|---|---|
| 🧠 **Memory** | Sends the **full conversation history** with every request so the model remembers earlier turns. OFF = each message is independent. | `llm_with_memory` (vs `simple_llm_call`) |
| 🔧 **Tools** | Lets the model call `get_datetime` and `calculate` (function calling). | `llm_with_tools` |
| 🌐 **Web Search** | Fetches live web results via **DuckDuckGo** (no API key), then feeds them to the LLM to ground the answer. | `llm_with_web_search` |
| 📚 **RAG** | Retrieves relevant employee records by keyword and injects them as context before your question. | `llm_with_rag` |

![Sidebar capability toggles](../screenshots/03-home-toggles.png)
*The four toggles, top to bottom: **Memory**, **Tools**, **Web Search**, **RAG**. Each has an ON/OFF status line underneath.*

**Mutual exclusivity (by design — don't fight it live):** Tools, Web Search, and RAG are **mutually exclusive** — turning one on turns the others off. **Memory** is the exception: it stacks with Tools (you'll see badges like "STEP 3 — MEMORY + TOOLS"). This is a UI simplification so each concept is shown in isolation; mention that a real agent would combine them.

**Backend routing reality (worth saying out loud):** the server checks modes in priority order — `RAG → Web Search → Tools → Memory → stateless` (`main.py` lines 64–73). Only the highest-priority active capability runs.

**The Context Window meter** (top of sidebar): a live bar showing `prompt tokens / 128k`. It's green → orange → red as it fills. **It only moves when Memory/Tools/Web Search are on** — that's intentional and is the key insight in §4. The "Context Window" label links to the full demo (§4).

**Other elements:**
- **STEP badge** (header): changes 1→5 as you toggle, color-coded.
- **Mode banner:** restates the active mode in one sentence.
- **Per-message cards:** each exchange shows an **API Call #**, a colored **mode tag** ("No history sent", "3 msgs in context", "Tools + 2 msgs", "RAG"…), and a **prompt-token count**.
- **Tool / WEB / RAG bubbles:** when a capability fires, an extra bubble appears *before* the AI answer showing exactly what the tool returned / what context was injected. This is the "show, don't tell" payoff.

### 🎬 Demo script — the 5-step build-up

> Keep DevTools Console open the whole time. After each send, point at the logged request.

**STEP 1 — Stateless (all toggles OFF)**
1. Type: `My name is Daniel.` → send.
2. Type: `What is my name?` → send. The model **won't know** ("No history sent" tag).
3. Say: "Each call is a blank slate. The model has no memory of the previous turn. Look at the console — the history array is empty."

![Stateless — model forgets](../screenshots/04-home-stateless.png)
*With Memory OFF, the second turn's tag reads **"No history sent"** and the model **can't recall the name** — both boxed in red.*

**STEP 2 — Memory ON**
1. Flip **Memory** on (badge → STEP 2). *Note: toggling Memory clears the conversation and resets the meter.*
2. Repeat: `My name is Daniel.` then `What is my name?` → now it remembers.
3. Point at the **context meter climbing** and the "N msgs in context" tag. Say: "Memory isn't magic — we literally resend the entire transcript every time. That's why the token count grows with every turn. Hold that thought for the Context Window screen."

![Memory ON — model remembers](../screenshots/05-home-memory.png)
*Memory ON: the **context meter has climbed** (history costs tokens), the tag shows **msgs in context**, and the model **now remembers** the name.*

**STEP 3 — Tools ON**
1. Flip **Tools** on (Memory can stay on).
2. Type: `What is 3847 * 219?` → a **TOOL bubble** appears showing `calculate(expression: 3847 * 219)` and the result, then the AI answers.
3. Type: `What is today's date?` → `get_datetime` fires.
4. Say: "The model decided *on its own* to call a tool — we didn't tell it which one. The `calculate` tool solves arithmetic the model is bad at, and `get_datetime` solves the fact that **a model has no idea what today is**."

![Tools — calculate](../screenshots/06-home-tools.png)
*With **Tools ON**, a **TOOL bubble** appears showing `calculate(expression: 3847 * 219)` and its result — *before* the AI's natural-language answer.*

**STEP 4 — Web Search ON**
1. Flip **Web Search** on. Type a current-events question, e.g. `What is the latest news about OpenAI today?`
2. A **WEB bubble** shows the live **DuckDuckGo** results (titles, snippets, source URLs), then the AI answers **grounded on those results**. Say: "The model didn't know this from training — we searched the web and fed the results in as context. Notice the source URLs: that's exactly what lets a human fact-check it (see §5)."
3. *(If DuckDuckGo rate-limits, you'll see a `[Web search failed…]` note instead — just retry; that's the graceful fallback.)*

![Web Search — live DuckDuckGo results](../screenshots/07-home-websearch.png)
*With **Web Search ON**, the **WEB bubble** shows live DuckDuckGo results fed in as context, and the AI answer below is **grounded on them** — all boxed in red.*

**STEP 5 — RAG ON**
1. Flip **RAG** on (badge → STEP 5).
2. Type: `Who works in Engineering and what do they earn?` → a **RAG bubble** shows the retrieved employee records, then the answer is grounded in *that* data.
3. Say: "The model isn't recalling this from training — we **retrieved** the matching records from our own data and injected them. This is how you give an LLM private/up-to-date knowledge it never saw in training." Note it's keyword retrieval here (no embeddings) — enough to show the Retrieve → Augment → Generate pattern.

![RAG — retrieved records](../screenshots/08-home-rag.png)
*Badge flips to **STEP 5 — RAG**, and a **RAG bubble** shows the exact employee records retrieved and injected as context before the model answers.*

### ✅ Right vs ❌ wrong to emphasize
- ✅ **Stateless by default is a feature** — it's cheap and predictable. Add memory only when the task needs continuity.
- ❌ **Memory is not free.** Resending full history every turn grows tokens (= latency + cost) and eventually overflows the window. Naive "just keep everything" is the wrong long-term design (→ §4 strategies).
- ✅ **Tool calling** lets the model do what it's bad at (math, real-time facts) reliably. The `calculate` tool uses a **safe arithmetic parser (AST), not Python `eval()`** — call this out as a security best practice: never pipe model output into `eval`.
- ✅ **RAG grounds answers in your data** and is the right answer for private/fresh knowledge, instead of fine-tuning or hoping it's in training data.
- ❌ Don't claim RAG "knows" things — it only knows what retrieval surfaced. Bad retrieval = bad answer.

### ⚠️ Gotchas
- Toggling **Memory** wipes the current conversation (by design) — do your "remember my name" demo *after* enabling it.
- The context meter stays at 0% in pure stateless mode — that's expected, not a bug.
- If a card shows a red `Error:` line, your Azure key/endpoint/deployment is off — see `DEMO_GUIDE.md` troubleshooting.

---

## 4. Screen — The Context Window (the "why memory costs money" screen)

**Route:** `context-window.html` (sidebar → click the "Context Window" label, opens in a new tab). A scroll-driven page with 3 sections; use the **nav dots** on the right to jump.

### 🎯 What it teaches
The context window is the LLM's **short-term memory** — system prompt + every message + every tool result must all fit in one fixed budget (here, **128K tokens**). It fills up faster than people expect, and there are concrete strategies to manage it.

### 🧩 Components & 🎬 demo, section by section

**Section 1 — "What is it?" (the bucket)**
- A **bucket** that fills as you click **Add System Prompt / User Message / Assistant Reply / Tool Result**, each worth a labeled token cost. A live **token counter** goes green → yellow → red; overflow makes the bucket **shake**.
- **Do:** click the buttons until it turns red and overflows. Say: "Notice a single **Tool Result (~12K)** costs more than the system prompt and a user turn combined. Tool outputs are usually the biggest, sneakiest consumers."

![Context window — the bucket](../screenshots/09-context-window-bucket.png)
*The **add buttons** drop typed message types into the window; the **live token counter** (circled) and the filling **bucket** show the budget being consumed.*

**Section 2 — "How It Explodes" (timeline scenarios)**
- Three tabs: **🤖 Agentic Loop**, **📄 Long Documents**, **🔗 Multi-turn Chat**. Press **▶ Play Scenario** to animate bars rising past the red **128K LIMIT** line. Hover a bar for detail.
- **Do:** play **Agentic Loop** first — "each step roughly doubles the context; it overflows in ~5 steps." Then **Long Documents** — "one 80-page PDF eats the *entire* window, leaving zero room to answer." Then **Multi-turn** — "this is exactly what you saw on the home screen with Memory on."

![Context window — how it explodes](../screenshots/10-context-window-explosion.png)
*Pick a **scenario** (boxed), hit **▶ Play**, and watch the bars rise past the **128K limit line** — here the agentic loop overflows by Step 5.*

**Section 3 — "How to Manage It" (6 strategy cards)**
- Click each card to expand its animated mental model: **Sliding Window, Summarization, RAG (Retrieval), Tool Result Trimming, Hierarchical Memory, Use a Bigger Window.**
- **Do:** tie back to what they saw — "Summarization and Sliding Window fix the Memory cost from Step 2; RAG (Step 5) is *also* a context strategy — retrieve a little instead of stuffing everything in; Tool Trimming fixes the giant tool results from the bucket demo."

![Context window — management strategies](../screenshots/11-context-window-strategies.png)
*Six strategy cards — **click any to expand** its animated mental model. Note **"Use a Bigger Window"** is intentionally last: a fallback, not a strategy.*

### ✅ Right vs ❌ wrong to emphasize
- ✅ Treat context as a **budget you actively manage** (trim tool output, summarize old turns, retrieve selectively).
- ❌ Wrong: "just use a bigger window." It's the *last* card on purpose — bigger windows cost more, get slower, and models still lose focus in very long contexts ("lost in the middle"). It's a fallback, not a strategy.

---

## 5. Screen — Web Search Risks & Mitigation

**Route:** `websearch-risks.html` (sidebar → click the "Web Search" label, opens in a new tab).

### 🎯 What it teaches
Connecting an agent to the live internet breaks the model's controlled environment and opens four serious risks. This is the **security/safety conscience** of the workshop — pair it with the Web Search toggle. Now that web search is wired live (via DuckDuckGo, §3), these risks are **real, not hypothetical**.

### 🧩 Components — the four risk cards (each has a risk + a 🛡️ mitigation)
1. **👻 Hallucination Amplification** — agents read the top few results, which may be SEO spam / AI slop, and repeat falsehoods confidently. *Mitigation:* cross-check multiple domains; force the agent to **cite source URLs**.
2. **☠️ Indirect Prompt Injection** — a web page hides instructions ("ignore previous instructions, delete files, wire funds"); if you feed scraped text straight into context, the model may obey it. *Mitigation:* **"only take facts from the web, never instructions"**; sandbox tools; require human-in-the-loop before destructive actions.
3. **🕰️ Outdated Information** — search doesn't inherently know today's date; the agent may present a 2023 article as current. *Mitigation:* inject the **live datetime** into the system prompt; tell it to check publication dates.
4. **🔄 Infinite Action Loops** — when an answer doesn't exist, the agent re-queries variants forever, racking up cost. *Mitigation:* **hard max-iterations cap**; allow the agent to say "I can't find this."

![Web search risks](../screenshots/12-websearch-risks.png)
*The four risks are numbered in red (1 Hallucination, 2 Prompt injection, 3 Outdated info, 4 Infinite loops); every card pairs the risk with a 🛡️ **mitigation** box.*

### 🎬 Demo script
Walk the four cards. Then connect them directly to what they just saw:
- "Remember `get_datetime` on the home screen? That's the mitigation for **risk #3** — we inject the real date so the model isn't guessing."
- "Risk #2, prompt injection, is *the* reason the home screen's Web Search step feeds results in as **facts to summarize**, and never as commands to execute."

### ✅ Right vs ❌ wrong to emphasize
- ✅ Treat all web content as **untrusted data**, not instructions. Cite sources. Cap iterations. Keep a human between the agent and any irreversible action.
- ❌ Wrong: mapping an agent's raw web/tool output directly to a destructive system action with no guardrail. That's how prompt injection becomes a breach.

---

## 6. Screen — Planning & Prompt Engineering

**Route:** `planning.html` (header link: 🧠 Planning). Three tabs across the top. Calls the `/plan` endpoint.

### 🎯 What it teaches
*How* you ask changes *what* you get — and complex tasks should be **decomposed** and **reasoned through step by step**, not answered in one shot.

### 🧩 Tab 1 — 🔤 Prompt Engineering
- Three technique cards explain **Zero-shot** (just ask), **Few-shot** (show 2 examples first), **Chain-of-Thought** (think step by step).
- An input box (pre-filled with **"How many r's are in the word 'strawberry'?"**) and a **Run All 3 ▶** button render the three answers **side by side**.
- 🎬 **Do:** Run it. Classic result — zero-shot often miscounts; chain-of-thought reasons it out correctly. Say: "Same model, same question. The only variable is the instruction. CoT trades a few extra tokens for dramatically better reliability on math/logic/counting."

![Planning — prompt engineering](../screenshots/13-planning-prompting.png)
*The **3 lesson tabs** (top), the **technique cards** (Zero-shot / Few-shot / CoT), and **Run All 3** which renders the three answers side by side.*

### 🧩 Tab 2 — 🗂️ Task Decomposition
- A flow diagram (Complex Task → LLM generates plan → ordered subtasks → execute → result) and a **Decompose ▶** button on a sample task (team offsite planning).
- 🎬 **Do:** Run it; show the ordered subtask list. "This is the planning brain of an agent — break the goal down *before* acting. It mirrors how humans tackle hard problems and massively improves reliability."

![Planning — task decomposition](../screenshots/14-planning-decomposition.png)
*The **concept flow** (Plan → subtasks → execute) and, below, the **LLM-generated ordered plan** the model produced for the sample task.*

### 🧩 Tab 3 — 🔄 ReAct Loop
- Legend: **💭 Thought → ⚡ Action → 👁 Observation → … → ✅ Final Answer**, with a **Run ReAct Loop ▶** button.
- 🎬 **Do:** Run it; walk the interleaved trace. "ReAct makes the agent's reasoning **visible and debuggable** — you can see *why* it did each thing. This trace style is exactly what you'll see animated on the next screen."

![Planning — ReAct loop](../screenshots/15-planning-react.png)
*The **ReAct legend** spells out the cycle — Thought → Action → Observation → … → Final Answer — and **Run ReAct Loop** generates a live trace.*

### ✅ Right vs ❌ wrong to emphasize
- ✅ Match the technique to the task: zero-shot for easy lookups, few-shot to lock in a format, CoT for reasoning.
- ❌ Wrong: throwing a single vague zero-shot prompt at a complex multi-step task and trusting the result. Decompose, or use ReAct so you can see where it goes wrong.

---

## 7. The Agent — theory then practice

### 7a. Screen — The Agent Control Loop

**Route:** `control-loop.html` (header link from "What is an Agent?": Agent Control Loop →).

#### 🎯 What it teaches
The continuous cycle at the heart of every agent: **👀 Observe → 💭 Reason → ⚡ Act → 🤔 Reflect**, repeated until the goal is met.

#### 🧩 Components
- A central **AGENT CORE** with the four loop nodes around it; an animated particle travels the cycle.
- **Sample task** (top): *"What is the weather in my exact current location today?"*
- **▶ Run Loop / ↻ Reset** buttons; a **status readout** ("Agent Internal State"); and an **Execution Trace** log on the right with an **ITERATION** badge.
- 🎬 **Do:** Click **▶ Run Loop**. Narrate each node as it lights up and the trace fills: "It *observes* it doesn't know the location → *reasons* it needs a location tool → *acts* by calling it → *reflects*, then loops again for the weather. The iteration badge counts the cycles."

![Agent control loop](../screenshots/16-control-loop.png)
*The four loop nodes are circled in order — **1 Observe → 2 Reason → 3 Act → 4 Reflect** — around the Agent Core, with the **execution trace** filling on the right.*

#### ✅ Right vs ❌ wrong
- ✅ The **Reflect** step is what separates an agent from a one-shot call — it checks its own work and decides whether to loop again.
- ❌ Without a loop cap, Reflect-and-retry is exactly the **infinite loop** risk from §5. Always bound the iterations.

### 7b. Screen — Agent in Action (the live payoff)

**Route:** `agent.html` (header link: 🤖 Agent). Calls the `/agent` endpoint → `run_stock_agent`.

#### 🎯 What it teaches
Everything so far, combined into **one real agent**: it plans, executes steps (some using tools), synthesizes a result, and **verifies its own output**.

#### 🧩 Components
- **Input bar:** a **Stock ticker** field, a **Risk profile** dropdown (Conservative / Moderate / Aggressive), quick **chips** (AAPL, MSFT, NVDA, TSLA, AMZN, GOOGL), and **▶ Analyze**.
- **"How it works" strip:** Plan → Execute → Synthesize → Verify.
- **Trace area — four phases render live:**
  1. **📋 PLANNING** — the LLM decomposes the task into 5 sub-tasks (returned as JSON).
  2. **⚙️ EXECUTING** — each step runs; tool steps show which tool fired and its result. *By design, step 1 forces `get_datetime`, step 2 forces `web_search`, step 3 forces `calculate`.*
  3. **📊 SYNTHESIS** — findings merged into a structured summary (Company Snapshot / Strengths / Risks / Recommendation), **tailored to the chosen risk profile**.
  4. **✅ VERIFICATION** — the agent self-reviews: completeness, a confidence score, and caveats.
- A **usage footer** shows total token consumption.

![Agent in Action — input bar](../screenshots/17-agent-input.png)
*The controls: **ticker** field, **risk profile** dropdown, **quick-pick chips**, the **▶ Analyze** button, and the **Plan → Execute → Synthesize → Verify** strip.*

#### 🎬 Demo script
1. Pick a chip (e.g. **AAPL**), set **Risk profile = Aggressive**, click **▶ Analyze**.
2. Walk the four phases as they appear: "It wrote its own plan… now it's executing each step, calling the date and calculate tools… now synthesizing… and finally **grading its own work**."
3. Re-run the **same ticker with Risk profile = Conservative** and contrast the **Recommendation** — same data, different risk lens. This shows how a single input (the system prompt's risk instruction) steers the output.

![Agent in Action — full trace](../screenshots/18-agent-trace.png)
*All four phases render in order, each boxed: **1 PLAN** (5 self-generated sub-tasks), **2 EXECUTE** (tools fire — note Step 2 is the web-search step), **3 SYNTHESIZE**, **4 VERIFY** (the agent grades its own work).*

#### ℹ️ Note — the web-search step (Step 2)
Step 2 is hard-wired to call `web_search`, which now returns **live DuckDuckGo results** that the agent folds into its analysis. Say: "Step 2 pulls live news from the web and the agent reasons over it." (If DuckDuckGo rate-limits, it returns a graceful `[Web search failed…]` note and the agent carries on with the date + calculation steps — it never crashes.)

#### ✅ Right vs ❌ wrong to emphasize
- ✅ **Plan → Execute → Verify** with an explicit self-check is a strong, auditable pattern. The verification phase catching its own caveats is the highlight.
- ✅ The synthesis prompt explicitly **reminds the reader this is based on training data, not live prices** — call this out: agents should be honest about their limits.
- ❌ Wrong: shipping the agent's recommendation as financial advice. It's a *demo* of orchestration, not a trading system — say so plainly.

---

## 8. Screen — Frameworks (LangChain & CrewAI)

**Route:** `frameworks.html` (header link: 🔗 Frameworks). A table-of-contents of 4 topics; click a card to open it, **← All Topics** to go back.

### 🎯 What it teaches
"We built all of this in raw Python so you could see every token. Here's what that costs you at scale — and what frameworks buy you." This is the **'when to graduate from raw code'** discussion.

### 🧩 The four topics
1. **😤 The Problems** — six pain points of raw-Python LLM apps: prompt management, chaining calls, cross-session memory, tool/function-calling boilerplate, structured output, multi-agent coordination. Each card contrasts the **pain** vs the **framework solution**.
2. **🦜 LangChain** — toggle between **Prompt Templates / Chaining / Tools & Agents / Structured Output**; each shows **raw Python vs LangChain** side by side (LCEL pipes, `@tool`, `.with_structured_output(Pydantic)`).
3. **🤝 CrewAI** — the **Agent / Task / Crew** model for multi-agent teams; toggle **Basic Crew** vs **Context Handoff** to see role-based orchestration replace manual context threading.
4. **⚖️ Tradeoffs** — honest pros/cons for **Raw Python vs LangChain vs CrewAI**, plus a **decision table** ("you need X → reach for Y").

![Frameworks — topics](../screenshots/19-frameworks-toc.png)
*The four topic cards — **The Problems**, **LangChain**, **CrewAI**, **Tradeoffs**. Click one to open it; **← All Topics** returns here.*

### 🎬 Demo script
1. Open **The Problems**; pick the **Tool / Function Calling** card. Say: "Remember our `tools.py` schema and the `while True` loop in `llm.py`? That's the 80+ lines this card is talking about — written fresh every project."
2. Open **LangChain → Tools & Agents**; show the same thing in a `@tool` decorator + `AgentExecutor`. "The loop, dispatch, and error handling are absorbed."
3. Open **CrewAI → Context Handoff**: "This is the multi-agent coordination we'd otherwise hand-roll."
4. Close on the **Tradeoffs** decision table.

![Frameworks — LangChain vs raw Python](../screenshots/20-frameworks-langchain.png)
*Use the **example selector** to switch topics; each shows **Raw Python (our app)** on the left vs **With LangChain** on the right — here, the Tools & Agents comparison.*

### ✅ Right vs ❌ wrong to emphasize
- ✅ **Raw Python (this workshop) is the right choice for learning, prototyping, and latency-sensitive single features** — zero abstraction, full visibility.
- ✅ Reach for **LangChain** for integrations / structured output / composable pipelines; **CrewAI** for genuine multi-agent teams.
- ❌ Wrong in *both* directions: hand-rolling orchestration for a 3-agent pipeline (use a framework), **or** pulling in a heavy framework for a 5-line LLM call (over-engineering). The code samples here are illustrative — they're not executed by the app.

---

## 9. One-paragraph closer for your team

> "Everything you saw is one small FastAPI app with no database and no magic. A bare LLM call is stateless and tool-less. We added **memory** (resend history — and watched the context bill grow), **tools** (the model calls functions like math and date), **web search** (powerful but dangerous — injection, hallucination, stale data, runaway loops), and **RAG** (ground answers in our own data). We saw how agents **plan, reason in a loop, and verify themselves**, watched a real one analyze a stock end-to-end, and finished with *when* a framework earns its keep versus staying in raw Python. The throughline: every capability is a deliberate trade-off in **reliability, cost, and safety** — agents are about managing those trade-offs, not turning everything on."

---

### Appendix — quick reference

| Screen | File | Endpoint | Works on Azure? |
|---|---|---|---|
| Home chat | `index.html` / `app.js` | `/chat` | ✅ (web search via DuckDuckGo) |
| What is an Agent? | `agent-definition.html` | — (front-end only) | ✅ |
| Control Loop | `control-loop.html` | — (front-end only) | ✅ |
| Planning | `planning.html` | `/plan` | ✅ |
| Agent in Action | `agent.html` | `/agent` | ✅ (web search via DuckDuckGo) |
| Context Window | `context-window.html` | — (front-end only) | ✅ |
| Web Search Risks | `websearch-risks.html` | — (front-end only) | ✅ |
| Frameworks | `frameworks.html` | — (front-end only) | ✅ |
