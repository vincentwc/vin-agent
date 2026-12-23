import os
import time

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv(override=True)

provider = os.getenv("DEFAULT_PROVIDER", "zhipu").strip().upper()
client = OpenAI(
    api_key=os.getenv(f"{provider}_API_KEY"),
    base_url=os.getenv(f"{provider}_BASE_URL"),
    timeout=float(os.getenv("LLM_TIMEOUT_SECONDS", "30")),
)

model = os.environ.get(f"{provider}_MODEL")

start = time.perf_counter()
resp = client.chat.completions.create(
    model=model,
    messages=[
        {"role": "system", "content": "You are a concise assistant."},
        {"role": "user", "content": "用一句话解释什么是 AI Agent。"},
    ]
)

latency_ms = (time.perf_counter() - start) * 1000

print("content:", resp.choices[0].message.content)
print("model:", resp.model)
print("usage:", resp.usage.model_dump() if resp.usage else None)
print(f"latency_ms: {latency_ms:.1f}")

