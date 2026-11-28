
import unittest

from app.rag.loader import DocumentLoader


class TestDocumentLoader(unittest.TestCase):

    def setUp(self):
        """每个测试开始前创建一个新的 Loader 实例"""
        self.loader = DocumentLoader()

    def test_load_single_file(self):
        """测试单个文件是否成功加载"""

        documents = self.loader.load_files(["return_policy.md"])

        self.assertIn("return_policy.md", documents)
        self.assertIsInstance(documents["return_policy.md"], str)
        self.assertGreater(len(documents["return_policy.md"]), 0)

    def test_load_multiple_files(self):
        """测试多个文件是否成功加载"""

        file_names = [
            "return_policy.md",
            "refund_policy.md",
            "shipping_policy.md",
            "damaged_item_policy.md"
        ]

        documents = self.loader.load_files(file_names)

        self.assertEqual(len(documents), 4)
        self.assertEqual(self.loader.logs[0]["success_count"], 4)
        self.assertEqual(self.loader.logs[0]["status"], "success")

    def test_file_not_found(self):
        """测试文件不存在时是否正确记录失败"""

        documents = self.loader.load_files(["nonexistent.md"])

        self.assertEqual(len(documents), 0)
        self.assertEqual(self.loader.logs[0]["failure_count"], 1)
        self.assertEqual(self.loader.logs[0]["status"], "failed")

    def test_request_id_increment(self):
        """测试多次调用时请求编号是否递增"""

        self.loader.load_files(["return_policy.md"])
        self.loader.load_files(["refund_policy.md"])

        self.assertEqual(self.loader.logs[0]["request_id"], 1)
        self.assertEqual(self.loader.logs[1]["request_id"], 2)


if __name__ == "__main__":
    unittest.main()
