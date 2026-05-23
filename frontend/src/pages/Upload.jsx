import { useState } from "react";
import { uploadDocument, listDocuments } from "../api/client";
import DocumentCard from "../components/DocumentCard";

export default function Upload() {
  const [documents, setDocuments] = useState([]);
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState("");

  const handleUpload = async (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setLoading(true);
    setMessage("");
    try {
      const res = await uploadDocument(file);
      setMessage(res.data.message || "Uploaded!");
      const list = await listDocuments();
      setDocuments(list.data.documents || []);
    } catch {
      setMessage("Upload failed. Is the backend running?");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <h1 style={{ marginBottom: "1rem" }}>Upload Document</h1>
      <p style={{ color: "#666", marginBottom: "1.5rem" }}>
        Upload a PDF or PPTX to extract topics and build your study materials.
      </p>

      <div className="card" style={{ marginBottom: "1.5rem" }}>
        <input type="file" accept=".pdf,.pptx" onChange={handleUpload} disabled={loading} />
        {message && <p style={{ marginTop: "0.75rem", color: "#4361ee" }}>{message}</p>}
      </div>

      <h2 style={{ marginBottom: "0.75rem" }}>Your Documents</h2>
      {documents.length === 0 ? (
        <p style={{ color: "#999" }}>No documents yet.</p>
      ) : (
        documents.map((doc) => <DocumentCard key={doc.id} document={doc} />)
      )}
    </div>
  );
}
