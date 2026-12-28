import pymysql

from repotutor.security import hash_password, verify_password

from repotutor.user_repository import (
    get_user_by_username,
    get_user_by_email,
    get_user_by_id,
    get_user_for_login,
    create_user,
    update_user_email,
    update_user_password,
    deactivate_user
)
def cancel_account(connection, user_id, username, password):
    """验证用户身份并注销账号。"""

    if not password:
        raise ValueError("密码不能为空")

    try:
        # 查询用户登录信息
        user = get_user_for_login(connection, username)

        if user is None:
            raise ValueError("用户不存在")

        # 解包用户信息
        db_user_id, username, password_hash, email, status = user

        # 验证用户身份
        if db_user_id != user_id:
            raise ValueError("用户身份异常")

        # 验证密码
        if not verify_password(password, password_hash):
            raise ValueError("密码错误")

        # 判断账号状态
        if status == 0:
            raise ValueError("账号已被禁用")

        if status == 2:
            raise ValueError("账号已经注销")

        # 执行逻辑删除
        affected_rows = deactivate_user(connection, user_id)

        if affected_rows != 1:
            raise ValueError("账号注销失败")

        connection.commit()

    except Exception:
        connection.rollback()
        raise
def register_user(connection, username, password, email):
    """验证注册信息并创建新用户。"""

    username = username.strip()
    email = email.strip()

    # 检查用户名
    if not username:
        raise ValueError("用户名不能为空")

    if len(username) > 50:
        raise ValueError("用户名不能超过50个字符")

    # 检查密码
    if not password or not password.strip():
        raise ValueError("密码不能为空")

    if len(password) < 6:
        raise ValueError("密码长度不能少于6个字符")

    # 检查邮箱
    if not email:
        raise ValueError("邮箱不能为空")

    if email.count("@") != 1 or email.startswith("@") or email.endswith("@"):
        raise ValueError("邮箱格式不正确")

    if len(email) > 100:
        raise ValueError("邮箱不能超过100个字符")

    try:
        # 检查用户名是否已存在
        if get_user_by_username(connection, username) is not None:
            raise ValueError("用户名已被注册")

        # 检查邮箱是否已存在
        if get_user_by_email(connection, email) is not None:
            raise ValueError("邮箱已被注册")

        # 生成密码哈希
        password_hash = hash_password(password)

        # 创建用户
        user_id = create_user(
            connection,
            username,
            password_hash,
            email
        )

        # 提交事务
        connection.commit()

        return user_id

    except pymysql.err.IntegrityError as error:
        connection.rollback()

        if error.args[0] == 1062:
            raise ValueError("用户名或邮箱已被注册") from error

        raise

    except Exception:
        connection.rollback()
        raise
def login_user(connection, username, password):
    """验证用户登录信息并返回用户基本信息。"""

    username = username.strip()

    # 检查输入是否为空
    if not username:
        raise ValueError("用户名不能为空")

    if not password:
        raise ValueError("密码不能为空")

    # 查询用户登录信息
    user = get_user_for_login(connection, username)

    # 判断用户是否存在
    if user is None:
        raise ValueError("用户名或密码错误")

    # 解包用户信息
    user_id, username, password_hash, email, status = user

    # 验证密码
    if not verify_password(password, password_hash):
        raise ValueError("用户名或密码错误")

    # 检查账号状态
    if status == 0:
        raise ValueError("该账号已被禁用")

    if status == 2:
        raise ValueError("该账号已注销")

    if status != 1:
        raise ValueError("账号状态异常")
    # 返回用户基本信息
    return {
        "id": user_id,
        "username": username,
        "email": email,
        "status": status
    }
def change_email(connection, user_id, new_email):
    """修改用户邮箱。"""

    new_email = new_email.strip()

    if not new_email:
        raise ValueError("新邮箱不能为空")

    if new_email.count("@") != 1:
        raise ValueError("邮箱格式不正确")

    if new_email.startswith("@") or new_email.endswith("@"):
        raise ValueError("邮箱格式不正确")

    if len(new_email) > 100:
        raise ValueError("邮箱长度不能超过100个字符")

    try:
        user = get_user_by_id(connection, user_id)

        if user is None:
            raise ValueError("用户不存在")

        if user[3] != 1:
            raise ValueError("账号已被禁用")

        if user[2] == new_email:
            raise ValueError("新邮箱不能与原邮箱相同")

        existing_user = get_user_by_email(connection, new_email)

        if existing_user is not None and existing_user[0] != user_id:
            raise ValueError("该邮箱已被其他用户使用")

        affected_rows = update_user_email(
            connection,
            user_id,
            new_email
        )

        if affected_rows == 0:
            raise ValueError("邮箱未发生修改")

        connection.commit()

        return new_email

    except pymysql.err.IntegrityError as error:
        connection.rollback()

        if error.args[0] == 1062:
            raise ValueError("该邮箱已被其他用户使用") from error

        raise

    except Exception:
        connection.rollback()
        raise
def change_password(connection, username, old_password, new_password):
    """验证原密码并修改用户密码。"""

    if not old_password:
        raise ValueError("原密码不能为空")

    if not new_password.strip():
        raise ValueError("新密码不能为空")

    if len(new_password) < 6:
        raise ValueError("新密码长度必须大于6个字符")

    if old_password == new_password:
        raise ValueError("新密码不能与原密码相同")

    try:
        user = get_user_for_login(connection, username)

        if user is None:
            raise ValueError("用户不存在")

        user_id, username, password_hash, email, status = user

        if status != 1:
            raise ValueError("该账号已被禁用")

        if not verify_password(old_password, password_hash):
            raise ValueError("原密码错误")

        new_password_hash = hash_password(new_password)

        affected_rows = update_user_password(
            connection,
            user_id,
            new_password_hash
        )

        if affected_rows != 1:
            raise ValueError("密码修改失败")

        connection.commit()

    except Exception:
        connection.rollback()
        raise