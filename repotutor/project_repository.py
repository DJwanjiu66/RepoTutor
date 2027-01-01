def create_project(connection, user_id, project_name, project_path):
    """向数据库中添加一个新项目。"""

    sql = """
        INSERT INTO projects (user_id, project_name, project_path)
        VALUES (%s, %s, %s)
    """

    with connection.cursor() as cursor:
        cursor.execute(sql, (user_id, project_name, project_path))
        return cursor.lastrowid
def get_projects_by_user_id(connection, user_id):
    """查询当前用户所有未删除的项目。"""

    sql = """
        SELECT id, project_name, project_path
        FROM projects
        WHERE user_id = %s AND status = 1
        ORDER BY created_at DESC, id DESC
    """

    with connection.cursor() as cursor:
        cursor.execute(sql, (user_id,))
        return cursor.fetchall()
def get_project_by_id(connection, project_id, user_id):
    """根据项目ID查询当前用户的项目。"""

    sql = """
        SELECT id, project_name, project_path
        FROM projects
        WHERE id = %s AND user_id = %s AND status = 1
    """

    with connection.cursor() as cursor:
        cursor.execute(sql, (project_id, user_id))
        return cursor.fetchone()
def get_project_by_path(connection, user_id, project_path):
    """根据项目路径查询当前用户的项目。"""

    sql = """
        SELECT id, project_name, project_path
        FROM projects
        WHERE user_id = %s AND project_path = %s AND status = 1
        ORDER BY id DESC
        LIMIT 1
    """

    with connection.cursor() as cursor:
        cursor.execute(sql, (user_id, project_path))
        return cursor.fetchone()
def delete_project(connection, project_id, user_id):
    """逻辑删除当前用户的指定项目。"""

    sql = """
        UPDATE projects
        SET status = 0
        WHERE id = %s AND user_id = %s AND status = 1
    """

    with connection.cursor() as cursor:
        cursor.execute(sql, (project_id, user_id))
        return cursor.rowcount
def get_projects_with_reports(connection, user_id):
    """查询当前用户的项目及其历史分析报告。"""

    sql = """
        SELECT
            p.id,
            p.project_name,
            r.id,
            r.total_lines,
            r.created_at
        FROM projects AS p
        LEFT JOIN analysis_reports AS r
        ON r.project_id = p.id
        WHERE p.user_id = %s AND p.status = 1
        ORDER BY p.id DESC, r.created_at DESC, r.id DESC
    """

    with connection.cursor() as cursor:
        cursor.execute(sql, (user_id,))
        return cursor.fetchall()
def get_project_statistics(connection, user_id, min_scans=0):
    """统计当前用户各个项目的扫描次数和最近扫描时间。"""

    sql = """
        SELECT
            p.id,
            p.project_name,
            COUNT(r.id) AS scan_count,
            MAX(r.created_at) AS last_scan
        FROM projects AS p
        LEFT JOIN analysis_reports AS r
        ON r.project_id = p.id
        WHERE p.user_id = %s AND p.status = 1
        GROUP BY p.id, p.project_name
        HAVING COUNT(r.id) >= %s
        ORDER BY scan_count DESC, p.id DESC
    """

    with connection.cursor() as cursor:
        cursor.execute(sql, (user_id, min_scans))
        return cursor.fetchall()
def get_latest_scan(connection, user_id):
    """查询当前用户最近一次扫描的项目和报告。"""

    sql = """
        SELECT
            p.project_name,
            r.total_lines,
            r.created_at
        FROM projects AS p
        INNER JOIN analysis_reports AS r
        ON r.project_id = p.id
        WHERE p.user_id = %s AND p.status = 1
        ORDER BY r.created_at DESC, r.id DESC
        LIMIT 1
    """

    with connection.cursor() as cursor:
        cursor.execute(sql, (user_id,))
        return cursor.fetchone()
def search_projects(connection, user_id, keyword="", page=1, page_size=10):
    """根据关键词分页查询当前用户的项目。"""

    # 检查分页参数
    if page < 1:
        raise ValueError("页码不能小于1")

    if page_size < 1 or page_size > 100:
        raise ValueError("每页数量必须在1到100之间")

    # 计算需要跳过的记录数量
    offset = (page - 1) * page_size

    # 构造模糊搜索关键词
    pattern = f"%{keyword}%"

    # 查询符合条件的项目总数
    count_sql = """
        SELECT COUNT(*)
        FROM projects
        WHERE user_id = %s
        AND status = 1
        AND project_name LIKE %s
    """

    # 分页查询项目
    search_sql = """
        SELECT id, project_name, project_path
        FROM projects
        WHERE user_id = %s
        AND status = 1
        AND project_name LIKE %s
        ORDER BY created_at DESC, id DESC
        LIMIT %s OFFSET %s
    """

    with connection.cursor() as cursor:

        cursor.execute(count_sql, (user_id, pattern))
        total = cursor.fetchone()[0]

        cursor.execute(
            search_sql,
            (user_id, pattern, page_size, offset)
        )

        projects = cursor.fetchall()

    return projects, total