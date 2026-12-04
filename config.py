import os
from dotenv import load_dotenv
from autogen_ext.models.openai import OpenAIChatCompletionClient

load_dotenv()

API_KEY = os.getenv("AVALAI_API_KEY")

if not API_KEY:
    raise ValueError("AVALAI_API_KEY not found in .env file")

MODEL_NAME = "gpt-6.1-terra"

def create_model_client():
    return OpenAIChatCompletionClient(
        model=MODEL_NAME,
        api_key=API_KEY,
        base_url="https://api.avalai.ir/v1",
        model_info={
            "vision": False,
            "function_calling": False,
            "json_output": False,
            "family": "unknown",
            "structured_output": False,
        },
    )