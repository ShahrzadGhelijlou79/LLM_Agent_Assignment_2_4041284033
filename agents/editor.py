
from pathlib import Path

from autogen_agentchat.agents import AssistantAgent

from config import create_model_client


def create_editor_agent(model_client=None):
    """
    Creates the Editor agent.

    The Editor evaluates the story and provides
    specific, actionable revision instructions.
    """

    prompt_path = (
        Path(__file__).resolve().parent.parent
        / "prompts"
        / "editor_prompt.txt"
    )

    system_message = prompt_path.read_text(encoding="utf-8")

    if model_client is None:
        model_client = create_model_client()

    editor = AssistantAgent(
        name="editor",
        model_client=model_client,
        system_message=system_message,
    )

    return editor
