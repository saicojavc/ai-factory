from __future__ import annotations

import pathlib
import subprocess


def git(args: list[str], cwd, check: bool = True) -> subprocess.CompletedProcess:
    proc = subprocess.run(["git", *args], cwd=str(cwd), capture_output=True, text=True)
    if check and proc.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} failed in {cwd}:\n{proc.stderr.strip()}")
    return proc


def is_repo(path) -> bool:
    p = pathlib.Path(path)
    return (p / ".git").exists() or git(["rev-parse", "--git-dir"], p, check=False).returncode == 0


def head(path) -> str:
    return git(["rev-parse", "HEAD"], path).stdout.strip()


def current_branch(path) -> str:
    proc = git(["rev-parse", "--abbrev-ref", "HEAD"], path, check=False)
    name = proc.stdout.strip()
    return name if proc.returncode == 0 and name and name != "HEAD" else "main"


def is_dirty(path) -> bool:
    return bool(git(["status", "--porcelain"], path).stdout.strip())


def worktree_add(repo, path, branch: str, base: str = "HEAD") -> None:
    pathlib.Path(path).parent.mkdir(parents=True, exist_ok=True)
    if pathlib.Path(path).exists():
        raise RuntimeError(f"worktree path already exists: {path}")
    git(["worktree", "add", "-b", branch, str(path), base], repo)


def commit_all(path, message: str) -> str | None:
    if not is_dirty(path):
        return None
    git(["add", "-A"], path)
    git(["commit", "-m", message], path)
    return head(path)


def diff(repo, base: str, head_rev: str = "HEAD", max_chars: int = 60000) -> str:
    text = git(["diff", f"{base}..{head_rev}"], repo).stdout
    if len(text) > max_chars:
        text = text[:max_chars] + f"\n\n[... diff truncated at {max_chars} chars ...]\n"
    return text


def changed_files(repo, base: str, head_rev: str = "HEAD") -> list[str]:
    out = git(["diff", "--name-only", f"{base}..{head_rev}"], repo).stdout
    return [line.strip() for line in out.splitlines() if line.strip()]


def merge(repo, branch: str, message: str | None = None) -> str:
    if is_dirty(repo):
        raise RuntimeError("target repo has uncommitted changes; commit or stash before integrating")
    proc = git(["merge", "--ff-only", branch], repo, check=False)
    if proc.returncode != 0:
        git(["merge", "--no-ff", "-m", message or f"factory: merge {branch}", branch], repo)
    return head(repo)


def branch_name(spec_id: str, suffix: str = "") -> str:
    return f"factory/{spec_id}{suffix}"
