from langchain_core.prompts import PromptTemplate
from langchain_openai import ChatOpenAI
llm=ChatOpenAI(
    model="deepseek-v4-pro-0813",
    base_url="https://ws-k0bypthnwok3uwdj.cn-beijing.maas.aliyuncs.com/compatible-mode/v1"
)
# 1.准备提示词模版
prompt = PromptTemplate.from_template("我的邻居姓：{lastname},刚生了{gender},你帮我起名字,简洁回答")
# 2.给模版中的变量赋值
value = prompt.format(lastname="孔",gender="女儿")
# 3.调用大模型
res = llm.invoke(value)
print(res.content)