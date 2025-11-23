import React, { useState, useEffect } from "react";
import client from "../api/client";

export default function ClinicianDashboard() {
  const [images, setImages] = useState([]);
  const [comment, setComment] = useState("");

  const fetchAll = async () => {
    try {
      const res = await client.get("/clinician/all");
      setImages(res.data);
    } catch (err) {
      alert("Clinician access required or error.");
    }
  };

  useEffect(() => { fetchAll(); }, []);

  const addComment = async (id) => {
    if (!comment) return;
    try {
      await client.post(`/clinician/comment/${id}`, null, { params: { comment }});
      setComment("");
      fetchAll();
    } catch (err) {
      alert("Error adding comment");
    }
  };

  return (
    <div>
      <h3>Clinician Dashboard</h3>
      <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, 260px)", gap: 12 }}>
        {images.map(img => (
          <div key={img.id} style={{ border: "1px solid #ddd", padding: 12, borderRadius: 8 }}>
            <img src={(process.env.REACT_APP_API_URL || "http://127.0.0.1:8000") + img.url} alt="scan" style={{ width: "220px", borderRadius: 6 }} />
            <p><strong>Owner ID:</strong> {img.owner_id}</p>
            <p><strong>Prediction:</strong> {img.prediction}</p>
            <p><strong>Summary:</strong> {img.summary}</p>
            <textarea placeholder="Add note..." rows="3" value={comment} onChange={e => setComment(e.target.value)} style={{ width: "100%" }} />
            <button onClick={() => addComment(img.id)}>Add Clinician Note</button>
          </div>
        ))}
      </div>
    </div>
  );
}
