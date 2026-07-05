"""
Q&A Agent
----------
Job: answer follow-up questions about a repo that's already been
analyzed, reusing the context the other agents already built instead
of re-reading the whole codebase from scratch.

Note: for very large repos, context-stuffing like this stops scaling
well - that's the natural place to swap in a vector store (Chroma/
FAISS) and retrieve only the relevant chunks per question. Kept
simple here on purpose; see README for that extension point.
"""
from app.llm_client import generate

SYSTEM_PROMPT = """You are answering questions about a specific
codebase. You're given its file tree, per-file summaries, and an
architecture summary. Answer the user's question using ONLY that
context.

If the answer isn't clearly supported by the context, say so plainly
instead of guessing. When relevant, point to specific file paths.
Keep answers concise and to the point.
"""


def answer_question(
    question: str, file_tree: str, file_summaries: str, architecture_summary: str
) -> str:
    prompt = (
        f"FILE TREE:\n{file_tree}\n\n"
        f"PER-FILE SUMMARIES:\n{file_summaries}\n\n"
        f"ARCHITECTURE SUMMARY:\n{architecture_summary}\n\n"
        f"QUESTION: {question}"
    )
    return generate(prompt, system=SYSTEM_PROMPT)
