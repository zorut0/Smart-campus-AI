import React, { useEffect, useState } from "react";
import { getDashboard } from "../api.js";

export default function Dashboard() {
  const [data, setData] = useState(null);

  useEffect(() => {
    let mounted = true;
    getDashboard().then((res) => {
      if (mounted) setData(res);
    });
    return () => {
      mounted = false;
    };
  }, []);

  return (
    <section className="page">
      <header className="page-header">
        <h1>Campus Pulse</h1>
        <p>Real-time overview of the five core modules.</p>
      </header>
      {!data && <div className="card">Loading data...</div>}
      {data && (
        <div className="grid">
          <div className="card">
            <h3>Occupancy</h3>
            <p className="big">{data.module1.last_count}</p>
            <span className={`pill ${data.module1.occupancy_status}`}>
              {data.module1.occupancy_status}
            </span>
          </div>
          <div className="card">
            <h3>Engagement</h3>
            <p className="big">{data.module2.engagement_score}%</p>
            <p>Happy: {data.module2.last_emotions.happy || 0}</p>
          </div>
          <div className="card">
            <h3>Risk Level</h3>
            <p className="big">{data.module3.risk_level}</p>
            <p>Alerts: {data.alerts.length}</p>
          </div>
          <div className="card">
            <h3>Resource Advice</h3>
            <p>{data.module4.decision}</p>
            <p className="big">{data.module4.efficiency_score}</p>
          </div>
          <div className="card">
            <h3>AI Assistant</h3>
            <p>{data.module5.last_response || "Ask a question"}</p>
          </div>
        </div>
      )}
    </section>
  );
}
