export default function DocumentCard({ document, onDelete }) {
  return (
    <div className="card" style={{ marginBottom: "1rem" }}>
      <div style={{ display: "flex", justifyContent: "space-between", gap: "1rem" }}>
        <div>
          <h3 style={{ marginBottom: "0.25rem" }}>{document.filename}</h3>
          <p style={{ color: "#666", fontSize: "0.85rem" }}>
            {document.course_name} · {document.chapter}
          </p>
          <p style={{ color: "#666", fontSize: "0.85rem" }}>
            {document.chunk_count} chunks
          </p>
        </div>
        {onDelete && (
          <button
            type="button"
            onClick={() => onDelete(document.doc_id)}
            style={{
              alignSelf: "flex-start",
              background: "transparent",
              border: "1px solid #ccc",
              borderRadius: 6,
              padding: "0.25rem 0.6rem",
              cursor: "pointer",
            }}
          >
            Delete
          </button>
        )}
      </div>
      {document.topics?.length > 0 && (
        <div style={{ display: "flex", flexWrap: "wrap", gap: "0.4rem", marginTop: "0.75rem" }}>
          {document.topics.map((topic) => (
            <span
              key={topic}
              style={{
                padding: "0.15rem 0.6rem",
                borderRadius: 12,
                fontSize: "0.75rem",
                background: "#eef2ff",
                color: "#3730a3",
              }}
            >
              {topic}
            </span>
          ))}
        </div>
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
