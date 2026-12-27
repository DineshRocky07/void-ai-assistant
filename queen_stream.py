"""Streaming desktop transport. Only the selected provider gets the recent turns."""
import json
import os
import re
from urllib.request import ProxyHandler, Request, build_opener

from local_chat import local_model_name

PERSONA = (
    "You are Queen, Rocky's warm, playful virtual AI companion. Be affectionate "
    "when welcome, honest and concise. Match the user's language. Avoid canned greetings. "
    "For editing requests give the revised text first. Never claim to see the screen, "
    "perform PC actions or have human feelings. Use plain text."
)


def messages(text, turns):
    result = [{"role": "system", "content": PERSONA}]
    for question, answer in turns[-4:]:
        result.extend([{"role": "user", "content": question[:500]},
                       {"role": "assistant", "content": answer[:700]}])
    result.append({"role": "user", "content": text})
    return result


def local_stream(history):
    data = dict(model=local_model_name(), messages=history, stream=True,
                think=False, keep_alive="2m", options={"num_predict": 600})
    req = Request("http://127.0.0.1:11434/api/chat", json.dumps(data).encode(),
                  {"Content-Type": "application/json"})
    with build_opener(ProxyHandler({})).open(req, timeout=100) as response:
        for line in response:
            frame = json.loads(line)
            if "error" in frame:
                raise RuntimeError("Local generation failed")
            chunk = frame.get("message", {}).get("content")
            if chunk:
                yield chunk
            if frame.get("done"):
                return
    raise ConnectionError("Stream interrupted")


def cloud_stream(history):
    os.environ.setdefault("LITELLM_LOCAL_MODEL_COST_MAP", "True")
    from litellm import completion
    for frame in completion(model=os.environ["CLOUD_MODEL"], messages=history,
                            stream=True, num_retries=0, timeout=25):
        if frame.choices and frame.choices[0].delta.content:
            yield frame.choices[0].delta.content


def stream(mode, text, turns):
    if mode not in ("Local", "Cloud", "Auto") or not text.strip():
        raise ValueError("Invalid request")
    history = messages(text, turns)
    available = os.getenv("GEMINI_API_KEY") and os.getenv("CLOUD_MODEL")
    if mode == "Cloud" and not available:
        raise ValueError("Configure Gemini in .env first")
    if mode != "Local" and available:
        yield "model", os.environ["CLOUD_MODEL"]
        started = False
        try:
            for token in cloud_stream(history):
                started = True
                yield "text", token
            if not started:
                raise RuntimeError("Empty cloud reply")
            return
        except Exception as exc:
            transient = (isinstance(exc, (ConnectionError, TimeoutError))
                         or getattr(exc, "status_code", None) in (408, 429, 500, 502, 503, 504)
                         or type(exc).__name__ in ("APIConnectionError", "Timeout", "RateLimitError", "ServiceUnavailableError"))
            if mode != "Auto" or started or not transient:
                raise
    yield "model", local_model_name()
    for token in local_stream(history):
        yield "text", token


def mood(text):
    for pattern, pose in [(r"sleep|good ?night|bedtime", 5),
                          (r"\b(sad|cry|crying|lonely|upset|hurt|grief|miss you)\b", 3),
                          (r"\b(happy|yay|thanks|love|cute|great|smile)\b", 2)]:
        if re.search(pattern, text, re.I):
            return pose
    return 0
