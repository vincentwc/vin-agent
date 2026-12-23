import os
import dotenv
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from datetime import datetime

dotenv.load_dotenv()

# 1. 编排prompt
prompt = ChatPromptTemplate.from_messages([
    ("system", "你是openai开发的聊天机器人，请回答用户问题，现在的时间是{now}"),
    ("human", "{query}")
]).partial(now=datetime.now())

# 2. 创建大预言模型
llm = ChatOpenAI(
    model=os.getenv("OPENAI_MODEL"),
    base_url=os.getenv("OPENAI_BASE_URL"),
    api_key=os.getenv("OPENAI_API_KEY"),
)

response = llm.stream(prompt.invoke({"query": "你能简单的介绍一下LLM和LLMOps吗？"}))

for chunk in response:
    print(chunk.content, flush=True, end="")
