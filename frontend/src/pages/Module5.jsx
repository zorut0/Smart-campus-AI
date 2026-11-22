import React, { useState } from "react";
import { askAssistant } from "../api.js";

export default function Module5() {
  const [message, setMessage] = useState("");
  const [chat, setChat] = useState([]);
  const [status, setStatus] = useState("idle");

  const onSend = async () => {
    if (!message.trim()) return;
    const entry = { from: "user", text: message };
    setChat((prev) => [...prev, entry]);
    setStatus("processing");
    const res = await askAssistant(message);
    setChat((prev) => [...prev, { from: "assistant", text: res.response }]);
    setMessage("");
    setStatus("idle");
  };

  return (
    <section className="page">
      <header className="page-header">
        <h1>Module 5 - AI Assistant</h1>
        <p>Ask questions and view dashboard insights.</p>
      </header>
      <div className="card">
        <div className="chat">
          {chat.map((msg, idx) => (
            <div key={idx} className={`chat-line ${msg.from}`}>
              <span>{msg.text}</span>
            </div>
          ))}
          {chat.length === 0 && <p className="hint">Ask about alerts or occupancy.</p>}
        </div>
        <div className="chat-input">
          <input
            value={message}
            onChange={(e) => setMessage(e.target.value)}
            placeholder="Ask the assistant"
          />
          <button onClick={onSend} disabled={status !== "idle"}>
            {status === "processing" ? "Thinking..." : "Send"}
          </button>
        </div>
      </div>
    </section>
  );
}
