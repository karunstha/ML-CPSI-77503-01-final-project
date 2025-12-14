import React, { useRef, useState, useEffect } from "react";
import "./App.css";

function App() {
  const videoRef = useRef(null);
  const canvasRef = useRef(null);
  const [videoURL, setVideoURL] = useState(null);
  const videoURLRef = useRef(null);
  const [playing, setPlaying] = useState(false);

  const intervalRef = useRef(null);
  const [responses, setResponses] = useState([]);
  const [apiUrl, setApiUrl] = useState("http://127.0.0.1:8000/caption");
  const [sending, setSending] = useState(false);

  useEffect(() => {
    return () => {
      if (videoURLRef.current) URL.revokeObjectURL(videoURLRef.current);
      if (intervalRef.current) clearInterval(intervalRef.current);
    };
  }, []);

  const handleFile = (e) => {
    const file = e.target.files && e.target.files[0];
    if (!file) return;
    if (!file.type.startsWith("video/")) {
      alert("Please upload a video file");
      return;
    }
    if (videoURLRef.current) URL.revokeObjectURL(videoURLRef.current);
    const url = URL.createObjectURL(file);
    setVideoURL(url);
    videoURLRef.current = url;
    setResponses([]);
    setPlaying(false);
    if (intervalRef.current) {
      clearInterval(intervalRef.current);
      intervalRef.current = null;
    }
  };

  const startCapture = () => {
    const video = videoRef.current;
    const canvas = canvasRef.current;
    if (!video || !canvas) return;

    video.play().catch((err) => {
      console.warn("play() failed:", err);
    });
    setPlaying(true);

    const sendFrame = async () => {
      if (video.paused || video.ended) return;
      const ctx = canvas.getContext("2d");

      const targetWidth = 256;
      const vW = video.videoWidth || 256;
      const vH = video.videoHeight || 256;
      const scale = vW ? targetWidth / vW : 1;
      const targetHeight = Math.max(1, Math.round(vH * scale));

      canvas.width = targetWidth;
      canvas.height = targetHeight;

      try {
        ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
      } catch (err) {
        console.warn("drawImage failed", err);
        return;
      }

      setSending(true);
      canvas.toBlob(async (blob) => {
        if (!blob) {
          setSending(false);
          return;
        }

        try {
          const form = new FormData();
          form.append("file", blob, "frame.png");
          form.append("video_id", videoURL);
          form.append("timestamp", Date.now());
          form.append("videoTime", video.currentTime);

          const res = await fetch(apiUrl, {
            method: "POST",
            body: form,
          });
          const json = await (res.ok ? res.json() : res.text());
          if (res.ok && json["caption"] === "nil") {
          } else {
            setResponses((prev) => [
              {
                id: Date.now() + Math.random(),
                time: new Date().toISOString(),
                status: res.status,
                body: json,
              },
              ...prev,
            ]);
          }
        } catch (err) {
          setResponses((prev) => [
            {
              id: Date.now() + Math.random(),
              time: new Date().toISOString(),
              status: "error",
              body: String(err),
            },
            ...prev,
          ]);
        } finally {
          setSending(false);
        }
      }, "image/png");
    };

    sendFrame();
    const id = setInterval(sendFrame, 5000);
    intervalRef.current = id;
  };

  const stopCapture = () => {
    const video = videoRef.current;
    if (video) video.pause();
    setPlaying(false);
    if (intervalRef.current) {
      clearInterval(intervalRef.current);
      intervalRef.current = null;
    }
  };

  return (
    <div className="App">
      <main className="container">
        <h1>VideoContext</h1>

        <section className="uploader">
          <label className="file-label">
            Upload video
            <input type="file" accept="video/*" onChange={handleFile} />
          </label>

          <label className="api-label">
            API URL
            <input
              value={apiUrl}
              onChange={(e) => setApiUrl(e.target.value)}
              placeholder="https://your-api.example/process"
            />
          </label>

          <div className="controls">
            <button onClick={startCapture} disabled={!videoURL || playing}>
              Start (capture every 1s)
            </button>
            <button onClick={stopCapture} disabled={!playing}>
              Stop
            </button>
            {sending && <span className="sending">Sending...</span>}
          </div>
        </section>

        <section className="player">
          {videoURL ? (
            <>
              <video
                ref={videoRef}
                src={videoURL}
                controls
                crossOrigin="anonymous"
              />
              <canvas ref={canvasRef} style={{ display: "none" }} />
            </>
          ) : (
            <div className="placeholder">No video loaded</div>
          )}
        </section>

        <section className="responses">
          <h2>Responses</h2>
          {responses.length === 0 ? (
            <div className="empty">No responses yet</div>
          ) : (
            <ul>
              {responses.map((r) => (
                <li key={r.id} className="response-item">
                  <div className="meta">
                    <strong>{r.time}</strong> — status: {r.status}
                  </div>
                  <pre className="body">
                    {typeof r.body === "string"
                      ? r.body
                      : JSON.stringify(r.body, null, 2)}
                  </pre>
                </li>
              ))}
            </ul>
          )}
        </section>
      </main>
    </div>
  );
}

export default App;
