"""
A tiny in-memory store for job state.

This is intentionally NOT a database - the goal of this project is to
be easy to read end-to-end. Swap this for Redis/Postgres if you ever
need jobs to survive a server restart or run across multiple workers.
"""
import threading
import uuid
from typing import Dict, Optional

from app.models import JobStatus, AgentStep

PIPELINE_STEPS = [
    ("crawler", "Reading repository files"),
    ("analyzer", "Understanding code file by file"),
    ("architect", "Mapping how it all fits together"),
    ("writer", "Writing the documentation"),
]


class Job:
    def __init__(self, job_id: str, repo_url: str):
        self.job_id = job_id
        self.repo_url = repo_url
        self.status = "running"
        self.error: Optional[str] = None
        self.steps = [
            AgentStep(name=name, label=label, status="pending")
            for name, label in PIPELINE_STEPS
        ]
        # Data produced by each agent, kept around so the Q&A agent
        # can reuse it later without re-running the whole pipeline.
        self.file_tree: Optional[str] = None
        self.file_summaries: Optional[str] = None
        self.architecture_summary: Optional[str] = None
        self.documentation_md: Optional[str] = None
        self.file_count: int = 0

    def progress(self) -> int:
        done = sum(1 for s in self.steps if s.status == "done")
        return int((done / len(self.steps)) * 100)

    def to_status(self) -> JobStatus:
        return JobStatus(
            job_id=self.job_id,
            repo_url=self.repo_url,
            status=self.status,
            progress=self.progress(),
            steps=self.steps,
            error=self.error,
        )

    def set_step(self, name: str, status: str, detail: Optional[str] = None):
        for step in self.steps:
            if step.name == name:
                step.status = status
                step.detail = detail
                return


class JobStore:
    """Thread-safe dict of job_id -> Job, since FastAPI background
    tasks run in a worker thread pool."""

    def __init__(self):
        self._jobs: Dict[str, Job] = {}
        self._lock = threading.Lock()

    def create(self, repo_url: str) -> Job:
        job_id = str(uuid.uuid4())
        job = Job(job_id, repo_url)
        with self._lock:
            self._jobs[job_id] = job
        return job

    def get(self, job_id: str) -> Optional[Job]:
        with self._lock:
            return self._jobs.get(job_id)


job_store = JobStore()
