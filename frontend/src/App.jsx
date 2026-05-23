import { Link, Route, Routes, NavLink } from "react-router-dom";
import Upload from "./pages/Upload";
import Assess from "./pages/Assess";
import Chat from "./pages/Chat";
import Dashboard from "./pages/Dashboard";

const navStyle = {
  display: "flex",
  gap: "1.5rem",
  padding: "1rem 2rem",
  background: "#1a1a2e",
  alignItems: "center",
};

const linkStyle = ({ isActive }) => ({
  color: isActive ? "#4361ee" : "#e0e0e0",
  fontWeight: isActive ? 600 : 400,
});

export default function App() {
  return (
    <>
      <nav style={navStyle}>
        <Link to="/" style={{ color: "white", fontWeight: 700, fontSize: "1.2rem" }}>
          Study Buddy
        </Link>
        <NavLink to="/" style={linkStyle} end>Dashboard</NavLink>
        <NavLink to="/upload" style={linkStyle}>Upload</NavLink>
        <NavLink to="/assess" style={linkStyle}>Assess</NavLink>
        <NavLink to="/chat" style={linkStyle}>Chat</NavLink>
      </nav>
      <main style={{ maxWidth: 960, margin: "2rem auto", padding: "0 1rem" }}>
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/upload" element={<Upload />} />
          <Route path="/assess" element={<Assess />} />
          <Route path="/chat" element={<Chat />} />
        </Routes>
      </main>
    </>
  );
}
