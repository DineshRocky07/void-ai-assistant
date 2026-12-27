import os
from dotenv import load_dotenv

load_dotenv()

os.environ["LITELLM_LOCAL_MODEL_COST_MAP"] = "True"

from litellm import completion


def ask_cloud(prompt: str) -> str:
    response = completion(
        model=os.getenv("CLOUD_MODEL"),
        messages=[
            {"role": "user", "content": prompt}
        ],
        temperature=0.2,
        timeout=20,
        num_retries=0
    )

    return response.choices[0].message.content


if __name__ == "__main__":
    print(ask_cloud("Explain AI agents in one sentence."))