# AI 美食推荐 Agent 🍜

基于 **LangChain Agent + RAG + Streamlit** 的美食推荐助手。支持按「城市 / 季节 / 用餐时段」推荐本地美食，也能用自然语言直接提问，例如：

- 成都春季早餐吃什么？
- 广州现在的时令美食？
- 西安秋天夜宵推荐

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![Streamlit](https://img.shields.io/badge/Streamlit-1.58-red)
![LangChain](https://img.shields.io/badge/LangChain-1.x-green)
![License](https://img.shields.io/badge/License-MIT-yellow)

## 功能特性

- **多工具 Agent**：模型根据问题自主选择工具，而不是固定流程
  - `get_food`：按城市、季节、用餐时段做结构化精确查询
  - `get_time`：获取当前日期、星期、季节和用餐时段（模型自身无法可靠获得）
  - `get_food_rag`：从本地美食文档中做向量检索
- **RAG 知识库**：加载 `./text` 下的 txt 文档，切分后经 DashScope Embedding 向量化并检索 Top-3 片段
- **多轮会话页面**：Streamlit `session_state` 维护当前会话，支持新建 / 加载 / 删除历史会话（本地 JSON）
- **回答约束**：提示词要求优先依据参考资料作答，知识库无记录时明确说明，避免随意编造

## 整体流程

```mermaid
flowchart LR
    U[用户提问] --> S[Streamlit 页面]
    S --> A[LangChain Agent]
    A -->|结构化查询| T1[get_food]
    A -->|时间/季节| T2[get_time]
    A -->|知识检索| T3[get_food_rag]
    T3 --> V[(InMemoryVectorStore)]
    T1 --> A
    T2 --> A
    T3 --> A
    A --> R[生成回答]
    R --> S
    S --> H[保存会话 JSON]
```

RAG 检索链路：`读取 txt → RecursiveCharacterTextSplitter 切分 → text-embedding-v4 向量化 → 内存向量库 → similarity_search(k=3) → 拼接参考资料`。

## 技术栈

| 组件 | 用途 |
| --- | --- |
| Streamlit | 聊天式前端、会话状态管理 |
| LangChain（`create_agent`） | Agent 编排、工具调用 |
| langchain-openai（ChatOpenAI） | 通过 OpenAI 兼容协议调用模型 |
| dashscope（内置封装 dashscope_embeddings.py） | DashScope Embedding（`text-embedding-v4`），因 langchain-dashscope 不兼容 LangChain 1.x，改为本地实现 |
| InMemoryVectorStore | 内存向量存储 |

## 快速开始

```bash
git clone https://github.com/githu-gif/RAG.git
cd RAG
pip install -r requirements.txt
```

配置环境变量：

```powershell
# Windows PowerShell
$env:OPENAI_API_KEY="你的模型 API Key"
$env:MODEL_BASE_URL="https://<your-endpoint>/compatible-mode/v1"
$env:MODEL_NAME="deepseek-v4-pro-0813"
$env:DASHSCOPE_API_KEY="你的 DashScope API Key"
```

```bash
# macOS / Linux
export OPENAI_API_KEY="你的模型 API Key"
export MODEL_BASE_URL="https://<your-endpoint>/compatible-mode/v1"
export MODEL_NAME="deepseek-v4-pro-0813"
export DASHSCOPE_API_KEY="你的 DashScope API Key"
```

启动：

```bash
streamlit run main_food.py
```

也可以直接 `python main_food.py`，脚本检测到 Streamlit 运行时未初始化时会自动用 `streamlit run` 重启自身。

### 模型配置

所有配置均通过环境变量读取，代码中不保存任何服务地址或密钥：

| 环境变量 | 是否必需 | 说明 |
| --- | --- | --- |
| `MODEL_BASE_URL` | 必需 | OpenAI 兼容的模型服务地址，未设置时页面会给出提示并停止运行 |
| `MODEL_NAME` | 可选 | 模型名称，默认 `deepseek-v4-pro-0813` |
| `OPENAI_API_KEY` | 必需 | 作为 `ChatOpenAI` 的鉴权 Key，需与服务地址匹配 |
| `DASHSCOPE_API_KEY` | 必需 | `DashScopeEmbeddings` 自动读取，用于文本向量化 |


## 目录结构

```
RAG/
├── main_food.py          # 美食推荐主程序（Agent + Streamlit 页面）
├── tool_food.py          # 三个工具：get_food / get_time / get_food_rag
├── text/
│   └── 美食推荐.txt       # 美食知识库（10 座城市 × 4 季节 × 4 时段）
├── lessons/              # 学习过程中的练习脚本与示例数据
├── data/                 # 本地会话存档（已 gitignore，运行后自动生成）
├── requirements.txt
└── LICENSE
```

> `lessons/` 目录是学习过程中的练习脚本和示例数据（`01~14` 编号脚本、`main_rag.py`、`main_agent.py`、`tool.py` 等），与主程序无关，项目主入口为 `main_food.py`。

## 关键参数

| 参数 | 位置 | 说明 |
| --- | --- | --- |
| `chunk_size=100` | `tool_food.py` | 每块约 100 字符，语料较短所以切得较细 |
| `chunk_overlap=50` | `tool_food.py` | 相邻块重叠，降低答案被边界截断的概率 |
| `k=3` | `tool_food.py` | 返回最相关的 3 个片段 |
| `batch_size=10` | `tool_food.py` | DashScope Embedding 单次批量限制，需分批入库 |

## 已知限制

- 每次调用 `get_food_rag` 都会重新读取文件、切分并生成向量，未做索引缓存，延迟较高
- 会话历史仅用于页面展示，尚未把历史消息传入 Agent，对「那晚餐呢」这类追问支持不足
- `./text` 下所有 txt 会被合并检索，未按城市等元数据过滤
- `get_time` 返回的「下午茶」时段不在 `get_food` 的可选值中，存在边界不一致

## 后续优化方向

1. 向量索引持久化（FAISS / Chroma），仅在文档变更时更新
2. 真正的多轮上下文：把历史消息传入 Agent，并做长度或摘要控制
3. 为文本块补充 `city / season / meal / source` 元数据，先过滤再检索
4. 增加无答案判定与相似度阈值，降低幻觉
5. 建立评测集，衡量检索命中率与答案忠实度

## License

[MIT](LICENSE)
