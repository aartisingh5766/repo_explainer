import { useState } from "react";
import { askQuestion } from "../api.js";

export default function QAPanel({ jobId }) {
  const [question, setQuestion] = useState("");
  const [thread, setThread] = useState([]); // [{ question, answer }]
  const [asking, setAsking] = useState(false);

  async function handleAsk(e) {
    e.preventDefault();
    const q = question.trim();
    if (!q || asking) return;

    setAsking(true);
    setQuestion("");
    try {
      const { answer } = await askQuestion(jobId, q);
      setThread((prev) => [...prev, { question: q, answer }]);
    } catch (err) {
      setThread((prev) => [...prev, { question: q, answer: `Error: ${err.message}` }]);
    } finally {
      setAsking(false);
    }
  }

  return (
    <div className="qa-panel">
      <h3>Ask about this repo</h3>

      {thread.length === 0 ? (
        <p className="empty-state">
          e.g. "Where does request handling start?" or "What would break if I removed the auth module?"
        </p>
      ) : (
        <div className="qa-thread">
          {thread.map((entry, i) => (
            <div key={i}>
              <div className="qa-bubble question">{entry.question}</div>
              <div className="qa-bubble answer" style={{ marginTop: 6 }}>
                {entry.answer}
              </div>
            </div>
          ))}
        </div>
      )}

      <form className="qa-form" onSubmit={handleAsk}>
        <input
          type="text"
          placeholder="Ask a follow-up question..."
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          disabled={asking}
        />
        <button type="submit" disabled={asking || !question.trim()}>
          {asking ? "Thinking..." : "Ask"}
        </button>
      </form>
    </div>
  );
}
