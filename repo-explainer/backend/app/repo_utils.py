"""
Everything to do with turning a GitHub URL into a clean list of
(path, content) pairs that agents can reason about.
"""
import os
import shutil
import uuid
from dataclasses import dataclass
from typing import List

import git

from app.config import settings


@dataclass
class RepoFile:
    path: str       # path relative to repo root, e.g. "src/utils/math.py"
    content: str    # possibly truncated file content


def clone_repo(repo_url: str) -> str:
    """Clones the repo into a fresh temp folder and returns its path."""
    os.makedirs(settings.CLONE_DIR, exist_ok=True)
    target_dir = os.path.join(settings.CLONE_DIR, str(uuid.uuid4()))
    git.Repo.clone_from(repo_url, target_dir, depth=1)  # shallow = fast
    return target_dir


def collect_files(repo_dir: str) -> List[RepoFile]:
    """Walks the repo, skips noisy directories/binaries, and returns
    a size-capped list of readable source files."""
    collected: List[RepoFile] = []
    total_chars = 0

    for root, dirs, files in os.walk(repo_dir):
        # Prune ignored directories in-place so os.walk skips them.
        dirs[:] = [d for d in dirs if d not in settings.IGNORED_DIRS]

        for filename in files:
            if len(collected) >= settings.MAX_FILES:
                break
            ext = os.path.splitext(filename)[1].lower()
            if ext not in settings.ALLOWED_EXTENSIONS:
                continue

            full_path = os.path.join(root, filename)
            rel_path = os.path.relpath(full_path, repo_dir)

            try:
                with open(full_path, "r", encoding="utf-8", errors="ignore") as f:
                    content = f.read()
            except (OSError, UnicodeDecodeError):
                continue

            if not content.strip():
                continue

            content = content[: settings.MAX_FILE_CHARS]
            total_chars += len(content)
            if total_chars > settings.MAX_TOTAL_CHARS:
                break

            collected.append(RepoFile(path=rel_path, content=content))

        if len(collected) >= settings.MAX_FILES or total_chars > settings.MAX_TOTAL_CHARS:
            break

    return collected


def build_file_tree(files: List[RepoFile]) -> str:
    """Simple indented tree string, good enough for prompts and UI."""
    paths = sorted(f.path for f in files)
    return "\n".join(paths)


def cleanup_repo(repo_dir: str):
    shutil.rmtree(repo_dir, ignore_errors=True)
