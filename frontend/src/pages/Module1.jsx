import React, { useEffect, useState } from "react";
import { listVideos, uploadVideos, processModule1 } from "../api.js";

export default function Module1() {
  const [videos, setVideos] = useState([]);
  const [selectedVideo, setSelectedVideo] = useState("");
  const [capacity, setCapacity] = useState(40);
  const [result, setResult] = useState(null);
  const [status, setStatus] = useState("idle");
  const [error, setError] = useState("");

  useEffect(() => {
    listVideos().then((res) => {
      const list = res.videos || [];
      setVideos(list);
      if (!selectedVideo && list.length > 0) {
        setSelectedVideo(list[0]);
      }
    });
  }, []);

  const onUpload = async (event) => {
    if (!event.target.files?.length) return;
    setError("");
    setStatus("uploading");
    const res = await uploadVideos(event.target.files);
    setVideos((prev) => {
      const next = Array.from(new Set([...prev, ...res.saved]));
      if (!selectedVideo && next.length > 0) {
        setSelectedVideo(next[0]);
      }
      return next;
    });
    setStatus("idle");
  };

  const onProcess = async () => {
    setError("");
    setStatus("processing");
    try {
      const res = await processModule1({
        video_id: selectedVideo || null,
        occupancy_capacity: Number(capacity),
        sample_interval_sec: 5,
        sample_count: 10
      });
      if (res.detail) {
        setError(res.detail);
        setResult(null);
      } else {
        setResult(res);
      }
    } catch (err) {
      setError("Failed to process module 1.");
    }
    setStatus("idle");
  };

  return (
    <section className="page">
      <header className="page-header">
        <h1>Module 1 - Occupancy</h1>
        <p>Detect and count persons, then classify occupancy.</p>
      </header>
      <div className="card">
        <h3>Upload Classroom Videos</h3>
        <input type="file" multiple accept="video/*" onChange={onUpload} />
        <p className="hint">Add 3 sample videos now, we will connect cameras later.</p>
      </div>
      <div className="card">
        <h3>Available Videos</h3>
        <label>
          Select Video
          <select
            value={selectedVideo}
            onChange={(e) => setSelectedVideo(e.target.value)}
            disabled={videos.length === 0}
          >
            {videos.map((name) => (
              <option key={name} value={name}>
                {name}
              </option>
            ))}
            {videos.length === 0 && <option value="">No videos uploaded</option>}
          </select>
        </label>
        <ul>
          {videos.map((name) => (
            <li key={name}>{name}</li>
          ))}
          {videos.length === 0 && <li>No videos uploaded yet.</li>}
        </ul>
      </div>
      <div className="card">
        <h3>Run Occupancy Check</h3>
        <label>
          Capacity
          <input
            type="number"
            value={capacity}
            onChange={(e) => setCapacity(e.target.value)}
            min="1"
          />
        </label>
        <button onClick={onProcess} disabled={status !== "idle"}>
          {status === "processing" ? "Processing..." : "Analyze"}
        </button>
        {error && <p className="error">{error}</p>}
        {result && (
          <div className="result">
            <p>Count: {result.count}</p>
            <p>Status: {result.occupancy_status}</p>
            <p>Average Count: {result.average_count}</p>
            <p>Peak Count: {result.peak_count}</p>
            <div className="steps">
              {result.steps?.map((step) => (
                <span key={step} className="pill">
                  {step.replace(/_/g, " ")}
                </span>
              ))}
            </div>
            <div className="timeline">
              <div className="timeline-header">
                <span>Time (sec)</span>
                <span>Count</span>
                <span>Status</span>
              </div>
              {result.timeline?.map((entry) => (
                <div key={entry.time_sec} className="timeline-row">
                  <span>{entry.time_sec}</span>
                  <span>{entry.count}</span>
                  <span>{entry.status}</span>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </section>
  );
}
