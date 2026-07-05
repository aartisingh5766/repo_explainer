"""
Analyzer Agent
--------------
Job: read the actual source files and explain, in plain language,
what each one does. Runs in batches (a handful of files per LLM
call) so a 100-file repo doesn't mean 100 separate API calls.
"""
from typing import List

from app.llm_client import generate
from app.repo_utils import RepoFile

SYSTEM_PROMPT = """You are a senior engineer explaining a codebase to a
new teammate. For each file you're given, write 2-4 sentences covering:
what it does, its main functions/classes, and anything notable (e.g.
"this is the entry point", "this defines the database models").

Be concrete and grounded ONLY in the code shown to you. Never invent
functions, classes, or behavior that isn't in the file. If a file's
purpose is unclear from what's shown, say so plainly instead of
guessing.

Format your answer as:
### <file path>
<your explanation>
"""

BATCH_SIZE = 6  # files per LLM call - keeps prompts small and focused


def _format_batch_prompt(batch: List[RepoFile]) -> str:
    parts = []
    for f in batch:
        parts.append(f"--- FILE: {f.path} ---\n{f.content}")
    return "\n\n".join(parts)


def analyze_files(files: List[RepoFile]) -> str:
    """Returns one combined markdown string of per-file summaries."""
    summaries = []

    for i in range(0, len(files), BATCH_SIZE):
        batch = files[i : i + BATCH_SIZE]
        prompt = _format_batch_prompt(batch)
        result = generate(prompt, system=SYSTEM_PROMPT)
        summaries.append(result)

    return "\n\n".join(summaries)
