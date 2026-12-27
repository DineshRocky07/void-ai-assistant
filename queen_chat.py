"""One Queen reply over stdin/stdout. No listener or chat files."""
import contextlib
import json
import os
import sys

from local_chat import ask_local


def respond(request):
    mode = request["mode"]
    if mode not in ("local", "cloud", "auto"):
        raise ValueError("Unknown mode")
    text = request["text"].strip()
    if not text:
        raise ValueError("Empty message")
    turns = request.get("history", [])[-4:]
    lines = ["You are Queen, a friendly AI assistant in VOID on Windows. "
             "Reply naturally and briefly. For rewriting, return the revised text. "
             "You cannot see the screen or perform actions in this chat."]
    for pair in turns:
        lines.extend(("User: " + pair["question"][:500], "Queen: " + pair["answer"][:700]))
    prompt = "\n".join(lines + ["User: " + text, "Queen:"])
    if mode == "local":
        answer = ask_local(prompt)
    else:
        os.environ["AI_MODE"] = mode
        from router import ask_ai
        answer = ask_ai(prompt)
    if not isinstance(answer, str) or not answer.strip():
        raise ValueError("Empty reply")
    return answer.strip()


if __name__ == "__main__":
    try:
        with contextlib.redirect_stdout(sys.stderr):
            result = {"reply": respond(json.loads(sys.stdin.buffer.read().decode("utf-8-sig")))}
    except Exception as error:
        result = {"error": type(error).__name__}
    print(json.dumps(result, ensure_ascii=True))
