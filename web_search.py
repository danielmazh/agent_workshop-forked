import os
from ddgs import DDGS
from dotenv import load_dotenv

load_dotenv()

# How many web results to fetch and feed into the LLM as grounding context.
WEB_SEARCH_MAX_RESULTS = int(os.getenv("WEB_SEARCH_MAX_RESULTS", "5"))


def run_web_search(query: str) -> str:
    """
    Live web search via DuckDuckGo (no API key required), which works on Azure.

    The hosted OpenAI `web_search_preview` tool is not available on Azure OpenAI,
    so we fetch results directly from DuckDuckGo instead. The contract is
    unchanged: this returns a plain string of web-grounded information (title,
    snippet, and source URL per result) that is then fed as context into our
    regular LLM pipeline, which produces the final answer.

    On failure we return an explanatory string instead of raising, so the
    workshop never crashes mid-demo.
    """
    try:
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=WEB_SEARCH_MAX_RESULTS))
    except Exception as exc:
        return f"[Web search failed: {type(exc).__name__}] No live results for {query!r}."

    if not results:
        return f"[No web results found for {query!r}.]"

    lines = [f"Top {len(results)} live web results for: {query}\n"]
    for i, r in enumerate(results, 1):
        title = (r.get("title") or "").strip()
        body = (r.get("body") or "").strip()
        url = (r.get("href") or "").strip()
        lines.append(f"{i}. {title}\n   {body}\n   Source: {url}")
    return "\n\n".join(lines)
