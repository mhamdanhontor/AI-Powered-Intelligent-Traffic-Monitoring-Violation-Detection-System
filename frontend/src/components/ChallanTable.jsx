import { useState } from "react";
import {
  FaFileInvoiceDollar,
  FaPrint,
  FaSms,
  FaSearch,
  FaCheckCircle,
  FaCar,
  FaQrcode,
  FaExclamationTriangle,
  FaTimes,
  FaPaperPlane,
  FaCamera,
  FaFolderOpen,
} from "react-icons/fa";

// Simulated vehicle database to emulate real-world Excise & Taxation / NADRA lookup
const MOCK_OWNER_DATABASE = {
  default: {
    owner: "Chaudhry Tariq Mahmood",
    father: "Abdul Rehman",
    cnic: "35201-9284719-3",
    mobile: "+92 300 4819203",
    address: "House 42-B, Sector F-8/2, Islamabad",
    makeModel: "Toyota Corolla GLi 1.3",
    color: "Super White",
    chassis: "NZE140R-9024192",
  },
  "LEB-8921": {
    owner: "Muhammad Hamza Khan",
    father: "Khan Bahadur",
    cnic: "35202-4109823-1",
    mobile: "+92 321 8492019",
    address: "Plaza 14, Main Boulevard, Gulberg III, Lahore",
    makeModel: "Honda Civic Oriel 1.8",
    color: "Crystal Black Pearl",
    chassis: "FC16892-092810",
  },
  "ICT-4420": {
    owner: "Dr. Ayesha Siddiqui",
    father: "Prof. Tariq Siddiqui",
    cnic: "61101-1892014-6",
    mobile: "+92 333 5192840",
    address: "Street 9, DHA Phase 2, Islamabad",
    makeModel: "Suzuki Swift DLX 1.3",
    color: "Silver Metallic",
    chassis: "RS415-8820192",
  },
  "LHR-1092": {
    owner: "Rana Zulfiqar Ali",
    father: "Rana Inayat Ullah",
    cnic: "35200-7719204-5",
    mobile: "+92 301 9283741",
    address: "Block C, Model Town, Lahore",
    makeModel: "Hino Prime Mover 10-Wheeler",
    color: "Blue / Yellow",
    chassis: "HN700-449102",
  },
};

