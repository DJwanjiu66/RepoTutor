import json
from pathlib import Path


def save_report(report: dict, output_path: Path) -> None:
    """将项目分析结果保存为JSON文件。"""

    # 创建报告所在目录
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # 将分析结果写入文件
    with output_path.open("w", encoding="utf-8") as f:
        json.dump(
            report,
            f,
            ensure_ascii=False,
            indent=4
        )


def load_report(file_path: Path) -> dict:
    """从JSON文件中读取项目分析报告。"""

    with file_path.open("r", encoding="utf-8") as f:
        report = json.load(f)

    return report