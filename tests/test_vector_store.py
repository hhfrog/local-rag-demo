
import json
import tempfile
import unittest
from pathlib import Path

import numpy as np

from app.rag.vector_store import VectorStore


# 项目根目录
PROJECT_ROOT = Path(__file__).resolve().parents[1]

# 测试临时文件统一放在项目根目录的 temp 文件夹
TEMP_ROOT = PROJECT_ROOT / "temp"
TEMP_ROOT.mkdir(exist_ok=True)


class TestVectorStore(unittest.TestCase):

    def setUp(self):
        # 每个测试创建独立的临时目录
        self.temp_dir = tempfile.TemporaryDirectory(dir=TEMP_ROOT)
        temp_path = Path(self.temp_dir.name)

        self.processed_dir = temp_path / "data" / "processed"
        self.storage_dir = temp_path / "storage"

        self.store = VectorStore(
            processed_dir=self.processed_dir,
            storage_dir=self.storage_dir
        )

        # 构造测试数据，不需要加载 Embedding 模型
        self.chunks = [
            {
                "chunk_id": "return_policy.md::chunk_0000",
                "source": "return_policy.md",
                "heading": "Return Policy",
                "text": "Customers can request a return within 30 days.",
                "embedding": [1.0, 0.0, 0.0]
            },
            {
                "chunk_id": "refund_policy.md::chunk_0000",
                "source": "refund_policy.md",
                "heading": "Refund Policy",
                "text": "Refunds are issued through the original payment method.",
                "embedding": [0.0, 1.0, 0.0]
            },
            {
                "chunk_id": "shipping_policy.md::chunk_0000",
                "source": "shipping_policy.md",
                "heading": "Shipping Policy",
                "text": "Orders are normally processed within 1-3 business days.",
                "embedding": [0.0, 0.0, 1.0]
            }
        ]

    def tearDown(self):
        # 删除当前测试产生的所有临时文件
        self.temp_dir.cleanup()

    def test_save_and_load(self):
        """测试正常保存和加载"""

        self.store.save_index(self.chunks)
        loaded_chunks = self.store.load_index()

        self.assertEqual(len(loaded_chunks), 3)

        for original, loaded in zip(self.chunks, loaded_chunks):
            self.assertEqual(
                original["chunk_id"], loaded["chunk_id"]
            )
            self.assertEqual(
                original["source"], loaded["source"]
            )
            self.assertEqual(
                original["heading"], loaded["heading"]
            )
            self.assertEqual(
                original["text"], loaded["text"]
            )
            np.testing.assert_allclose(
                original["embedding"], loaded["embedding"]
            )

    def test_files_created(self):
        """测试是否正确创建两个存储文件"""

        self.store.save_index(self.chunks)

        self.assertTrue(self.store.chunks_path.exists())
        self.assertTrue(self.store.index_path.exists())

    def test_storage_content(self):
        """测试 JSON 和 NPZ 是否分别保存正确的数据"""

        self.store.save_index(self.chunks)

        # 检查 JSON 中是否保存文本和元数据
        with open(self.store.chunks_path, "r", encoding="utf-8") as f:
            metadata = json.load(f)

        self.assertEqual(len(metadata), 3)
        self.assertEqual(
            metadata[0]["chunk_id"],
            self.chunks[0]["chunk_id"]
        )
        self.assertNotIn("embedding", metadata[0])

        # 检查 NPZ 中是否保存向量和 ID
        with np.load(self.store.index_path, allow_pickle=False) as data:
            embeddings = data["embeddings"]
            chunk_ids = data["chunk_ids"]

        self.assertEqual(embeddings.shape, (3, 3))
        self.assertEqual(chunk_ids.tolist(), [
            chunk["chunk_id"] for chunk in self.chunks
        ])

    def test_empty_chunks(self):
        """测试空输入"""

        with self.assertRaises(ValueError):
            self.store.save_index([])

    def test_missing_field(self):
        """测试缺少必要字段"""

        invalid_chunks = [
            {
                "chunk_id": "test_001",
                "source": "test.md",
                "heading": "Test",
                "text": "Test text"
                # 缺少 embedding
            }
        ]

        with self.assertRaises(ValueError):
            self.store.save_index(invalid_chunks)

    def test_duplicate_chunk_id(self):
        """测试重复的 Chunk ID"""

        invalid_chunks = [
            self.chunks[0],
            self.chunks[0]
        ]

        with self.assertRaises(ValueError):
            self.store.save_index(invalid_chunks)

    def test_invalid_embedding(self):
        """测试包含 NaN 或 Inf 的向量"""

        invalid_chunks = [
            {
                **self.chunks[0],
                "embedding": [1.0, float("nan"), 0.0]
            }
        ]

        with self.assertRaises(ValueError):
            self.store.save_index(invalid_chunks)

    def test_missing_storage_file(self):
        """测试存储文件不存在时是否正确报错"""

        with self.assertRaises(FileNotFoundError):
            self.store.load_index()

    def test_metadata_count_mismatch(self):
        """测试文本块数量与向量数量不一致"""

        self.store.save_index(self.chunks)

        # 手动修改 JSON，删除一条元数据
        with open(self.store.chunks_path, "r", encoding="utf-8") as f:
            metadata = json.load(f)

        metadata.pop()

        with open(self.store.chunks_path, "w", encoding="utf-8") as f:
            json.dump(metadata, f, ensure_ascii=False)

        with self.assertRaises(ValueError):
            self.store.load_index()

    def test_chunk_id_mismatch(self):
        """测试文本块 ID 与向量索引 ID 不一致"""

        self.store.save_index(self.chunks)

        # 修改 NPZ 中的 Chunk ID
        with np.load(self.store.index_path, allow_pickle=False) as data:
            embeddings = data["embeddings"]
            chunk_ids = data["chunk_ids"]

        chunk_ids[0] = "wrong_chunk_id"

        np.savez_compressed(
            self.store.index_path,
            embeddings=embeddings,
            chunk_ids=chunk_ids
        )

        with self.assertRaises(ValueError):
            self.store.load_index()


if __name__ == "__main__":
    unittest.main()
