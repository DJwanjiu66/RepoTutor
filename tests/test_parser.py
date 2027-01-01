from repotutor.parser import analyze_project


def test_file_count(tmp_path):
    """测试文件数量统计。"""

    (tmp_path / "main.py").write_text(
        "print('Hello')", encoding="utf-8"
    )
    (tmp_path / "app.py").write_text(
        "print('RepoTutor')", encoding="utf-8"
    )

    result = analyze_project(tmp_path)

    assert result["file_count"] == 2


def test_folder_count(tmp_path):
    """测试文件夹数量统计。"""

    (tmp_path / "backend").mkdir()
    (tmp_path / "frontend").mkdir()

    result = analyze_project(tmp_path)

    assert result["folder_count"] == 2


def test_ignore_dirs(tmp_path):
    """测试是否正确忽略无关目录。"""

    (tmp_path / ".git").mkdir()
    (tmp_path / ".venv").mkdir()

    (tmp_path / ".venv" / "example.py").write_text(
        "print('test')", encoding="utf-8"
    )
    (tmp_path / "main.py").write_text(
        "print('Hello')", encoding="utf-8"
    )

    result = analyze_project(tmp_path)

    assert result["file_count"] == 1
    assert result["folder_count"] == 0


def test_language_count(tmp_path):
    """测试编程语言识别。"""

    (tmp_path / "main.py").write_text(
        "print('Hello')", encoding="utf-8"
    )
    (tmp_path / "app.js").write_text(
        "console.log('Hello')", encoding="utf-8"
    )

    result = analyze_project(tmp_path)

    assert result["language_count"]["Python"] == 1
    assert result["language_count"]["JavaScript"] == 1


def test_code_lines(tmp_path):
    """测试源代码行数统计。"""

    code = "a = 10\nb = 20\nprint(a + b)\n"

    (tmp_path / "main.py").write_text(
        code, encoding="utf-8"
    )

    result = analyze_project(tmp_path)

    assert result["total_lines"] == 3
    assert result["line_count"]["Python"] == 3


def test_empty_project(tmp_path):
    """测试空项目目录。"""

    result = analyze_project(tmp_path)

    assert result["file_count"] == 0
    assert result["folder_count"] == 0
    assert result["total_lines"] == 0
    assert result["language_count"] == {}
def test_file_details_and_private_config(tmp_path):
    """测试文件详情及敏感配置文件过滤。"""

    (tmp_path / "main.py").write_text(
        "print(1)\n",
        encoding="utf-8"
    )

    (tmp_path / "app.js").write_text(
        "console.log(1);\n",
        encoding="utf-8"
    )

    (tmp_path / ".env").write_text(
        "DEMO=value",
        encoding="utf-8"
    )

    (tmp_path / ".env.local").write_text(
        "DEMO=value",
        encoding="utf-8"
    )

    result = analyze_project(tmp_path)

    files = {
        file["file_name"]: file
        for file in result["files"]
    }

    assert result["file_count"] == len(files) == 2

    assert set(files) == {"main.py", "app.js"}

    assert files["main.py"]["ast_data"] is not None
    assert files["app.js"]["ast_data"] is None