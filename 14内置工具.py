from langchain.agents import create_agent
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
model = ChatOpenAI(
    model="deepseek-v4-pro-0813",
    base_url="https://ws-k0bypthnwok3uwdj.cn-beijing.maas.aliyuncs.com/compatible-mode/v1"
)