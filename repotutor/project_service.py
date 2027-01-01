from repotutor.project_repository import (
    create_project,
    get_project_by_path
)

from repotutor.report_repository import (
    create_analysis_report,
    insert_project_files
)


def save_scan(connection, user_id, project_path, result):
    """保存项目、分析报告以及文件明细。"""

    path = str(project_path)

    try:
        # 查询当前用户是否已经扫描过该项目
        project = get_project_by_path(
            connection,
            user_id,
            path
        )

        # 项目不存在时创建新项目
        if project is None:
            project_id = create_project(
                connection,
                user_id,
                result["project_name"],
                path
            )

        # 项目已存在时复用原来的项目ID
        else:
            project_id = project[0]

        # 创建新的分析报告
        report_id = create_analysis_report(
            connection,
            project_id,
            result
        )

        # 批量保存文件详细信息
        count = insert_project_files(
            connection,
            report_id,
            result["files"]
        )

        # 检查实际写入数量
        if count != result["file_count"]:
            raise RuntimeError("文件保存数量与扫描数量不一致")

        # 所有操作成功后统一提交
        connection.commit()

        return project_id, report_id, count

    except Exception:
        connection.rollback()
        raise