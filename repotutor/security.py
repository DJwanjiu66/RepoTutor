from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError, InvalidHashError


password_hasher = PasswordHasher()


def hash_password(password):
    """将用户密码转换为哈希值。"""
    return password_hasher.hash(password)


def verify_password(password, password_hash):
    """验证用户输入的密码是否正确。"""
    try:
        return password_hasher.verify(password_hash, password)

    except (VerifyMismatchError, InvalidHashError):
        return False
if __name__ == "__main__":
    password = "Example123!"

    # 对相同密码进行两次哈希
    hash1 = hash_password(password)
    hash2 = hash_password(password)

    print("第一次哈希：", hash1)
    print("第二次哈希：", hash2)

    print("-" * 50)

    # 判断两次哈希是否相同
    print("哈希值是否相同：", hash1 == hash2)

    # 查看哈希字符串的长度
    print("哈希值长度：", len(hash1))

    # 验证正确密码
    print("正确密码验证：", verify_password(password, hash1))

    # 验证错误密码
    print("错误密码验证：", verify_password("wrong_password", hash1))

    # 验证无效哈希
    print("无效哈希验证：", verify_password(password, "test_hash_001"))