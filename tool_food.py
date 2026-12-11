from datetime import datetime, timedelta
import os
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.vectorstores import InMemoryVectorStore
from dashscope_embeddings import DashScopeEmbeddings

from langchain_core.tools import tool


@tool
def get_food(city: str, season: str, meal: str) -> str:
    """
    根据城市、季节、用餐时段查询当地美食推荐
    Args:
        city:具体的城市名称,例如 北京、上海、广州、成都、西安、杭州、长沙、重庆、南京、武汉
        season:季节,可选值 春季、夏季、秋季、冬季
        meal:用餐时段,可选值 早餐、午餐、晚餐、夜宵
    """
    food_db = {
        "北京": {
            "春季": {"早餐": "豆汁焦圈", "午餐": "春饼烤鸭", "晚餐": "葱烧海参", "夜宵": "炸灌肠"},
            "夏季": {"早餐": "杏仁豆腐", "午餐": "麻酱凉面", "晚餐": "蒜泥白肉", "夜宵": "小龙虾"},
            "秋季": {"早餐": "糖油饼", "午餐": "栗子鸡", "晚餐": "铜锅涮羊肉", "夜宵": "爆肚"},
            "冬季": {"早餐": "面茶", "午餐": "羊蝎子", "晚餐": "涮羊肉火锅", "夜宵": "卤煮火烧"},
        },
        "上海": {
            "春季": {"早餐": "生煎包", "午餐": "腌笃鲜", "晚餐": "红烧肉", "夜宵": "葱油拌面"},
            "夏季": {"早餐": "冷面", "午餐": "白斩鸡", "晚餐": "醉鸡", "夜宵": "糟卤毛豆"},
            "秋季": {"早餐": "蟹壳黄", "午餐": "大闸蟹", "晚餐": "蟹粉狮子头", "夜宵": "粢饭团"},
            "冬季": {"早餐": "小笼包", "午餐": "排骨年糕", "晚餐": "腌笃鲜砂锅", "夜宵": "排骨年糕"},
        },
        "广州": {
            "春季": {"早餐": "肠粉", "午餐": "白切鸡", "晚餐": "烧鹅", "夜宵": "艇仔粥"},
            "夏季": {"早餐": "及第粥", "午餐": "冬瓜盅", "晚餐": "荷香蒸饭", "夜宵": "炒田螺"},
            "秋季": {"早餐": "虾饺", "午餐": "腊味煲仔饭", "晚餐": "老火靓汤", "夜宵": "干炒牛河"},
            "冬季": {"早餐": "糯米鸡", "午餐": "羊肉煲", "晚餐": "打边炉", "夜宵": "烤生蚝"},
        },
        "成都": {
            "春季": {"早餐": "红油抄手", "午餐": "回锅肉", "晚餐": "麻婆豆腐", "夜宵": "串串香"},
            "夏季": {"早餐": "凉粉", "午餐": "冷吃兔", "晚餐": "钵钵鸡", "夜宵": "麻辣小龙虾"},
            "秋季": {"早餐": "担担面", "午餐": "水煮牛肉", "晚餐": "夫妻肺片", "夜宵": "冒菜"},
            "冬季": {"早餐": "肥肠粉", "午餐": "羊肉汤", "晚餐": "毛血旺", "夜宵": "烧烤"},
        },
        "西安": {
            "春季": {"早餐": "胡辣汤", "午餐": "肉夹馍", "晚餐": "羊肉泡馍", "夜宵": "烤肉"},
            "夏季": {"早餐": "凉皮", "午餐": "biangbiang面", "晚餐": "酸汤水饺", "夜宵": "烤面筋"},
            "秋季": {"早餐": "油茶麻花", "午餐": "葫芦鸡", "晚餐": "水盆羊肉", "夜宵": "烤油馍"},
            "冬季": {"早餐": "甑糕", "午餐": "羊肉面", "晚餐": "炖土鸡", "夜宵": "砂锅米线"},
        },
        "杭州": {
            "春季": {"早餐": "片儿川", "午餐": "龙井虾仁", "晚餐": "东坡肉", "夜宵": "葱包桧"},
            "夏季": {"早餐": "西湖藕粉", "午餐": "西湖醋鱼", "晚餐": "荷叶粉蒸肉", "夜宵": "小笼包"},
            "秋季": {"早餐": "桂花酒酿圆子", "午餐": "桂花糖藕", "晚餐": "蟹酿橙", "夜宵": "油冬儿"},
            "冬季": {"早餐": "猫耳朵", "午餐": "笋干老鸭煲", "晚餐": "清汤鱼圆", "夜宵": "定胜糕"},
        },
        "长沙": {
            "春季": {"早餐": "米粉", "午餐": "剁椒鱼头", "晚餐": "口味虾", "夜宵": "臭豆腐"},
            "夏季": {"早餐": "刮凉粉", "午餐": "辣椒炒肉", "晚餐": "口味蛇", "夜宵": "口味蟹"},
            "秋季": {"早餐": "糖油粑粑", "午餐": "腊味合蒸", "晚餐": "永州血鸭", "夜宵": "烧烤"},
            "冬季": {"早餐": "猪血粑粑", "午餐": "麻辣子鸡", "晚餐": "组庵鱼翅", "夜宵": "口味虾"},
        },
        "重庆": {
            "春季": {"早餐": "小面", "午餐": "毛血旺", "晚餐": "辣子鸡", "夜宵": "烤鱼"},
            "夏季": {"早餐": "凉虾", "午餐": "酸辣粉", "晚餐": "泉水鸡", "夜宵": "麻辣小龙虾"},
            "秋季": {"早餐": "抄手", "午餐": "水煮鱼", "晚餐": "老火锅", "夜宵": "串串香"},
            "冬季": {"早餐": "汤圆", "午餐": "羊肉汤锅", "晚餐": "鸳鸯火锅", "夜宵": "烤脑花"},
        },
        "南京": {
            "春季": {"早餐": "鸭血粉丝汤", "午餐": "盐水鸭", "晚餐": "美人肝", "夜宵": "活珠子"},
            "夏季": {"早餐": "凉面", "午餐": "美人肝", "晚餐": "炖菜核", "夜宵": "鸭油烧饼"},
            "秋季": {"早餐": "赤豆元宵", "午餐": "桂花鸭", "晚餐": "蟹黄汤包", "夜宵": "牛肉锅贴"},
            "冬季": {"早餐": "蒸饺", "午餐": "炖生敲", "晚餐": "狮子头", "夜宵": "回卤干"},
        },
        "武汉": {
            "春季": {"早餐": "热干面", "午餐": "排骨藕汤", "晚餐": "豆皮", "夜宵": "鸭脖"},
            "夏季": {"早餐": "凉面", "午餐": "清蒸武昌鱼", "晚餐": "沔阳三蒸", "夜宵": "麻辣小龙虾"},
            "秋季": {"早餐": "豆皮", "午餐": "红烧鮰鱼", "晚餐": "八卦汤", "夜宵": "烧烤"},
            "冬季": {"早餐": "糊汤粉", "午餐": "腊肉炒菜薹", "晚餐": "黄陂三合", "夜宵": "欢喜坨"},
        },
    }
    city_data = food_db.get(city)
    if not city_data:
        return f"{city} 暂无美食信息,目前支持的城市:北京、上海、广州、成都、西安、杭州、长沙、重庆、南京、武汉"
    season_data = city_data.get(season)
    if not season_data:
        return f"{city} 暂无 {season} 的美食信息,季节可选:春季、夏季、秋季、冬季"
    result = season_data.get(meal)
    if not result:
        return f"{city} {season} 暂无 {meal} 的美食信息,时段可选:早餐、午餐、晚餐、夜宵"
    return f"{city} {season} {meal} 推荐美食:{result}"


