
import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()


def pick_llm(level: str):
    """
    Pick the appropriate LLM based on the level.
    """

    level = level.lower().strip()

    if level == "low":

        llm = ChatGoogleGenerativeAI(
            model="gemini-3.5-flash-lite"
        )

    elif level == "medium":

        llm = ChatGoogleGenerativeAI(
            model="gemini-3.5-flash"
        )

    elif level == "high":

        llm = ChatGoogleGenerativeAI(
            model="gemini-3.8-flash"
        )

    else:
        raise ValueError(
            "Invalid level. Choose from 'low', 'medium', or 'high'."
        )

    return llm


if __name__ == "__main__":

    llm_object = pick_llm("high")

    response = llm_object.invoke(
        "What is the capital of France? Answer in one line."
    )

    content = response.content

    if isinstance(content, list):
        for item in content:
            if isinstance(item, dict) and item.get("type") == "text":
                print(item["text"])
            elif hasattr(item, "text"):
                print(item.text)
    else:
        print(content)
