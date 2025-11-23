import React, { useState, useEffect } from "react";
import client from "../api/client";

export default function Dashboard() {
  const [file, setFile] = useState(null);
  const [images, setImages] = useState([]);

  const fetchImages = async () => {
    try {
      const res = await client.get("/images/");
      setImages(res.data);
    } catch (err) {
      console.error(err);
    }
  };

  useEffect(() => {
    fetchImages();
  }, []);

  const upload = async (e) => {
    e.preventDefault();
    if (!file) return;
    const fd = new FormData();
    fd.append("file", file);
    await client.post("/images/upload", fd, { headers: {"Content-Type": "multipart/form-data"} });
    setFile(null);
    fetchImages();
  };

  return (
    <div>
      <h3>Your Scans</h3>
      <form onSubmit={upload}>
        <input type="file" onChange={e => setFile(e.target.files[0])} /><br/>
        <button type="submit">Upload</button>
      </form>

      <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, 260px)", gap: 12, marginTop: 20 }}>
        {images.map(img => (
          <div key={img.id} style={{ border: "1px solid #ddd", padding: 12, borderRadius: 8 }}>
            <img src={(process.env.REACT_APP_API_URL ? process.env.REACT_APP_API_URL : "http://127.0.0.1:8000") + img.url} alt="scan" style={{ width: "220px", borderRadius: 6 }} />
            <p><strong>Prediction:</strong> {img.prediction || "Pending"}</p>
            <p><strong>Confidence:</strong> {img.confidence ? img.confidence.toFixed(1) + "%" : "N/A"}</p>
            <p><strong>Summary:</strong> {img.summary}</p>
            <a href={(process.env.REACT_APP_API_URL || "http://127.0.0.1:8000") + `/reports/${img.id}/pdf`} target="_blank" rel="noreferrer">
              <button>Download PDF</button>
            </a>
          </div>
        ))}
      </div>
    </div>
  );
}
