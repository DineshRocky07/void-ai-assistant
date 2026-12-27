"""Run from the project root with python -m tests.stream_test."""

if __name__ == "__main__":
    from agent import build_agent

    agent = build_agent("local")

    question = "Check my laptop RAM usage"

    for chunk in agent.stream(
        {"messages": [
            {"role": "user", "content": question}
        ]},
        stream_mode="updates"
    ):
        print(chunk)
        print("-" * 50)
