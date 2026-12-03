
from sentence_transformers import SentenceTransformer
import numpy as np

class Embedder:
    def __init__(
        self,
        model_name: str = "BAAI/bge-small-en-v1.5",
        batch_size: int = 16
    ):
        self.model_name = model_name
        self.batch_size = batch_size

        # 加载本地 Embedding 模型
        self.model = SentenceTransformer(
            model_name,
            device="cpu"
        )

        self.logs = []

    def embed_chunks(self, chunks: list[dict]) -> list[dict]:
        """将 Chunk 文本转换为 Embedding 向量。"""

        if not chunks:
            return []

        results = []

        # 按批次提取文本
        for start in range(0, len(chunks), self.batch_size):

            batch = chunks[start:start + self.batch_size]

            texts = [
                f"Heading: {chunk['heading']}\nContent: {chunk['text']}"
                for chunk in batch
            ]
            
            if any(not text.strip() for text in texts):
                raise ValueError("Chunk 中存在空文本")

            # 文本向量化
            embeddings = self.model.encode(
                texts,
                batch_size=self.batch_size,
                normalize_embeddings=True,
                show_progress_bar=False,
                convert_to_numpy=True
            ) 

            # 将向量添加到原始 Chunk
            for chunk, embedding in zip(batch, embeddings):

                result = chunk.copy()
                result["embedding"] = embedding.tolist()

                results.append(result)

        # 记录处理日志
        self.logs.append({
            "model": self.model_name,
            "chunk_count": len(results),
            "embedding_dimension": len(results[0]["embedding"])
        })

        return results

    def embed_query(self, query: str) -> np.ndarray:
        """将用户问题转换为归一化的 Embedding 向量。"""

        if not query.strip():
            raise ValueError("Query cannot be empty.")

        embedding = self.model.encode(
            query,
            normalize_embeddings=True,
            show_progress_bar=False,
            convert_to_numpy=True
        )

        return embedding