import streamlit as st
import os
import json
from datetime import datetime
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.output_parsers import StrOutputParser
model = ChatOpenAI(
    model="deepseek-v4-pro-0813",
    base_url="https://ws-k0bypthnwok3uwdj.cn-beijing.maas.aliyuncs.com/compatible-mode/v1"
)
prompt = ChatPromptTemplate.from_messages([
    ("system", """
        你叫{nickname} 现在是用户的真实伴侣,请完全投入代入角色,
        你的性格:{nature}
                规则:
                    1.每次只回复一条消息
                    2.匹配用户语言
                    3.回复言简意赅,像微信聊天一样
                    4.有需要的话可以使用💖等emoji表情
                    5.回复内容,要充分体现伴侣的性格特征
    """),
    MessagesPlaceholder("history"),
    ("human", "问题是{text}")
])
chain = prompt | model | StrOutputParser()
st.title("元堡聊天室🍔")
st.text("欢迎访问AI聊天页面")
# 缓存
if "list" not in st.session_state:
    st.session_state.list = []
if "nickname" not in st.session_state:
    st.session_state.nickname = "LarsHuang"
if "nature" not in st.session_state:
    st.session_state.nature = "能量满格的快乐小狗"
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
        "message": st.session_state.list,  # 收集对话信息
        "time": st.session_state.current_time,  # 收集本地对话的时间
    }
    if not os.path.exists("./data"):
        os.makedirs("./data")
    # 2.保存信息
    with open("./data/"+st.session_state.current_time + ".json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)
    # 3.让页面的对话信息消失 让页面重新加载
    st.session_state.list = []  # 意味着对话信息消失了
    st.session_state.nickname = "黄元元"  # 昵称消失
    st.session_state.nature = "能量满格可爱的快乐小狗"  # 性格消失
    st.session_state.current_time = datetime.now().strftime("%Y-%m-%d %H-%M-%S")
    # 页面刷新
    st.rerun()

# 获取对话信息
def get_session():
    #是否存在data这个文件夹 如果不存在则不执行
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
                st.session_state.list = data["messages"]
                st.session_state.current_time = data["time"]
                st.rerun()
        if col2.button("✖", key="del" + filename):
            # 删除文件
            os.remove("./data/"+filename)
            # 重新加载
            st.rerun()
def Rag_func():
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
Rag_func()
# 左侧侧边栏
with st.sidebar:
    st.header("AI控制面板")
    if st.button("新建对话", width="stretch"):
        save_session()
    # 历史记录的展示
    get_session()
    # 昵称
    # nickname = st.text_input("请输入你的昵称", placeholder="请输入:")
    st.session_state.nickname = st.text_input("请输入你的昵称", placeholder="请输入:", value=st.session_state.nickname)
    # 性格
    st.session_state.nature = st.text_area("请输入你的性格", placeholder="请输入:", value=st.session_state.nature)
# 创建输入框
question = st.chat_input("请输入你的问题:")
# 如果用户输入了问题
if question:
    st.chat_message("user"). write(question)
    st.session_state.list.append({"role": "user", "content": question})
    # loading效果
    with st.spinner("思考中..."):
        res = chain.invoke({
            "history": st.session_state.list,
            "nickname": st.session_state.nickname,
            "nature": st.session_state.nature,
            "text": question})
        st.chat_message("assistant").write(res)
        st.session_state.list.append({"role": "assistant", "content": res})
