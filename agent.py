import os
from dotenv import load_dotenv

load_dotenv()

os.environ["LITELLM_LOCAL_MODEL_COST_MAP"] = "True"


from langchain.agents import create_agent
from system_tools import check_storage, check_system_health
from router import get_agent_model



tools = [check_storage, check_system_health]


def build_agent(mode=None, persona="You are VOID Queen, a warm, playful AI companion."):
    return create_agent(
        model=get_agent_model(mode),
        tools=tools,
        system_prompt=persona + (
            " For current disk space, CPU or RAM, use the matching tool once. "
            "Never invent readings. Answer ordinary chat without tools."
        ),
    )


def ask_agent(question: str):
    from pc_checks import requested_checks, run_checks
    checks = requested_checks(question)
    if checks:
        return "".join(value for kind, value in run_checks(checks) if kind == "text").strip()
    agent = build_agent()

    response = agent.invoke({
        "messages": [
            {"role": "user", "content": question}
        ]
    })

    return response["messages"][-1].text


if __name__ == "__main__":
    while True:
        question = input("You: ")

        if question.lower() == "exit":
            break

        print("Queen:", ask_agent(question))
