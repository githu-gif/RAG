import os
from langchain.agents import create_agent
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
model = ChatOpenAI(
    model="deepseek-v4-pro-0813",
    base_url=os.getenv("MODEL_BASE_URL")
)