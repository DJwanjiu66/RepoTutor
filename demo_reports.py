import pymysql
from getpass import getpass

from repotutor.database import get_connection
from repotutor.user_service import login_user

from repotutor.project_repository import (
    get_projects_by_user_id,
    get_project_by_id
)

from repotutor.report_repository import (
    get_reports_by_project_id,
    get_report_detail,
    get_report_file_preview
)


def main():
    """测试项目历史分析报告查询。"""

    try:
        # 用户登录
        print("\n========== 用户登录 ==========")

        username = input("请输入用户名：")
        password = getpass("请输入密码：")

        with get_connection() as connection:

            current_user = login_user(
                connection, username, password
            )

            user_id = current_user["id"]

            projects = get_projects_by_user_id(
                connection, user_id
            )

        print("登录成功！")

        # 显示项目列表
        print("\n========== 我的项目 ==========")

        if not projects:
            print("当前没有项目")
            return

        for project_id, name, path in projects:
            print(f"{project_id}. {name} - {path}")

        project_id = int(input("\n请输入项目编号："))

        # 查询项目及历史报告
        with get_connection() as connection:

            project = get_project_by_id(
                connection, project_id, user_id
            )

            if project is None:
                print("项目不存在或无权访问")
                return

            reports = get_reports_by_project_id(
                connection, user_id, project_id
            )

        print(f"\n当前项目：{project[1]}")
        print("\n========== 历史分析报告 ==========")

        if not reports:
            print("暂无历史分析报告")
            return

        for report in reports:

            print(f"报告编号：{report['id']}")
            print(f"文件数量：{report['file_count']}")
            print(f"代码行数：{report['total_lines']}")
            print(f"扫描时间：{report['created_at']}")
            print("-" * 40)

        report_id = int(input("请输入报告编号："))

        # 查询报告详情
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

        print(f"报告编号：{report['id']}")
        print(f"文件数量：{report['file_count']}")
        print(f"文件夹数量：{report['folder_count']}")
        print(f"代码总行数：{report['total_lines']}")
        print(f"扫描时间：{report['created_at']}")
        print(f"读取失败数量：{len(report['failed_files'])}")

        print("\n========== 编程语言统计 ==========")

        for language, count in report["language_count"].items():
            print(f"{language}：{count} 个文件")

        print("\n========== 各语言代码行数 ==========")

        for language, count in report["line_count"].items():
            print(f"{language}：{count} 行")

        print("\n========== 文件预览（最多10条） ==========")

        for file in files:
            print(
                f"{file['relative_path']} | "
                f"{file['language']} | "
                f"{file['line_count']} 行"
            )

    except ValueError as error:
        print(f"操作失败：{error}")

    except pymysql.MySQLError as error:
        print(f"数据库操作失败：{error}")


if __name__ == "__main__":
    main()