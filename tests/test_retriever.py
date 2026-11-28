
import unittest
import tempfile
from pathlib import Path

import numpy as np

from app.rag.vector_store import VectorStore
from app.rag.retriever import Retriever


# 模拟 Embedder，不加载真实模型
class MockEmbedder:

    def __init__(self):
        self.query_embedding = None

    def embed_query(self, query):
        if not query.strip():
            raise ValueError("Query cannot be empty.")

        return self.query_embedding


class TestRetriever(unittest.TestCase):

    def setUp(self):
        # 创建独立临时目录
        self.temp_dir = tempfile.TemporaryDirectory(
            dir=Path(__file__).resolve().parents[1] / "temp"
        )

        temp_path = Path(self.temp_dir.name)

        # 初始化 VectorStore
        self.vector_store = VectorStore(
            processed_dir=temp_path / "processed",
            storage_dir=temp_path / "storage"
        )

        # 构造人工测试数据
        self.chunks = [
            {
                "chunk_id": "chunk_001",
                "source": "return_policy.md",
                "heading": "Return Policy",
                "text": "Customers can return products within 30 days.",
                "embedding": [1.0, 0.0, 0.0]
            },
            {
                "chunk_id": "chunk_002",
                "source": "refund_policy.md",
                "heading": "Refund Policy",
                "text": "Refunds are issued through the original payment method.",
                "embedding": [0.8, 0.6, 0.0]
            },
            {
                "chunk_id": "chunk_003",
                "source": "shipping_policy.md",
                "heading": "Shipping Policy",
                "text": "Orders are processed within 1-3 business days.",
                "embedding": [0.0, 1.0, 0.0]
            },
            {
                "chunk_id": "chunk_004",
                "source": "damaged_item_policy.md",
                "heading": "Damaged Item Policy",
                "text": "Customers should report damaged products.",
                "embedding": [0.0, 0.0, 1.0]
            }
        ]

        # 保存测试向量
        self.vector_store.save_index(self.chunks)

        # 模拟查询向量
        self.embedder = MockEmbedder()
        self.embedder.query_embedding = np.array(
            [1.0, 0.0, 0.0],
            dtype=np.float32
        )

    def tearDown(self):
        self.temp_dir.cleanup()

    def create_retriever(self, method):
        """创建指定搜索方式的 Retriever。"""

        return Retriever(
            embedder=self.embedder,
            vector_store=self.vector_store,
            search_method=method
        )

    def test_brute_force(self):
        """测试暴力搜索的结果排序。"""

        retriever = self.create_retriever("brute_force")

        results = retriever.retrieve(
            "How long can I return a product?",
            top_k=3
        )

        self.assertEqual(len(results), 3)

        # 第一条结果应当是完全匹配的向量
        self.assertEqual(
            results[0]["chunk_id"], "chunk_001"
        )

        # 相似度应当从高到低排列
        scores = [result["score"] for result in results]

        self.assertEqual(scores, sorted(scores, reverse=True))

        # 第一条结果的余弦相似度应为 1
        self.assertAlmostEqual(scores[0], 1.0, places=5)

    def test_hnsw(self):
        """测试 HNSW 搜索能否正常返回结果。"""

        retriever = self.create_retriever("hnsw")

        results = retriever.retrieve(
            "How long can I return a product?",
            top_k=3
        )

        self.assertEqual(len(results), 3)

        # 查询向量与 chunk_001 完全相同
        self.assertEqual(
            results[0]["chunk_id"], "chunk_001"
        )

        # 检查分数是否有效
        for result in results:
            self.assertTrue(np.isfinite(result["score"]))

    def test_search_methods_consistency(self):
        """测试 HNSW 与暴力搜索结果具有一定的一致性。检查两种算法的 Top-K 重合率，不再要求完全一致"""
        brute_retriever = self.create_retriever("brute_force")
        hnsw_retriever = self.create_retriever("hnsw")

        brute_results = brute_retriever.retrieve(
            "test question", top_k=3
        )
        hnsw_results = hnsw_retriever.retrieve(
            "test question", top_k=3
        )

        brute_ids = {item["chunk_id"] for item in brute_results}
        hnsw_ids = {item["chunk_id"] for item in hnsw_results}

        recall = len(brute_ids & hnsw_ids) / len(brute_ids)

        self.assertGreaterEqual(recall, 2 / 3)

    def test_top_k_limit(self):
        """测试 Top-K 超过向量数量时的处理。"""

        retriever = self.create_retriever("brute_force")

        results = retriever.retrieve(
            "Return policy question",
            top_k=100
        )

        self.assertEqual(len(results), len(self.chunks))

    def test_return_metadata(self):
        """测试是否正确返回文本和元数据。"""

        retriever = self.create_retriever("brute_force")

        results = retriever.retrieve(
            "Return policy question",
            top_k=1
        )

        result = results[0]

        self.assertIn("text", result)
        self.assertIn("source", result)
        self.assertIn("heading", result)
        self.assertIn("score", result)

        # 检索结果不应包含 Embedding
        self.assertNotIn("embedding", result)

    def test_empty_question(self):
        """测试空问题。"""

        retriever = self.create_retriever("brute_force")

        with self.assertRaises(ValueError):
            retriever.retrieve("", top_k=3)

    def test_invalid_top_k(self):
        """测试非法 Top-K。"""

        retriever = self.create_retriever("brute_force")

        with self.assertRaises(ValueError):
            retriever.retrieve("Return policy", top_k=0)

    def test_invalid_search_method(self):
        """测试非法搜索算法。"""

        with self.assertRaises(ValueError):
            Retriever(
                embedder=self.embedder,
                vector_store=self.vector_store,
                search_method="invalid"
            )

    def test_dimension_mismatch(self):
        """测试查询向量维度不一致。"""

        retriever = self.create_retriever("brute_force")

        self.embedder.query_embedding = np.array(
            [1.0, 0.0],
            dtype=np.float32
        )

        with self.assertRaises(ValueError):
            retriever.retrieve("Return policy", top_k=3)

    def test_zero_query_embedding(self):
        """测试零向量查询。"""

        retriever = self.create_retriever("brute_force")

        self.embedder.query_embedding = np.array(
            [0.0, 0.0, 0.0],
            dtype=np.float32
        )

        with self.assertRaises(ValueError):
            retriever.retrieve("Return policy", top_k=3)


if __name__ == "__main__":
    unittest.main()
