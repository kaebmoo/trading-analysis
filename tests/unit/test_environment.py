import ast
import re
import subprocess
import sys
import tomllib
from pathlib import Path

import trading_analysis

ROOT = Path(__file__).resolve().parents[2]
IMPORT_NAMES = {"pyyaml": "yaml"}


def distribution_name(requirement: str) -> str:
    name = re.split(r"[^\w.-]", requirement, maxsplit=1)[0]
    return re.sub(r"[-_.]+", "-", name).lower()


def source_imports(source: Path) -> set[str]:
    imports: set[str] = set()
    for path in source.rglob("*.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imports.update(alias.name.split(".")[0] for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
                imports.add(node.module.split(".")[0])
    return imports


def unused_dependencies(requirements: list[str], imports: set[str]) -> set[str]:
    names = {distribution_name(requirement) for requirement in requirements}
    return {name for name in names if IMPORT_NAMES.get(name, name.replace("-", "_")) not in imports}


def test_tc_004a_core_import() -> None:
    assert trading_analysis.__version__ == "0.1.0"
    subprocess.run(
        [sys.executable, "-c", "import sys, trading_analysis; assert 'talib' not in sys.modules"],
        cwd=ROOT,
        check=True,
    )


def test_tc_004a_project_requirements() -> None:
    with (ROOT / "pyproject.toml").open("rb") as file:
        config = tomllib.load(file)
    project = config["project"]
    assert project["requires-python"] == ">=3.12,<3.14"
    runtime = project["dependencies"]
    requirements = [*runtime, *config["dependency-groups"]["dev"]]
    for requirement in requirements:
        assert re.fullmatch(r"[\w.-]+(?:\[[\w.,-]+\])?==[0-9][\w.+!-]*", requirement), requirement
    for group in project.get("optional-dependencies", {}).values():
        requirements.extend(group)
    assert {distribution_name(req) for req in requirements}.isdisjoint({"ta-lib", "talib"})
    assert unused_dependencies(runtime, source_imports(ROOT / "src")) == set()


def test_tc_004a_unused_dependency_is_reported() -> None:
    assert unused_dependencies(["PyYAML==1.0", "unused==2.0"], {"yaml"}) == {"unused"}


def test_tc_004a_python_version() -> None:
    assert (ROOT / ".python-version").read_text(encoding="utf-8").strip() == "3.13.9"
    assert (3, 12) <= sys.version_info[:2] < (3, 14)
