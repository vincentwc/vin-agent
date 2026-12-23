import os

from dotenv import load_dotenv
from openai import OpenAI
from pydantic import BaseModel

load_dotenv(override=True)

class WeatherAnswer(BaseModel):
    city: str
    temperature_c: float


provider = os.getenv("DEFAULT_PROVIDER", "zhipu").strip().upper()
client = OpenAI(
    api_key=os.getenv(f"{provider}_API_KEY"),
    base_url=os.getenv(f"{provider}_BASE_URL"),
    timeout=float(os.getenv("LLM_TIMEOUT_SECONDS", "30")),
)

model = os.environ.get(f"{provider}_MODEL")

resp = client.chat.completions.create(
    model=model,
    messages=[
        {"role": "system", "content": "Return a JSON object with keys: city, temperature_c."},
        {"role": "user", "content": "Give a sample weather JSON for Beijing."},
    ],
    response_format={"type": "json_object"},
)

raw = resp.choices[0].message.content or ""
data = WeatherAnswer.model_validate_json(raw)
print("raw:", raw)
print("parsed:", data)
print("json_schema:", WeatherAnswer.model_json_schema())

