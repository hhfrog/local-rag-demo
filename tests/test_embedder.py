
import unittest

from app.rag.embedder import Embedder
from app.rag.loader import DocumentLoader
from app.rag.chunker import Chunker

dims = 384

class TestEmbedder(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        # 整个测试类只加载一次模型，避免重复加载
        cls.embedder = Embedder()

    def setUp(self):
        # 加载四份政策文档
        self.loader = DocumentLoader()
        documents = self.loader.load_files([
            "return_policy.md",
            "refund_policy.md",
            "shipping_policy.md",
            "damaged_item_policy.md"
        ])

        # 文档分块
        self.chunker = Chunker(chunk_size=1000)
        self.chunks = self.chunker.chunk_documents(documents)

    def test_embed_chunks(self):
        """测试文本向量化是否成功"""

        results = self.embedder.embed_chunks(self.chunks)

        self.assertEqual(len(results), len(self.chunks))

        for chunk in results:
            self.assertIn("embedding", chunk)
            self.assertEqual(len(chunk["embedding"]), dims)
            self.assertTrue(all(isinstance(x, float) for x in chunk["embedding"]))

    def test_metadata_preservation(self):
        """测试向量化后原始元数据是否保留"""

        results = self.embedder.embed_chunks(self.chunks)

        for original, result in zip(self.chunks, results):
            self.assertEqual(original["chunk_id"], result["chunk_id"])
            self.assertEqual(original["source"], result["source"])
            self.assertEqual(original["heading"], result["heading"])
            self.assertEqual(original["text"], result["text"])

    def test_batch_processing(self):
        """测试批量处理"""

        results = self.embedder.embed_chunks(self.chunks)

        self.assertEqual(len(results), len(self.chunks))

        # 检查所有 Chunk 都成功生成向量
        for result in results:
            self.assertEqual(len(result["embedding"]), dims)

    def test_empty_input(self):
        """测试空输入"""

        results = self.embedder.embed_chunks([])

        self.assertEqual(results, [])

    def test_embedding_normalization(self):
        """测试向量是否完成归一化"""

        results = self.embedder.embed_chunks(self.chunks)

        for result in results:
            embedding = result["embedding"]

            norm = sum(x ** 2 for x in embedding) ** 0.5

            self.assertAlmostEqual(norm, 1.0, places=5)


if __name__ == "__main__":
    unittest.main()
