
import unittest
from unittest.mock import Mock, patch

from app.rag.generator import Generator


class TestGenerator(unittest.TestCase):

    def setUp(self):
        # 模拟检索结果
        self.retrieved_chunks = [
            {
                "chunk_id": "chunk_001",
                "source": "damaged_item_policy.md",
                "heading": "Damaged Items",
                "text": (
                    "If a product arrives damaged, "
                    "customers should provide photos. "
                    "The seller may offer a replacement "
                    "or refund after investigation."
                ),
                "score": 0.95
            },
            {
                "chunk_id": "chunk_002",
                "source": "refund_policy.md",
                "heading": "Refund Processing",
                "text": (
                    "Refund processing follows the "
                    "Refund Policy and requires approval."
                ),
                "score": 0.88
            }
        ]

        self.question = "What should I do if my product arrives damaged?"

        # 模拟 API 返回结果
        self.mock_response = Mock()
        self.mock_response.choices = [
            Mock(
                message=Mock(
                    content="Please provide photos of the damaged product. "
                            "The support team will review your case."
                )
            )
        ]

    @patch("app.rag.generator.load_dotenv")
    @patch("app.rag.generator.OpenAI")
    @patch.dict(
        "os.environ",
        {
            "LLM_API_KEY": "test-api-key",
            "LLM_BASE_URL": "https://api.deepseek.com",
            "LLM_MODEL_ID": "deepseek-v4-pro",
            "LLM_TIMEOUT": "60"
        }
    )
    def create_generator(self, mock_openai, mock_load_dotenv):
        """创建使用模拟 API 客户端的 Generator。"""
        generator = Generator()

        self.mock_client = mock_openai.return_value
        self.mock_client.chat.completions.create.return_value = (
            self.mock_response
        )

        return generator

    def test_format_context(self):
        """测试检索结果能否正确转换为上下文文本。"""
        generator = self.create_generator()

        context = generator._format_context(self.retrieved_chunks)

        self.assertIn("damaged_item_policy.md", context)
        self.assertIn("Damaged Items", context)
        self.assertIn("chunk_001", context)
        self.assertIn("provide photos", context)

    def test_generate(self):
        """测试回答生成及返回结果。"""
        generator = self.create_generator()

        answer = generator.generate(
            self.question,
            self.retrieved_chunks
        )

        self.assertIsInstance(answer, str)
        self.assertIn("damaged product", answer)

        # 确认 API 被调用
        self.mock_client.chat.completions.create.assert_called_once()

    def test_generate_empty_question(self):
        """测试空问题。"""
        generator = self.create_generator()

        with self.assertRaises(ValueError):
            generator.generate("", self.retrieved_chunks)

    def test_generate_invalid_chunks(self):
        """测试非法检索结果类型。"""
        generator = self.create_generator()

        with self.assertRaises(TypeError):
            generator.generate(self.question, "invalid")

    def test_generate_no_chunks(self):
        """测试没有检索结果时不调用 API。"""
        generator = self.create_generator()

        answer = generator.generate(self.question, [])

        self.assertIsInstance(answer, str)
        self.assertIn("没有检索到", answer)

        self.mock_client.chat.completions.create.assert_not_called()

    def test_generate_empty_context(self):
        """测试检索结果中没有有效文本时不调用 API。"""
        generator = self.create_generator()

        chunks = [
            {
                "chunk_id": "chunk_001",
                "source": "test.md",
                "heading": "Test",
                "text": "   "
            }
        ]

        answer = generator.generate(self.question, chunks)

        self.assertIn("没有可用于回答", answer)
        self.mock_client.chat.completions.create.assert_not_called()

    def test_generate_empty_response(self):
        """测试模型返回空回答。"""
        generator = self.create_generator()

        self.mock_client.chat.completions.create.return_value.choices[
            0
        ].message.content = None

        with self.assertRaises(ValueError):
            generator.generate(self.question, self.retrieved_chunks)


if __name__ == "__main__":
    unittest.main()
