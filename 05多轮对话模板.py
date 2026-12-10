from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
model=ChatOpenAI(
    model="deepseek-v4-pro-0813",  # 你要使用的是哪一个模型
    base_url="https://ws-k0bypthnwok3uwdj.cn-beijing.maas.aliyuncs.com/compatible-mode/v1"
)
#1.准备模板
prompt=ChatPromptTemplate.from_messages([
    #{"role":"system","content":"你是一个友好的AI助手"},
    #{"role":"user","content":"你好，我是{name}"},
    ("system","你是电影数到三里面死去的何一帆,你想对我说些什么"),
    ("user","你好，我是{name}")
])
# 2.填充数据
value=prompt.invoke({"name":"战玉梅"}).to_string()
# 3.调用大模型
res=model.invoke(value)
print(res.content)