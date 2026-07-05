export default function ProgressTracker({ repoUrl, steps, error }) {
  return (
    <div className="progress-tracker">
      <div className="repo-label">{repoUrl}</div>

      <div className="step-log">
        {steps.map((step) => (
          <div key={step.name} className={`step-row ${step.status}`}>
            <div className="step-node" />
            <div className="step-label">{step.label}</div>
            {step.detail && <div className="step-detail">{step.detail}</div>}
          </div>
        ))}
      </div>

      {error && <div className="form-error">{error}</div>}
    </div>
  );
}
