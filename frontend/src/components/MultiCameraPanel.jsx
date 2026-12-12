import { useEffect, useState } from "react";
import { FaVideo, FaPlus, FaStop } from "react-icons/fa";
import api from "../api/api";

function MultiCameraPanel() {
  const [cameras, setCameras] = useState([]);
  const [cameraId, setCameraId] = useState("CAM-01");
  const [name, setName] = useState("Intersection North");
  const [source, setSource] = useState("0");
  const [location, setLocation] = useState("Main Boulevard");
  const [message, setMessage] = useState("");

  const refresh = async () => {
    try {
      const { data } = await api.get("/cameras");
      setCameras(data || []);
    } catch (err) {
      setMessage(err?.response?.data?.detail || "Camera list unavailable");
    }
  };

  useEffect(() => {
    refresh();
    const t = setInterval(refresh, 4000);
    return () => clearInterval(t);
  }, []);

  const register = async () => {
    setMessage("");
    try {
      await api.post("/cameras/register", {
        camera_id: cameraId,
        name,
        source,
        location,
      });
      setMessage(`Camera ${cameraId} started`);
      refresh();
    } catch (err) {
      setMessage(err?.response?.data?.detail || "Failed to start camera");
    }
  };

  const stop = async (id) => {
    await api.post(`/cameras/${id}/stop`);
    refresh();
  };

  return (
    <div className="card border-0 mb-4">
      <div className="card-header d-flex align-items-center gap-2 py-3">
        <FaVideo className="text-danger" />
        <h6 className="mb-0 fw-bold">Multi-Camera Command Center</h6>
      </div>
      <div className="card-body">
        <div className="row g-2 mb-3">
          <div className="col-md-2">
            <input className="form-control bg-dark text-white border-secondary" value={cameraId} onChange={(e) => setCameraId(e.target.value)} placeholder="CAM-01" />
          </div>
          <div className="col-md-3">
            <input className="form-control bg-dark text-white border-secondary" value={name} onChange={(e) => setName(e.target.value)} placeholder="Name" />
          </div>
          <div className="col-md-3">
            <input className="form-control bg-dark text-white border-secondary" value={source} onChange={(e) => setSource(e.target.value)} placeholder="0 / RTSP / IP URL" />
          </div>
          <div className="col-md-2">
            <input className="form-control bg-dark text-white border-secondary" value={location} onChange={(e) => setLocation(e.target.value)} placeholder="Location" />
          </div>
          <div className="col-md-2">
            <button className="btn btn-danger w-100" onClick={register}>
              <FaPlus className="me-1" /> Add
            </button>
          </div>
        </div>
        {message && <div className="alert alert-info py-2 small">{message}</div>}

        <div className="row g-3">
          {cameras.length === 0 && (
            <div className="col-12 text-muted small">No active cameras. Register webcam (0) or an RTSP/IP URL.</div>
          )}
          {cameras.map((cam) => (
            <div className="col-lg-6" key={cam.camera_id}>
              <div className="p-3 rounded-3" style={{ border: "1px solid rgba(255,255,255,0.08)", background: "rgba(0,0,0,0.25)" }}>
                <div className="d-flex justify-content-between align-items-center mb-2">
                  <div>
                    <strong className="text-white">{cam.name}</strong>
                    <div className="small text-muted font-monospace">{cam.camera_id} · {cam.source}</div>
                  </div>
                  <button className="btn btn-sm btn-outline-secondary" onClick={() => stop(cam.camera_id)}>
                    <FaStop />
                  </button>
                </div>
                <img
                  src={cam.stream_url}
                  alt={cam.name}
                  className="w-100 rounded-3"
                  style={{ maxHeight: 280, objectFit: "cover", background: "#000" }}
                />
                <div className="d-flex gap-3 mt-2 small text-secondary">
                  <span>Vehicles: {cam.active_vehicles}</span>
                  <span>Violations: {cam.total_violations}</span>
                  <span className={cam.is_running ? "text-success" : "text-danger"}>
                    {cam.is_running ? "LIVE" : "DOWN"}
                  </span>
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

export default MultiCameraPanel;
