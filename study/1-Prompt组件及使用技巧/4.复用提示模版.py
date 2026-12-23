from langchain_core.prompts import PromptTemplate
from langchain_core.runnables import RunnableLambda

full_template = PromptTemplate.from_template("""{instruction}

{example}

{start}""")

# 描述模板
instruction_prompt = PromptTemplate.from_template("你正在模拟{person}")

# 事例模版
example_template = PromptTemplate.from_template("""下面是一个交互例子：

Q：{example_q}
A:{example_a}""")

# 开始模版
start_template = PromptTemplate.from_template("""现在，你是一个真实的人，请回答用户问题：

Q：{input}
A:""")

pipeline_prompts = [
    ("instruction", instruction_prompt),
    ("example", example_template),
    ("start", start_template),
]

data = {
    "person": "马斯克",
    "example_q": "你最喜欢的车是什么？",
    "example_a": "特斯拉",
    "input": "你最喜欢的社交媒体是什么？",
}

for name, prompt in pipeline_prompts:
    data[name] = prompt.invoke(data).to_string()

print("=========")

as_text = RunnableLambda(lambda value: value.to_string())
pipeline = (
    {
        "instruction": instruction_prompt | as_text,
        "example": example_template | as_text,
        "start": start_template | as_text,
    }
    | full_template
)
print(pipeline.invoke(data).to_string())
