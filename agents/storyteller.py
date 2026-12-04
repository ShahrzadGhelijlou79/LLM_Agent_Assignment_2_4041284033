
from pathlib import Path

from autogen_agentchat.agents import AssistantAgent

from config import create_model_client


def create_storyteller_agent(model_client=None):
    """
    Creates the Storyteller agent.

    The Storyteller transforms the approved story
    into an engaging version suitable for reading aloud.
    """

    prompt_path = (
        Path(__file__).resolve().parent.parent
        / "prompts"
        / "storyteller_prompt.txt"
    )

    system_message = prompt_path.read_text(encoding="utf-8")

    if model_client is None:
        model_client = create_model_client()

    storyteller = AssistantAgent(
        name="storyteller",
        model_client=model_client,
        system_message=system_message,
    )

    return storyteller
