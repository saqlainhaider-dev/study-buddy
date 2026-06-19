import { useEffect, useState } from "react";
import { deleteDocument, listDocuments, uploadDocument } from "../api/client";
import DocumentCard from "../components/DocumentCard";

export default function Upload() {
  const [documents, setDocuments] = useState([]);
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState("");
  const [courseName, setCourseName] = useState("");
  const [chapter, setChapter] = useState("");

  const refreshDocuments = async () => {
    const list = await listDocuments();
    setDocuments(list.data.documents || []);
  };

  useEffect(() => {
    refreshDocuments().catch(() => setDocuments([]));
  }, []);

  const handleUpload = async (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    if (!courseName.trim() || !chapter.trim()) {
      setMessage("Please enter course name and chapter before uploading.");
      return;
    }

    setLoading(true);
    setMessage("");
    try {
      const res = await uploadDocument(file, courseName.trim(), chapter.trim());
      const topics = res.data.topics?.length
        ? ` Topics: ${res.data.topics.join(", ")}`
        : "";
      setMessage(
        `Processed ${res.data.chunk_count} chunks.${topics}`,
      );
      await refreshDocuments();
    } catch {
      setMessage("Upload failed. Is the backend running with a valid OpenAI API key?");
    } finally {
      setLoading(false);
      e.target.value = "";
    }
  };

  const handleDelete = async (docId) => {
    try {
      await deleteDocument(docId);
      await refreshDocuments();
    } catch {
      setMessage("Failed to delete document.");
    }
  };

  return (
    <div>
      <h1 style={{ marginBottom: "1rem" }}>Upload Document</h1>
      <p style={{ color: "#666", marginBottom: "1.5rem" }}>
        Upload a PDF or PPTX to extract topics and build your study materials.
      </p>

      <div className="card" style={{ marginBottom: "1.5rem" }}>
        <div style={{ display: "grid", gap: "0.75rem", marginBottom: "1rem" }}>
          <input
            type="text"
            placeholder="Course name"
            value={courseName}
            onChange={(e) => setCourseName(e.target.value)}
            disabled={loading}
          />
          <input
            type="text"
            placeholder="Chapter name"
            value={chapter}
            onChange={(e) => setChapter(e.target.value)}
            disabled={loading}
          />
        </div>
        <input type="file" accept=".pdf,.pptx" onChange={handleUpload} disabled={loading} />
        {loading && <p style={{ marginTop: "0.75rem", color: "#666" }}>Processing document...</p>}
        {message && <p style={{ marginTop: "0.75rem", color: "#4361ee" }}>{message}</p>}
      </div>

      <h2 style={{ marginBottom: "0.75rem" }}>Your Documents</h2>
      {documents.length === 0 ? (
        <p style={{ color: "#999" }}>No documents yet.</p>
      ) : (
        documents.map((doc) => (
          <DocumentCard key={doc.doc_id} document={doc} onDelete={handleDelete} />
        ))
      )}
    </div>
  );
}
