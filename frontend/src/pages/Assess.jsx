import { useState } from "react";
import { getAssessment, submitAttempt } from "../api/client";
import QuestionCard from "../components/QuestionCard";
import ScoreBar from "../components/ScoreBar";

export default function Assess() {
  const [assessmentId, setAssessmentId] = useState("");
  const [assessment, setAssessment] = useState(null);
  const [answers, setAnswers] = useState({});
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);

  const loadAssessment = async () => {
    if (!assessmentId) return;
    setLoading(true);
    try {
      const res = await getAssessment(assessmentId);
      setAssessment(res.data);
      setResult(null);
      setAnswers({});
    } catch {
      setAssessment(null);
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = async () => {
    setLoading(true);
    try {
      const res = await submitAttempt(assessmentId, answers);
      setResult(res.data);
    } catch {
      setResult({ feedback: "Submission failed." });
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <h1 style={{ marginBottom: "1rem" }}>Take Assessment</h1>

      <div className="card" style={{ marginBottom: "1.5rem", display: "flex", gap: "0.5rem" }}>
        <input
          type="number"
          placeholder="Assessment ID"
          value={assessmentId}
          onChange={(e) => setAssessmentId(e.target.value)}
        />
        <button onClick={loadAssessment} disabled={loading}>Load</button>
      </div>

      {assessment?.questions?.map((q, i) => (
        <QuestionCard
          key={q.id || i}
          question={q}
          index={i}
          onChange={(id, val) => setAnswers((prev) => ({ ...prev, [id]: val }))}
          disabled={!!result}
        />
      ))}

      {assessment && !result && (
        <button onClick={handleSubmit} disabled={loading} style={{ marginTop: "1rem" }}>
          Submit
        </button>
      )}

      {result && (
        <div className="card" style={{ marginTop: "1.5rem" }}>
          {result.score != null && <ScoreBar score={result.score} />}
          {result.feedback && <p>{result.feedback}</p>}
        </div>
      )}
    </div>
  );
}
