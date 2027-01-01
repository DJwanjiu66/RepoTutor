import pymysql
from getpass import getpass
from pathlib import Path

from repotutor.database import get_connection
from repotutor.parser import analyze_project
from repotutor.project_service import save_scan
from repotutor.user_service import login_user


def main():
    """用户登录并扫描项目，将分析结果保存到数据库。"""

    print("\n========== RepoTutor 用户登录 ==========")

    username = input("请输入用户名：")
    password = getpass("请输入密码：")

    try:
        # 用户登录
        with get_connection() as connection:
            current_user = login_user(
                connection,
                username,
                password
            )

        print(f"\n登录成功，欢迎 {current_user['username']}！")

        user_id = current_user["id"]

        # 获取项目路径
        print("\n========== 项目扫描 ==========")

        user_input = input("请输入项目路径：").strip().strip('"')

        if not user_input:
            raise ValueError("项目路径不能为空")

        project_path = Path(user_input).expanduser().resolve()

        if not project_path.is_dir():
            raise NotADirectoryError("项目路径不存在或不是文件夹")

        # 扫描项目
        print("\n正在扫描项目，请稍候...")

        result = analyze_project(project_path)

        print("\n========== 项目分析结果 ==========")

        print(f"项目名称：{result['project_name']}")
        print(f"文件数量：{result['file_count']}")
        print(f"文件夹数量：{result['folder_count']}")
        print(f"代码总行数：{result['total_lines']}")

        print("\n编程语言统计：")

        for language, count in result["language_count"].items():
            print(f"{language}：{count} 个文件")

        # 保存扫描结果
        print("\n正在保存项目分析结果...")

        with get_connection() as connection:
            project_id, report_id, file_count = save_scan(
                connection,
                user_id,
                project_path,
                result
            )

        print("\n========== 保存成功 ==========")

        print(f"项目编号：{project_id}")
        print(f"分析报告编号：{report_id}")
        print(f"保存文件数量：{file_count}")

        print("\n项目分析结果已成功保存至MySQL！")

    except ValueError as error:
        print(f"操作失败：{error}")

    except OSError as error:
        print(f"文件操作失败：{error}")

    except pymysql.MySQLError as error:
        print(f"数据库操作失败：{error}")

    except RuntimeError as error:
        print(f"项目保存失败：{error}")


if __name__ == "__main__":
    main()