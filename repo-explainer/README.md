# Repo Explainer — Multi-Agent Documentation Generator

Point it at a public GitHub repo. Four agents take turns reading the
code, explaining it, mapping how the pieces fit together, and writing
up the result as documentation you can actually read. Then ask
follow-up questions about the repo without re-running anything.

This project is built to be a clean, readable example of a **real**
multi-agent pipeline — not a single LLM call wearing a costume.

```
Crawler → Analyzer → Architect → Writer → (Q&A agent, on demand)
```

## Why these four agents (and not just one prompt)

Each agent has a narrow job and only sees what it needs:

| Agent      | Input                              | Output                          |
|------------|-------------------------------------|----------------------------------|
| Crawler    | GitHub URL                          | Cloned repo, filtered file list  |
| Analyzer   | Batches of source files             | Per-file plain-language summary  |
| Architect  | File tree + all file summaries      | System-level architecture writeup|
| Writer     | Architecture summary + summaries    | Final README-style markdown      |
| Q&A        | A question + everything above       | A grounded answer                |

Splitting it this way means:
- **Smaller, focused prompts** — the analyzer never has to hold the
  whole repo in its head at once, it just explains 6 files at a time.
- **Reusable context** — the Q&A agent doesn't re-read the codebase,
  it reuses what the other agents already figured out.
- **Debuggable failures** — if the output is wrong, you know exactly
  which agent to blame and can inspect its input/output in isolation.

## Project structure

```
repo-explainer/
├── backend/
│   ├── app/
│   │   ├── main.py            # FastAPI routes
│   │   ├── orchestrator.py    # Runs the 4 agents in order
│   │   ├── agents/
│   │   │   ├── analyzer.py
│   │   │   ├── architect.py
│   │   │   ├── writer.py
│   │   │   └── qa.py
│   │   ├── llm_client.py      # One function: generate(prompt, system)
│   │   ├── repo_utils.py      # Clone + filter repo files
│   │   ├── job_store.py       # In-memory job/progress tracking
│   │   ├── config.py
│   │   └── models.py          # Pydantic request/response schemas
│   ├── requirements.txt
│   └── .env.example
└── frontend/
    ├── src/
    │   ├── App.jsx             # Polls job status, renders result
    │   ├── api.js              # All backend calls, in one place
    │   └── components/
    │       ├── RepoForm.jsx
    │       ├── ProgressTracker.jsx
    │       ├── DocViewer.jsx
    │       └── QAPanel.jsx
    └── package.json
```

## Setup

### 1. Get a free API key

You do **not** need a paid plan. Pick one:

- **Gemini (recommended)** — free tier, huge context window (great
  for code). Get a key at https://aistudio.google.com/app/apikey
- **Groq** — also free, very fast. Get a key at
  https://console.groq.com/keys

### 2. Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env
# open .env and paste your API key (GEMINI_API_KEY or GROQ_API_KEY)
# and set LLM_PROVIDER accordingly

uvicorn app.main:app --reload --port 8000
```

Check it's alive: open http://localhost:8000/api/health

### 3. Frontend

```bash
cd frontend
npm install
cp .env.example .env   # defaults to http://localhost:8000, fine for local dev
npm run dev
```

Open http://localhost:5173, paste a GitHub URL (e.g.
`https://github.com/psf/requests`), and watch the pipeline run.

## How the pipeline actually runs

1. `POST /api/analyze` clones the repo and kicks off a background task,
   returning a `job_id` immediately.
2. The frontend polls `GET /api/jobs/{job_id}` every 2s to update the
   step-by-step progress tracker.
3. Once `status: "done"`, the frontend fetches
   `GET /api/jobs/{job_id}/result` for the final markdown doc.
4. `POST /api/jobs/{job_id}/ask` lets you ask follow-up questions —
   the Q&A agent reuses the stored file tree, summaries, and
   architecture writeup instead of starting over.

## Testing it yourself

Try repos of increasing size and watch where things get interesting:

| Size            | Example repo                          | What to check                        |
|-----------------|----------------------------------------|----------------------------------------|
| Tiny (~10 files)| a small CLI tool of your own           | Does the doc read as accurate?         |
| Medium (~100)   | `https://github.com/psf/requests`      | Does batching keep costs/time sane?    |
| Large (1000+)   | a big framework repo                   | Does it hit `MAX_FILES`/`MAX_TOTAL_CHARS`? |

Things worth specifically checking (this is where multi-agent systems
tend to break in ways a single prompt wouldn't reveal):

- **Hallucination check** — does the generated doc reference
  functions/files that don't actually exist in the repo? Spot-check
  a few claims against the source.
- **Q&A grounding** — ask something the repo *doesn't* answer (e.g.
  "how does this handle GDPR compliance?" on a repo with no such
  logic) and confirm the agent says it can't tell, instead of
  inventing an answer.
- **Failure visibility** — try a private repo URL or a nonexistent
  one; the crawler step should visibly fail in the UI, not hang.
- **Token/cost tracking** — watch how long the analyzer step takes as
  file count grows; this is the part that scales worst.

## Known limitations / good next steps

- **Q&A uses context-stuffing, not retrieval.** For small-to-medium
  repos this is fine and keeps the code simple. For genuinely large
  repos, swap `agents/qa.py` to retrieve relevant chunks from a
  vector store (Chroma/FAISS) instead of stuffing everything into
  one prompt.
- **No AST-level parsing.** File summaries come from raw text, not a
  real dependency graph. Adding `tree-sitter` would let the architect
  agent reason about actual import/call relationships instead of
  inferring them from prose.
- **In-memory job store.** Fine for a demo; restarting the backend
  loses in-progress jobs. Swap `job_store.py` for Redis if you need
  jobs to survive restarts.
- **Sequential pipeline.** Agents run one after another. If you want
  to parallelize (e.g. run several analyzer batches concurrently),
  a framework like LangGraph or CrewAI would let you do that without
  a full rewrite.

## Extending this into other projects

Once this works, the code-analysis machinery here (crawler + analyzer)
is most of what you'd need for:
- A **PR review agent swarm** — same crawler, but agents specialize in
  style / logic / security / test coverage and their outputs get
  merged into one review.
- A **bug-fix agent** — one agent reproduces an issue, one localizes
  the faulty file using the same file-summary approach, one proposes
  a patch.
