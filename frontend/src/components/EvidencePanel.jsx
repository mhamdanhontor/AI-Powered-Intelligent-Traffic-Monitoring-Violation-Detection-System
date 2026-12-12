import { useEffect, useState } from "react";
import { FaFingerprint, FaDownload } from "react-icons/fa";
import api from "../api/api";

function EvidencePanel() {
  const [rows, setRows] = useState([]);
  const [error, setError] = useState("");

  const load = async () => {
    try {
      const { data } = await api.get("/evidence");
      setRows(data || []);
    } catch (err) {
      setError(err?.response?.data?.detail || "Evidence API unavailable");
    }
  };

  useEffect(() => {
    load();
  }, []);

  return (
    <div className="card border-0 mb-4">
      <div className="card-header d-flex justify-content-between align-items-center py-3">
        <div className="d-flex align-items-center gap-2">
          <FaFingerprint className="text-info" />
          <h6 className="mb-0 fw-bold">Tamper-Evident Evidence Packages</h6>
        </div>
        <button className="btn btn-sm btn-outline-info" onClick={load}>Refresh</button>
      </div>
      <div className="card-body p-0">
        {error && <div className="alert alert-warning m-3 py-2 small">{error}</div>}
        <div className="table-responsive">
          <table className="table table-dark table-hover mb-0 align-middle">
            <thead>
              <tr className="small text-secondary">
                <th>Evidence ID</th>
                <th>Type</th>
                <th>Plate</th>
                <th>Track</th>
                <th>SHA-256</th>
                <th>Time</th>
              </tr>
            </thead>
            <tbody>
              {rows.length === 0 ? (
                <tr>
                  <td colSpan={6} className="text-center text-muted py-4 small">
                    No evidence packages yet. Process a video to generate hashed snapshots.
                  </td>
                </tr>
              ) : (
                rows.map((r) => (
                  <tr key={r.evidence_id}>
                    <td className="font-monospace text-info small">{r.evidence_id}</td>
                    <td className="text-uppercase small">{r.violation_type}</td>
                    <td className="font-monospace">{r.plate_number || "—"}</td>
                    <td>{r.track_id}</td>
                    <td className="font-monospace small text-secondary" title={r.content_hash}>
                      {(r.content_hash || "").slice(0, 16)}…
                    </td>
                    <td className="small">{r.timestamp}</td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
        <div className="p-3 small text-muted d-flex align-items-center gap-2">
          <FaDownload /> PDF challans: <code>/api/challans/{"{challan_no}"}/pdf</code> · Verify: <code>/api/challans/verify/{"{challan_no}"}</code>
        </div>
      </div>
    </div>
  );
}

export default EvidencePanel;
