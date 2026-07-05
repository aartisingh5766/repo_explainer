"""
Orchestrator
------------
The only piece that knows about ALL the agents. It runs them in
sequence, updates job status after each step, and stores intermediate
outputs on the Job so the Q&A agent can reuse them later.

This is deliberately a straight-line pipeline (crawler -> analyzer ->
architect -> writer) rather than a graph, because that's the right
amount of complexity for this project. If you outgrow this, tools
like LangGraph let you add branching/parallel agents without
rewriting everything.
"""
from app.job_store import Job
from app.repo_utils import clone_repo, collect_files, build_file_tree, cleanup_repo
from app.agents.analyzer import analyze_files
from app.agents.architect import build_architecture_summary
from app.agents.writer import write_documentation


def run_pipeline(job: Job):
    repo_dir = None
    try:
        # --- Step 1: Crawler ---
        job.set_step("crawler", "running")
        repo_dir = clone_repo(job.repo_url)
        files = collect_files(repo_dir)

        if not files:
            raise ValueError(
                "No readable source files found. The repo may be empty, "
                "private, or use file types this tool doesn't scan yet."
            )

        job.file_tree = build_file_tree(files)
        job.file_count = len(files)
        job.set_step("crawler", "done", detail=f"{len(files)} files found")

        # --- Step 2: Analyzer ---
        job.set_step("analyzer", "running")
        job.file_summaries = analyze_files(files)
        job.set_step("analyzer", "done", detail=f"{len(files)} files explained")

        # --- Step 3: Architect ---
        job.set_step("architect", "running")
        job.architecture_summary = build_architecture_summary(
            job.file_tree, job.file_summaries
        )
        job.set_step("architect", "done")

        # --- Step 4: Writer ---
        job.set_step("writer", "running")
        job.documentation_md = write_documentation(
            job.architecture_summary, job.file_summaries
        )
        job.set_step("writer", "done")

        job.status = "done"

    except Exception as exc:  # noqa: BLE001 - surface any failure to the UI
        job.status = "error"
        job.error = str(exc)
        for step in job.steps:
            if step.status == "running":
                step.status = "error"

    finally:
        if repo_dir:
            cleanup_repo(repo_dir)
