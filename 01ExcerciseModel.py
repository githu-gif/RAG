# 1. 导入langchain包（导入langchain_openai 中的 ChatOpenAI这个模块）
from langchain_openai import ChatOpenAI
# 2.创建大模型的客户端（创建大模型对象）
client = ChatOpenAI(
    model="deepseek-v4-pro-0813", #你要使用的是哪一个模型
    base_url="https://ws-k0bypthnwok3uwdj.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",  # 这个调用大模型的地址是啥
)
# 3.和大模型开始交互对话
res = client.invoke("你好,你叫什么？简洁回答我问题")
# 4.打印 结果
print(res.content)