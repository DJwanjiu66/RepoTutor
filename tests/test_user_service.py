from unittest.mock import Mock

import pytest

from repotutor import user_service as service
def test_register(monkeypatch):
    """测试用户正常注册。"""

    db = Mock()

    monkeypatch.setattr(
        service, "get_user_by_username", lambda *_: None
    )

    monkeypatch.setattr(
        service, "get_user_by_email", lambda *_: None
    )

    create = Mock(return_value=8)

    monkeypatch.setattr(service, "create_user", create)

    user_id = service.register_user(
        db,
        "demo",
        "example7",
        "demo@example.com"
    )

    assert user_id == 8

    db.commit.assert_called_once_with()
    db.rollback.assert_not_called()

    assert service.verify_password(
        "example7",
        create.call_args.args[2]
    )
@pytest.mark.parametrize(
    "status, message",
    [
        (0, "禁用"),
        (2, "注销")
    ]
)
def test_login_blocked(monkeypatch, status, message):
    """测试禁用和注销账号无法登录。"""

    row = (
        8,
        "demo",
        service.hash_password("example7"),
        "demo@example.com",
        status
    )

    monkeypatch.setattr(
        service,
        "get_user_for_login",
        Mock(return_value=row)
    )

    with pytest.raises(ValueError, match=message):
        service.login_user(
            Mock(),
            "demo",
            "example7"
        )
def test_cancel_wrong_password(monkeypatch):
    """测试使用错误密码注销账号。"""

    db = Mock()

    row = (
        8,
        "demo",
        service.hash_password("example7"),
        "demo@example.com",
        1
    )

    monkeypatch.setattr(
        service,
        "get_user_for_login",
        Mock(return_value=row)
    )

    deactivate = Mock()

    monkeypatch.setattr(
        service,
        "deactivate_user",
        deactivate
    )

    with pytest.raises(ValueError, match="密码错误"):
        service.cancel_account(
            db,
            8,
            "demo",
            "wrong"
        )

    deactivate.assert_not_called()

    db.rollback.assert_called_once_with()

    db.commit.assert_not_called()