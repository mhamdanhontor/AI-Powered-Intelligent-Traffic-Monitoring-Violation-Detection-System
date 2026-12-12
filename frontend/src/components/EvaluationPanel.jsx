import { useState } from "react";
import { FaFlask, FaPlay } from "react-icons/fa";
import api from "../api/api";

function MetricCard({ title, value, sub }) {
  return (
    <div className="col-md-3 col-sm-6">
      <div className="p-3 rounded-3 h-100" style={{ background: "rgba(255,255,255,0.03)", border: "1px solid rgba(255,255,255,0.08)" }}>
        <div className="text-secondary small">{title}</div>
        <div className="fs-4 fw-bold text-info font-monospace">{value}</div>
        {sub && <div className="small text-muted">{sub}</div>}
      </div>
    </div>
  );
}

function EvaluationPanel() {
  const [report, setReport] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const runDemo = async () => {
    setLoading(true);
    setError("");
    try {
      const { data } = await api.get("/evaluation/demo");
      setReport(data);
    } catch (err) {
      setError(err?.response?.data?.detail || "Evaluation failed — login required");
    } finally {
      setLoading(false);
    }
  };

  const runLabeled = async () => {
    setLoading(true);
    setError("");
    try {
      const { data } = await api.get("/evaluation/labeled-clips", {
        params: { refresh: false },
      });
      setReport({
        detections: data.detections,
        ocr: data.ocr,
        speed: data.speed,
        latency: data.latency,
        note: data.note || "Local labeled-clip evaluation suite",
        clip_results: data.clip_results,
      });
    } catch (err) {
      setError(err?.response?.data?.detail || "Labeled-clip evaluation unavailable");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="card border-0 mb-4">
      <div className="card-header d-flex justify-content-between align-items-center py-3">
        <div className="d-flex align-items-center gap-2">
          <FaFlask className="text-warning" />
          <h6 className="mb-0 fw-bold">Formal Evaluation & Benchmark Suite</h6>
        </div>
        <div className="d-flex gap-2">
          <button className="btn btn-sm btn-outline-warning" onClick={runDemo} disabled={loading}>
            Synthetic Demo
          </button>
          <button className="btn btn-sm btn-warning text-dark fw-bold" onClick={runLabeled} disabled={loading}>
            <FaPlay className="me-1" /> {loading ? "Running…" : "Labeled Local Clips"}
          </button>
        </div>
      </div>
      <div className="card-body">
        <p className="text-muted small mb-3">
          Precision / recall / F1, OCR word &amp; char accuracy, speed MAE, and latency FPS — from
          <code className="mx-1">research/datasets/eval_clips</code>
          (and optional synthetic demo).
        </p>
        {error && <div className="alert alert-danger py-2 small">{error}</div>}
        {report && (
          <>
            <div className="row g-3 mb-3">
              <MetricCard title="Detection F1" value={report.detections?.f1} sub={`P=${report.detections?.precision} R=${report.detections?.recall}`} />
              <MetricCard title="OCR Word Acc" value={report.ocr?.word_accuracy} sub={`Char=${report.ocr?.char_accuracy}`} />
              <MetricCard title="Speed MAE" value={`${report.speed?.mae_kmh ?? "—"} km/h`} sub={`RMSE=${report.speed?.rmse_kmh ?? "—"}`} />
              <MetricCard title="Pipeline FPS" value={report.latency?.fps} sub={`${report.latency?.ms_per_frame} ms/frame`} />
            </div>
            <div className="small text-secondary mb-3">{report.note}</div>
            {Array.isArray(report.clip_results) && report.clip_results.length > 0 && (
              <div className="table-responsive">
                <table className="table table-dark table-sm mb-0">
                  <thead>
                    <tr className="small text-secondary">
                      <th>Clip</th>
                      <th>True</th>
                      <th>Pred</th>
                      <th>Match</th>
                    </tr>
                  </thead>
                  <tbody>
                    {report.clip_results.map((c) => (
                      <tr key={c.clip_id}>
                        <td className="font-monospace small">{c.clip_id}</td>
                        <td>{c.y_true}</td>
                        <td>{c.y_pred}</td>
                        <td className={c.correct ? "text-success" : "text-danger"}>
                          {c.correct ? "✓" : "✗"}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </>
        )}
      </div>
    </div>
  );
}

export default EvaluationPanel;
