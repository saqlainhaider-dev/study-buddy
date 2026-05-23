import { useEffect, useState } from "react";
import { healthCheck } from "../api/client";
import ScoreBar from "../components/ScoreBar";

export default function Dashboard() {
  const [health, setHealth] = useState(null);

  useEffect(() => {
    healthCheck()
      .then((res) => setHealth(res.data))
      .catch(() => setHealth({ status: "error", qdrant: "unreachable" }));
  }, []);

  const stats = {
    documents: 0,
    assessmentsTaken: 0,
    avgScore: 0,
    weakTopics: [],
  };

  return (
    <div>
      <h1 style={{ marginBottom: "1rem" }}>Dashboard</h1>

      {health && (
        <div className="card" style={{ marginBottom: "1.5rem" }}>
          <p>
            Backend: <strong>{health.status}</strong> · Qdrant:{" "}
            <strong>{health.qdrant}</strong>
          </p>
        </div>
      )}

      <div style={{ display: "grid", gridTemplateColumns: "repeat(3, 1fr)", gap: "1rem", marginBottom: "1.5rem" }}>
        {[
          { label: "Documents", value: stats.documents },
          { label: "Assessments Taken", value: stats.assessmentsTaken },
          { label: "Avg Score", value: `${stats.avgScore}%` },
        ].map((s) => (
          <div key={s.label} className="card" style={{ textAlign: "center" }}>
            <p style={{ fontSize: "2rem", fontWeight: 700, color: "#4361ee" }}>{s.value}</p>
            <p style={{ color: "#666", fontSize: "0.85rem" }}>{s.label}</p>
          </div>
        ))}
      </div>

      <div className="card">
        <h2 style={{ marginBottom: "1rem" }}>Progress</h2>
        <ScoreBar score={stats.avgScore} label="Overall Score" />
        <h3 style={{ marginTop: "1rem", marginBottom: "0.5rem" }}>Weak Topics</h3>
        {stats.weakTopics.length === 0 ? (
          <p style={{ color: "#999" }}>Complete assessments to see weak areas.</p>
        ) : (
          <ul>
            {stats.weakTopics.map((t) => (
              <li key={t}>{t}</li>
            ))}
          </ul>
        )}
      </div>
    </div>
  );
}
