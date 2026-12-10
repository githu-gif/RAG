from datetime import datetime, timedelta
import os
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_dashscope import DashScopeEmbeddings

from langchain_core.tools import tool
@tool
def get_weather(city:str)->str:
    """
    根据城市查询天气情况
    Args:
        city:具体的城市
    """
    weather_db = {
        "北京": "温度是15℃，空气质量良，湿度60%",
        "上海": "温度是20℃，空气质量中等，湿度70%",
        "广州": "温度是25℃，空气质量差，湿度80%",
        "深圳": "温度是22℃，空气质量良，湿度75%",
        "杭州": "温度是20℃，空气质量良，湿度70%",
        "武汉": "温度是25℃，空气质量差，湿度80%",
        "西安": "温度是15℃，空气质量良，湿度60%",
        "成都": "温度是20℃，空气质量中等，湿度70%",
        "天津": "温度是10℃，空气质量良，湿度50%",
        "重庆": "温度是25℃，空气质量差，湿度80%",
        "南京": "温度是15℃，空气质量良，湿度60%",
        "长沙": "温度是20℃，空气质量中等，湿度70%",
        "合肥": "温度是25℃，空气质量差，湿度80%",
        "福州": "温度是15℃，空气质量良，湿度60%",
        "台北": "温度是20℃，空气质量中等，湿度70%",
        "济南": "温度是25℃，空气质量差，湿度80%"
    }
    result = weather_db.get(city)
    if result:
        return city+result
    else:
        return city + "暂无城市信息"
@tool
def get_time(query:str="current")->str:
    """
    query:查询日期参数
    "current":获取当前日期
    "date":今天的日期
    "tomorrow":明天的日期
    "yesterday":昨天的日期
    "weekday":今天是周几
    """
    now = datetime.now()
    if query=="current":
        return now.strftime("当前时间是：%Y-%m-%d %H-%D-%S")
    elif query=="date":
        return now.strftime("今天是:%Y-%m-%d")
    elif query=="tomorrow":
        return(now + timedelta(days=1)).strftime("明天是:%Y-%m-%d")
    elif query=="yesterday":
        return(now + timedelta(days=1)).strftime("昨天是:%Y-%m-%d")
    elif query=="weekday":
        weekdays =["星期一","星期二","星期三","星期四","星期五","星期六","星期日"]
        return f"今天是{weekdays[now.weekday()]}"
    else:
        return "不支持的查询类型"

@tool
def get_Rag(query):
    """
    根据用户的问题从骑行知识库中检索相关参考资料
    Args:
        query:用户的问题
    """
    return Rag_func(query)


def Rag_func(query):
    texts = []
    # 循环文件夹中的每一个文件
    for filename in os.listdir("./text"):
        # 如果文件的后缀名是txt则进行操作
        if filename.endswith(".txt"):
            # 让文件夹和文件做拼接
            file_path = os.path.join("./text", filename)
            # 读取
            with open(file_path, "r", encoding="utf-8") as f:
                # fread读取文件内容
                content = f.read()
                # 把内容存在texts中
                texts.append(content)
    # 创建分割器
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=100,  # 100个字符为1块
        chunk_overlap=50,  # 重复
        length_function=len
    )
    # 数据的转换：list---str
    res_text = "".join(texts)
    # 开始分块
    chunks = splitter.split_text(res_text)
    # 创建向量库
    vector_store = InMemoryVectorStore(embedding=DashScopeEmbeddings(model="text-embedding-v4"))
    # 把块的内容丢到向量库中
    vector_store.add_texts(chunks)
    # 测试
    res = vector_store.similarity_search(query, k=3)
    # 把检测出来的结果做拼接----纯文本
    chunk_text = "["
    for doc in res:
        chunk_text += doc.page_content
    chunk_text += "]"
    return chunk_text
    # res = chain.invoke({
    #     "history": st.session_state.list,
    #     "text": question,
    #     "nickname": st.session_state.nickname,
    #     "nature": st.session_state.nature,
    #     "new_text": Rag_func(question)
    # })
