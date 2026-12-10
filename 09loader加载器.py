#from langchain_community.document_loaders import CSVLoader
#from langchain_community.document_loaders import JSONLoader
#from langchain_community.document_loaders import PyPDFLoader
# 1. CSV加载器,可加载csv文件
# loader=CSVLoader(
#     file_path="stu.csv",#要读取的文件
#     encoding="utf-8",#文件编码格式
# )
# doc=loader.load()
# for i in doc:
#     print(i.page_content)
import TextLoader

# # 2. json加载器
# loader=JSONLoader(
#     file_path="stus.json",
#     jq_schema=".[].name"
# )
# doc=loader.load()
# print(doc)

# 3. Text加载器
loader=TextLoader(
    file_path="尺码推荐.txt",
    encoding="utf-8"
)
doc=loader.load()
print(doc)

# 4. pdf加载器
# loader=PyPDFLoader(
#     file_path="pdf1.pdf",
#     mode="page" #按页读取,按照单个文件读取:single
# )
# doc=loader.load()
# print(len(doc))