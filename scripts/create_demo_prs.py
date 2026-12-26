"""Script to initialize a git repo from demo-repo and generate all 8 scripted PR branches."""

from pathlib import Path
import shutil
import subprocess
import sys


def _git(cwd: Path, *args: str) -> str:
    proc = subprocess.run(
        ["git", *args],
        cwd=cwd,
        capture_output=True,
        text=True,
        check=True,
    )
    return proc.stdout.strip()


def _commit_branch(repo: Path, branch: str, message: str) -> str:
    _git(repo, "checkout", "-B", branch, "main")
    _git(repo, "add", ".")
    _git(repo, "commit", "-m", message)
    return _git(repo, "rev-parse", "HEAD")


def create_demo_git_repo(target_dir: Path) -> dict[str, str]:
    """Create a git repository with main + 8 PR branches matching Section 13 scenarios."""
    demo_src = Path(__file__).resolve().parent.parent
    if target_dir.exists():
        shutil.rmtree(target_dir)
    shutil.copytree(demo_src, target_dir, ignore=shutil.ignore_patterns("__pycache__", ".git"))

    _git(target_dir, "init", "-b", "main")
    _git(target_dir, "config", "user.email", "demo@buildsentry.local")
    _git(target_dir, "config", "user.name", "BuildSentry Demo")
    _git(target_dir, "add", ".")
    _git(target_dir, "commit", "-m", "Initial main baseline")
    main_sha = _git(target_dir, "rev-parse", "HEAD")

    branches: dict[str, str] = {"main": main_sha}

    # 1. Isolated change (search.py -> only test_search.py affected)
    _git(target_dir, "checkout", "main")
    (target_dir / "src/demo_app/search.py").write_text(
        'def tokenize_query(query: str) -> list[str]:\n    return [t.strip().lower() for t in query.split() if t.strip()]\n',
        encoding="utf-8",
    )
    branches["pr-1-isolated-change"] = _commit_branch(
        target_dir, "pr-1-isolated-change", "PR 1: isolated change in search.py"
    )

    # 2. Shared utility change (utils.py -> test_utils.py + test_billing.py)
    _git(target_dir, "checkout", "main")
    (target_dir / "src/demo_app/utils.py").write_text(
        "def normalize_currency(amount: float) -> float:\n    return round(float(amount), 2)\n",
        encoding="utf-8",
    )
    branches["pr-2-shared-utility"] = _commit_branch(
        target_dir, "pr-2-shared-utility", "PR 2: shared utility change in utils.py"
    )

    # 3. Assertion failure
    _git(target_dir, "checkout", "main")
    (target_dir / "src/demo_app/billing.py").write_text(
        "from demo_app.utils import normalize_currency\n\ndef compute_total(subtotal: float, tax_rate: float) -> float:\n    return normalize_currency(subtotal + tax_rate)\n",
        encoding="utf-8",
    )
    branches["pr-3-assertion-failure"] = _commit_branch(
        target_dir, "pr-3-assertion-failure", "PR 3: assertion failure in billing"
    )

    # 4. Syntax error
    _git(target_dir, "checkout", "main")
    (target_dir / "src/demo_app/search.py").write_text(
        "def tokenize_query(query: str):\n    return [x for x in\n",
        encoding="utf-8",
    )
    branches["pr-4-syntax-error"] = _commit_branch(
        target_dir, "pr-4-syntax-error", "PR 4: syntax error in search.py"
    )

    # 5. Missing dependency
    _git(target_dir, "checkout", "main")
    (target_dir / "src/demo_app/search.py").write_text(
        "import nonexistent_pkg_xyz\n\ndef tokenize_query(query: str) -> list[str]:\n    return query.split()\n",
        encoding="utf-8",
    )
    branches["pr-5-missing-dependency"] = _commit_branch(
        target_dir, "pr-5-missing-dependency", "PR 5: missing dependency"
    )

    # 6. Timeout
    _git(target_dir, "checkout", "main")
    (target_dir / "tests/test_search.py").write_text(
        "import time\n\ndef test_tokenize_query() -> None:\n    time.sleep(120)\n",
        encoding="utf-8",
    )
    branches["pr-6-timeout"] = _commit_branch(
        target_dir, "pr-6-timeout", "PR 6: timeout test"
    )

    # 7. Intentionally flaky test (stateful / random flip)
    _git(target_dir, "checkout", "main")
    (target_dir / "tests/test_search.py").write_text(
        "import random\n\ndef test_tokenize_query() -> None:\n    assert random.random() > 0.5\n",
        encoding="utf-8",
    )
    branches["pr-7-flaky-test"] = _commit_branch(
        target_dir, "pr-7-flaky-test", "PR 7: intentionally flaky test"
    )

    # 8. Configuration change forcing full suite
    _git(target_dir, "checkout", "main")
    (target_dir / "tests/conftest.py").write_text(
        "import pytest\n\n@pytest.fixture\ndef sample_fix():\n    return 1\n",
        encoding="utf-8",
    )
    branches["pr-8-config-full-suite"] = _commit_branch(
        target_dir, "pr-8-config-full-suite", "PR 8: conftest.py forces full suite"
    )

    _git(target_dir, "checkout", "main")
    return branches


if __name__ == "__main__":
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("./tmp_demo_git")
    res = create_demo_git_repo(out)
    for k, v in res.items():
        print(f"{k}: {v}")
