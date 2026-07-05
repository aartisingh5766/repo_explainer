"""
All request/response shapes the API speaks, in one place so the
frontend contract is easy to see at a glance.
"""
from typing import Optional, List
from pydantic import BaseModel


class AnalyzeRequest(BaseModel):
    repo_url: str  # e.g. https://github.com/psf/requests


class AnalyzeResponse(BaseModel):
    job_id: str


class AgentStep(BaseModel):
    name: str            # "crawler" | "analyzer" | "architect" | "writer"
    label: str           # human readable, e.g. "Reading repository files"
    status: str          # "pending" | "running" | "done" | "error"
    detail: Optional[str] = None


class JobStatus(BaseModel):
    job_id: str
    repo_url: str
    status: str          # "running" | "done" | "error"
    progress: int         # 0-100
    steps: List[AgentStep]
    error: Optional[str] = None


class JobResult(BaseModel):
    job_id: str
    repo_url: str
    documentation_md: str
    file_count: int
    architecture_summary: str


class AskRequest(BaseModel):
    question: str


class AskResponse(BaseModel):
    answer: str