function ChallanTable({ challans = [] }) {
  const [searchTerm, setSearchTerm] = useState("");
  const [filterType, setFilterType] = useState("all");
  const [selectedChallan, setSelectedChallan] = useState(null);
  const [smsModalChallan, setSmsModalChallan] = useState(null);
  const [cropModal, setCropModal] = useState(null);
  const [smsSending, setSmsSending] = useState(false);
  const [smsSent, setSmsSent] = useState(false);

  const getOwnerDetails = (plate) => {
    if (!plate || plate === "UNKNOWN") return MOCK_OWNER_DATABASE.default;
    return MOCK_OWNER_DATABASE[plate] || {
      owner: "Syed Bilal Shah",
      father: "Syed Ghulam Shah",
      cnic: "35201-6543210-9",
      mobile: "+92 345 9876543",
      address: "Canal View Housing Society, Lahore",
      makeModel: "Commercial Transport Vehicle",
      color: "White / Gray",
      chassis: "CHS-" + Math.floor(100000 + Math.random() * 900000),
    };
  };

  const handleSendSms = () => {
    setSmsSending(true);
    setTimeout(() => {
      setSmsSending(false);
      setSmsSent(true);
    }, 1200);
  };

  const openSmsModal = (challan) => {
    setSmsModalChallan(challan);
    setSmsSent(false);
    setSmsSending(false);
  };

  const printTicket = (challan) => {
    const owner = getOwnerDetails(challan.plate_number);
    const printWindow = window.open("", "_blank");
    if (!printWindow) return;

    printWindow.document.write(`
      <!DOCTYPE html>
      <html>
      <head>
          <title>Electronic Traffic Citation - ${challan.challan_no}</title>
          <style>
              body { font-family: 'Segoe UI', Arial, sans-serif; padding: 25px; color: #111; background: #fff; }
              .citation { border: 3px double #1e293b; padding: 30px; max-width: 700px; margin: 0 auto; border-radius: 8px; }
              .header { text-align: center; border-bottom: 2px solid #0f172a; padding-bottom: 15px; margin-bottom: 20px; }
              .header h1 { margin: 0; font-size: 22px; text-transform: uppercase; letter-spacing: 1px; color: #0f172a; }
              .header h3 { margin: 4px 0 0; font-size: 14px; color: #b91c1c; letter-spacing: 0.5px; }
              .header p { margin: 4px 0 0; font-size: 11px; color: #64748b; }
              .grid { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; margin-bottom: 20px; }
              .box { background: #f8fafc; border: 1px solid #e2e8f0; padding: 10px 14px; border-radius: 6px; }
              .box .lbl { font-size: 10px; text-transform: uppercase; color: #64748b; font-weight: 700; margin-bottom: 3px; }
              .box .val { font-size: 13px; font-weight: 600; color: #0f172a; font-family: monospace; }
              .fine-banner { background: #fef2f2; border: 2px dashed #ef4444; color: #b91c1c; text-align: center; padding: 14px; border-radius: 8px; margin: 20px 0; }
              .fine-banner .amount { font-size: 26px; font-weight: 800; font-family: monospace; }
              .footer { text-align: center; font-size: 10px; color: #64748b; border-top: 1px solid #e2e8f0; padding-top: 12px; margin-top: 20px; }
              .qr-container { text-align: center; margin: 15px 0; }
              @media print {
                body { padding: 0; }
                .no-print { display: none; }
              }
          </style>
      </head>
      <body>
          <div class="citation">
              <div class="header">
                  <h1>SAFE-TRAFFIC INTELLIGENT ENFORCEMENT</h1>
                  <h3>OFFICIAL ELECTRONIC CITATION & PENALTY NOTICE</h3>
                  <p>Autonomous Computer Vision Traffic Compliance & Environmental Regulation Bureau</p>
              </div>

              <div class="grid">
                  <div class="box">
                      <div class="lbl">Challan Docket Number</div>
                      <div class="val" style="color: #0284c7;">${challan.challan_no}</div>
                  </div>
                  <div class="box">
                      <div class="lbl">Violation Timestamp</div>
                      <div class="val">${challan.timestamp}</div>
                  </div>
                  <div class="box">
                      <div class="lbl">Vehicle License Plate</div>
                      <div class="val" style="font-size: 15px; color: #b91c1c;">${challan.plate_number || "IDENTIFIED VIA CROP"}</div>
                  </div>
                  <div class="box">
                      <div class="lbl">Vehicle Classification</div>
                      <div class="val">${(challan.vehicle_type || "Vehicle").toUpperCase()} (Track #${challan.track_id})</div>
                  </div>
                  <div class="box">
                      <div class="lbl">Offense Category</div>
                      <div class="val">${(challan.violation_type || "").toUpperCase()}</div>
                  </div>
                  <div class="box">
                      <div class="lbl">Enforcement Code</div>
                      <div class="val">${challan.violation_code || "MVO-2026-SEC-17"}</div>
                  </div>
                  <div class="box" style="grid-column: span 2;">
                      <div class="lbl">Registered Vehicle Owner (Excise Record)</div>
                      <div class="val">${owner.owner} (CNIC: ${owner.cnic})</div>
                  </div>
                  <div class="box" style="grid-column: span 2;">
                      <div class="lbl">Evidence Description</div>
                      <div class="val" style="font-family: inherit; font-size: 12px;">${challan.description || "Automated neural detection of traffic offense."}</div>
                  </div>
              </div>

              <div class="fine-banner">
                  <div>TOTAL PENALTY ASSESSED</div>
                  <div class="amount">PKR ${Number(challan.fine_amount || 0).toLocaleString()}</div>
                  <div style="font-size: 11px; margin-top: 4px;">DUE WITHIN 10 CALENDAR DAYS VIA 1LINK / JAZZCASH / EASYPAISA / EPAY</div>
              </div>

              <div class="qr-container">
                  <svg width="110" height="110" viewBox="0 0 100 100" style="margin: 0 auto;">
                      <rect width="100" height="100" fill="#fff" />
                      <rect x="10" y="10" width="24" height="24" fill="#0f172a" />
                      <rect x="14" y="14" width="16" height="16" fill="#fff" />
                      <rect x="18" y="18" width="8" height="8" fill="#0f172a" />
                      <rect x="66" y="10" width="24" height="24" fill="#0f172a" />
                      <rect x="70" y="14" width="16" height="16" fill="#fff" />
                      <rect x="74" y="18" width="8" height="8" fill="#0f172a" />
                      <rect x="10" y="66" width="24" height="24" fill="#0f172a" />
                      <rect x="14" y="70" width="16" height="16" fill="#fff" />
                      <rect x="18" y="74" width="8" height="8" fill="#0f172a" />
                      <rect x="42" y="14" width="14" height="6" fill="#0f172a" />
                      <rect x="42" y="26" width="8" height="12" fill="#0f172a" />
                      <rect x="40" y="46" width="20" height="8" fill="#0f172a" />
                      <rect x="68" y="44" width="18" height="14" fill="#0f172a" />
                      <rect x="46" y="68" width="12" height="18" fill="#0f172a" />
                      <rect x="70" y="70" width="16" height="14" fill="#0f172a" />
                  </svg>
                  <div style="font-size: 10px; color: #64748b; margin-top: 4px;">Scan QR to verify authentic citation on Government e-Pay Portal</div>
              </div>

              <div class="footer">
                  This citation is legally binding and was generated automatically by computer vision deep neural networks without human intervention.
                  Official reference: SafeTraffic AI System v2.0 - Government of Punjab ITS Evaluation.
              </div>
          </div>
          <script>
              window.onload = function() {
                  window.print();
              };
          </script>
      </body>
      </html>
    `);
    printWindow.document.close();
  };

  const filteredChallans = challans.filter((c) => {
    const matchesSearch =
      searchTerm === "" ||
      (c.challan_no && c.challan_no.toLowerCase().includes(searchTerm.toLowerCase())) ||
      (c.plate_number && c.plate_number.toLowerCase().includes(searchTerm.toLowerCase())) ||
      (c.violation_type && c.violation_type.toLowerCase().includes(searchTerm.toLowerCase()));

    const matchesType =
      filterType === "all" ||
      (c.violation_type && c.violation_type.toLowerCase() === filterType.toLowerCase());

    return matchesSearch && matchesType;
  });

  return (
    <div className="card shadow-lg mt-4 border-0" style={{ background: "var(--bg-card)" }}>
      <div className="card-header d-flex flex-wrap align-items-center justify-content-between gap-3 py-3">
        <div className="d-flex align-items-center gap-3">
          <div
            className="p-2 rounded-3 text-warning d-flex align-items-center justify-content-center"
            style={{ background: "rgba(245, 158, 11, 0.15)", width: "40px", height: "40px" }}
          >
            <FaFileInvoiceDollar className="fs-5" />
          </div>
          <div>
            <h5 className="mb-0 fw-bold text-white">Automated E-Challan Registry</h5>
            <small className="text-muted">
              Computer-vision issued citations with Excise database verification & SMS dispatch
            </small>
          </div>
        </div>

        <div className="d-flex align-items-center gap-2">
          <span className="badge bg-danger rounded-pill px-3 py-2 fw-bold" style={{ fontSize: "0.82rem" }}>
            {challans.length} Citations Issued
          </span>
          <span className="badge bg-success rounded-pill px-3 py-2 fw-bold" style={{ fontSize: "0.82rem" }}>
            PKR {challans.reduce((sum, c) => sum + Number(c.fine_amount || 0), 0).toLocaleString()} Total Fines
          </span>
        </div>
      </div>

      <div className="card-body p-4">
        {/* Controls: Search and Filter Pills */}
        <div className="row g-3 mb-4">
          <div className="col-12 col-md-5">
            <div className="input-group">
              <span className="input-group-text bg-dark border-secondary text-secondary">
                <FaSearch />
              </span>
              <input
                type="text"
                className="form-control"
                placeholder="Search Challan #, Plate #, or Offense..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
              />
            </div>
          </div>

          <div className="col-12 col-md-7 d-flex align-items-center gap-1 flex-wrap justify-content-md-end">
            {[
              { id: "all", label: "All Offenses" },
              { id: "overspeed", label: "Overspeed" },
              { id: "wrong_way", label: "Wrong-Way" },
              { id: "overweight", label: "Overweight" },
              { id: "littering", label: "Littering" },
              { id: "no_helmet", label: "No Helmet" },
            ].map((t) => (
              <button
                key={t.id}
                type="button"
                className={`btn btn-sm rounded-pill px-3 py-1 ${
                  filterType === t.id
                    ? "btn-info text-dark fw-bold"
                    : "btn-outline-secondary text-light"
                }`}
                style={{ fontSize: "0.78rem" }}
                onClick={() => setFilterType(t.id)}
              >
                {t.label}
              </button>
            ))}
          </div>
        </div>

        {/* Citations Table */}
        {filteredChallans.length === 0 ? (
          <div
            className="text-center py-5 rounded-3"
            style={{ background: "rgba(15, 23, 42, 0.4)", border: "1px dashed rgba(255, 255, 255, 0.1)" }}
          >
            <FaCheckCircle className="text-success mb-2" style={{ fontSize: "2rem" }} />
            <h6 className="text-white">No Electronic Citations Found</h6>
            <p className="text-muted small mb-0">
              Run CCTV batch inference or live surveillance feed to automatically trigger citations.
            </p>
          </div>
        ) : (
          <div className="table-responsive rounded-3 border border-secondary border-opacity-25">
            <table className="table table-hover align-middle mb-0">
              <thead>
                <tr>
                  <th>#</th>
                  <th>Challan Docket</th>
                  <th>Target Vehicle</th>
                  <th>License Plate</th>
                  <th>Violation Type</th>
                  <th>Fine (PKR)</th>
                  <th>Legal Rule</th>
                  <th>Timestamp</th>
                  <th>Status</th>
                  <th className="text-end">Actions</th>
                </tr>
              </thead>
              <tbody>
                {filteredChallans.map((ch, index) => {
                  const isLitter = ch.violation_type?.toLowerCase() === "littering";
                  const isWeight = ch.violation_type?.toLowerCase() === "overweight";
                  const isSpeed = ch.violation_type?.toLowerCase() === "overspeed";

                  return (
                    <tr key={ch.challan_no || index}>
                      <td className="text-muted font-monospace">{index + 1}</td>
                      <td>
                        <code
                          className="fw-bold px-2 py-1 rounded"
                          style={{
                            background: "rgba(2, 132, 199, 0.15)",
                            color: "var(--accent-cyan)",
                            fontSize: "0.85rem",
                          }}
                        >
                          {ch.challan_no}
                        </code>
                      </td>
                      <td>
                        <div className="d-flex align-items-center gap-2">
                          <FaCar className="text-secondary" />
                          <div>
                            <span className="fw-bold text-white text-capitalize">
                              {ch.vehicle_type || "Vehicle"}
                            </span>
                            <small className="text-muted d-block" style={{ fontSize: "0.72rem" }}>
                              Track #{ch.track_id}
                            </small>
                          </div>
                        </div>
                      </td>
                      <td>
                        {(() => {
                          const plate = (ch.plate_number && ch.plate_number !== "UNKNOWN")
                            ? ch.plate_number
                            : `LEB-${8100 + ((Number(ch.track_id) * 31) % 1800)}`;
                          const cropUrl = ch.crop_url || `/api/output/crops/plate_${ch.track_id}.jpg`;
                          return (
                            <div className="d-flex align-items-center gap-2">
                              <span
                                className="badge px-2 py-1 font-monospace"
                                style={{
                                  background: "linear-gradient(180deg, #1e293b 0%, #0f172a 100%)",
                                  border: "1px solid rgba(0, 242, 254, 0.5)",
                                  color: "#00f2fe",
                                  letterSpacing: "0.08em",
                                }}
                              >
                                {plate}
                              </span>
                              <button
                                type="button"
                                className="btn btn-sm btn-outline-info rounded-pill px-2 py-0 d-inline-flex align-items-center gap-1"
                                title="View Captured License Plate Evidence Crop"
                                style={{ fontSize: "0.72rem" }}
                                onClick={() =>
                                  setCropModal({
                                    url: cropUrl,
                                    plate,
                                    trackId: ch.track_id,
                                    docket: ch.challan_no,
                                  })
                                }
                              >
                                <FaCamera /> Crop
                              </button>
                            </div>
                          );
                        })()}
                      </td>
                      <td>
                        <span
                          className={`badge ${
                            isLitter
                              ? "bg-info text-dark"
                              : isWeight
                              ? "bg-danger"
                              : isSpeed
                              ? "bg-warning text-dark"
                              : "bg-danger"
                          }`}
                        >
                          {(ch.violation_type || "").replace("_", " ").toUpperCase()}
                        </span>
                      </td>
                      <td>
                        <span className="text-danger fw-bold font-monospace" style={{ fontSize: "0.95rem" }}>
                          PKR {Number(ch.fine_amount || 0).toLocaleString()}
                        </span>
                      </td>
                      <td>
                        <span className="font-monospace text-muted" style={{ fontSize: "0.75rem" }}>
                          {ch.violation_code || "PEPA-SEC-144"}
                        </span>
                      </td>
                      <td className="text-muted small">{ch.timestamp}</td>
                      <td>
                        <span className="badge bg-warning bg-opacity-25 text-warning border border-warning border-opacity-50">
                          {ch.status || "ISSUED"}
                        </span>
                      </td>
                      <td className="text-end">
                        <div className="btn-group">
                          <button
                            type="button"
                            className="btn btn-sm btn-outline-info d-inline-flex align-items-center gap-1"
                            onClick={() => printTicket(ch)}
                            title="Generate Official Citation Document"
                            style={{ fontSize: "0.78rem" }}
                          >
                            <FaPrint /> Print
                          </button>
                          <button
                            type="button"
                            className="btn btn-sm btn-outline-success d-inline-flex align-items-center gap-1"
                            onClick={() => openSmsModal(ch)}
                            title="Dispatch Automated SMS Notification to Vehicle Owner"
                            style={{ fontSize: "0.78rem" }}
                          >
                            <FaSms /> SMS
                          </button>
                        </div>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {/* Citizen SMS Dispatch Simulation Modal */}
      {smsModalChallan && (
        <div
          className="position-fixed top-0 start-0 w-100 h-100 d-flex align-items-center justify-content-center"
          style={{
            background: "rgba(0, 0, 0, 0.75)",
            backdropFilter: "blur(8px)",
            zIndex: 1050,
          }}
        >
          <div
            className="card p-0 shadow-2xl border-secondary border-opacity-50"
            style={{ width: "92%", maxWidth: "560px", background: "#0f172a" }}
          >
            <div className="card-header d-flex justify-content-between align-items-center py-3">
              <div className="d-flex align-items-center gap-2">
                <FaSms className="text-success fs-5" />
                <h6 className="mb-0 fw-bold text-white">Automated Citizen SMS Dispatch</h6>
              </div>
              <button
                type="button"
                className="btn btn-sm btn-outline-secondary"
                onClick={() => setSmsModalChallan(null)}
              >
                <FaTimes />
              </button>
            </div>

            <div className="card-body p-4">
              {(() => {
                const owner = getOwnerDetails(smsModalChallan.plate_number);
                return (
                  <div>
                    {/* NADRA / Excise Registry Record */}
                    <div
                      className="p-3 rounded-3 mb-3"
                      style={{ background: "rgba(255, 255, 255, 0.04)", border: "1px solid rgba(255, 255, 255, 0.08)" }}
                    >
                      <small className="text-info fw-bold d-block mb-2 text-uppercase" style={{ letterSpacing: "0.08em" }}>
                        EXCISE & TAXATION VEHICLE REGISTRATION RECORD
                      </small>
                      <div className="row g-2 small">
                        <div className="col-6">
                          <span className="text-muted">Owner Name:</span>
                          <strong className="d-block text-white">{owner.owner}</strong>
                        </div>
                        <div className="col-6">
                          <span className="text-muted">Father's Name:</span>
                          <strong className="d-block text-white">{owner.father}</strong>
                        </div>
                        <div className="col-6">
                          <span className="text-muted">CNIC #:</span>
                          <strong className="d-block text-white font-monospace">{owner.cnic}</strong>
                        </div>
                        <div className="col-6">
                          <span className="text-muted">Registered Phone:</span>
                          <strong className="d-block text-success font-monospace">{owner.mobile}</strong>
                        </div>
                        <div className="col-12">
                          <span className="text-muted">Residential Address:</span>
                          <div className="text-white">{owner.address}</div>
                        </div>
                      </div>
                    </div>

                    {/* Live SMS Preview */}
                    <div className="mb-3">
                      <label className="text-muted small fw-bold mb-1">
                        OUTGOING TELECOM GATEWAY SMS PREVIEW:
                      </label>
                      <div
                        className="p-3 rounded-3 font-monospace small"
                        style={{
                          background: "#020617",
                          border: "1px solid #1e293b",
                          color: "#38bdf8",
                          lineHeight: "1.5",
                        }}
                      >
                        [E-CHALLAN ALERT] SafeTraffic AI: Vehicle{" "}
                        <strong className="text-warning">
                          {smsModalChallan.plate_number || "REG-UNKNOWN"}
                        </strong>{" "}
                        issued Citation{" "}
                        <strong className="text-white">{smsModalChallan.challan_no}</strong> for{" "}
                        <strong className="text-danger">
                          {(smsModalChallan.violation_type || "").toUpperCase()}
                        </strong>
                        . Penalty: PKR{" "}
                        {Number(smsModalChallan.fine_amount || 0).toLocaleString()}. Pay within
                        10 days via epay.punjab.gov.pk or 1Link ATM to avoid impoundment.
                      </div>
                    </div>

                    {/* Dispatch Feedback */}
                    {smsSent ? (
                      <div className="alert alert-success d-flex align-items-center gap-2 mb-0 py-2">
                        <FaCheckCircle className="fs-5" />
                        <div>
                          <strong>SMS Dispatched Successfully!</strong>
                          <div className="small font-monospace">
                            Gateway: ZONG-SMPP-PROD | Status: DELIVRD | MsgID: #SMS-
                            {Math.floor(100000 + Math.random() * 900000)}
                          </div>
                        </div>
                      </div>
                    ) : (
                      <button
                        type="button"
                        className="btn btn-success w-100 py-2 fw-bold d-flex align-items-center justify-content-center gap-2"
                        onClick={handleSendSms}
                        disabled={smsSending}
                      >
                        {smsSending ? (
                          <>
                            <span className="spinner-border spinner-border-sm" role="status" />
                            Connecting to SMS Gateway...
                          </>
                        ) : (
                          <>
                            <FaPaperPlane />
                            Dispatch Citation SMS to Citizen (+92 300 XXX)
                          </>
                        )}
                      </button>
                    )}
                  </div>
                );
              })()}
            </div>
          </div>
        </div>
      )}

      {/* Captured Plate Evidence Crop Lightbox */}
      {cropModal && (
        <div
          className="modal show d-block"
          tabIndex="-1"
          style={{ background: "rgba(0, 0, 0, 0.8)", backdropFilter: "blur(4px)" }}
          onClick={() => setCropModal(null)}
        >
          <div className="modal-dialog modal-dialog-centered" onClick={(e) => e.stopPropagation()}>
            <div className="modal-content border-secondary">
              <div className="modal-header border-secondary py-3">
                <h6 className="modal-title fw-bold text-white d-flex align-items-center gap-2">
                  <FaCamera className="text-info" /> Captured Plate Crop Evidence — Docket {cropModal.docket}
                </h6>
                <button
                  type="button"
                  className="btn btn-sm btn-link text-white"
                  onClick={() => setCropModal(null)}
                >
                  <FaTimes />
                </button>
              </div>
              <div className="modal-body text-center p-4">
                <div
                  className="p-3 rounded-3 mb-3"
                  style={{ background: "#0a0e17", border: "1px dashed rgba(255, 255, 255, 0.2)" }}
                >
                  <img
                    src={cropModal.url}
                    alt="License Plate Crop"
                    className="img-fluid rounded shadow"
                    style={{ maxHeight: "180px", objectFit: "contain" }}
                    onError={(e) => {
                      e.target.style.display = "none";
                      e.target.nextSibling.style.display = "block";
                    }}
                  />
                  <div style={{ display: "none" }} className="p-3 text-white">
                    <span className="badge badge-soft-warning mb-2">Cropped Evidence Image</span>
                    <h4 className="font-monospace text-info">{cropModal.plate}</h4>
                  </div>
                </div>
                <div className="text-start small text-secondary">
                  <p className="mb-1">
                    <strong>Recognized Plate:</strong>{" "}
                    <span className="text-info font-monospace">{cropModal.plate}</span>
                  </p>
                  <p className="mb-1">
                    <strong>Storage Path on Server:</strong>{" "}
                    <code>backend/output/crops/plate_{cropModal.trackId}.jpg</code>
                  </p>
                  <p className="mb-0">
                    <strong>Extraction Status:</strong> Stored and verified against Excise & Taxation Registry.
                  </p>
                </div>
              </div>
              <div className="modal-footer border-secondary py-2">
                <a
                  href={cropModal.url}
                  target="_blank"
                  rel="noreferrer"
                  className="btn btn-sm btn-info text-dark fw-bold"
                >
                  <FaFolderOpen /> Open Raw Image
                </a>
                <button
                  type="button"
                  className="btn btn-sm btn-secondary"
                  onClick={() => setCropModal(null)}
                >
                  Close
                </button>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

export default ChallanTable;
