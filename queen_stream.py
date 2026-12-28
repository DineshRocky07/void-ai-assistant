"""Streaming desktop transport. Only the selected provider gets the recent turns."""
import os
import re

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


def agent_events(mode, history):
    # Import on the worker thread so the avatar opens quickly.
    from agent import build_agent
    agent = build_agent(mode, history[0]["content"])
    events = agent.stream(
        {"messages": history[1:]},
        config={"recursion_limit": 8},
        stream_mode=["messages", "updates"],
    )
    yield from display_events(events)


def display_events(events):
    """Show only assistant text and tool names, never raw tool results."""
    streamed = False
    for kind, data in events:
        if kind == "messages":
            chunk, _ = data
            if chunk.type == "AIMessageChunk" and chunk.text:
                streamed = True
                yield "text", chunk.text
        elif kind == "updates" and data.get("model"):
            for reply in data["model"].get("messages", []):
                for call in reply.tool_calls:
                    yield "tool", call["name"]
                if not streamed and not reply.tool_calls and reply.text:
                    yield "text", reply.text
                streamed = False


def local_stream(history):
    return agent_events("local", history)


def cloud_stream(history):
    return agent_events("cloud", history)


def stream(mode, text, turns):
    if mode not in ("Local", "Cloud", "Auto") or not text.strip():
        raise ValueError("Invalid request")
    from pc_checks import requested_checks, run_checks
    checks = requested_checks(text)
    if checks:
        yield "model", "Local PC"
        yield from run_checks(checks)
        return
    history = messages(text, turns)
    available = os.getenv("GEMINI_API_KEY") and os.getenv("CLOUD_MODEL")
    if mode == "Cloud" and not available:
        raise ValueError("Configure Gemini in .env first")
    if mode != "Local" and available:
        yield "model", os.environ["CLOUD_MODEL"]
        started = False
        try:
            for event in cloud_stream(history):
                started = True
                yield event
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
    yield from local_stream(history)


def mood(text):
    for pattern, pose in [(r"sleep|good ?night|bedtime", 5),
                          (r"\b(sad|cry|crying|lonely|upset|hurt|grief|miss you)\b", 3),
                          (r"\b(happy|yay|thanks|love|cute|great|smile)\b", 2)]:
        if re.search(pattern, text, re.I):
            return pose
    return 0
