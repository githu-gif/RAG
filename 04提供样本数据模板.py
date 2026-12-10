from langchain_core.prompts import FewShotPromptTemplate,PromptTemplate
from langchain_openai import ChatOpenAI
llm=ChatOpenAI(
    model="deepseek-v4-pro-0813",
    base_url="https://ws-k0bypthnwok3uwdj.cn-beijing.maas.aliyuncs.com/compatible-mode/v1"
)
#1.定义模板
prompt_tem=PromptTemplate.from_template("单词:{word},反义词:{anw}")
#2.准备样本数据
data=[
    {"word":"中国","anw":"外国"},
    {"word":"大","anw":"小"},
    {"word":"fast","anw":"slow"}
]
#3.准备填充数据
few_tem=FewShotPromptTemplate(
    examples=data,
    example_prompt=prompt_tem,
    prefix="请根据参考示例,给出单词的反义词",
    suffix="请告诉我{input}的反义词是什么?",
    input_variables=["input"]
)
# 4.开始填充数据
value=few_tem.invoke(input={"input":"农业"}).to_string()
# 5.调用大模型
res=llm.invoke(value)
print(res.content)

