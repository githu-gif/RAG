from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import PromptTemplate
from langchain_openai import ChatOpenAI
# 链式输出
model=ChatOpenAI(
    model="deepseek-v4-pro-0813",  # 你要使用的是哪一个模型
    base_url="https://ws-k0bypthnwok3uwdj.cn-beijing.maas.aliyuncs.com/compatible-mode/v1"
)
chat_prompt = PromptTemplate.from_template("请将{input}翻译成英文")
# AIMessages({你好})----“你好”
#         模版------->大模型调用----转换为字符串-----给大模型调用----在转换为字符串
chain = chat_prompt|model|StrOutputParser()|model|StrOutputParser()
res = chain.invoke({"input":"你好"})
print(res)
# 1.先执行res = chain.invoke({"input":"你好"})
# 2.把你好传递给input
# 3.上一个组件的输出 作为下一个组件的输入  意味着模版让模型去执行
# 4.执行的结果在转换为字符串
# 注意点：只有Runnable才能入链