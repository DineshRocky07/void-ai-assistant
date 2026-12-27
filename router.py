import os
from dotenv import load_dotenv

from cloud_model import ask_cloud
from local_chat import ask_local
from litellm.exceptions import (
    APIConnectionError,
    Timeout,
    RateLimitError,
    ServiceUnavailableError,
)


load_dotenv()

def ask_ai(prompt: str):
    mode = os.getenv("AI_MODE", "auto").lower()

    if mode == "local":
        return ask_local(prompt)

    if mode == "cloud":
        if not os.getenv("GEMINI_API_KEY"):
            raise ValueError("CLOUD mode requires GEMINI_API_KEY")
        return ask_cloud(prompt)

    if mode != "auto":
        raise ValueError("Invalid AI_MODE")

    if not os.getenv("GEMINI_API_KEY"):
        return ask_local(prompt)

    try:
        print("Using Gemini")
        return ask_cloud(prompt)
    except (APIConnectionError, Timeout,
            RateLimitError, ServiceUnavailableError):
        print("Switching to Ollama")
        return ask_local(prompt)

if __name__ == "__main__":
    while True:
        question = input("You: ")

        if question.lower() == "exit":
            break

        print("VOID:", ask_ai(question))
