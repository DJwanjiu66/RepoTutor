import pymysql
from getpass import getpass

from repotutor.database import get_connection
from repotutor.user_service import login_user

from repotutor.project_repository import (
    get_project_statistics,
    get_latest_scan
)


def main():
    """展示当前用户的项目统计信息。"""

    print("\n========== RepoTutor 用户登录 ==========")

    username = input("请输入用户名：")
    password = getpass("请输入密码：")

    try:
        with get_connection() as connection:

            # 用户登录
            current_user = login_user(
                connection,
                username,
                password
            )

            user_id = current_user["id"]

            # 查询项目统计信息
            projects = get_project_statistics(
                connection,
                user_id
            )

            # 查询最近一次扫描记录
            latest_scan = get_latest_scan(
                connection,
                user_id
            )

        print("\n========== 我的项目统计 ==========")

        print(f"当前用户：{current_user['username']}")
        print(f"项目总数：{len(projects)}")

        # 计算累计扫描次数
        total_scans = 0

        for project_id, name, scan_count, last_scan in projects:
            total_scans += scan_count

        print(f"累计扫描次数：{total_scans}")

        # 展示最近一次扫描信息
        if latest_scan is not None:
            project_name, total_lines, created_at = latest_scan

            print(f"最近扫描项目：{project_name}")
            print(f"最近扫描代码行数：{total_lines}")
            print(f"最近扫描时间：{created_at}")

        else:
            print("暂无扫描记录")

        # 显示每个项目的统计信息
        print("\n========== 项目详细统计 ==========")

        if not projects:
            print("当前用户暂无项目")
            return

        for project_id, name, scan_count, last_scan in projects:

            print(f"项目编号：{project_id}")
            print(f"项目名称：{name}")
            print(f"扫描次数：{scan_count}")

            if last_scan is None:
                print("最近扫描时间：暂无")
            else:
                print(f"最近扫描时间：{last_scan}")

            print("-" * 40)

    except ValueError as error:
        print(f"操作失败：{error}")

    except pymysql.MySQLError as error:
        print(f"数据库操作失败：{error}")


if __name__ == "__main__":
    main()