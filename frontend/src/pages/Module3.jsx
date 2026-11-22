import React, { useState } from "react";
import { processModule3 } from "../api.js";

export default function Module3() {
  const [density, setDensity] = useState(0.4);
  const [result, setResult] = useState(null);
  const [status, setStatus] = useState("idle");

  const onProcess = async () => {
    setStatus("processing");
    const res = await processModule3({ crowd_density: Number(density) });
    setResult(res);
    setStatus("idle");
  };

  return (
    <section className="page">
      <header className="page-header">
        <h1>Module 3 - Safety Alerts</h1>
        <p>Detect anomalies and classify risk level.</p>
      </header>
      <div className="card">
        <label>
          Crowd Density
          <input
            type="number"
            step="0.1"
            min="0"
            max="1"
            value={density}
            onChange={(e) => setDensity(e.target.value)}
          />
        </label>
        <button onClick={onProcess} disabled={status !== "idle"}>
          {status === "processing" ? "Scanning..." : "Run Detection"}
        </button>
        {result && (
          <div className="result">
            <p>Risk Level: {result.risk_level}</p>
            <p>Density: {result.crowd_density}</p>
            {result.alert && <p>Alert: {result.alert.message}</p>}
          </div>
        )}
      </div>
    </section>
  );
}
