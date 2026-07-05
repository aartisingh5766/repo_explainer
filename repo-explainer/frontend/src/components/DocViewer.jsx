import ReactMarkdown from "react-markdown";

export default function DocViewer({ markdown }) {
  return (
    <div className="doc-viewer">
      <ReactMarkdown>{markdown}</ReactMarkdown>
    </div>
  );
}
