import ast
import tokenize
from pathlib import Path


def get_function_info(node) -> dict:
    """获取函数名称、参数及所在行数。"""

    parameters = []

    for arg in node.args.posonlyargs + node.args.args:
        parameters.append(arg.arg)

    if node.args.vararg:
        parameters.append("*" + node.args.vararg.arg)

    for arg in node.args.kwonlyargs:
        parameters.append(arg.arg)

    if node.args.kwarg:
        parameters.append("**" + node.args.kwarg.arg)

    return {
        "name": node.name,
        "parameters": parameters,
        "start_line": node.lineno,
        "end_line": node.end_lineno,
        "is_async": isinstance(node, ast.AsyncFunctionDef)
    }


def analyze_python_file(file_path: Path) -> dict:
    """分析单个Python文件中的函数、类和导入模块。"""

    functions = []
    classes = []
    imports = set()

    try:
        # 读取Python源码
        with tokenize.open(file_path) as f:
            source_code = f.read()

        # 将源码转换为抽象语法树
        tree = ast.parse(source_code, filename=str(file_path))

    except (SyntaxError, UnicodeDecodeError, OSError) as error:
        return {
            "file_name": file_path.name,
            "functions": [],
            "classes": [],
            "imports": [],
            "error": str(error)
        }

    # 提取顶层函数与类
    for node in tree.body:

        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            functions.append(get_function_info(node))

        elif isinstance(node, ast.ClassDef):
            methods = []

            for item in node.body:
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    methods.append(get_function_info(item))

            classes.append({
                "name": node.name,
                "methods": methods,
                "start_line": node.lineno,
                "end_line": node.end_lineno
            })

    # 提取导入模块
    for node in ast.walk(tree):

        if isinstance(node, ast.Import):
            for module in node.names:
                imports.add(module.name)

        elif isinstance(node, ast.ImportFrom):
            module_name = "." * node.level + (node.module or "")
            imports.add(module_name)

    return {
        "file_name": file_path.name,
        "functions": functions,
        "classes": classes,
        "imports": sorted(imports),
        "error": None
    }