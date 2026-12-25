"""A local-only Ollama client. No cloud keys or third-party packages required."""
import json
import os
import sys
from urllib.request import ProxyHandler, Request, build_opener

ENDPOINT = "http://127.0.0.1:11434/api/generate"


def ask_local(prompt, model="gemma3:270m"):
    if not prompt.strip():
        raise ValueError("Enter a question.")
    payload = {"model": model, "prompt": prompt, "stream": False}
    request = Request(ENDPOINT, data=json.dumps(payload).encode(),
                      headers={"Content-Type": "application/json"})
    # Keep the request on loopback even when the laptop has an HTTP proxy.
    with build_opener(ProxyHandler({})).open(request, timeout=90) as response:
        answer = json.load(response).get("response")
    if not isinstance(answer, str) or not answer.strip():
        raise ValueError("Ollama returned no text.")
    return answer.strip()


if __name__ == "__main__":
    model = os.getenv("OLLAMA_MODEL", "gemma3:270m")
    prompt = " ".join(sys.argv[1:]) or input("You: ")
    try:
        print(f"[local / {model}]", ask_local(prompt, model))
    except OSError:
        sys.exit("Local request failed. Start Ollama and check the model with ollama list.")
    except ValueError as error:
        sys.exit(str(error))
