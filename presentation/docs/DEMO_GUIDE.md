# Demo Setup Guide — Agent Workshop

A step-by-step guide to get the UI running for a team demo, as simply as possible.

> **What this is:** a FastAPI app that serves a web UI walking through the building blocks of AI agents (stateless LLM → memory → tools → web search → RAG → planning → full agent). The `start.sh` script does almost all the work for you.

> **Provider note:** this app is wired for **Azure OpenAI** (not the public OpenAI API). All modules use the `AzureOpenAI` client and call your `gpt-4o` deployment.

---

## Prerequisites (one-time)

| Requirement | Check it | Notes |
|---|---|---|
| **Python 3.10+** | `python3.12 --version` | The pinned `fastapi`/`uvicorn` require 3.10+. `start.sh` auto-selects the newest installed interpreter (3.10–3.13); your `3.9.6` is too old and is skipped. |
| **Azure OpenAI access** | — | Required. You need an Azure OpenAI resource with a `gpt-4o` chat deployment, plus its key, endpoint, and API version. |
| **ngrok** *(optional)* | `command -v ngrok` | Only needed if you want a public URL for remote teammates. Not installed yet. |

You do **not** need to install Python packages by hand — `start.sh` creates a virtual environment and installs everything from `requirements.txt` automatically.

---

## Step 1 — Add your Azure OpenAI credentials

The app reads its config from a `.env` file (gitignored, never committed). If you don't have one yet, create it from the template:

```bash
cd /Users/daniel.mazhbits/c-projects/agent_workshop-forked
cp .env.example .env
```

Then open `.env` and fill in your Azure values:

```
AZURE_OPENAI_API_KEY=your-azure-openai-key
AZURE_OPENAI_ENDPOINT=https://<your-resource>.openai.azure.com/
AZURE_OPENAI_API_VERSION=2025-04-01-preview
AZURE_OPENAI_CHAT_DEPLOYMENT=gpt-4o
```

> 💡 `AZURE_OPENAI_CHAT_DEPLOYMENT` is the **deployment name** you created in the Azure portal — not an OpenAI model id. On Azure, the `model=` argument in the code is sent as this deployment name. Make sure it matches a deployment that exists in your resource (here, `gpt-4o`).

---

## Step 2 — Start the server

```bash
./start.sh
```

This single command will:
1. Create the `.venv` virtual environment (first run only)
2. Install all dependencies
3. Start the server at **http://127.0.0.1:8000**
4. Open the UI in your browser automatically (after ~2 seconds)

Leave this terminal running for the whole demo. **Press `Ctrl+C` to stop.**

> First run takes ~30–60s to install dependencies. Later runs are instant.

---

## Step 3 — Verify it's working

When the browser opens you should see the **Agent Workshop** UI with a `🤖` header and a `STEP 1 — STATELESS LLM` badge.

Quick smoke test before the demo:
1. Type a message in the chat and send it → you should get a reply. *(If you get an error, your Azure key/endpoint/deployment is wrong or missing — see Troubleshooting.)*
2. Click **💡 What is an Agent?**, **🧠 Planning**, and **🤖 Agent** in the header — confirm all pages load.
3. On the Agent page, try a stock ticker (e.g. `AAPL`) to confirm the multi-step agent runs end-to-end.

If those three work, you're ready. ✅

---

## Step 4 (optional) — Share a public URL with remote teammates

If teammates aren't on your machine, expose the app via ngrok:

```bash
# One-time setup
brew install ngrok/ngrok/ngrok
ngrok config add-authtoken <your-token>   # free token at https://ngrok.com

# Then launch in share mode
./start.sh --share
```

This prints a public `https://...ngrok...` URL (also copied to your clipboard) that you can paste into your team chat. Anyone with the link can use the UI live.

> For an **in-person / screen-share demo, skip this entirely** — plain `./start.sh` is all you need.

---

## Recommended demo flow

Walk the modules top-to-bottom — each builds on the last:

1. **Stateless LLM** — ask something, then a follow-up; show it has no memory.
2. **Memory** — repeat; now it remembers context.
3. **Tools** — ask a math/date question; show the function call.
4. **Web Search** — toggle it on and ask a current-events question; live **DuckDuckGo** results are fetched (no API key) and the model grounds its answer on them, with source URLs. *(DuckDuckGo's free endpoint can occasionally rate-limit; on failure it shows a graceful "[Web search failed…]" note instead of crashing — just retry.)*
5. **RAG** — ask about an employee (fictional demo data in `rag.py`).
6. **Planning** — show zero-shot vs chain-of-thought vs ReAct on the same task.
7. **Agent** — run a stock ticker; watch Plan → Execute → Synthesise → Verify.

---

## Troubleshooting

| Symptom | Fix |
|---|---|
| Chat returns an error / 401 | Bad Azure key. Confirm `AZURE_OPENAI_API_KEY` in `.env` has no quotes/spaces, then restart `./start.sh`. |
| Error mentions `DeploymentNotFound` / 404 | `AZURE_OPENAI_CHAT_DEPLOYMENT` doesn't match a deployment in your resource, or `AZURE_OPENAI_ENDPOINT` is wrong. Verify both in the Azure portal. |
| "[Web search failed…]" message | DuckDuckGo rate-limited or unreachable. Retry the query; if it persists, check your network. Web search uses the `ddgs` package (no API key). |
| `port 8000 already in use` | Something else is on 8000. Run `./start.sh --port=8001` (UI opens on the new port). |
| `permission denied: ./start.sh` | `chmod +x start.sh` then retry. *(Already executable on your machine.)* |
| Browser didn't open | Manually visit **http://127.0.0.1:8000**. |
| `ngrok not found` (share mode) | Install it: `brew install ngrok/ngrok/ngrok`, then `ngrok config add-authtoken <token>`. |
| Want to reset everything | `rm -rf .venv` then `./start.sh` rebuilds it clean. |

---

## TL;DR

```bash
cp .env.example .env       # then fill in your Azure key, endpoint, version & deployment
./start.sh                 # builds venv, installs deps, opens the UI
```

That's it — two commands and you're demoing.
