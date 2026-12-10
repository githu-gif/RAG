import numpy
# 导入创建向量库的包
from langchain_core.vectorstores import InMemoryVectorStore
# 把字符串转化为向量的模型
from langchain_community.embeddings import DashScopeEmbeddings
# 转为字符串
from langchain_core.output_parsers import StrOutputParser
# 导入模板
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
model = ChatOpenAI(
    model="deepseek-v4-pro-0813",
    base_url="https://ws-k0bypthnwok3uwdj.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)
# 一,索引阶段
# 1.创建向量库,使用模型:text-embedding-v4
vector_store = InMemoryVectorStore(embedding=DashScopeEmbeddings(model="text-embedding-v4"))
# 2.准备知识库


documents = ["江西农业大学是一所位于中国江西省的农业大学", "江西农业大学数据2402班今天上课", "真烦", "今天天气很好"]
# 3.将知识库添加到向量库中
vector_store.add_texts(documents)

# 二,检索阶段
# 1.用户输入问题
query = "江西农业大学是一所怎样的学校?"
# 2.去向量库中检索文档(检索时,会自动将文档转换成向量进行检索)
result = vector_store.similarity_search(query, k=2)  # k为回答返回的条数
print(result)
# 3.拼接段落
result_text = "["
for doc in result:
    result_text += doc.page_content
result_text += "]"

# 三.生成阶段
# 1.使用模板创建提示,包含两个参数,包含用户问题的从向量库中检索出来的文档
prompt = ChatPromptTemplate.from_messages([
    ("system", "以我提供一致参考资料为主,简洁专业地回答用户问题,参考资料为{text}"),
    ("human", "用户提问{question}"),
])
# 2.组装拼接
chain = prompt | model | StrOutputParser()
# 3.询问大模型
value = chain.invoke({"question": query, "text": result_text})
print(value)
#
#
# import numpy
# print(numpy.__version__)
