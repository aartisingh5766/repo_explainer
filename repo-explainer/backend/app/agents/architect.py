"""
Architect Agent
----------------
Job: take the per-file summaries + the file tree, and figure out the
BIG PICTURE - how the pieces connect, what the tech stack is, what
the main components/modules are and how data flows between them.

This is the step that turns "a pile of file summaries" into an
actual understanding of the system.
"""
from app.llm_client import generate

SYSTEM_PROMPT = """You are a software architect. You're given a
repository's file tree and short summaries of what each file does.
Your job is to describe the SYSTEM as a whole, not restate the files.

Cover, in this order:
1. What this project is / what problem it solves (infer from the code,
   don't guess wildly - if unclear, say the purpose is unclear).
2. Tech stack detected (languages, frameworks, notable libraries).
3. Main components/modules and each one's responsibility.
4. How data/control flows between components (the request path or
   main execution path, if it's identifiable).
5. Anything structurally notable (e.g. "no tests directory found",
   "uses a plugin pattern in X").

Ground every claim in the file tree or summaries you were given.
Do not invent components that aren't evidenced by the files shown.
Write in clear prose with short headers, aimed at a developer seeing
this repo for the first time.
"""


def build_architecture_summary(file_tree: str, file_summaries: str) -> str:
    prompt = (
        f"FILE TREE:\n{file_tree}\n\n"
        f"PER-FILE SUMMARIES:\n{file_summaries}"
    )
    return generate(prompt, system=SYSTEM_PROMPT)
