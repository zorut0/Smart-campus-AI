import React from "react";
import { Routes, Route, Navigate } from "react-router-dom";
import Nav from "./components/Nav.jsx";
import Dashboard from "./pages/Dashboard.jsx";
import Module1 from "./pages/Module1.jsx";
import Module2 from "./pages/Module2.jsx";
import Module3 from "./pages/Module3.jsx";
import Module4 from "./pages/Module4.jsx";
import Module5 from "./pages/Module5.jsx";

export default function App() {
  return (
    <div className="app-shell">
      <Nav />
      <main className="main-content">
        <Routes>
          <Route path="/" element={<Navigate to="/dashboard" replace />} />
          <Route path="/dashboard" element={<Dashboard />} />
          <Route path="/module-1" element={<Module1 />} />
          <Route path="/module-2" element={<Module2 />} />
          <Route path="/module-3" element={<Module3 />} />
          <Route path="/module-4" element={<Module4 />} />
          <Route path="/module-5" element={<Module5 />} />
        </Routes>
      </main>
    </div>
  );
}
