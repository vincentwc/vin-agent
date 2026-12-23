import os

import dotenv
from langchain_core.output_parsers import StrOutputParser
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate

dotenv.load_dotenv()

# 1. 编排提示模版
prompt = ChatPromptTemplate.from_template("{query}")

# 2. 构建大语言模型
llm = ChatOpenAI(
    model=os.getenv("OPENAI_MODEL"),
    base_url=os.getenv("OPENAI_BASE_URL"),
    api_key=os.getenv("OPENAI_API_KEY"),
)

# 3. 创建字符串输出解析器
parser = StrOutputParser()

# 4. 调用大预言模型生成结果并解析
content = parser.invoke(llm.invoke(prompt.invoke({"query":"你好，你是？"})))
print(content)

