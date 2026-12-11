"""DashScope 文本向量封装（兼容 LangChain Embeddings 接口）。

langchain-dashscope 0.1.x 依赖 langchain-core 1.x 中已移除的 pydantic_v1 模块,
无法与新版本 LangChain 共存,因此改为直接基于 dashscope SDK 实现。
模型与密钥配置方式不变:DASHSCOPE_API_KEY 环境变量 + text-embedding-v4 模型。
"""
import os
from typing import List

import dashscope
from langchain_core.embeddings import Embeddings

# DashScope 向量接口单次请求最多 10 条文本
_MAX_BATCH = 10


class DashScopeEmbeddings(Embeddings):
    """基于 DashScope(百炼) text-embedding 系列模型的向量封装。"""

    def __init__(self, model: str = "text-embedding-v4"):
        self.model = model

    def _embed_batch(self, texts: List[str]) -> List[List[float]]:
        api_key = os.getenv("DASHSCOPE_API_KEY")
        if not api_key:
            raise RuntimeError("未配置 DASHSCOPE_API_KEY 环境变量,无法调用向量模型")
        embeddings: List[List[float]] = [None] * len(texts)  # type: ignore
        # 超过单次上限时分批调用,按返回的 index 回填,保证顺序一致
        for start in range(0, len(texts), _MAX_BATCH):
            batch = texts[start:start + _MAX_BATCH]
            resp = dashscope.TextEmbedding.call(
                model=self.model,
                input=batch,
                api_key=api_key,
            )
            if resp.status_code != 200:
                raise RuntimeError(
                    f"DashScope 向量调用失败: {resp.code} {resp.message}"
                )
            for item in resp.output["embeddings"]:
                embeddings[start + item["index"]] = item["embedding"]
        return embeddings

    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        return self._embed_batch(list(texts))

    def embed_query(self, text: str) -> List[float]:
        return self._embed_batch([text])[0]
