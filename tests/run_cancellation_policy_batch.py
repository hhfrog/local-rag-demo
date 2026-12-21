"""批量运行 Cancellation Policy 测试题。

在项目根目录执行：

    python -m tests.run_cancellation_policy_batch

知识库只加载一次。每题检索一次，再用同一次返回的 chunks 生成回答。
不调用 app.main，也不重复检索。
"""

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.rag.generator import Generator
from app.rag.pipeline import RAGPipeline


QUESTION_FILE = ROOT / "tests" / "cancellation_policy_questions.md"
RESULT_FILE = ROOT / "tests" / "results" / "cancellation_policy_results.json"
QUESTION_PATTERN = re.compile(r"\*\*(CAN-001-T\d+)\*\*\s+(.+)")
TEXT_EDGE_WORDS = 8


def load_questions(path):
    questions = []
    seen = set()

    for line in path.read_text(encoding="utf-8").splitlines():
        match = QUESTION_PATTERN.search(line.strip())
        if not match:
            continue

        test_id = match.group(1)
        if test_id in seen:
            raise ValueError(f"Duplicate test id: {test_id}")

        seen.add(test_id)
        questions.append({
            "test_id": test_id,
            "query": match.group(2).strip()
        })

    if not questions:
        raise ValueError(f"No questions found in {path}")

    return questions


def preview_text(text, word_count=TEXT_EDGE_WORDS):
    words = str(text).split()

    if len(words) <= word_count * 2:
        return " ".join(words)

    head = " ".join(words[:word_count])
    tail = " ".join(words[-word_count:])
    return f"{head} ... {tail}"


def compact_chunks(chunks):
    compacted = []

    for chunk in chunks:
        compacted.append({
            "heading": chunk.get("heading", ""),
            "text": preview_text(chunk.get("text", "")),
            "score": chunk.get("score")
        })

    return compacted


def prepare_pipeline():
    pipeline = RAGPipeline(search_method="brute_force")
    document_names = sorted(
        path.name for path in (ROOT / "data" / "raw").glob("*.md")
    )

    index_ready = (
        pipeline.vector_store.chunks_path.exists()
        and pipeline.vector_store.index_path.exists()
    )

    if index_ready:
        pipeline.load_knowledge_base()
        sources = {chunk["source"] for chunk in pipeline.retriever.chunks}
        if "cancellation_policy.md" in sources:
            return pipeline

    pipeline.build_knowledge_base(document_names)
    return pipeline


def run_one(pipeline, question):
    record = {
        "test_id": question["test_id"],
        "query": question["query"],
        "retrieved_chunks": [],
        "answer": None,
        "error": None
    }

    try:
        if pipeline.retriever is None:
            raise RuntimeError("Knowledge base is not loaded.")

        retrieved = pipeline.retriever.retrieve(question["query"])
        record["retrieved_chunks"] = compact_chunks(retrieved)

        if pipeline.generator is None:
            pipeline.generator = Generator()

        record["answer"] = pipeline.generator.generate(
            question["query"],
            retrieved
        )
    except Exception as error:
        record["error"] = str(error)

    return record


def main():
    questions = load_questions(QUESTION_FILE)
    pipeline = prepare_pipeline()
    results = []

    for index, question in enumerate(questions, start=1):
        print(f"[{index}/{len(questions)}] {question['test_id']}")
        results.append(run_one(pipeline, question))

    RESULT_FILE.parent.mkdir(parents=True, exist_ok=True)
    RESULT_FILE.write_text(
        json.dumps(results, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )
    print(f"Saved {len(results)} results to {RESULT_FILE}")


if __name__ == "__main__":
    main()
