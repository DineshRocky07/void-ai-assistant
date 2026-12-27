"""A local-only Ollama client. No cloud keys required for text chat."""
import json
import os
import sys
from urllib.request import ProxyHandler, Request, build_opener

ENDPOINT = "http://127.0.0.1:11434/api/generate"


DEFAULT_MODEL = "qwen3:1.7b"


def local_model_name():
    name = os.getenv("OLLAMA_MODEL") or os.getenv("LOCAL_MODEL") or DEFAULT_MODEL
    return name.removeprefix("ollama/").removeprefix("ollama_chat/")


def local_agent_model():
    """LangChain needs Ollama's chat interface for native tool calls."""
    os.environ.setdefault("LITELLM_LOCAL_MODEL_COST_MAP", "True")
    from langchain_litellm import ChatLiteLLM

    return ChatLiteLLM(
        model=f"ollama_chat/{local_model_name()}",
        api_base="http://127.0.0.1:11434",
        temperature=0,
        model_kwargs={"think": False},
    )


def ask_local(prompt, model=None):
    model = model or local_model_name()
    if not prompt.strip():
        raise ValueError("Enter a question.")
    payload = {"model": model, "prompt": prompt, "stream": False, "think": False}
    request = Request(ENDPOINT, data=json.dumps(payload).encode(),
                      headers={"Content-Type": "application/json"})
    # Keep the request on loopback even when the laptop has an HTTP proxy.
    with build_opener(ProxyHandler({})).open(request, timeout=90) as response:
        answer = json.load(response).get("response")
    if not isinstance(answer, str) or not answer.strip():
        raise ValueError("Ollama returned no text.")
    return answer.strip()


if __name__ == "__main__":
    model = local_model_name()
    prompt = " ".join(sys.argv[1:]) or input("You: ")
    try:
        print(f"[local / {model}]", ask_local(prompt, model))
    except OSError:
        sys.exit("Local request failed. Start Ollama and check the model with ollama list.")
    except ValueError as error:
        sys.exit(str(error))
