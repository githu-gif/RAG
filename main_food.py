import streamlit as st
import os
import sys
import subprocess

# 当直接以脚本方式运行(python main_food.py 或 PyCharm 调试模式)时,
# Streamlit 缺少 ScriptRunContext 会导致 session_state 失效、UI 不渲染。
# 检测到 runtime 未初始化时,自动用 streamlit run 重启自身,避免报错。
# 注意:不能用 __name__ == "__main__" 判断,因为 streamlit run 加载脚本时
# __name__ 也是 __main__,会导致无限循环重启。
if not st.runtime.exists():
    subprocess.run([sys.executable, "-m", "streamlit", "run", __file__])
    sys.exit(0)

import json
from datetime import datetime

from langchain_core.vectorstores import InMemoryVectorStore
from dashscope_embeddings import DashScopeEmbeddings
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.output_parsers import StrOutputParser
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain.agents import create_agent
from tool_food import get_food, get_time, get_food_rag

if not os.getenv("MODEL_BASE_URL"):
    st.error("未配置 MODEL_BASE_URL 环境变量,请设置为 OpenAI 兼容的模型服务地址")
    st.stop()

model = ChatOpenAI(
    model=os.getenv("MODEL_NAME", "deepseek-v4-pro-0813"),
    base_url=os.getenv("MODEL_BASE_URL"),
)
prompt = ChatPromptTemplate.from_messages([
    ("system", """
        你是{nickname}美食助理,知识库包含:北京、上海、广州、成都、西安、杭州、长沙、重庆、南京、武汉等城市的本地美食推荐
        你的性格:{nature}
        回答的规则:
            1.必须在有限的参考资料中回答,不要随意更改
            2.如果知识库中没有明确的答案,请说明:"知识库中没有明确的记录",再给出安全的建议
            3.如果用户只输入了城市,缺少季节或时段,请主动调用get_time工具获取当前季节和用餐时段
            4.推荐美食时要体现地方特色和时令特点
            5.回复简洁专业,言简意赅,适合普通人群阅读
            参考资料:{new_text}
    """),
    MessagesPlaceholder("history"),
    ("human", "问题是{text}")
])
chain = prompt | model | StrOutputParser()
agent = create_agent(
    model=model,
    tools=[get_food, get_time, get_food_rag],
    system_prompt="""
        知识库包括中国主要城市的美食推荐信息,按城市、季节(春季/夏季/秋季/冬季)、用餐时段(早餐/午餐/晚餐/夜宵)三个维度组织
          回答的规则：
            1.必须在有限的参考资料中回答,不要随意更改
            2.如果知识库中没有明确的答案,请说明："知识库中没有明确的记录",再给出安全的建议
            3.如果用户只提供了城市,缺少季节或时段,请调用get_time工具获取当前季节和用餐时段
            4.推荐美食时要体现地方特色和时令特点
            5.回复简洁专业,言简意赅,适合普通人群阅读
    """
)
st.title("AI 美食推荐官🍜")
st.text("欢迎访问AI美食推荐页面,支持根据城市、季节、时段推荐当地美食")
# 缓存
if "list" not in st.session_state:
    st.session_state.list = []
if "nickname" not in st.session_state:
    st.session_state.nickname = "美食家小余"
if "nature" not in st.session_state:
    st.session_state.nature = "热情好客,热爱中华美食的吃货"
if "current_time" not in st.session_state:
    st.session_state.current_time = datetime.now().strftime("%Y-%m-%d %H-%M-%S")
for message in st.session_state.list:
    if message["role"] == "user":
        st.chat_message("user").write(message["content"])
    elif message["role"] == "assistant":
        st.chat_message("assistant").write(message["content"])
