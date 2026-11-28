
import re


class Chunker:
    def __init__(self, chunk_size: int = 1000):
        self.chunk_size = chunk_size
        self.logs = []

        # 大分隔符：Markdown 标题
        # 小分隔符：从较大的文本结构逐步细化到较小的结构
        self.split_char_b = [
            "\n\n",
            "\n",
            "。", "！", "？",
            ".", "!", "?",
            "；", ";",
            "，", ","
        ]

    def _split_by_heading(self, text: str) -> list[dict]:
        """按照 Markdown 标题拆分文档，保留章节标题信息。"""

        sections = []
        heading_stack = []
        current_lines = []

        def save_section():
            if not current_lines:
                return

            content = "\n".join(current_lines).strip()

            if content:
                sections.append({
                    "text": content,
                    "heading": " > ".join(heading_stack)
                })

        for line in text.splitlines():

            # 识别 Markdown 标题，支持 # 到 ######
            match = re.match(r"^(#{1,6})\s+(.+?)\s*$", line)

            if match:
                save_section()

                level = len(match.group(1))
                title = match.group(2)

                # 更新标题层级
                heading_stack[:] = heading_stack[:level - 1]
                heading_stack.append(title)

                current_lines = [line]

            else:
                current_lines.append(line)

        save_section()

        return sections

    def _merge_chunks(self, parts: list[str]) -> list[str]:
        """将较小文本单元合并为不超过 chunk_size 的 Chunk。"""

        chunks = []
        current = ""

        for part in parts:
            if not part:
                continue

            if not current:
                current = part
            elif len(current) + len(part) <= self.chunk_size:
                current += part
            else:
                chunks.append(current.strip())
                current = part

        if current.strip():
            chunks.append(current.strip())

        return chunks

    def _split_recursive(
        self,
        text: str,
        separators: list[str] = None
    ) -> list[str]:
        """递归细分超长文本。"""

        if len(text) <= self.chunk_size:
            return [text.strip()] if text.strip() else []

        if separators is None:
            separators = self.split_char_b

        # 逐级尝试分隔符
        for i, separator in enumerate(separators):

            if separator not in text:
                continue

            # 切分时保留分隔符
            raw_parts = text.split(separator)

            parts = [
                part + separator
                for part in raw_parts[:-1]
            ]
            parts.append(raw_parts[-1])

            result = []

            for part in parts:
                if not part.strip():
                    continue

                if len(part) > self.chunk_size:
                    # 当前子块仍然超长，使用更细的分隔符
                    result.extend(
                        self._split_recursive(
                            part,
                            separators[i + 1:]
                        )
                    )
                else:
                    result.append(part)

            # 将较小文本单元重新组合
            return self._merge_chunks(result)

        # 所有分隔符都无法继续切分时，按字符长度兜底
        return [
            text[i:i + self.chunk_size].strip()
            for i in range(0, len(text), self.chunk_size)
            if text[i:i + self.chunk_size].strip()
        ]

    def chunk_text(
        self,
        text: str,
        source: str = "unknown"
    ) -> list[dict]:

        chunks = []

        # 第一层：按照 Markdown 标题拆分
        sections = self._split_by_heading(text)

        for section in sections:

            section_text = section["text"]
            heading = section["heading"]

            # 第二层：检查章节长度，超长则递归细分
            if len(section_text) > self.chunk_size:
                parts = self._split_recursive(section_text)
            else:
                parts = [section_text]

            # 生成最终 Chunk 和元数据
            for part in parts:
                if not part.strip():
                    continue

                chunk_id = f"{source}::chunk_{len(chunks):04d}"

                chunks.append({
                    "chunk_id": chunk_id,
                    "source": source,
                    "heading": heading,
                    "text": part.strip()
                })

        # 记录本次处理日志
        self.logs.append({
            "source": source,
            "original_length": len(text),
            "chunk_count": len(chunks),
            "chunk_size": self.chunk_size
        })

        return chunks

    def chunk_documents(
        self,
        documents: dict[str, str]
    ) -> list[dict]:
        """批量处理文档，输入为文件名与文本内容组成的字典。"""

        all_chunks = []

        for source, text in documents.items():
            chunks = self.chunk_text(text, source)
            all_chunks.extend(chunks)

        return all_chunks




        

