from unittest.mock import Mock

import pytest

from repotutor import project_service as service
from repotutor.parser import analyze_project


@pytest.fixture
def scan_setup(monkeypatch, tmp_path):
    """准备项目扫描结果和模拟数据库。"""

    (tmp_path / "main.py").write_text(
        "print('Hello')\n",
        encoding="utf-8"
    )

    result = analyze_project(tmp_path)

    db = Mock()

    find = Mock(return_value=None)
    create = Mock(return_value=101)
    report = Mock(return_value=201)
    insert = Mock(return_value=1)

    monkeypatch.setattr(service, "get_project_by_path", find)
    monkeypatch.setattr(service, "create_project", create)
    monkeypatch.setattr(service, "create_analysis_report", report)
    monkeypatch.setattr(service, "insert_project_files", insert)

    return db, result, find, create, report, insert


def test_save_new_project(scan_setup, tmp_path):
    """测试首次扫描并保存项目。"""

    db, result, find, create, report, insert = scan_setup

    saved = service.save_scan(db, 8, tmp_path, result)

    assert saved == (101, 201, 1)

    find.assert_called_once_with(db, 8, str(tmp_path))

    create.assert_called_once_with(
        db, 8, result["project_name"], str(tmp_path)
    )

    report.assert_called_once_with(db, 101, result)

    insert.assert_called_once_with(db, 201, result["files"])

    db.commit.assert_called_once_with()
    db.rollback.assert_not_called()


def test_reuse_existing_project(scan_setup, tmp_path):
    """测试重复扫描时复用已有项目。"""

    db, result, find, create, report, insert = scan_setup

    find.return_value = (101, "demo", str(tmp_path))

    saved = service.save_scan(db, 8, tmp_path, result)

    assert saved == (101, 201, 1)

    create.assert_not_called()
    report.assert_called_once_with(db, 101, result)
    db.commit.assert_called_once_with()


def test_save_failed(scan_setup, tmp_path):
    """测试文件写入失败时的事务回滚。"""

    db, result, find, create, report, insert = scan_setup

    insert.side_effect = RuntimeError("模拟写入失败")

    with pytest.raises(RuntimeError, match="写入失败"):
        service.save_scan(db, 8, tmp_path, result)

    db.rollback.assert_called_once_with()
    db.commit.assert_not_called()


def test_file_count_mismatch(scan_setup, tmp_path):
    """测试实际保存数量与扫描数量不一致。"""

    db, result, find, create, report, insert = scan_setup

    insert.return_value = 0

    with pytest.raises(RuntimeError, match="数量"):
        service.save_scan(db, 8, tmp_path, result)

    db.rollback.assert_called_once_with()
    db.commit.assert_not_called()