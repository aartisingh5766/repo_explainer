import { useEffect, useRef, useState } from "react";
import RepoForm from "./components/RepoForm.jsx";
import ProgressTracker from "./components/ProgressTracker.jsx";
import DocViewer from "./components/DocViewer.jsx";
import QAPanel from "./components/QAPanel.jsx";
import { startAnalysis, getJobStatus, getJobResult } from "./api.js";

const POLL_INTERVAL_MS = 2000;

export default function App() {
  const [jobId, setJobId] = useState(null);
  const [repoUrl, setRepoUrl] = useState("");
  const [steps, setSteps] = useState([]);
  const [jobStatus, setJobStatus] = useState(null); // "running" | "done" | "error"
  const [jobError, setJobError] = useState(null);
  const [result, setResult] = useState(null);

  const pollRef = useRef(null);

  async function handleSubmit(url) {
    // Reset everything for a fresh run.
    setRepoUrl(url);
    setResult(null);
    setJobError(null);
    setJobStatus("running");

    try {
      const { job_id } = await startAnalysis(url);
      setJobId(job_id);
    } catch (err) {
      setJobStatus("error");
      setJobError(err.message);
    }
  }

  // Poll the backend while a job is running.
  useEffect(() => {
    if (!jobId || jobStatus !== "running") return;

    async function poll() {
      try {
        const status = await getJobStatus(jobId);
        setSteps(status.steps);

        if (status.status === "done") {
          const res = await getJobResult(jobId);
          setResult(res);
          setJobStatus("done");
        } else if (status.status === "error") {
          setJobError(status.error);
          setJobStatus("error");
        }
      } catch (err) {
        setJobError(err.message);
        setJobStatus("error");
      }
    }

    poll(); // fire immediately, then on an interval
    pollRef.current = setInterval(poll, POLL_INTERVAL_MS);
    return () => clearInterval(pollRef.current);
  }, [jobId, jobStatus]);

  const isBusy = jobStatus === "running";

  return (
    <div className="app-shell">
      <header className="app-header">
        <span className="eyebrow">$ multi-agent / repo-explainer</span>
        <h1>Point it at a repo. Get docs back.</h1>
        <p>
          Four agents take turns: one reads the code, one explains each file,
          one maps how it all fits together, and one writes it up.
        </p>
      </header>

      <RepoForm onSubmit={handleSubmit} disabled={isBusy} />

      {jobId && steps.length > 0 && (
        <ProgressTracker repoUrl={repoUrl} steps={steps} error={jobError} />
      )}

      {result && (
        <>
          <DocViewer markdown={result.documentation_md} />
          <QAPanel jobId={jobId} />
        </>
      )}
    </div>
  );
}
