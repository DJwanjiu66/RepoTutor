from pathlib import Path
from repotutor.parser import analyze_project
from repotutor.report import save_report

def main():
    """运行项目分析程序。"""

    while True:
        user_input = input("请输入项目路径: ").strip().strip('"')

        project_path = Path(user_input).expanduser()

        if not user_input:
            print("项目路径不能为空，请重新输入。")
            continue

        if not project_path.exists():
            print("该路径不存在，请重新输入。")
            continue

        if not project_path.is_dir():
            print("请输入文件夹路径，而不是文件路径。")
            continue

        break

    result = analyze_project(project_path)
    # 设置报告保存路径
    report_path = Path("reports/project_report.json")

    # 保存分析结果
    try:
        save_report(result, report_path)
        print(f"分析报告已保存至: {report_path.resolve()}")

    except OSError as error:
        print(f"报告保存失败: {error}")
    print("\n========== 项目分析报告 ==========")

    print(f"项目名称: {result['project_name']}")
    print(f"文件总数: {result['file_count']}")
    print(f"文件夹总数: {result['folder_count']}")
    print(f"源代码总行数: {result['total_lines']}")

    print("\n========== 文件类型统计 ==========")

    for extension, count in result["extension_count"].items():
        print(f"{extension}: {count} 个文件")

    print("\n========== 编程语言统计 ==========")

    for language, count in result["language_count"].items():
        print(f"{language}: {count} 个文件")

    print("\n========== 代码行数统计 ==========")

    for language, lines in result["line_count"].items():
        print(f"{language}: {lines} 行")

    if result["failed_files"]:
        print("\n========== 无法读取的文件 ==========")

        for file in result["failed_files"]:
            print(file)
    print("\n========== Python源码分析 ==========")

    for file in result["python_files"]:

        print(f"\n文件: {file['relative_path']}")

        if file["error"]:
            print(f"解析失败: {file['error']}")
            continue

        # 输出导入模块
        if file["imports"]:
            print("导入模块:", ", ".join(file["imports"]))

        # 输出普通函数
        for function in file["functions"]:
            parameters = ", ".join(function["parameters"])

            print(
                f"函数: {function['name']}({parameters}) "
                f"第{function['start_line']}-{function['end_line']}行"
            )

        # 输出类与方法
        for cls in file["classes"]:
            print(f"类: {cls['name']}")

            for method in cls["methods"]:
                parameters = ", ".join(method["parameters"])

                print(
                    f"  方法: {method['name']}({parameters}) "
                    f"第{method['start_line']}-{method['end_line']}行"
                )

if __name__ == "__main__":
    main()