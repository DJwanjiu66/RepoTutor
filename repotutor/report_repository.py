import json
from pymysql.cursors import DictCursor

def create_analysis_report(connection, project_id, result):
    """将项目分析结果保存到数据库。"""

    sql = """
        INSERT INTO analysis_reports (
            project_id,
            file_count,
            folder_count,
            total_lines,
            extension_count,
            language_count,
            line_count,
            failed_files
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
    """

    values = (
        project_id,
        result["file_count"],
        result["folder_count"],
        result["total_lines"],
        json.dumps(result["extension_count"], ensure_ascii=False),
        json.dumps(result["language_count"], ensure_ascii=False),
        json.dumps(result["line_count"], ensure_ascii=False),
        json.dumps(result["failed_files"], ensure_ascii=False)
    )

    with connection.cursor() as cursor:
        cursor.execute(sql, values)
        return cursor.lastrowid
def insert_project_files(connection, report_id, files):
    """批量保存项目文件的详细信息。"""

    if not files:
        return 0

    sql = """
        INSERT INTO project_files (
            report_id,
            file_name,
            relative_path,
            extension,
            language,
            line_count,
            ast_data
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s)
    """

    rows = []

    for file in files:

        ast_data = file["ast_data"]

        if ast_data is not None:
            ast_data = json.dumps(
                ast_data,
                ensure_ascii=False
            )

        rows.append((
            report_id,
            file["file_name"],
            file["relative_path"],
            file["extension"],
            file["language"],
            file["line_count"],
            ast_data
        ))

    with connection.cursor() as cursor:
        cursor.executemany(sql, rows)
        return cursor.rowcount
def get_reports_by_project_id(connection, user_id, project_id):
    """查询当前用户指定项目的历史分析报告。"""

    sql = """
        SELECT
            r.id,
            r.file_count,
            r.folder_count,
            r.total_lines,
            r.created_at
        FROM analysis_reports AS r
        INNER JOIN projects AS p
        ON r.project_id = p.id
        WHERE p.user_id = %s
        AND p.id = %s
        AND p.status = 1
        ORDER BY r.created_at DESC, r.id DESC
    """

    with connection.cursor(DictCursor) as cursor:
        cursor.execute(sql, (user_id, project_id))
        return cursor.fetchall()
def get_report_detail(connection, user_id, project_id, report_id):
    """查询指定分析报告的详细信息。"""

    sql = """
        SELECT
            r.id,
            r.file_count,
            r.folder_count,
            r.total_lines,
            r.extension_count,
            r.language_count,
            r.line_count,
            r.failed_files,
            r.created_at
        FROM analysis_reports AS r
        INNER JOIN projects AS p
        ON r.project_id = p.id
        WHERE p.user_id = %s
        AND p.id = %s
        AND r.id = %s
        AND p.status = 1
    """

    with connection.cursor(DictCursor) as cursor:

        cursor.execute(
            sql,
            (user_id, project_id, report_id)
        )

        report = cursor.fetchone()

    if report is None:
        return None

    # 将 JSON 字符串转换为 Python 数据
    report["extension_count"] = json.loads(
        report["extension_count"]
    )

    report["language_count"] = json.loads(
        report["language_count"]
    )

    report["line_count"] = json.loads(
        report["line_count"]
    )

    report["failed_files"] = json.loads(
        report["failed_files"]
    )

    return report
def get_report_file_preview(connection, user_id, project_id, report_id):
    """查询指定报告中的前10个文件。"""

    sql = """
        SELECT
            f.relative_path,
            f.language,
            f.line_count
        FROM project_files AS f
        INNER JOIN analysis_reports AS r
        ON f.report_id = r.id
        INNER JOIN projects AS p
        ON r.project_id = p.id
        WHERE p.user_id = %s
        AND p.id = %s
        AND r.id = %s
        AND p.status = 1
        ORDER BY f.id
        LIMIT 10
    """

    with connection.cursor(DictCursor) as cursor:
        cursor.execute(
            sql,
            (user_id, project_id, report_id)
        )

        return cursor.fetchall()