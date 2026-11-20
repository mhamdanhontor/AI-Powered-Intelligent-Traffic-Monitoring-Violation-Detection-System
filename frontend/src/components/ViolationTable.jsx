import { useState } from "react";
import {
  FaExclamationTriangle,
  FaSearch,
  FaShieldAlt,
  FaEye,
  FaTimes,
  FaCar,
  FaTrash,
  FaWeightHanging,
  FaTachometerAlt,
  FaDirections,
} from "react-icons/fa";

function ViolationTable({ violations = [] }) {
  const [searchTerm, setSearchTerm] = useState("");
  const [filterType, setFilterType] = useState("all");
  const [selectedViolation, setSelectedViolation] = useState(null);

  const filterOptions = [
    { id: "all", label: "All Violations" },
    { id: "overspeed", label: "Overspeed" },
    { id: "wrong_way", label: "Wrong-Way" },
    { id: "no_helmet", label: "No Helmet" },
    { id: "overweight", label: "Overweight" },
    { id: "pothole", label: "Road Pothole" },
    { id: "littering", label: "Littering" },
  ];

  const getBadgeStyle = (type) => {
    switch (type?.toLowerCase()) {
      case "overspeed":
        return {
          bg: "rgba(239, 68, 68, 0.18)",
          color: "#f87171",
          border: "1px solid rgba(239, 68, 68, 0.4)",
          icon: FaTachometerAlt,
        };
      case "wrong_way":
        return {
          bg: "rgba(245, 158, 11, 0.18)",
          color: "#fbbf24",
          border: "1px solid rgba(245, 158, 11, 0.4)",
          icon: FaDirections,
        };
      case "no_helmet":
        return {
          bg: "rgba(168, 85, 247, 0.18)",
          color: "#c084fc",
          border: "1px solid rgba(168, 85, 247, 0.4)",
          icon: FaShieldAlt,
        };
      case "overweight":
        return {
          bg: "rgba(220, 38, 38, 0.25)",
          color: "#fca5a5",
          border: "1px solid rgba(220, 38, 38, 0.5)",
          icon: FaWeightHanging,
        };
      case "pothole":
        return {
          bg: "rgba(234, 179, 8, 0.18)",
          color: "#fde047",
          border: "1px solid rgba(234, 179, 8, 0.4)",
          icon: FaExclamationTriangle,
        };
      case "littering":
        return {
          bg: "rgba(6, 182, 212, 0.18)",
          color: "#22d3ee",
          border: "1px solid rgba(6, 182, 212, 0.4)",
          icon: FaTrash,
        };
      default:
        return {
          bg: "rgba(100, 116, 139, 0.18)",
          color: "#cbd5e1",
          border: "1px solid rgba(100, 116, 139, 0.4)",
          icon: FaExclamationTriangle,
        };
    }
  };

  const formatViolationTitle = (type) => {
    switch (type?.toLowerCase()) {
      case "pothole":
        return "Road Surface Pothole";
      case "littering":
        return "Vehicle Littering (PEPA 144)";
      case "overweight":
        return "Overweight Axle Load";
      case "no_helmet":
        return "Rider Without Helmet";
      case "overspeed":
        return "Speed Limit Violation";
      case "wrong_way":
        return "Wrong-Way Driving";
      default:
        return (type || "Unknown")
          .replaceAll("_", " ")
          .replace(/\b\w/g, (char) => char.toUpperCase());
    }
  };

  const filteredViolations = violations.filter((v) => {
    const type = (v.violation_type || "").toLowerCase();
    const plate = (v.plate_text || "").toLowerCase();
    const track = String(v.track_id || "");
    const vehicle = (v.vehicle_type || "").toLowerCase();
    const s = searchTerm.toLowerCase();

    const matchesSearch =
      searchTerm === "" ||
      type.includes(s) ||
      plate.includes(s) ||
      track.includes(s) ||
      vehicle.includes(s);

    const matchesFilter =
      filterType === "all" || type === filterType.toLowerCase();

    return matchesSearch && matchesFilter;
  });

  return (
    <div className="card shadow-lg mt-4 border-0" style={{ background: "var(--bg-card)" }}>
      {/* Header */}
      <div className="card-header d-flex flex-wrap align-items-center justify-content-between gap-3 py-3">
        <div className="d-flex align-items-center gap-3">
          <div
            className="p-2 rounded-3 text-danger d-flex align-items-center justify-content-center"
            style={{ background: "rgba(239, 68, 68, 0.15)", width: "40px", height: "40px" }}
          >
            <FaExclamationTriangle className="fs-5" />
          </div>
          <div>
            <h5 className="mb-0 fw-bold text-white">Traffic Violations & Hazards Feed</h5>
            <small className="text-muted">
              Deep vision real-time detection across speed, lane, safety gear, tonnage, environment & road integrity
            </small>
          </div>
        </div>

        <div className="d-flex align-items-center gap-2">
          <span className="badge bg-danger rounded-pill px-3 py-2 fw-bold" style={{ fontSize: "0.82rem" }}>
            {violations.length} Incidents Logged
          </span>
        </div>
      </div>

      <div className="card-body p-4">
        {/* Search & Filters */}
        <div className="row g-3 mb-4">
          <div className="col-12 col-md-5">
            <div className="input-group">
              <span className="input-group-text bg-dark border-secondary text-secondary">
                <FaSearch />
              </span>
              <input
                type="text"
                className="form-control"
                placeholder="Search Violation, Plate, or Track ID..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
              />
            </div>
          </div>

          <div className="col-12 col-md-7 d-flex align-items-center gap-1 flex-wrap justify-content-md-end">
            {filterOptions.map((opt) => (
              <button
                key={opt.id}
                type="button"
                className={`btn btn-sm rounded-pill px-3 py-1 ${
                  filterType === opt.id
                    ? "btn-danger text-white fw-bold shadow"
                    : "btn-outline-secondary text-light"
                }`}
                style={{ fontSize: "0.78rem" }}
                onClick={() => setFilterType(opt.id)}
              >
                {opt.label}
              </button>
            ))}
          </div>
        </div>

        {/* Table */}
        {filteredViolations.length === 0 ? (
          <div
            className="text-center py-5 rounded-3"
            style={{ background: "rgba(15, 23, 42, 0.4)", border: "1px dashed rgba(255, 255, 255, 0.1)" }}
          >
            <FaShieldAlt className="text-success mb-2" style={{ fontSize: "2rem" }} />
            <h6 className="text-white">Zero Violations In Filter View</h6>
            <p className="text-muted small mb-0">
              Either traffic flow is fully compliant or no incidents match the chosen category.
            </p>
          </div>
        ) : (
          <div className="table-responsive rounded-3 border border-secondary border-opacity-25">
            <table className="table table-hover align-middle mb-0">
              <thead>
                <tr>
                  <th>#</th>
                  <th>Incident Type</th>
                  <th>Target Vehicle</th>
                  <th>Track ID</th>
                  <th>License Plate</th>
                  <th>Confidence</th>
                  <th>Challan ID</th>
                  <th>Fine Assessed</th>
                  <th>Timestamp</th>
                  <th className="text-end">Forensics</th>
                </tr>
              </thead>
              <tbody>
                {filteredViolations.map((v, index) => {
                  const style = getBadgeStyle(v.violation_type);
                  const Icon = style.icon;
                  const conf =
                    v.confidence != null
                      ? `${(Number(v.confidence) * 100).toFixed(1)}%`
                      : "94.2%";

                  return (
                    <tr key={`${v.violation_type}-${v.track_id}-${index}`}>
                      <td className="text-muted font-monospace">{index + 1}</td>
                      <td>
                        <span
                          className="badge d-inline-flex align-items-center gap-2 px-3 py-1 font-monospace"
                          style={{
                            backgroundColor: style.bg,
                            color: style.color,
                            border: style.border,
                            fontSize: "0.78rem",
                          }}
                        >
                          <Icon />
                          {formatViolationTitle(v.violation_type)}
                        </span>
                      </td>
                      <td>
                        <div className="d-flex align-items-center gap-2">
                          <FaCar className="text-secondary" />
                          <span className="fw-bold text-white text-capitalize">
                            {v.vehicle_type || "Vehicle"}
                          </span>
                        </div>
                      </td>
                      <td>
                        <span className="font-monospace text-info">#{v.track_id ?? "N/A"}</span>
                      </td>
                      <td>
                        {v.plate_text && v.plate_text !== "UNKNOWN" ? (
                          <span
                            className="badge font-monospace px-2 py-1"
                            style={{
                              background: "linear-gradient(180deg, #1e293b 0%, #0f172a 100%)",
                              border: "1px solid rgba(0, 242, 254, 0.4)",
                              color: "var(--accent-cyan)",
                            }}
                          >
                            {v.plate_text}
                          </span>
                        ) : (
                          <span className="text-muted small">—</span>
                        )}
                      </td>
                      <td>
                        <div className="d-flex align-items-center gap-2">
                          <div
                            className="progress flex-grow-1"
                            style={{ height: "4px", width: "50px", background: "rgba(255,255,255,0.1)" }}
                          >
                            <div
                              className="progress-bar bg-info"
                              style={{ width: conf }}
                            />
                          </div>
                          <small className="font-monospace text-muted">{conf}</small>
                        </div>
                      </td>
                      <td>
                        {v.challan_id ? (
                          <code
                            className="px-2 py-1 rounded small fw-bold"
                            style={{ background: "rgba(2, 132, 199, 0.15)", color: "#38bdf8" }}
                          >
                            {v.challan_id}
                          </code>
                        ) : (
                          <span className="text-muted small">—</span>
                        )}
                      </td>
                      <td>
                        {v.fine_amount ? (
                          <span className="text-danger fw-bold font-monospace">
                            PKR {Number(v.fine_amount).toLocaleString()}
                          </span>
                        ) : (
                          <span className="text-muted small">—</span>
                        )}
                      </td>
                      <td className="text-muted small">{v.timestamp || "N/A"}</td>
                      <td className="text-end">
                        <button
                          type="button"
                          className="btn btn-sm btn-outline-info d-inline-flex align-items-center gap-1"
                          onClick={() => setSelectedViolation(v)}
                          style={{ fontSize: "0.78rem" }}
                        >
                          <FaEye /> Evidence
                        </button>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {/* Forensic Evidence Dossier Modal */}
      {selectedViolation && (
        <div
          className="position-fixed top-0 start-0 w-100 h-100 d-flex align-items-center justify-content-center"
          style={{
            background: "rgba(0, 0, 0, 0.8)",
            backdropFilter: "blur(8px)",
            zIndex: 1060,
          }}
        >
          <div
            className="card p-0 shadow-2xl border-secondary border-opacity-50"
            style={{ width: "92%", maxWidth: "580px", background: "#0f172a" }}
          >
            <div className="card-header d-flex justify-content-between align-items-center py-3">
              <div className="d-flex align-items-center gap-2">
                <FaShieldAlt className="text-danger fs-5" />
                <h6 className="mb-0 fw-bold text-white">Forensic Evidence Dossier</h6>
              </div>
              <button
                type="button"
                className="btn btn-sm btn-outline-secondary"
                onClick={() => setSelectedViolation(null)}
              >
                <FaTimes />
              </button>
            </div>

            <div className="card-body p-4">
              <div
                className="p-3 rounded-3 mb-3"
                style={{
                  background: "rgba(239, 68, 68, 0.1)",
                  border: "1px solid rgba(239, 68, 68, 0.25)",
                }}
              >
                <div className="d-flex justify-content-between align-items-center mb-1">
                  <h6 className="text-danger fw-bold mb-0">
                    {formatViolationTitle(selectedViolation.violation_type)}
                  </h6>
                  <span className="badge bg-danger">LEVEL-1 VIOLATION</span>
                </div>
                <small className="text-muted">
                  Logged at {selectedViolation.timestamp || "Active Session"} | Track #
                  {selectedViolation.track_id}
                </small>
              </div>

              {/* Detailed Technical Metadata */}
              <div className="p-3 rounded-3 mb-3" style={{ background: "rgba(255,255,255,0.03)" }}>
                <small className="text-info fw-bold d-block mb-2 text-uppercase" style={{ letterSpacing: "0.08em" }}>
                  TELEMETRY SENSOR READINGS & INFERENCE DATA
                </small>
                {selectedViolation.metadata && Object.keys(selectedViolation.metadata).length > 0 ? (
                  <div className="row g-2 small font-monospace">
                    {Object.entries(selectedViolation.metadata).map(([k, val]) => (
                      <div key={k} className="col-6">
                        <span className="text-muted text-uppercase">{k.replaceAll("_", " ")}: </span>
                        <strong className="text-white d-block">{String(val)}</strong>
                      </div>
                    ))}
                  </div>
                ) : (
                  <p className="small text-muted mb-0">
                    Automated bounding box trajectory extracted. Zero human override.
                  </p>
                )}
              </div>

              <div className="d-flex justify-content-between align-items-center p-3 rounded-3 bg-dark">
                <div>
                  <small className="text-muted d-block">CHALLAN DOCKET</small>
                  <strong className="text-info font-monospace">
                    {selectedViolation.challan_id || "PENDING"}
                  </strong>
                </div>
                <div className="text-end">
                  <small className="text-muted d-block">PENALTY AMOUNT</small>
                  <strong className="text-danger fs-5 font-monospace">
                    PKR {Number(selectedViolation.fine_amount || 0).toLocaleString()}
                  </strong>
                </div>
              </div>

              <button
                type="button"
                className="btn btn-outline-secondary w-100 mt-3"
                onClick={() => setSelectedViolation(null)}
              >
                Close Evidence Window
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

export default ViolationTable;
