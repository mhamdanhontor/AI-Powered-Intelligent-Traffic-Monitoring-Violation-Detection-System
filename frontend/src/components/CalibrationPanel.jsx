import { useEffect, useState } from "react";
import { FaDraftingCompass, FaCheckCircle } from "react-icons/fa";
import api from "../api/api";

const DEFAULT_IMAGE = [
  [200, 400],
  [1080, 400],
  [1180, 680],
  [120, 680],
];
const DEFAULT_WORLD = [
  [0, 0],
  [12, 0],
  [12, 8],
  [0, 8],
];

function CalibrationPanel() {
  const [status, setStatus] = useState(null);
  const [imagePoints, setImagePoints] = useState(JSON.stringify(DEFAULT_IMAGE));
  const [worldPoints, setWorldPoints] = useState(JSON.stringify(DEFAULT_WORLD));
  const [message, setMessage] = useState("");
  const [saving, setSaving] = useState(false);

  const refresh = async () => {
    try {
      const { data } = await api.get("/calibration");
      setStatus(data);
    } catch (err) {
      setMessage(err?.response?.data?.detail || "Unable to load calibration");
    }
  };

  useEffect(() => {
    refresh();
  }, []);

  const save = async () => {
    setSaving(true);
    setMessage("");
    try {
      const payload = {
        image_points: JSON.parse(imagePoints),
        world_points: JSON.parse(worldPoints),
      };
      const { data } = await api.post("/calibration", payload);
      setStatus(data);
      setMessage("Homography calibration saved. Speed estimator will use meter-accurate mapping.");
    } catch (err) {
      setMessage(err?.response?.data?.detail || "Calibration failed");
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="card border-0 mb-4">
      <div className="card-header d-flex align-items-center gap-2 py-3">
        <FaDraftingCompass className="text-info" />
        <h6 className="mb-0 fw-bold">Homography Camera Calibration</h6>
        {status?.is_calibrated && (
          <span className="badge bg-success ms-auto d-flex align-items-center gap-1">
            <FaCheckCircle /> Calibrated
          </span>
        )}
      </div>
      <div className="card-body">
        <p className="text-muted small">
          Map 4 road-plane image points (pixels) to real-world meters. This upgrades speed estimation from
          uncalibrated line distance to perspective-correct geometry.
        </p>
        <div className="row g-3">
          <div className="col-md-6">
            <label className="form-label small text-secondary">Image points [[x,y] × 4]</label>
            <textarea
              className="form-control bg-dark text-white border-secondary font-monospace"
              rows={5}
              value={imagePoints}
              onChange={(e) => setImagePoints(e.target.value)}
            />
          </div>
          <div className="col-md-6">
            <label className="form-label small text-secondary">World points [[X,Y meters] × 4]</label>
            <textarea
              className="form-control bg-dark text-white border-secondary font-monospace"
              rows={5}
              value={worldPoints}
              onChange={(e) => setWorldPoints(e.target.value)}
            />
          </div>
        </div>
        <div className="d-flex gap-2 mt-3">
          <button className="btn btn-info text-dark fw-bold" onClick={save} disabled={saving}>
            {saving ? "Computing…" : "Save Homography"}
          </button>
          <button className="btn btn-outline-secondary" onClick={refresh}>
            Refresh Status
          </button>
        </div>
        {message && <div className="alert alert-info mt-3 mb-0 py-2 small">{message}</div>}
        {status && (
          <div className="mt-3 small text-secondary font-monospace">
            ppm={status.pixels_per_meter} · gate={status.distance_meters}m · calibrated=
            {String(status.is_calibrated)}
          </div>
        )}
      </div>
    </div>
  );
}

export default CalibrationPanel;
