import { useState } from "react";
import { sendChatMessage } from "../api/client";
import ChatWindow from "../components/ChatWindow";

export default function Chat() {
  const [topic, setTopic] = useState("");
  const [sessionId, setSessionId] = useState(null);
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);

  const handleSend = async (text) => {
    if (!topic.trim()) return;
    setMessages((prev) => [...prev, { role: "user", content: text }]);
    setLoading(true);
    try {
      const res = await sendChatMessage({ topic, message: text, session_id: sessionId });
      setSessionId(res.data.session_id);
      setMessages((prev) => [...prev, { role: "assistant", content: res.data.reply }]);
    } catch {
      setMessages((prev) => [
        ...prev,
        { role: "assistant", content: "Error connecting to chat service." },
      ]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <h1 style={{ marginBottom: "1rem" }}>Topic Chat</h1>

      <div className="card" style={{ marginBottom: "1rem" }}>
        <label style={{ display: "block", marginBottom: "0.25rem", fontWeight: 600 }}>Topic</label>
        <input
          type="text"
          placeholder="e.g. Photosynthesis"
          value={topic}
          onChange={(e) => setTopic(e.target.value)}
        />
      </div>

      <ChatWindow messages={messages} onSend={handleSend} loading={loading} />
    </div>
  );
}
