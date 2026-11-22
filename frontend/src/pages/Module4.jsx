import React, { useState } from "react";
import { processModule4 } from "../api.js";

export default function Module4() {
  const [occupancy, setOccupancy] = useState(30);
  const [result, setResult] = useState(null);
  const [status, setStatus] = useState("idle");

  const onProcess = async () => {
    setStatus("processing");
    const res = await processModule4({ current_occupancy: Number(occupancy) });
    setResult(res);
    setStatus("idle");
  };

  return (
    <section className="page">
      <header className="page-header">
        <h1>Module 4 - Resource Optimization</h1>
        <p>Reinforcement learning driven decisions for efficiency.</p>
      </header>
      <div className="card">
        <label>
          Current Occupancy
          <input
            type="number"
            value={occupancy}
            onChange={(e) => setOccupancy(e.target.value)}
          />
        </label>
        <button onClick={onProcess} disabled={status !== "idle"}>
          {status === "processing" ? "Optimizing..." : "Generate Decision"}
        </button>
        {result && (
          <div className="result">
            <p>{result.decision}</p>
            <p>Efficiency: {result.efficiency_score}</p>
          </div>
        )}
      </div>
    </section>
  );
}
