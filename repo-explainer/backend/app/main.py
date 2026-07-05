"""
FastAPI entrypoint.

Endpoints:
  POST /api/analyze          -> start analyzing a repo, returns job_id
  GET  /api/jobs/{job_id}     -> poll job status/progress
  GET  /api/jobs/{job_id}/result -> get final documentation once done
  POST /api/jobs/{job_id}/ask -> ask a follow-up question about the repo
"""
from fastapi import FastAPI, BackgroundTasks, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.models import (
    AnalyzeRequest,
    AnalyzeResponse,
    JobStatus,
    JobResult,
    AskRequest,
    AskResponse,
)
from app.job_store import job_store
from app.orchestrator import run_pipeline
from app.agents.qa import answer_question

app = FastAPI(title="Repo Explainer API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.post("/api/analyze", response_model=AnalyzeResponse)
def analyze(req: AnalyzeRequest, background_tasks: BackgroundTasks):
    job = job_store.create(req.repo_url)
    # Runs in a background thread so this endpoint returns immediately
    # and the frontend can poll for progress.
    background_tasks.add_task(run_pipeline, job)
    return AnalyzeResponse(job_id=job.job_id)


@app.get("/api/jobs/{job_id}", response_model=JobStatus)
def get_job_status(job_id: str):
    job = job_store.get(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job.to_status()


@app.get("/api/jobs/{job_id}/result", response_model=JobResult)
def get_job_result(job_id: str):
    job = job_store.get(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    if job.status != "done":
        raise HTTPException(status_code=409, detail="Job is not finished yet")
    return JobResult(
        job_id=job.job_id,
        repo_url=job.repo_url,
        documentation_md=job.documentation_md,
        file_count=job.file_count,
        architecture_summary=job.architecture_summary,
    )


@app.post("/api/jobs/{job_id}/ask", response_model=AskResponse)
def ask_question(job_id: str, req: AskRequest):
    job = job_store.get(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    if job.status != "done":
        raise HTTPException(status_code=409, detail="Job is not finished yet")

    answer = answer_question(
        question=req.question,
        file_tree=job.file_tree,
        file_summaries=job.file_summaries,
        architecture_summary=job.architecture_summary,
    )
    return AskResponse(answer=answer)
