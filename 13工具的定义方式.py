import os
from langchain.agents import create_agent
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
model = ChatOpenAI(
    model="deepseek-v4-pro-0813",
    base_url=os.getenv("MODEL_BASE_URL")
)
#加入tool时，下面的函数就是工具
@tool
def get_sum(a:int,b:int) -> int:
    return a+b
agent =create_agent(
    tools=[get_sum],
    model = model
)
# @tool("get_sum", description="计算两个数的和")
# def get_sum(a:int,b:int)->int:
#     return a+b
res = agent.invoke({
    "messages": [
        {"role": "user", "content": "1+1是多少？"}
    ]
})
print(res["messages"][-1].content)
