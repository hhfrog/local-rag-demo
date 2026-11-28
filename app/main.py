
from app.rag.pipeline import RAGPipeline


def main():

    print("=" * 50)
    print("Cross-border E-commerce After-sales RAG System")
    print("=" * 50)

    # 1. 初始化 RAG Pipeline
    pipeline = RAGPipeline(
        search_method="brute_force"
    )

    # 2. 检查已有索引
    chunks_exists = pipeline.vector_store.chunks_path.exists()
    index_exists = pipeline.vector_store.index_path.exists()

    try:
        if chunks_exists and index_exists:
            print("\nLoading existing knowledge base...")

            count = pipeline.load_knowledge_base()

        else:
            print("\nBuilding knowledge base...")

            count = pipeline.build_knowledge_base()

        print(f"Knowledge base ready. Total chunks: {count}")

    except Exception as e:
        print(f"\nFailed to initialize knowledge base: {e}")
        return

    # 3. 进入问答循环
    print("\nSystem is ready.")
    print("Enter your question to start.")
    print("Enter /rebuild to rebuild the knowledge base.")
    print("Enter /exit to quit.")

    while True:

        question = input("\nCustomer: ").strip()

        if not question:
            continue

        if question.lower() == "/exit":
            print("Goodbye!")
            break

        if question.lower() == "/rebuild":

            print("\nRebuilding knowledge base...")

            try:
                count = pipeline.build_knowledge_base()
                print(f"Knowledge base rebuilt. Total chunks: {count}")

            except Exception as e:
                print(f"Rebuild failed: {e}")

            continue

        # 4. 调用 Pipeline 生成回答
        try:
            answer = pipeline.ask(question)

            print("\nAssistant:")
            print(answer)

        except Exception as e:
            print(f"\nError: {e}")


if __name__ == "__main__":
    main()
