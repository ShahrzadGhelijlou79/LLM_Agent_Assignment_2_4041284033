
from pathlib import Path

from autogen_agentchat.agents import AssistantAgent

from config import create_model_client


def create_author_agent(model_client=None):
    """
    Creates the Author agent.

    The Author analyzes the child's preferences
    and writes the initial story draft.
    """

    prompt_path = (
        Path(__file__).resolve().parent.parent
        / "prompts"
        / "author_prompt.txt"
    )

    system_message = prompt_path.read_text(encoding="utf-8")

    if model_client is None:
        model_client = create_model_client()

    author = AssistantAgent(
        name="author",
        model_client=model_client,
        system_message=system_message,
    )

    return author
