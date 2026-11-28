from pathlib import Path


class DocumentLoader:

    def __init__(self):
        # 项目原始文档目录
        self.data_dir = (
            Path(__file__).resolve().parents[2] / "data" / "raw"
        )

        # 保存历史加载日志
        self.logs = []

    def load_files(self, document_names: list[str]) -> dict[str, str]:
        """
        输入：文件名列表 list[str]
        输出：文档内容字典 dict[str, str]
        作用：批量读取 Markdown 文档，并记录加载日志
        """

        # 1. 初始化本次请求日志
        request_id = len(self.logs) + 1

        log = {
            "request_id": request_id,
            "requested_files": document_names.copy(),
            "file_status": {},
            "success_count": 0,
            "failure_count": 0,
            "status": "processing"
        }

        # 2. 存放成功加载的文档
        documents = {}

        # 3. 逐个读取文件
        for document_name in document_names:

            # 防止传入子目录或其他路径
            if Path(document_name).name != document_name:
                log["file_status"][document_name] = "failed"
                log["failure_count"] += 1
                continue

            file_path = self.data_dir / document_name

            try:
                # 读取 Markdown 文件
                content = file_path.read_text(encoding="utf-8")

                documents[document_name] = content
                log["file_status"][document_name] = "success"
                log["success_count"] += 1

            except (FileNotFoundError, UnicodeDecodeError, OSError):
                log["file_status"][document_name] = "failed"
                log["failure_count"] += 1

        # 4. 更新本次请求的总体状态
        if log["success_count"] == len(document_names) and document_names:
            log["status"] = "success"

        elif log["success_count"] > 0:
            log["status"] = "partial_success"

        else:
            log["status"] = "failed"

        # 5. 保存日志
        self.logs.append(log)

        return documents
