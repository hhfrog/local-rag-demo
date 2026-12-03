
import unittest

from app.rag.loader import DocumentLoader
from app.rag.chunker import Chunker


class TestChunker(unittest.TestCase):

    def setUp(self):
        # 加载四份真实政策文档
        self.loader = DocumentLoader()

        self.documents = self.loader.load_files([
            "return_policy.md",
            "refund_policy.md",
            "shipping_policy.md",
            "damaged_item_policy.md"
        ])

        self.chunker = Chunker(chunk_size=1000)

    def test_consecutive_heading_levels(self):
        """测试连续多级 Markdown 标题的层级更新"""

        text = (
            "# 一级标题\n"
            "## 二级标题\n"
            "### 三级标题a\n"
            "正文a\n"
            "### 三级标题b\n"
            "正文b\n"
        )

        chunks = self.chunker.chunk_text(text, "heading_test.md")

        # 检查是否正确生成章节
        self.assertEqual(len(chunks), 2)

    def test_load_four_documents(self):
        """测试四份政策文档是否成功加载"""

        self.assertEqual(len(self.documents), 4)

        for filename, content in self.documents.items():
            self.assertTrue(content.strip(), f"{filename} 内容为空")

    def test_chunk_documents(self):
        """测试四份文档能否正常完成批量分块"""

        chunks = self.chunker.chunk_documents(self.documents)

        self.assertGreater(len(chunks), 0)

        for chunk in chunks:
            self.assertIn("chunk_id", chunk)
            self.assertIn("source", chunk)
            self.assertIn("heading", chunk)
            self.assertIn("text", chunk)

            self.assertTrue(chunk["text"].strip())
            self.assertLessEqual(
                len(chunk["text"]),
                self.chunker.chunk_size
            )

    def test_source_and_chunk_id(self):
        """测试来源信息和 Chunk ID 是否正确"""

        chunks = self.chunker.chunk_documents(self.documents)

        chunk_ids = [chunk["chunk_id"] for chunk in chunks]

        # 每个 Chunk ID 应当唯一
        self.assertEqual(len(chunk_ids), len(set(chunk_ids)))

        # 每个 Chunk 都应当对应原始文件
        for chunk in chunks:
            self.assertIn(chunk["source"], self.documents)

    def test_recursive_split(self):
        """测试超长章节能否递归切分"""

        text = (
            "## Refund Policy\n\n"
            + ("Refund requests must be reviewed within 3 business days.\n\n" * 30)
        )

        chunker = Chunker(chunk_size=100)
        chunks = chunker.chunk_text(text, "test.md")

        self.assertGreater(len(chunks), 1)

        for chunk in chunks:
            self.assertLessEqual(len(chunk["text"]), 100)

            # 拆分后的子块仍然保留章节标题
            self.assertIn("Refund Policy", chunk["heading"])

    def test_logs(self):
        """测试处理日志是否正常记录"""

        self.chunker.chunk_documents(self.documents)

        self.assertEqual(len(self.chunker.logs), 4)

        for log in self.chunker.logs:
            self.assertGreater(log["chunk_count"], 0)


if __name__ == "__main__":
    unittest.main()
