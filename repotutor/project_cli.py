from pathlib import Path

from repotutor.database import get_connection
from repotutor.parser import analyze_project
from repotutor.project_service import save_scan

from repotutor.project_repository import (
    search_projects,
    get_projects_by_user_id,
    get_project_statistics,
    get_latest_scan,
    delete_project
)

from repotutor.report_repository import (
    get_reports_by_project_id,
    get_report_detail,
    get_report_file_preview
)


def scan_project(user_id):
    """扫描项目并保存分析报告。"""

    print("\n========== 扫描项目 ==========")

    user_input = input("请输入项目路径：").strip().strip('"')

    if not user_input:
        raise ValueError("项目路径不能为空")

    path = Path(user_input).expanduser().resolve()

    if not path.is_dir():
        raise ValueError("项目路径不存在或不是文件夹")

    print("正在扫描项目，请稍候...")

    result = analyze_project(path)

    with get_connection() as connection:

        project_id, report_id, file_count = save_scan(
            connection, user_id, path, result
        )

    print("\n扫描成功！")
    print(f"项目名称：{result['project_name']}")
    print(f"项目编号：{project_id}")
    print(f"报告编号：{report_id}")
    print(f"文件数量：{file_count}")
    print(f"代码总行数：{result['total_lines']}")


def show_projects(user_id):
    """搜索并分页显示项目。"""

    print("\n========== 我的项目 ==========")

    keyword = input("请输入搜索关键词（回车查询全部）：").strip()
    page = int(input("请输入页码（默认1）：").strip() or "1")

    page_size = 10

    with get_connection() as connection:

        projects, total = search_projects(
            connection, user_id, keyword, page, page_size
        )

    total_pages = (total + page_size - 1) // page_size

    print(f"项目总数：{total}")
    print(f"总页数：{total_pages}")

    if total == 0:
        print("没有符合条件的项目")
        return

    if page > total_pages:
        print("页码超出范围")
        return

    print(f"当前页码：{page}")

    for project_id, name, path in projects:

        print(f"项目编号：{project_id}")
        print(f"项目名称：{name}")
        print(f"项目路径：{path}")
        print("-" * 40)


def show_statistics(user_id):
    """显示项目统计信息。"""

    print("\n========== 项目统计 ==========")

    with get_connection() as connection:

        projects = get_project_statistics(
            connection, user_id
        )

        latest = get_latest_scan(
            connection, user_id
        )

    total_scans = 0

    for project_id, name, count, last_scan in projects:
        total_scans += count

    print(f"项目总数：{len(projects)}")
    print(f"累计扫描次数：{total_scans}")

    if latest:
        name, total_lines, created_at = latest

        print(f"最近扫描项目：{name}")
        print(f"最近扫描时间：{created_at}")
        print(f"代码行数：{total_lines}")

    print("-" * 40)

    for project_id, name, count, last_scan in projects:

        print(f"项目名称：{name}")
        print(f"扫描次数：{count}")
        print(f"最近扫描时间：{last_scan}")
        print("-" * 40)


def choose_project(user_id):
    """显示当前用户的项目，并选择其中一个。"""

    with get_connection() as connection:

        projects = get_projects_by_user_id(
            connection, user_id
        )

    if not projects:
        print("当前没有项目")
        return None

    for project_id, name, path in projects:
        print(f"{project_id}. {name} - {path}")

    selected_id = int(input("请输入项目编号："))

    for project in projects:
        if project[0] == selected_id:
            return project

    print("项目不存在或无权访问")
    return None


def show_reports(user_id):
    """查看项目的历史分析报告。"""

    print("\n========== 历史分析报告 ==========")

    project = choose_project(user_id)

    if project is None:
        return

    project_id, name, path = project

    with get_connection() as connection:

        reports = get_reports_by_project_id(
            connection, user_id, project_id
        )

    if not reports:
        print("暂无分析报告")
        return

    for report in reports:

        print(f"报告编号：{report['id']}")
        print(f"文件数量：{report['file_count']}")
        print(f"代码行数：{report['total_lines']}")
        print(f"扫描时间：{report['created_at']}")
        print("-" * 40)

    report_id = int(input("请输入报告编号："))

    with get_connection() as connection:

        report = get_report_detail(
            connection, user_id, project_id, report_id
        )

        if report is None:
            print("报告不存在或无权访问")
            return

        files = get_report_file_preview(
            connection, user_id, project_id, report_id
        )

    print("\n========== 报告详情 ==========")

    print(f"项目名称：{name}")
    print(f"报告编号：{report['id']}")
    print(f"文件数量：{report['file_count']}")
    print(f"文件夹数量：{report['folder_count']}")
    print(f"代码总行数：{report['total_lines']}")
    print(f"扫描时间：{report['created_at']}")

    print("\n========== 编程语言统计 ==========")

    for language, count in report["language_count"].items():
        print(f"{language}：{count} 个文件")

    print("\n========== 代码行数统计 ==========")

    for language, count in report["line_count"].items():
        print(f"{language}：{count} 行")

    print("\n========== 文件预览 ==========")

    for file in files:
        print(
            f"{file['relative_path']} | "
            f"{file['language']} | "
            f"{file['line_count']} 行"
        )


def remove_project(user_id):
    """逻辑删除指定项目。"""

    print("\n========== 删除项目 ==========")

    project = choose_project(user_id)

    if project is None:
        return

    project_id, name, path = project

    print(f"即将删除项目：{name}")

    confirm = input("请输入 YES 确认删除：").strip()

    if confirm != "YES":
        print("已取消删除")
        return

    with get_connection() as connection:

        count = delete_project(
            connection, project_id, user_id
        )

        connection.commit()

    if count == 1:
        print("项目删除成功")
    else:
        print("项目不存在或已被删除")