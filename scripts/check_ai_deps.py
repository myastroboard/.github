"""Check what the AI job of ai-deps.yml produced, before anything is published.

Runs in the job that holds the MyAstroBot token. The commits and the text come from a job that ran
an AI assistant and freshly downloaded packages, so both are treated as untrusted. Any problem
stops the run and nothing is published. The rules mirror standards/ai-tasks/deps.md.
"""

import argparse
import json
import re
import subprocess
import sys
import tomllib
from fnmatch import fnmatch
from pathlib import Path
from typing import NoReturn

MAX_COMMITS = 40
MAX_BODY = 60000

# Never changed by the task, whatever the reason.
FORBIDDEN_ROOTS = {".github", ".claude", ".ai-deps", ".git"}
FORBIDDEN_DIRS = {"tests", "__tests__", "e2e"}
FORBIDDEN_NAMES = (
    "Dockerfile*",
    "*.dockerfile",
    "docker-compose*",
    "compose*.y*ml",
    "CHANGELOG.md",
    "CLAUDE.md",
    "AGENTS.md",
    "LICENSE*",
    "VERSION",
    ".env*",
    ".gitattributes",
    ".gitmodules",
    ".nvmrc",
    ".node-version",
    ".python-version",
    "conftest.py",
    "test_*.py",
    "*.test.*",
    "*.spec.*",
)
SECRET = re.compile(
    r"sk-ant-[A-Za-z0-9_-]{10,}"
    r"|\bgh[opsur]_[A-Za-z0-9]{30,}"
    r"|github_pat_[A-Za-z0-9_]{20,}"
    r"|-----BEGIN [A-Z ]*PRIVATE KEY"
)
SESSION_LINK = re.compile(r"claude\.ai/(?:code|chat|share)")
SUBJECT = re.compile(r"(?:chore|docs|fix|refactor)\(deps[^)]*\): \S")


def fail(message: str) -> NoReturn:
    print(f"::error::Dependency update rejected: {message}. Nothing published.")
    sys.exit(1)


def git(*args: str) -> str:
    result = subprocess.run(["git", *args], capture_output=True, text=True, errors="replace")
    if result.returncode != 0:
        fail(f"git {args[0]} failed: {result.stderr.strip()[:300]}")
    return result.stdout


def is_forbidden(path: str) -> bool:
    parts = path.split("/")
    if parts[0] in FORBIDDEN_ROOTS or FORBIDDEN_DIRS.intersection(parts[:-1]):
        return True
    return any(fnmatch(parts[-1], pattern) for pattern in FORBIDDEN_NAMES)


def runtime_fields(revision: str, path: str) -> object:
    """Return the runtime version declared in a manifest, or None when it has none."""
    if not git("ls-tree", "--name-only", revision, "--", path).strip():
        return None
    text = git("show", f"{revision}:{path}")
    try:
        if path.endswith("package.json"):
            return json.loads(text).get("engines")
        data = tomllib.loads(text)
    except (json.JSONDecodeError, tomllib.TOMLDecodeError):
        fail(f"{path} is not valid")
    python = data.get("tool", {}).get("poetry", {}).get("dependencies", {}).get("python")
    return [data.get("project", {}).get("requires-python"), python]


def check_commits(base: str, head: str, email: str) -> None:
    commits = git("rev-list", "--reverse", f"{base}..{head}").split()
    if not commits:
        fail("no commit")
    if len(commits) > MAX_COMMITS:
        fail(f"more than {MAX_COMMITS} commits")
    parent = base
    for commit in commits:
        parents = git("log", "-1", "--format=%P", commit).split()
        if parents != [parent]:
            fail("the history is not a straight line from the base commit")
        parent = commit
        details = git("log", "-1", "--format=%ae%x00%ce%x00%B", commit)
        author, committer, message = details.split("\0", 2)
        if {author, committer} != {email}:
            fail(f"commit {commit[:7]} is not signed by MyAstroBot")
        if not SUBJECT.match(message):
            fail(f"commit {commit[:7]} does not follow the commit format")
        if "Co-Authored-By: Claude" not in message:
            fail(f"commit {commit[:7]} has no Co-Authored-By trailer")
        if SESSION_LINK.search(message) or SECRET.search(message):
            fail(f"commit {commit[:7]} message contains a session link or a secret")
        # Commit by commit: a change undone later would still reach the published history.
        check_files(parents[0], commit)


def check_files(base: str, head: str) -> None:
    raw = git("diff", "--raw", "--no-renames", "-z", base, head).split("\0")
    for meta, path in zip(raw[0::2], raw[1::2], strict=False):
        new_mode = meta.split()[1]
        if new_mode not in {"000000", "100644", "100755"}:
            fail(f"{path} is a link or a submodule")
        if is_forbidden(path):
            fail(f"{path} is outside the paths allowed by the declaration")
        if path.rsplit("/", 1)[-1] in {"package.json", "pyproject.toml"}:
            if runtime_fields(base, path) != runtime_fields(head, path):
                fail(f"{path} changes the runtime version")
    for line in git("diff", "--text", "--unified=0", "--no-ext-diff", base, head).splitlines():
        if line.startswith("+") and SECRET.search(line):
            fail("an added line looks like a secret")


def clean_body(source: Path, target: Path) -> None:
    if source.is_symlink() or not source.is_file():
        fail("the description is missing")
    body = source.read_text(encoding="utf-8", errors="replace").strip()
    if not body:
        fail("the description is empty")
    if len(body) > MAX_BODY:
        fail("the description is too long")
    if SECRET.search(body):
        fail("the description looks like it contains a secret")
    if SESSION_LINK.search(body):
        fail("the description links to an assistant session")
    # "@scope/package" or a changelog credit outside code would ping people.
    pieces = re.split(r"(```.*?```|`[^`\n]*`)", body, flags=re.DOTALL)
    for index in range(0, len(pieces), 2):
        pieces[index] = re.sub(r"(?<![\w.`/])@[A-Za-z0-9][\w./-]*", r"`\g<0>`", pieces[index])
    target.write_text("".join(pieces) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--body", type=Path, required=True)
    parser.add_argument("--clean-body", type=Path, required=True)
    parser.add_argument("--base")
    parser.add_argument("--head")
    parser.add_argument("--email")
    args = parser.parse_args()
    if args.head:
        check_commits(args.base, args.head, args.email)
    clean_body(args.body, args.clean_body)
    print("Checks passed.")


if __name__ == "__main__":
    main()
