import pymysql
from getpass import getpass
from pathlib import Path

from repotutor.database import get_connection
from repotutor.user_service import login_user
from repotutor.parser import analyze_project

from repotutor.report_repository import (
    create_analysis_report,
    insert_project_files
)
from repotutor.project_repository import (
    create_project,
    get_projects_by_user_id,
    get_project_by_id,
    get_project_by_path,
    delete_project,
    get_projects_with_reports
)


def main():
    """测试项目数据访问功能。"""

    try:
        with get_connection() as connection:

            # 用户登录
            print("\n========== RepoTutor 用户登录 ==========")

            username = input("请输入用户名：")
            password = getpass("请输入密码：")

            current_user = login_user(
                connection,
                username,
                password
            )

            user_id = current_user["id"]

            print(f"\n登录成功，欢迎 {current_user['username']}！")

            try:
                # 获取当前项目路径
                project_path = Path(__file__).resolve().parent

                project_name = project_path.name

                # 创建项目
                project_id = create_project(
                    connection,
                    user_id,
                    project_name,
                    str(project_path)
                )

                print("\n========== 创建项目 ==========")
                print(f"项目编号：{project_id}")
                print(f"项目名称：{project_name}")
                print(f"项目路径：{project_path}")

                # 查询当前用户的全部项目
                projects = get_projects_by_user_id(
                    connection,
                    user_id
                )
                # 扫描当前项目
                print("\n========== 正在扫描项目 ==========")

                result = analyze_project(project_path)

                print(f"项目名称：{result['project_name']}")
                print(f"文件数量：{result['file_count']}")
                print(f"文件夹数量：{result['folder_count']}")
                print(f"代码总行数：{result['total_lines']}")

                # 保存分析报告
                report_id = create_analysis_report(
                    connection,
                    project_id,
                    result
                )

                print("\n========== 保存分析报告 ==========")
                print(f"报告编号：{report_id}")

                # 批量保存文件信息
                inserted_count = insert_project_files(
                    connection,
                    report_id,
                    result["files"]
                )

                print("\n========== 保存文件明细 ==========")
                print(f"扫描文件数量：{result['file_count']}")
                print(f"成功插入数量：{inserted_count}")

                if inserted_count != result["file_count"]:
                    raise RuntimeError("文件明细保存数量不一致")

                print("文件明细全部写入成功！")

                print("\n========== 我的项目 ==========")

                for pid, name, path in projects:
                    print(f"项目编号：{pid}")
                    print(f"项目名称：{name}")
                    print(f"项目路径：{path}")
                    print("-" * 40)

                print(f"项目总数：{len(projects)}")

                # 根据项目ID查询
                project = get_project_by_id(
                    connection,
                    project_id,
                    user_id
                )

                print("\n根据ID查询：")
                print(project)

                # 根据项目路径查询
                project = get_project_by_path(
                    connection,
                    user_id,
                    str(project_path)
                )

                print("\n根据路径查询：")
                print(project)
                # 查询项目及其历史分析报告
                reports = get_projects_with_reports(
                    connection,
                    user_id
                )

                print("\n========== 项目分析报告 ==========")

                for pid, name, report_id, lines, created_at in reports:

                    print(f"项目编号：{pid}")
                    print(f"项目名称：{name}")

                    if report_id is None:
                        print("报告状态：暂无分析报告")

                    else:
                        print(f"报告编号：{report_id}")
                        print(f"代码行数：{lines}")
                        print(f"分析时间：{created_at}")

                    print("-" * 40)
                # 逻辑删除项目
                affected_rows = delete_project(

                    connection,
                    project_id,
                    user_id
                )

                print("\n========== 删除项目 ==========")
                print(f"受影响的记录数量：{affected_rows}")

                # 查询删除后的项目
                project = get_project_by_id(
                    connection,
                    project_id,
                    user_id
                )

                print(f"删除后查询结果：{project}")

            finally:
                # 本次属于测试，不保留数据
                connection.rollback()
                print("\n测试事务已回滚！")

    except ValueError as error:
        print(f"操作失败：{error}")

    except pymysql.MySQLError as error:
        print(f"数据库操作失败：{error}")


if __name__ == "__main__":
    main()