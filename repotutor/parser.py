from pathlib import Path
from repotutor.code_analyzer import analyze_python_file

# 需要忽略的目录
IGNORE_DIRS = {
    ".git",
    ".idea",
    ".venv",
    ".vscode",
    "__pycache__",
    ".pytest_cache",
    "node_modules",
    "reports"
}
# 文件扩展名与编程语言的映射
LANGUAGE_MAP = {
    ".py": "Python",
    ".java": "Java",
    ".js": "JavaScript",
    ".ts": "TypeScript",
    ".html": "HTML",
    ".css": "CSS",
    ".vue": "Vue",
    ".c": "C",
    ".cpp": "C++",
    ".h": "C/C++ Header",
    ".go": "Go",
    ".sql": "SQL"
}


def count_lines(file_path: Path) -> int:
    """统计单个文件的行数。"""

    with file_path.open("r", encoding="utf-8") as f:
        return sum(1 for line in f)


def analyze_project(project_path: Path) -> dict:
    """扫描项目目录，统计文件数量、编程语言及代码行数。"""

    if not project_path.is_dir():
        raise NotADirectoryError(f"无效的项目目录: {project_path}")

    file_count = 0
    folder_count = 0
    total_lines = 0

    extension_count = {}
    language_count = {}
    line_count = {}
    failed_files = []
    python_files = []
    file_details = []

    for root, dirs, files in project_path.walk():

        # 过滤无关目录
        dirs[:] = [
            d for d in dirs if d not in IGNORE_DIRS
        ]

        folder_count += len(dirs)

        for file in files:

            if file == ".env" or file.startswith(".env."):
                continue

            file_path = root / file

            if file_path.is_symlink() or not file_path.is_file():
                continue

            extension = file_path.suffix.lower() or "无"

            file_count += 1
            # 保存当前文件的基本信息
            detail = {
                "file_name": file,
                "relative_path": file_path.relative_to(project_path).as_posix(),
                "extension": file_path.suffix.lower() or None,
                "language": LANGUAGE_MAP.get(extension),
                "line_count": None,
                "ast_data": None
            }

            file_details.append(detail)

            # 分析Python源代码
            if extension == ".py":
                analysis = analyze_python_file(file_path)

                analysis["relative_path"] = str(
                    file_path.relative_to(project_path)
                )

                python_files.append(analysis)
                detail["ast_data"] = analysis

            # 统计文件扩展名
            extension_count[extension] = (
                extension_count.get(extension, 0) + 1
            )

            # 判断是否为支持的代码文件
            if extension in LANGUAGE_MAP:
                language = LANGUAGE_MAP[extension]

                language_count[language] = (
                    language_count.get(language, 0) + 1
                )

                try:
                    lines = count_lines(file_path)
                except (UnicodeDecodeError, OSError):
                    failed_files.append(
                        str(file_path.relative_to(project_path))
                    )
                    continue
                detail["line_count"] = lines
                total_lines += lines

                line_count[language] = (
                    line_count.get(language, 0) + lines
                )

    return {
        "project_name": project_path.name,
        "file_count": file_count,
        "folder_count": folder_count,
        "total_lines": total_lines,
        "extension_count": extension_count,
        "language_count": language_count,
        "line_count": line_count,
        "failed_files": failed_files,
        "python_files": python_files,
        "files": file_details
    }