import os
import random

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv(override=True)


def get_weather(city: str) -> dict:
    """ 学习阶段用本地假数据模拟工具调用 """
    return {"city": city, "weather": "sunny", "temperature_c": random.randint(0, 40)}


tools = [{
    "type": "function",
    "function": {
        "name": "get_weather",
        "description": "Get the current weather for a city.",
        "parameters": {
            "type": "object",
            "properties": {"city": {"type": "string", "description": "City name"}},
            "required": ["city"],
        },
    },
}]

provider = os.getenv("DEFAULT_PROVIDER", "zhipu").strip().upper()
client = OpenAI(
    api_key=os.getenv(f"{provider}_API_KEY"),
    base_url=os.getenv(f"{provider}_BASE_URL"),
    timeout=float(os.getenv("LLM_TIMEOUT_SECONDS", "30")),
)

model = os.environ.get(f"{provider}_MODEL")

stream = client.chat.completions.create(
    model=model,
    messages=[{"role": "user", "content": "Count from 1 to 10000, separated by spaces."}],
    stream=True,
    stream_options={"include_usage": True},
)
usage = None
for chunk in stream:
    if chunk.choices and chunk.choices[0].delta.content:
        print(chunk.choices[0].delta.content, end="", flush=True)
    if chunk.usage:
        usage = chunk.usage.model_dump()
print("\nusage:", usage)