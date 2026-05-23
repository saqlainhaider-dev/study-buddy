import { useState } from "react";

export default function QuestionCard({ question, index, onChange, disabled = false }) {
  const [answer, setAnswer] = useState("");

  const handleChange = (value) => {
    setAnswer(value);
    onChange?.(question.id, value);
  };

  return (
    <div className="card" style={{ marginBottom: "1rem" }}>
      <p style={{ fontWeight: 600, marginBottom: "0.75rem" }}>
        {index + 1}. {question.content}
      </p>

      {question.question_type === "mcq" && question.options && (
        <div style={{ display: "flex", flexDirection: "column", gap: "0.5rem" }}>
          {question.options.map((opt, i) => (
            <label key={i} style={{ display: "flex", alignItems: "center", gap: "0.5rem" }}>
              <input
                type="radio"
                name={`q-${question.id}`}
                value={opt}
                checked={answer === opt}
                onChange={() => handleChange(opt)}
                disabled={disabled}
              />
              {opt}
            </label>
          ))}
        </div>
      )}

      {question.question_type === "short" && (
        <input
          type="text"
          placeholder="Your answer..."
          value={answer}
          onChange={(e) => handleChange(e.target.value)}
          disabled={disabled}
        />
      )}

      {question.question_type === "long" && (
        <textarea
          rows={4}
          placeholder="Write your answer..."
          value={answer}
          onChange={(e) => handleChange(e.target.value)}
          disabled={disabled}
        />
      )}
    </div>
  );
}
