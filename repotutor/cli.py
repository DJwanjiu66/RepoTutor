import pymysql
from getpass import getpass

from repotutor.database import get_connection
from repotutor.user_service import (
    register_user,
    login_user,
    change_email,
    change_password,
    cancel_account
)
from repotutor.project_cli import (
    scan_project,
    show_projects,
    show_statistics,
    show_reports,
    remove_project
)
def delete_account(current_user):
    """处理用户注销账号的操作。"""

    print("\n========== 注销账号 ==========")
    print("警告：注销后该账号将无法继续登录！")
    print("系统将保留已有的项目和历史记录。")

    confirm = input("请输入 YES 确认注销：").strip()

    if confirm != "YES":
        print("已取消注销操作。")
        return False

    password = getpass("请输入账号密码进行验证：")

    try:
        with get_connection() as connection:
            cancel_account(
                connection,
                current_user["id"],
                current_user["username"],
                password
            )

        print("账号注销成功！")
        return True

    except ValueError as error:
        print(f"注销失败：{error}")
        return False
def register():
    """处理用户注册。"""

    print("\n========== 用户注册 ==========")

    username = input("请输入用户名：")
    email = input("请输入邮箱：")
    password = getpass("请输入密码：")
    confirm_password = getpass("请再次输入密码：")

    if password != confirm_password:
        print("两次输入的密码不一致！")
        return

    try:
        with get_connection() as connection:
            user_id = register_user(
                connection,
                username,
                password,
                email
            )

        print("注册成功！")
        print(f"用户编号：{user_id}")

    except ValueError as error:
        print(f"注册失败：{error}")
def login():
    """处理用户登录。"""

    print("\n========== 用户登录 ==========")

    username = input("请输入用户名：")
    password = getpass("请输入密码：")

    try:
        with get_connection() as connection:
            user = login_user(
                connection,
                username,
                password
            )

        print("登录成功！")
        print(f"欢迎回来，{user['username']}！")

        return user

    except ValueError as error:
        print(f"登录失败：{error}")
        return None
def show_user_info(user):
    """展示当前用户的信息。"""

    print("\n========== 个人信息 ==========")
    print(f"用户编号：{user['id']}")
    print(f"用户名：{user['username']}")
    print(f"邮箱：{user['email']}")
    print("账号状态：正常")
def modify_email(current_user):
    """处理修改邮箱操作。"""

    print("\n========== 修改邮箱 ==========")

    print(f"当前邮箱：{current_user['email']}")

    new_email = input("请输入新邮箱：")

    try:
        with get_connection() as connection:
            email = change_email(
                connection,
                current_user["id"],
                new_email
            )

        current_user["email"] = email

        print("邮箱修改成功！")
        print(f"新邮箱：{email}")

    except ValueError as error:
        print(f"修改失败：{error}")
def modify_password(current_user):
    """处理修改密码操作。"""

    print("\n========== 修改密码 ==========")

    old_password = getpass("请输入原密码：")
    new_password = getpass("请输入新密码：")
    confirm_password = getpass("请再次输入新密码：")

    if new_password != confirm_password:
        print("两次输入的新密码不一致！")
        return False

    try:
        with get_connection() as connection:
            change_password(
                connection,
                current_user["username"],
                old_password,
                new_password
            )

        print("密码修改成功，请重新登录！")
        return True

    except ValueError as error:
        print(f"修改失败：{error}")
        return False
def main():
    """RepoTutor 系统统一入口。"""

    current_user = None

    while True:

        try:

            if current_user is None:

                print("\n========== RepoTutor ==========")
                print("1. 用户注册")
                print("2. 用户登录")
                print("0. 退出程序")

                choice = input("请选择功能：").strip()

                if choice == "1":
                    register()

                elif choice == "2":
                    current_user = login()

                elif choice == "0":
                    break

                else:
                    print("请输入正确的功能编号")

            else:

                user_id = current_user["id"]

                print("\n========== RepoTutor ==========")
                print(f"当前用户：{current_user['username']}")

                print("1. 查看个人信息")
                print("2. 修改邮箱")
                print("3. 修改密码")
                print("4. 退出登录")
                print("5. 注销账号")
                print("6. 扫描项目")
                print("7. 搜索与查看项目")
                print("8. 项目数据统计")
                print("9. 查看历史分析报告")
                print("10. 删除项目")
                print("0. 退出程序")

                choice = input("请选择功能：").strip()

                if choice == "1":

                    show_user_info(current_user)

                elif choice == "2":

                    modify_email(current_user)

                elif choice == "3":

                    if modify_password(current_user):
                        current_user = None

                elif choice == "4":

                    current_user = None
                    print("退出登录成功")

                elif choice == "5":

                    if delete_account(current_user):
                        current_user = None

                elif choice == "6":

                    scan_project(user_id)

                elif choice == "7":

                    show_projects(user_id)

                elif choice == "8":

                    show_statistics(user_id)

                elif choice == "9":

                    show_reports(user_id)

                elif choice == "10":

                    remove_project(user_id)

                elif choice == "0":

                    break

                else:

                    print("请输入正确的功能编号")

        except pymysql.MySQLError as error:
            print(f"数据库操作失败：{error}")

        except ValueError as error:
            print(f"输入错误：{error}")

        except OSError as error:
            print(f"文件操作失败：{error}")

        except RuntimeError as error:
            print(f"系统操作失败：{error}")

    print("感谢使用 RepoTutor！")


if __name__ == "__main__":

    try:
        main()

    except (KeyboardInterrupt, EOFError):
        print("\n程序已退出")


