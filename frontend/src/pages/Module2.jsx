import React, { useState } from "react";
import { processModule2 } from "../api.js";

export default function Module2() {
  const [result, setResult] = useState(null);
  const [status, setStatus] = useState("idle");

  const onProcess = async () => {
    setStatus("processing");
    const res = await processModule2({});
    setResult(res);
    setStatus("idle");
  };

  return (
    <section className="page">
      <header className="page-header">
        <h1>Module 2 - Emotion Detection</h1>
        <p>Analyze engagement from facial expressions.</p>
      </header>
      <div className="card">
        <button onClick={onProcess} disabled={status !== "idle"}>
          {status === "processing" ? "Analyzing..." : "Analyze Emotions"}
        </button>
        {result && (
          <div className="result">
            <p>Engagement: {result.engagement_score}%</p>
            <div className="bar-row">
              {Object.entries(result.emotions).map(([key, value]) => (
                <div key={key} className="bar">
                  <span>{key}</span>
                  <strong>{value}</strong>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </section>
  );
}
