import json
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

messages = [{"role": "user", "content": "What is the weather in Beijing? Use the tool."}]
resp = client.chat.completions.create(
    model=model,
    messages=messages,
    tools=tools,
    tool_choice="auto",
)
msg = resp.choices[0].message
print("first response content:", msg.content)
print("tool_calls:", [tc.model_dump() for tc in (msg.tool_calls or [])])

messages.append(msg.model_dump(exclude_none=True))
for tc in msg.tool_calls or []:
    args = json.loads(tc.function.arguments)
    result = get_weather(**args)
    messages.append({
        "role": "tool",
        "tool_call_id": tc.id,
        "content": json.dumps(result, ensure_ascii=False),
    })

final = client.chat.completions.create(model=model, messages=messages, tools=tools)
print("final:", final.choices[0].message.content)
