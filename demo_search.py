import pymysql
from getpass import getpass

from repotutor.database import get_connection
from repotutor.user_service import login_user
from repotutor.project_repository import search_projects


def main():
    """测试项目搜索与分页查询。"""

    print("\n========== RepoTutor 用户登录 ==========")

    username = input("请输入用户名：")
    password = getpass("请输入密码：")

    try:
        with get_connection() as connection:
            current_user = login_user(
                connection,
                username,
                password
            )

        print("登录成功！")

        print("\n========== 项目搜索 ==========")

        keyword = input("请输入项目关键词（直接回车查询全部）：").strip()

        page = int(input("请输入页码："))

        page_size = 2

        with get_connection() as connection:

            projects, total = search_projects(
                connection,
                current_user["id"],
                keyword,
                page,
                page_size
            )

        # 计算总页数
        total_pages = (total + page_size - 1) // page_size

        print(f"\n搜索结果总数：{total}")
        print(f"总页数：{total_pages}")

        if total == 0:
            print("未找到符合条件的项目")
            return

        if page > total_pages:
            print("当前页码超出范围")
            return

        print(f"当前页码：{page}")
        print("-" * 40)

        for project_id, name, path in projects:

            print(f"项目编号：{project_id}")
            print(f"项目名称：{name}")
            print(f"项目路径：{path}")
            print("-" * 40)

    except ValueError as error:
        print(f"操作失败：{error}")

    except pymysql.MySQLError as error:
        print(f"数据库操作失败：{error}")


if __name__ == "__main__":
    main()