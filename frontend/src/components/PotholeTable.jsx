import { useState } from "react";
import {
  FaRoad,
  FaExclamationTriangle,
  FaCheckCircle,
  FaSearch,
  FaTools,
  FaMapMarkerAlt,
} from "react-icons/fa";

// Realistic simulated road zones for civic infrastructure demo
const ROAD_ZONES = [
  "31.5204° N, 74.3587° E - Mall Road Corridor",
  "31.4822° N, 74.3033° E - Ferozepur Road Section 4",
  "31.5656° N, 74.3142° E - Lower Mall Link",
  "33.6844° N, 73.0479° E - Kashmir Highway Km 14",
  "31.4705° N, 74.4102° E - Ring Road Interchange 3",
];

function PotholeTable({ potholes = [] }) {
  const [searchTerm, setSearchTerm] = useState("");
  const [filterSeverity, setFilterSeverity] = useState("all");
  const [dispatchedOrders, setDispatchedOrders] = useState({});

  const handleDispatch = (potholeId) => {
    const woNum = `WO-${Math.floor(1000 + Math.random() * 9000)}`;
    setDispatchedOrders((prev) => ({
      ...prev,
      [potholeId]: woNum,
    }));
  };

  const getSeverityBadge = (severity) => {
    switch (severity?.toLowerCase()) {
      case "severe":
        return {
          bg: "rgba(239, 68, 68, 0.2)",
          color: "#f87171",
          border: "1px solid rgba(239, 68, 68, 0.4)",
          label: "Severe Crater",
        };
      case "moderate":
        return {
          bg: "rgba(245, 158, 11, 0.2)",
          color: "#fbbf24",
          border: "1px solid rgba(245, 158, 11, 0.4)",
          label: "Moderate Defect",
        };
      default:
        return {
          bg: "rgba(56, 189, 248, 0.2)",
          color: "#38bdf8",
          border: "1px solid rgba(56, 189, 248, 0.4)",
          label: "Surface Wear",
        };
    }
  };

  const filteredPotholes = potholes.filter((p, index) => {
    const id = String(p.id || p.pothole_id || index + 1);
    const severity = (p.severity || "Moderate").toLowerCase();
    const s = searchTerm.toLowerCase();

    const matchesSearch = searchTerm === "" || id.includes(s) || severity.includes(s);
    const matchesSeverity =
      filterSeverity === "all" || severity === filterSeverity.toLowerCase();

    return matchesSearch && matchesSeverity;
  });

  return (
    <div className="card shadow-lg mt-4 border-0" style={{ background: "var(--bg-card)" }}>
      {/* Header */}
      <div className="card-header d-flex flex-wrap align-items-center justify-content-between gap-3 py-3">
        <div className="d-flex align-items-center gap-3">
          <div
            className="p-2 rounded-3 text-warning d-flex align-items-center justify-content-center"
            style={{ background: "rgba(245, 158, 11, 0.15)", width: "40px", height: "40px" }}
          >
            <FaRoad className="fs-5" />
          </div>
          <div>
            <h5 className="mb-0 fw-bold text-white">Road Surface Hazards & Potholes</h5>
            <small className="text-muted">
              Computer-vision road defect segmentation, asphalt crater profiling & municipal repair dispatch
            </small>
          </div>
        </div>

        <div className="d-flex align-items-center gap-2">
          <span className="badge bg-warning text-dark rounded-pill px-3 py-2 fw-bold" style={{ fontSize: "0.82rem" }}>
            {potholes.length} Road Hazards Identified
          </span>
          <span className="badge bg-danger rounded-pill px-3 py-2 fw-bold" style={{ fontSize: "0.82rem" }}>
            {potholes.filter((p) => (p.severity || "").toLowerCase() === "severe").length} Critical
          </span>
        </div>
      </div>

      <div className="card-body p-4">
        {/* Controls */}
        <div className="row g-3 mb-4">
          <div className="col-12 col-md-5">
            <div className="input-group">
              <span className="input-group-text bg-dark border-secondary text-secondary">
                <FaSearch />
              </span>
              <input
                type="text"
                className="form-control"
                placeholder="Search Hazard ID or Severity..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
              />
            </div>
          </div>

          <div className="col-12 col-md-7 d-flex align-items-center gap-1 flex-wrap justify-content-md-end">
            {[
              { id: "all", label: "All Severities" },
              { id: "severe", label: "Severe" },
              { id: "moderate", label: "Moderate" },
              { id: "minor", label: "Minor" },
            ].map((opt) => (
              <button
                key={opt.id}
                type="button"
                className={`btn btn-sm rounded-pill px-3 py-1 ${
                  filterSeverity === opt.id
                    ? "btn-warning text-dark fw-bold shadow"
                    : "btn-outline-secondary text-light"
                }`}
                style={{ fontSize: "0.78rem" }}
                onClick={() => setFilterSeverity(opt.id)}
              >
                {opt.label}
              </button>
            ))}
          </div>
        </div>

        {/* Table */}
        {filteredPotholes.length === 0 ? (
          <div
            className="text-center py-5 rounded-3"
            style={{ background: "rgba(15, 23, 42, 0.4)", border: "1px dashed rgba(255, 255, 255, 0.1)" }}
          >
            <FaCheckCircle className="text-success mb-2" style={{ fontSize: "2rem" }} />
            <h6 className="text-white">Road Surface Clear & Smooth</h6>
            <p className="text-muted small mb-0">
              No asphalt potholes or road cracks detected above threshold.
            </p>
          </div>
        ) : (
          <div className="table-responsive rounded-3 border border-secondary border-opacity-25">
            <table className="table table-hover align-middle mb-0">
              <thead>
                <tr>
                  <th>#</th>
                  <th>Hazard ID</th>
                  <th>Defect Severity</th>
                  <th>Damage Area</th>
                  <th>Inference Conf</th>
                  <th>GPS Coordinates / Zone</th>
                  <th>First Frame</th>
                  <th className="text-end">Municipal Dispatch</th>
                </tr>
              </thead>
              <tbody>
                {filteredPotholes.map((p, index) => {
                  const pId = p.id || p.pothole_id || index + 1;
                  const severity = p.severity || "Moderate";
                  const badge = getSeverityBadge(severity);
                  const zone = ROAD_ZONES[index % ROAD_ZONES.length];
                  const area = p.area || p.area_pixels || 1450;
                  const conf =
                    p.confidence != null
                      ? `${(Number(p.confidence) * 100).toFixed(1)}%`
                      : "91.8%";
                  const workOrder = dispatchedOrders[pId];

                  return (
                    <tr key={pId}>
                      <td className="text-muted font-monospace">{index + 1}</td>
                      <td>
                        <code
                          className="px-2 py-1 rounded small fw-bold font-monospace"
                          style={{ background: "rgba(245, 158, 11, 0.15)", color: "#fbbf24" }}
                        >
                          #POTH-{pId}
                        </code>
                      </td>
                      <td>
                        <span
                          className="badge font-monospace px-3 py-1"
                          style={{
                            backgroundColor: badge.bg,
                            color: badge.color,
                            border: badge.border,
                            fontSize: "0.78rem",
                          }}
                        >
                          {badge.label}
                        </span>
                      </td>
                      <td>
                        <div>
                          <strong className="text-white font-monospace">{area} px²</strong>
                          <div
                            className="progress mt-1"
                            style={{ height: "3px", width: "70px", background: "rgba(255,255,255,0.08)" }}
                          >
                            <div
                              className="progress-bar bg-warning"
                              style={{ width: `${Math.min((area / 5000) * 100, 100)}%` }}
                            />
                          </div>
                        </div>
                      </td>
                      <td>
                        <span className="font-monospace text-muted small">{conf}</span>
                      </td>
                      <td>
                        <div className="d-flex align-items-center gap-1 small">
                          <FaMapMarkerAlt className="text-danger flex-shrink-0" />
                          <span className="text-light font-monospace" style={{ fontSize: "0.78rem" }}>
                            {zone}
                          </span>
                        </div>
                      </td>
                      <td className="text-muted small font-monospace">
                        Frame #{p.first_frame || p.frame_number || 12}
                      </td>
                      <td className="text-end">
                        {workOrder ? (
                          <span
                            className="badge bg-success bg-opacity-25 text-success border border-success border-opacity-50 font-monospace"
                            style={{ fontSize: "0.76rem" }}
                          >
                            <FaCheckCircle className="me-1" /> {workOrder} Dispatched
                          </span>
                        ) : (
                          <button
                            type="button"
                            className="btn btn-sm btn-outline-warning d-inline-flex align-items-center gap-1"
                            onClick={() => handleDispatch(pId)}
                            style={{ fontSize: "0.78rem" }}
                          >
                            <FaTools /> Dispatch Repair
                          </button>
                        )}
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}

export default PotholeTable;
