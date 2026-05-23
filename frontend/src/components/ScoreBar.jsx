export default function ScoreBar({ score, max = 100, label = "Score" }) {
  const pct = Math.min(100, Math.max(0, (score / max) * 100));
  const color = pct >= 70 ? "#28a745" : pct >= 40 ? "#ffc107" : "#dc3545";

  return (
    <div style={{ marginBottom: "1rem" }}>
      <div style={{ display: "flex", justifyContent: "space-between", marginBottom: "0.25rem" }}>
        <span style={{ fontWeight: 600 }}>{label}</span>
        <span>{score}/{max}</span>
      </div>
      <div style={{ background: "#e9ecef", borderRadius: 8, height: 12, overflow: "hidden" }}>
        <div
          style={{
            width: `${pct}%`,
            height: "100%",
            background: color,
            borderRadius: 8,
            transition: "width 0.4s ease",
          }}
        />
      </div>
    </div>
  );
}
