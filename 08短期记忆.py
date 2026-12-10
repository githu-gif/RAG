# from langchain_openai import ChatOpenAI
# # 2.创建大模型的客户端（创建大模型对象）
# model = ChatOpenAI(
#     model="deepseek-v4-pro-0813", #你要使用的是哪一个模型
#     base_url="https://ws-k0bypthnwok3uwdj.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",  # 这个调用大模型的地址是啥
# )
from langchain_openai import ChatOpenAI
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import PromptTemplate
# 导入历史记录功能的新链
from langchain_core.runnables.history import RunnableWithMessageHistory
# 导入历史记录提供内存存储
from langchain_core.chat_history import InMemoryChatMessageHistory
# 定义模型
model = ChatOpenAI(
    model='deepseek-v4-pro-0813',
    base_url="https://ws-k0bypthnwok3uwdj.cn-beijing.maas.aliyuncs.com/compatible-mode/v1"
)
# 定义模版
prompt = PromptTemplate.from_template(
    "你需要根据会话历史回应用户问题，对话历史是：{chat_history},用户提问：{input},请回答")
# 1.定义基础链
base_chain = prompt|model|StrOutputParser()

history_list = {}
# 提供内存地址
def get_history(session_id):
    if session_id not in history_list:
        history_list[session_id] = InMemoryChatMessageHistory() #根据与id来存储用户与大模型对话的消息
    return history_list[session_id]
# 增强链：包含 基础链 内存地址的函数 输入的变量 包含历史消息的变量
conver_chain = RunnableWithMessageHistory(
    base_chain,
    get_history, #历史对话记录的函数拿过来
    input_messages_key="input",
    history_messages_key="chat_history"
)
# 配置session_config  会自动取执行函数 把user_001----session_id
session_config = {
    "configurable": {
        "session_id": "user_001"
    }
}
res = conver_chain.invoke({"input": "小明有2个猫"}, session_config)
print(res)
res = conver_chain.invoke({"input": "小明有3条狗"}, session_config)
print(res)
res = conver_chain.invoke({"input": "小明有几个宠物"}, session_config)
print(res)