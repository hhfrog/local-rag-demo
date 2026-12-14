
from app.rag.loader import DocumentLoader
from app.rag.chunker import Chunker
from app.rag.embedder import Embedder
from app.rag.vector_store import VectorStore
from app.rag.retriever import Retriever
from app.rag.generator import Generator


class RAGPipeline:

    # 知识库包含的政策文件
    DOCUMENT_NAMES = [
        "return_policy.md",
        "refund_policy.md",
        "shipping_policy.md",
        "damaged_item_policy.md",
        "exchange_policy.md",
        "cancellation_policy.md",
        "warranty_policy.md",
        "marketplace_seller_policy.md",
        "subscription_policy.md",
        "price_adjustment_policy.md",
    ]

    def __init__(
        self,
        search_method="brute_force",
        chunk_size=1000,
        embedding_model="BAAI/bge-small-en-v1.5"
    ):
        # 初始化基础模块
        self.loader = DocumentLoader()
        self.chunker = Chunker(chunk_size=chunk_size)
        self.embedder = Embedder(model_name=embedding_model)
        self.vector_store = VectorStore()

        # 检索器和生成器暂时不初始化
        self.retriever = None
        self.generator = None

        self.search_method = search_method
        self.logs = []

    def build_knowledge_base(self, document_names=None):
        """
        构建知识库。

        输入：
            document_names: list[str]，需要处理的政策文件名。

        输出：
            int，成功处理的 Chunk 数量。
        """

        if document_names is None:
            document_names = self.DOCUMENT_NAMES

        # 1. 加载原始政策文档
        documents = self.loader.load_files(document_names)

        # 检查是否有文件加载失败
        missing_files = [
            name for name in document_names
            if name not in documents
        ]

        if missing_files:
            raise FileNotFoundError(
                f"Failed to load policy documents: {missing_files}"
            )

        # 2. 文档分块
        chunks = self.chunker.chunk_documents(documents)

        if not chunks:
            raise ValueError("No chunks were generated.")

        # 3. 文本向量化
        embedded_chunks = self.embedder.embed_chunks(chunks)

        # 4. 保存文本和向量索引
        self.vector_store.save_index(embedded_chunks)

        # 5. 初始化检索器
        self.retriever = Retriever(
            embedder=self.embedder,
            vector_store=self.vector_store,
            search_method=self.search_method
        )

        self.logs.append({
            "operation": "build_knowledge_base",
            "document_count": len(documents),
            "chunk_count": len(embedded_chunks)
        })

        return len(embedded_chunks)

    def load_knowledge_base(self):
        """
        加载已经构建好的知识库。

        输出：
            int，已加载的 Chunk 数量。
        """

        self.retriever = Retriever(
            embedder=self.embedder,
            vector_store=self.vector_store,
            search_method=self.search_method
        )

        chunk_count = len(self.retriever.chunks)

        self.logs.append({
            "operation": "load_knowledge_base",
            "chunk_count": chunk_count
        })

        return chunk_count

    def ask(self, question: str, top_k=5) -> str:
        """
        执行完整的 RAG 问答流程。

        输入：
            question: str，用户问题。
            top_k: int，检索结果数量。

        输出：
            str，最终生成的回答。
        """

        if self.retriever is None:
            raise RuntimeError(
                "Knowledge base is not loaded. "
                "Please build or load it first."
            )

        # 1. 检索相关政策文本
        retrieved_chunks = self.retriever.retrieve(
            question,
            top_k=top_k
        )

        # 2. 按需初始化生成器
        if self.generator is None:
            self.generator = Generator()

        # 3. 根据检索结果生成回答
        answer = self.generator.generate(
            question,
            retrieved_chunks
        )

        self.logs.append({
            "operation": "ask",
            "question": question,
            "retrieved_count": len(retrieved_chunks)
        })

        return answer
