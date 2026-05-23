export default function DocumentCard({ document }) {
  return (
    <div className="card" style={{ marginBottom: "1rem" }}>
      <h3 style={{ marginBottom: "0.25rem" }}>{document.filename}</h3>
      {document.topic && (
        <p style={{ color: "#666", fontSize: "0.85rem" }}>Topic: {document.topic}</p>
      )}
      <span
        style={{
          display: "inline-block",
          marginTop: "0.5rem",
          padding: "0.15rem 0.6rem",
          borderRadius: 12,
          fontSize: "0.75rem",
          background: document.status === "processed" ? "#d4edda" : "#fff3cd",
          color: document.status === "processed" ? "#155724" : "#856404",
        }}
      >
        {document.status}
      </span>
    </div>
  );
}
