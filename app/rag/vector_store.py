
import json
from pathlib import Path

import numpy as np


class VectorStore:
    def __init__(self, processed_dir=None, storage_dir=None):
        # 项目根目录
        project_dir = Path(__file__).resolve().parents[2]

        # 支持自定义目录，方便后续编写独立测试
        self.processed_dir = (
            Path(processed_dir)
            if processed_dir is not None
            else project_dir / "data" / "processed"
        )

        self.storage_dir = (
            Path(storage_dir)
            if storage_dir is not None
            else project_dir / "storage"
        )

        self.chunks_path = self.processed_dir / "chunks.json"
        self.index_path = self.storage_dir / "vector_index.npz"

        self.logs = []

    def save_index(self, chunks):
        """
        保存文本块、元数据和 Embedding 向量。

        输入：
            chunks: list[dict]
                每个元素包含 chunk_id、source、heading、
                text 和 embedding。

        输出：
            None
        """

        if not chunks:
            raise ValueError("Cannot save an empty chunk list.")

        chunk_ids = []
        metadata = []
        embeddings = []

        # 提取文本信息和向量
        for chunk in chunks:
            required_fields = {
                "chunk_id", "source", "heading", "text", "embedding"
            }

            if not required_fields.issubset(chunk):
                raise ValueError("Chunk is missing required fields.")

            chunk_ids.append(chunk["chunk_id"])

            # 保存除 embedding 以外的所有信息
            metadata.append({
                key: value
                for key, value in chunk.items()
                if key != "embedding"
            })

            embeddings.append(chunk["embedding"])

        # 检查 chunk_id 是否重复
        if len(chunk_ids) != len(set(chunk_ids)):
            raise ValueError("Duplicate chunk_id detected.")

        # 转换为二维 NumPy 矩阵
        embeddings = np.asarray(embeddings, dtype=np.float32)

        # 检查向量矩阵
        if embeddings.ndim != 2:
            raise ValueError("Embeddings must be a 2D matrix.")

        if not np.isfinite(embeddings).all():
            raise ValueError("Embeddings contain NaN or Inf.")

        # 创建存储目录
        self.processed_dir.mkdir(parents=True, exist_ok=True)
        self.storage_dir.mkdir(parents=True, exist_ok=True)

        # 保存文本块和元数据
        with open(self.chunks_path, "w", encoding="utf-8") as f:
            json.dump(metadata, f, ensure_ascii=False, indent=4)

        # 保存向量矩阵和对应的 ID
        np.savez_compressed(
            self.index_path,
            embeddings=embeddings,
            chunk_ids=np.asarray(chunk_ids, dtype=str)
        )

        self.logs.append(
            f"Saved {len(chunks)} chunks, "
            f"embedding dimension: {embeddings.shape[1]}"
        )

    def load_index(self):
        """
        加载已保存的文本块、元数据和 Embedding。

        输入：
            None

        输出：
            list[dict]
                恢复为 Embedder 原来的数据结构。
        """

        if not self.chunks_path.exists():
            raise FileNotFoundError(self.chunks_path)

        if not self.index_path.exists():
            raise FileNotFoundError(self.index_path)

        # 加载文本信息
        with open(self.chunks_path, "r", encoding="utf-8") as f:
            metadata = json.load(f)

        # 加载向量矩阵和 ID
        with np.load(self.index_path, allow_pickle=False) as data:
            embeddings = data["embeddings"]
            chunk_ids = data["chunk_ids"]

        # 检查文本和向量数量是否一致
        if len(metadata) != len(embeddings):
            raise ValueError("Metadata and embeddings count mismatch.")

        if len(chunk_ids) != len(embeddings):
            raise ValueError("Chunk IDs and embeddings count mismatch.")

        # 检查 ID 对应关系
        metadata_ids = [item["chunk_id"] for item in metadata]

        if metadata_ids != chunk_ids.tolist():
            raise ValueError("Chunk ID order mismatch.")

        # 恢复原始数据结构
        chunks = []

        for item, embedding in zip(metadata, embeddings):
            chunk = item.copy()
            chunk["embedding"] = embedding.tolist()
            chunks.append(chunk)

        self.logs.append(f"Loaded {len(chunks)} chunks.")

        return chunks
