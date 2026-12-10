from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
model=ChatOpenAI(
    model="deepseek-v4-pro-0813",
    base_url="https://ws-k0bypthnwok3uwdj.cn-beijing.maas.aliyuncs.com/compatible-mode/v1"
)
prompt=ChatPromptTemplate.from_messages(
    [
        ("system","你是一个诗人,可以作诗,做事风格简洁"),
        MessagesPlaceholder("history"), # 当前模板的名字
        ("human","请继续")
     ])
# 准备数据
history_data = [
    ("human","你来写一首诗"),
    ("ai","锄禾日当午,汗滴禾下土。"),
    ("human","请继续"),
    ("ai","谁知盘中餐,粒粒皆辛苦。")
]
# 填充数据
his_template=prompt.invoke({"history":history_data}).to_string()
print(his_template)
# 调用大模型
res = model.invoke(his_template)
print(res.content)
