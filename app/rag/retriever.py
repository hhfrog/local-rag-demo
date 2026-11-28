
import numpy as np
import hnswlib


class Retriever:
    def __init__(
        self,
        embedder,
        vector_store,
        search_method="brute_force",
        hnsw_m=16,
        ef_construction=200,
        ef_search=50
    ):
        """
        输入：
            embedder: Embedder 对象
            vector_store: VectorStore 对象
            search_method: 检索算法，brute_force 或 hnsw

        输出：
            Retriever 对象
        """

        self.embedder = embedder
        self.vector_store = vector_store
        self.search_method = search_method

        self.hnsw_m = hnsw_m
        self.ef_construction = ef_construction
        self.ef_search = ef_search

        self.logs = []

        # 加载已经保存的文本块和向量
        self.chunks = self.vector_store.load_index()

        if not self.chunks:
            raise ValueError("Vector store is empty.")

        # 提取所有 Embedding，组成二维矩阵
        self.embeddings = np.asarray(
            [chunk["embedding"] for chunk in self.chunks],
            dtype=np.float32
        )

        if self.embeddings.ndim != 2:
            raise ValueError("Embeddings must be a 2D matrix.")

        if not np.isfinite(self.embeddings).all():
            raise ValueError("Embeddings contain NaN or Inf.")

        # 检查零向量，并统一进行 L2 归一化
        norms = np.linalg.norm(self.embeddings, axis=1, keepdims=True)

        if np.any(norms == 0):
            raise ValueError("Zero embedding detected.")

        self.embeddings = self.embeddings / norms

        self.embedding_dimension = self.embeddings.shape[1]

        # 根据选择的算法建立索引
        if self.search_method == "hnsw":
            self._build_hnsw_index()

        elif self.search_method != "brute_force":
            raise ValueError(
                "search_method must be 'brute_force' or 'hnsw'."
            )

    def _build_hnsw_index(self):
        """构建 HNSW 近似最近邻索引。"""

        self.index = hnswlib.Index(
            space="cosine",
            dim=self.embedding_dimension
        )

        self.index.init_index(
            max_elements=len(self.chunks),
            ef_construction=self.ef_construction,
            M=self.hnsw_m
        )

        # 使用矩阵行号作为内部索引标签
        labels = np.arange(len(self.chunks))

        self.index.add_items(
            self.embeddings,
            labels
        )

        self.index.set_ef(
            max(self.ef_search, 1)
        )

        self.logs.append(
            f"HNSW index built with {len(self.chunks)} vectors."
        )

    def _search_brute_force(self, query_embedding, top_k):
        """使用 NumPy 进行精确余弦相似度搜索。"""

        # 归一化查询向量
        query_norm = np.linalg.norm(query_embedding)

        if query_norm == 0:
            raise ValueError("Query embedding is a zero vector.")

        query_embedding = query_embedding / query_norm

        # 归一化向量之间的点积等于余弦相似度
        scores = self.embeddings @ query_embedding

        # 获取相似度最高的 Top-K
        indices = np.argsort(scores)[::-1][:top_k]

        return indices, scores[indices]

    def _search_hnsw(self, query_embedding, top_k):
        """使用 HNSW 进行近似最近邻搜索。"""

        query_norm = np.linalg.norm(query_embedding)

        if query_norm == 0:
            raise ValueError("Query embedding is a zero vector.")

        query_embedding = query_embedding / query_norm

        # HNSW 返回内部标签和 cosine distance
        labels, distances = self.index.knn_query(
            query_embedding.reshape(1, -1),
            k=top_k
        )

        # cosine similarity = 1 - cosine distance
        scores = 1.0 - distances[0]

        return labels[0], scores

    def retrieve(self, question: str, top_k=5):
        """
        根据用户问题检索最相关的政策文本块。

        输入：
            question: str，用户问题
            top_k: int，返回结果数量

        输出：
            list[dict]，包含文本块、元数据和相似度分数
        """

        if not isinstance(question, str) or not question.strip():
            raise ValueError("Question cannot be empty.")

        if not isinstance(top_k, int) or isinstance(top_k, bool) or top_k <= 0:
            raise ValueError("top_k must be a positive integer.")

        # 将用户问题转换为 Embedding
        query_embedding = np.asarray(
            self.embedder.embed_query(question),
            dtype=np.float32
        )

        if query_embedding.ndim != 1:
            raise ValueError("Query embedding must be a 1D vector.")

        if len(query_embedding) != self.embedding_dimension:
            raise ValueError("Query embedding dimension mismatch.")

        if not np.isfinite(query_embedding).all():
            raise ValueError("Query embedding contains NaN or Inf.")

        # 实际返回数量不能超过向量总数
        top_k = min(top_k, len(self.chunks))

        # 根据选择的算法执行搜索
        if self.search_method == "brute_force":
            indices, scores = self._search_brute_force(
                query_embedding, top_k
            )

        else:
            indices, scores = self._search_hnsw(
                query_embedding, top_k
            )

        # 根据索引位置找回原始文本块
        results = []

        for index, score in zip(indices, scores):

            chunk = self.chunks[int(index)]

            # 不把 Embedding 向量传递给后续生成模块
            result = {
                key: value
                for key, value in chunk.items()
                if key != "embedding"
            }

            result["score"] = float(score)

            results.append(result)

        self.logs.append({
            "question": question,
            "search_method": self.search_method,
            "result_count": len(results)
        })

        return results
