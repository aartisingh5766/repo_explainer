import { useState } from "react";

export default function RepoForm({ onSubmit, disabled }) {
  const [url, setUrl] = useState("");
  const [error, setError] = useState("");

  function handleSubmit(e) {
    e.preventDefault();
    const trimmed = url.trim();

    if (!trimmed.startsWith("https://github.com/")) {
      setError("Enter a valid GitHub URL, e.g. https://github.com/psf/requests");
      return;
    }

    setError("");
    onSubmit(trimmed);
  }

  return (
    <form className="repo-form" onSubmit={handleSubmit}>
      <input
        type="text"
        placeholder="https://github.com/owner/repo"
        value={url}
        onChange={(e) => setUrl(e.target.value)}
        disabled={disabled}
      />
      <button type="submit" disabled={disabled}>
        {disabled ? "Analyzing..." : "Explain this repo"}
      </button>
      {error && <div className="form-error">{error}</div>}
    </form>
  );
}