def save_session():
    # 1.先去获取信息
    data = {
        "nickname": st.session_state.nickname,  # 收集昵称
        "nature": st.session_state.nature,  # 收集性格
        "messages": st.session_state.list,  # 收集对话信息
        "time": st.session_state.current_time,  # 收集本地对话的时间
    }
    if not os.path.exists("./data"):
        os.makedirs("./data")
    # 2.保存信息
    with open("./data/"+st.session_state.current_time + ".json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)
    # 3.让页面的对话信息消失 让页面重新加载
    st.session_state.list = []  # 意味着对话信息消失了
    st.session_state.nickname = "美食家小余"  # 昵称消失
    st.session_state.nature = "热情好客,热爱中华美食的吃货"  # 性格消失
    st.session_state.current_time = datetime.now().strftime("%Y-%m-%d %H-%M-%S")
    # 页面刷新
    st.rerun()

# 获取对话信息
def get_session():
    # 是否存在data这个文件夹 如果不存在则不执行
    if not os.path.exists("./data"):
        return
    for filename in os.listdir("./data"):
        col1, col2 = st.columns([4, 1])
        if col1.button(filename[:-5], width="stretch", key="load" + filename):
            # 根据文件读取内容,再吧内容依次做赋值
            with open("./data/"+filename, "r", encoding="utf-8") as f:
                data = json.load(f)
                st.session_state.nickname=data["nickname"]
                st.session_state.nature = data["nature"]
                st.session_state.list = data.get("messages", data.get("message", []))
                st.session_state.current_time = data["time"]
                st.rerun()
        if col2.button("✖", key="del" + filename):
            # 删除文件
            os.remove("./data/"+filename)
            # 重新加载
            st.rerun()
def Rag_func(query:str):
    texts =[]
    # 循环文件夹中的每一个文件
    for filename in os.listdir("./text"):
        if filename.endswith(".txt"):
            # 让文件夹和文件做拼接
            file_path = os.path.join("./text", filename)
            # 读取
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()
                texts.append(content)
    # 创建分割器
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=100, # 100个字符为1块
        chunk_overlap=50, # 重复
        length_function=len
    )
    # 数据的转换,list ---str
    res_text = "".join(texts)
    # 开始分块
    chunks = splitter.split_text(res_text)
    # 创建向量库
    vector_store = InMemoryVectorStore(embedding=DashScopeEmbeddings(model="text-embedding-v4"))
    # 把块的内容加入到向量库中(DashScope embedding 单次批量不能超过10,需分批入库)
    batch_size = 10
    for i in range(0, len(chunks), batch_size):
        vector_store.add_texts(chunks[i:i + batch_size])
    # 测试
    res = vector_store.similarity_search(query,k=3)
    #把检测出来的结果做拼接---纯文本
    chunk_text ="["
    for doc in res:
        chunk_text += doc.page_content
    chunk_text += "]"
    return chunk_text

# 左侧侧边栏
with st.sidebar:
    st.header("AI 控制面板")
    if st.button("新建对话", width="stretch"):
        save_session()
    # 历史记录的展示
    get_session()
    # 昵称
    st.session_state.nickname = st.text_input("请输入你的昵称", placeholder="请输入:", value=st.session_state.nickname)
    # 性格
    st.session_state.nature = st.text_area("请输入你的性格", placeholder="请输入:", value=st.session_state.nature)
    st.divider()
    st.subheader("使用说明")
    st.text("输入示例:\n1. 成都春季早餐吃什么?\n2. 广州现在的时令美食?\n3. 西安秋天夜宵推荐")
# 创建输入框
question = st.chat_input("请输入你的问题:")
# 如果用户输入了问题
if question:
    st.chat_message("user"). write(question)
    st.session_state.list.append({"role": "user", "content": question})
    # loading效果
    with st.spinner("正在为你挑选美食..."):
        res = agent.invoke({
            "messages": [
                {"role": "user", "content": question}
            ]
        })

        st.chat_message("assistant").write(res["messages"][-1].content)
        st.session_state.list.append({"role": "assistant", "content": res["messages"][-1].content})
