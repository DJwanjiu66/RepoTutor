def get_all_users(connection):
    """查询所有用户的基本信息。"""
    sql = """
        SELECT id, username, email, status
        FROM users
        ORDER BY id
    """

    with connection.cursor() as cursor:
        cursor.execute(sql)
        return cursor.fetchall()
def get_user_by_id(connection, user_id):
    """根据用户ID查询用户信息。"""
    sql = """
        SELECT id, username, email, status
        FROM users
        WHERE id = %s
    """

    with connection.cursor() as cursor:
        cursor.execute(sql, (user_id,))
        return cursor.fetchone()
def get_user_by_username(connection, username):
    """根据用户名查询用户信息。"""
    sql = """
        SELECT id, username, email, status
        FROM users
        WHERE username = %s
    """

    with connection.cursor() as cursor:
        cursor.execute(sql, (username,))
        return cursor.fetchone()
def get_user_by_email(connection, email):
    """根据邮箱查询用户信息。"""
    sql = """
        SELECT id, username, email, status
        FROM users
        WHERE email = %s
    """

    with connection.cursor() as cursor:
        cursor.execute(sql, (email,))
        return cursor.fetchone()
def create_user(connection, username, password_hash, email):
    """向数据库中添加一个新用户。"""
    sql = """
        INSERT INTO users (username, password_hash, email)
        VALUES (%s, %s, %s)
    """

    with connection.cursor() as cursor:
        cursor.execute(sql, (username, password_hash, email))
        return cursor.lastrowid
def get_user_for_login(connection, username):
    """根据用户名查询登录验证所需的信息。"""
    sql = """
        SELECT id, username, password_hash, email, status
        FROM users
        WHERE username = %s
    """

    with connection.cursor() as cursor:
        cursor.execute(sql, (username,))
        return cursor.fetchone()
def update_user_email(connection, user_id, new_email):
    """根据用户ID修改邮箱。"""
    sql = """
        UPDATE users
        SET email = %s
        WHERE id = %s
    """

    with connection.cursor() as cursor:
        cursor.execute(sql, (new_email, user_id))
        return cursor.rowcount
def update_user_password(connection, user_id, password_hash):
    """根据用户ID修改密码哈希值。"""
    sql = """
        UPDATE users
        SET password_hash = %s
        WHERE id = %s
    """

    with connection.cursor() as cursor:
        cursor.execute(sql, (password_hash, user_id))
        return cursor.rowcount
def deactivate_user(connection, user_id):
    """将正常用户的账号状态修改为已注销。"""
    sql = """
        UPDATE users
        SET status = 2
        WHERE id = %s AND status = 1
    """

    with connection.cursor() as cursor:
        cursor.execute(sql, (user_id,))
        return cursor.rowcount