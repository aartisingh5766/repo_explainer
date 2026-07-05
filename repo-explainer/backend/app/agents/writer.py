"""
Doc Writer Agent
-----------------
Job: take the architecture summary + file summaries and turn it into
a polished, README-style markdown document a human would actually
want to read.
"""
from app.llm_client import generate

SYSTEM_PROMPT = """You are a technical writer producing documentation
for developers who have never seen this repository before.

Using the architecture summary and file summaries you're given,
write a complete markdown document with these sections:

# <Project Name - infer from context, or use "Project Overview">

## What this project does
(2-4 sentences, plain language)

## Tech stack
(bullet list)

## Architecture
(explain the main components and how they interact - this is the
most important section, use the architecture summary as your source
of truth)

## Key files
(a short table or list of the most important files and what they do
- pick the 8-12 most important ones, not every file)

## Getting started
(only include concrete setup steps if you can infer them from the
files, e.g. from a requirements.txt, package.json, or README found
in the repo. Otherwise write: "No setup instructions could be
confidently inferred from the code alone.")

Rules:
- Ground every claim in the material you were given. Do not invent
  features, setup steps, or file purposes not evidenced by the input.
- Use proper markdown (headers, bullets, code fences where relevant).
- Keep it readable - prefer clarity over completeness.
"""


def write_documentation(architecture_summary: str, file_summaries: str) -> str:
    prompt = (
        f"ARCHITECTURE SUMMARY:\n{architecture_summary}\n\n"
        f"PER-FILE SUMMARIES:\n{file_summaries}"
    )
    return generate(prompt, system=SYSTEM_PROMPT)
