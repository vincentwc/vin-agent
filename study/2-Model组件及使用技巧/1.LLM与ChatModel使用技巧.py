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

ai_message = llm.invoke(prompt.invoke({"query": "现在是几点,请讲一个程序员的冷笑话"}))
print(ai_message)
print(ai_message.content)
print(ai_message.response_metadata)
