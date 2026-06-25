import os
from openai import AzureOpenAI
from dotenv import load_dotenv

load_dotenv()

client = AzureOpenAI(
    api_key=os.getenv("AZURE_OPENAI_API_KEY"),
    azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
    api_version=os.getenv("AZURE_OPENAI_API_VERSION"),
)

# On Azure, `model` is the *deployment* name, not an OpenAI model id.
WEB_SEARCH_MODEL = os.getenv("AZURE_OPENAI_CHAT_DEPLOYMENT", "gpt-4o")


def run_web_search(query: str) -> str:
    """
    Calls OpenAI's built-in web_search_preview tool via the Responses API.

    NOTE: the hosted `web_search_preview` tool is an OpenAI-platform feature and
    is NOT available on Azure OpenAI. On Azure this call fails, so we catch the
    error and return an explanatory message instead of crashing the workshop.
    (Live web grounding on Azure requires a separate "Grounding with Bing Search"
    resource, which this workshop does not configure.)

    Returns the model's web-grounded answer as a plain string,
    which is then fed as context into our regular LLM pipeline.
    """
    try:
        response = client.responses.create(
            model=WEB_SEARCH_MODEL,
            tools=[{"type": "web_search_preview"}],
            input=query,
        )
        return response.output_text
    except Exception as exc:
        return (
            "[Web search unavailable] The hosted web_search_preview tool is not "
            "supported on Azure OpenAI, so no live results were fetched. "
            f"(query: {query!r}; error: {type(exc).__name__})"
        )
