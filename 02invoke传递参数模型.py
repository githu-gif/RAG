# 1. 导入langchain包（导入langchain_openai 中的 ChatOpenAI这个模块）
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage,AIMessage,SystemMessage
# 2.创建大模型的客户端（创建大模型对象）
client = ChatOpenAI(
    model="deepseek-v4-pro-0813", #你要使用的是哪一个模型
    base_url="https://ws-k0bypthnwok3uwdj.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",  # 这个调用大模型的地址是啥
)
# 方式一（普通字符串）
res = client.invoke("你好,你叫什么？简洁回答我问题")
# 4.打印 结果
print(res.content)

# 方式二（字典）
res = client.invoke([
   {"role":"system","content":"你是一个诗人,请简洁专业，避免废话的回复"}, # system 给大模型设置一个角色
   {"role":"assistant","content":"锄禾日当午，汗滴禾下土"}, # assistant代替大模型的回复
   {"role":"user","content":"好诗，好诗，再来一首"}#user 用户提问的问题
])
print(res.content)

# 方式三(元组格式)
res=client.invoke([
    ("system","你是一个诗人,请简洁专业，避免废话的回复"),
    ("assistant","锄禾日当午，汗滴禾下土"),
    ("user","好诗，好诗，再来一首")
])
print(res.content)

# 方式四 消息列表格式 注意这个格式需要导包：（from langchain_core.messages import HumanMessage,AIMessage,SystemMessage）
res=client.invoke(
    [
        SystemMessage(content="你是一个诗人,请简洁专业，避免废话的回复"),
        AIMessage(content="锄禾日当午，汗滴禾下土"),
        HumanMessage(content="好诗，好诗，再来一首")
        #消息列表方式不能传递变量
    ]
 )
print(res.content)