@tool
def get_time(query: str = "current") -> str:
    """
    query:查询时间参数
    "current":获取当前时间并判断用餐时段
    "date":今天的日期
    "weekday":今天是周几
    "season":根据月份判断当前季节
    """
    now = datetime.now()
    if query == "current":
        hour = now.hour
        if 5 <= hour < 10:
            meal = "早餐"
        elif 10 <= hour < 14:
            meal = "午餐"
        elif 14 <= hour < 18:
            meal = "下午茶"
        elif 18 <= hour < 22:
            meal = "晚餐"
        else:
            meal = "夜宵"
        return now.strftime(f"当前时间是:%Y-%m-%d %H-%M-%S, 用餐时段:{meal}")
    elif query == "date":
        return now.strftime("今天是:%Y-%m-%d")
    elif query == "weekday":
        weekdays = ["星期一", "星期二", "星期三", "星期四", "星期五", "星期六", "星期日"]
        return f"今天是{weekdays[now.weekday()]}"
    elif query == "season":
        month = now.month
        if 3 <= month <= 5:
            season = "春季"
        elif 6 <= month <= 8:
            season = "夏季"
        elif 9 <= month <= 11:
            season = "秋季"
        else:
            season = "冬季"
        return f"当前季节是:{season}"
    else:
        return "不支持的查询类型,可选:current、date、weekday、season"


@tool
def get_food_rag(query):
    """
    根据用户的问题从美食知识库中检索相关参考资料
    Args:
        query:用户的问题
    """
    return food_rag_func(query)


def food_rag_func(query):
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
    # 数据的转换:list---str
    res_text = "".join(texts)
    # 开始分块
    chunks = splitter.split_text(res_text)
    # 创建向量库
    vector_store = InMemoryVectorStore(embedding=DashScopeEmbeddings(model="text-embedding-v4"))
    # 把块的内容丢到向量库中(DashScope embedding 单次批量不能超过10,需分批入库)
    batch_size = 10
    for i in range(0, len(chunks), batch_size):
        vector_store.add_texts(chunks[i:i + batch_size])
    # 测试
    res = vector_store.similarity_search(query, k=3)
    # 把检测出来的结果做拼接----纯文本
    chunk_text = "["
    for doc in res:
        chunk_text += doc.page_content
    chunk_text += "]"
    return chunk_text
