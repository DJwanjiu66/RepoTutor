import pymysql

from repotutor import config


def get_connection():
    """根据项目配置创建数据库连接。"""

    if not config.DB_PASSWORD:
        raise ValueError("未配置数据库密码，请检查.env文件")

    return pymysql.connect(
        host=config.DB_HOST,
        port=config.DB_PORT,
        user=config.DB_USER,
        password=config.DB_PASSWORD,
        database=config.DB_NAME,
        charset=config.DB_CHARSET,
        autocommit=False
    )