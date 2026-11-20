import { useState } from "react";
import {
  FaSms,
  FaSearch,
  FaCheckCircle,
  FaPaperPlane,
  FaUserShield,
  FaCar,
  FaIdCard,
  FaPhoneAlt,
  FaHistory,
  FaSatelliteDish,
} from "react-icons/fa";

const VEHICLE_REGISTRY = {
  "LEB-8921": {
    owner: "Muhammad Hamza Khan",
    father: "Khan Bahadur",
    cnic: "35202-4109823-1",
    mobile: "+92 321 8492019",
    address: "Plaza 14, Main Boulevard, Gulberg III, Lahore",
    makeModel: "Honda Civic Oriel 1.8 i-VTEC",
    color: "Crystal Black Pearl",
    chassis: "FC16892-092810",
    engine: "R18Z1-4820192",
    regYear: "2023",
  },
  "ICT-4420": {
    owner: "Dr. Ayesha Siddiqui",
    father: "Prof. Tariq Siddiqui",
    cnic: "61101-1892014-6",
    mobile: "+92 333 5192840",
    address: "Street 9, Sector F-7/2, Islamabad",
    makeModel: "Toyota Corolla Altis 1.6",
    color: "Super White",
    chassis: "ZRE172-8820192",
    engine: "1ZR-FE-90182",
    regYear: "2024",
  },
  "LHR-1092": {
    owner: "Rana Zulfiqar Ali",
    father: "Rana Inayat Ullah",
    cnic: "35200-7719204-5",
    mobile: "+92 301 9283741",
    address: "Plot 44, Industrial Area, Kot Lakhpat, Lahore",
    makeModel: "Hino Prime Mover 10-Wheeler",
    color: "Blue / Silver",
    chassis: "HN700-449102",
    engine: "E13C-TR-2819",
    regYear: "2021",
  },
  "MN-7104": {
    owner: "Bilal Ahmed Wattoo",
    father: "Haji Munir Wattoo",
    cnic: "36302-9912048-3",
    mobile: "+92 300 7891234",
    address: "Bosan Road, Officers Colony, Multan",
    makeModel: "Honda CD-70 Dream",
    color: "Red",
    chassis: "CD70-8910231",
    engine: "CD70E-91028",
    regYear: "2025",
  },
};

function CitizenSmsGateway({ challans = [] }) {
  const [selectedPlate, setSelectedPlate] = useState("LEB-8921");
  const [customPlateInput, setCustomPlateInput] = useState("");
  const [offenseType, setOffenseType] = useState("OVERSPEED (82 km/h in 60 zone)");
  const [fineAmount, setFineAmount] = useState("2,500");
  const [sending, setSending] = useState(false);
  const [logs, setLogs] = useState([
    {
      id: "SMS-9102",
      recipient: "+92 321 8492019",
      plate: "LEB-8921",
      challanNo: "CH-2026-891023",
      status: "DELIVRD",
      time: "10:14:22 AM",
    },
    {
      id: "SMS-9101",
      recipient: "+92 301 9283741",
      plate: "LHR-1092",
      challanNo: "CH-2026-891019",
      status: "DELIVRD",
      time: "09:48:05 AM",
    },
  ]);

  const activePlate = customPlateInput.trim().toUpperCase() || selectedPlate;
  const ownerData =
    VEHICLE_REGISTRY[activePlate] || {
      owner: "Syed Bilal Shah",
      father: "Syed Ghulam Shah",
      cnic: "35201-6543210-9",
      mobile: "+92 345 9876543",
      address: "Canal View Housing Society, Lahore",
      makeModel: "Commercial Transport Vehicle",
      color: "White / Gray",
      chassis: "CHS-" + Math.floor(100000 + Math.random() * 900000),
      engine: "ENG-" + Math.floor(100000 + Math.random() * 900000),
      regYear: "2022",
    };

  const challanDocket = `CH-2026-${Math.floor(100000 + Math.random() * 900000)}`;

  const smsText = `[E-CHALLAN ALERT] SafeTraffic AI: Vehicle ${activePlate} registered to ${ownerData.owner} (CNIC: ${ownerData.cnic}) was detected committing ${offenseType}. Docket #${challanDocket}. Assessed fine: PKR ${fineAmount}. Please pay within 10 days via epay.punjab.gov.pk or 1Link ATM to avoid impoundment.`;

  const handleSend = () => {
    setSending(true);
    setTimeout(() => {
      setSending(false);
      const newLog = {
        id: `SMS-${Math.floor(1000 + Math.random() * 9000)}`,
        recipient: ownerData.mobile,
        plate: activePlate,
        challanNo: challanDocket,
        status: "DELIVRD",
        time: new Date().toLocaleTimeString(),
      };
      setLogs((prev) => [newLog, ...prev]);
    }, 1200);
  };

  return (
    <div className="card shadow-lg mt-4 border-0" style={{ background: "var(--bg-card)" }}>
      {/* Header */}
      <div className="card-header d-flex flex-wrap align-items-center justify-content-between gap-3 py-3">
        <div className="d-flex align-items-center gap-3">
          <div
            className="p-2 rounded-3 text-success d-flex align-items-center justify-content-center"
            style={{ background: "rgba(16, 185, 129, 0.15)", width: "40px", height: "40px" }}
          >
            <FaSms className="fs-5" />
          </div>
          <div>
            <h5 className="mb-0 fw-bold text-white">Citizen SMS Notification & Excise Gateway</h5>
            <small className="text-muted">
              Live automated integration bridge: Computer Vision ➔ Excise Registry ➔ Telecom SMS Gateway
            </small>
          </div>
        </div>

        <div className="d-flex align-items-center gap-2">
          <span className="badge bg-success bg-opacity-20 text-success border border-success border-opacity-30 rounded-pill px-3 py-2 fw-bold" style={{ fontSize: "0.82rem" }}>
            <FaSatelliteDish className="me-1" /> Telecom SMPP Gateway: Active
          </span>
        </div>
      </div>

      <div className="card-body p-4">
        {/* Preset Plates for quick demo during evaluation */}
        <div className="d-flex align-items-center gap-2 mb-4 flex-wrap">
          <span className="text-muted small fw-bold">QUICK TEST PLATES:</span>
          {Object.keys(VEHICLE_REGISTRY).map((plt) => (
            <button
              key={plt}
              type="button"
              className={`btn btn-sm rounded-pill font-monospace px-3 py-1 ${
                activePlate === plt && !customPlateInput
                  ? "btn-info text-dark fw-bold shadow"
                  : "btn-outline-secondary text-light"
              }`}
              style={{ fontSize: "0.78rem" }}
              onClick={() => {
                setSelectedPlate(plt);
                setCustomPlateInput("");
              }}
            >
              {plt}
            </button>
          ))}
        </div>

        <div className="row g-4">
          {/* Left Column: Search & Excise Vehicle Profile */}
          <div className="col-12 col-lg-6">
            <div
              className="p-3 rounded-3 mb-4"
              style={{ background: "rgba(15, 23, 42, 0.6)", border: "1px solid rgba(255, 255, 255, 0.08)" }}
            >
              <label className="text-muted small fw-bold mb-2 d-block">
                QUERY EXCISE & TAXATION VEHICLE REGISTRY:
              </label>
              <div className="input-group mb-3">
                <span className="input-group-text bg-dark border-secondary text-secondary">
                  <FaCar />
                </span>
                <input
                  type="text"
                  className="form-control font-monospace"
                  placeholder="Enter Plate # (e.g. LEB-8921)"
                  value={customPlateInput}
                  onChange={(e) => setCustomPlateInput(e.target.value)}
                />
              </div>

              {/* Owner Record Card */}
              <div
                className="p-3 rounded-3"
                style={{
                  background: "linear-gradient(135deg, rgba(30, 41, 59, 0.7) 0%, rgba(15, 23, 42, 0.9) 100%)",
                  border: "1px solid rgba(0, 242, 254, 0.25)",
                }}
              >
                <div className="d-flex justify-content-between align-items-center mb-3 border-bottom border-secondary border-opacity-25 pb-2">
                  <div className="d-flex align-items-center gap-2">
                    <FaUserShield className="text-info fs-5" />
                    <div>
                      <strong className="text-white d-block">{ownerData.owner}</strong>
                      <small className="text-muted">S/O {ownerData.father}</small>
                    </div>
                  </div>
                  <span
                    className="badge font-monospace px-2 py-1"
                    style={{
                      background: "linear-gradient(180deg, #1e293b 0%, #0f172a 100%)",
                      border: "1px solid rgba(0, 242, 254, 0.5)",
                      color: "var(--accent-cyan)",
                    }}
                  >
                    {activePlate}
                  </span>
                </div>

                <div className="row g-2 small">
                  <div className="col-6">
                    <span className="text-secondary d-block">CNIC Identification:</span>
                    <strong className="text-white font-monospace">{ownerData.cnic}</strong>
                  </div>
                  <div className="col-6">
                    <span className="text-secondary d-block">Registered Mobile:</span>
                    <strong className="text-success font-monospace">{ownerData.mobile}</strong>
                  </div>
                  <div className="col-6">
                    <span className="text-secondary d-block">Make & Model:</span>
                    <span className="text-light fw-bold">{ownerData.makeModel}</span>
                  </div>
                  <div className="col-6">
                    <span className="text-secondary d-block">Chassis & Engine #:</span>
                    <span className="text-info font-monospace" style={{ fontSize: "0.78rem" }}>
                      {ownerData.chassis}
                    </span>
                  </div>
                  <div className="col-12 mt-2">
                    <span className="text-secondary d-block">Registered Address:</span>
                    <span className="text-light">{ownerData.address}</span>
                  </div>
                </div>
              </div>
            </div>
          </div>

          {/* Right Column: SMS Preview & Dispatch */}
          <div className="col-12 col-lg-6">
            <div
              className="p-3 rounded-3 mb-4"
              style={{ background: "rgba(15, 23, 42, 0.6)", border: "1px solid rgba(255, 255, 255, 0.08)" }}
            >
              <div className="d-flex justify-content-between align-items-center mb-2">
                <label className="text-muted small fw-bold mb-0">
                  OUTGOING AUTOMATED SMS DISPATCH PREVIEW:
                </label>
                <span className="badge bg-secondary text-light font-monospace small">
                  {smsText.length} chars (1 SMS credit)
                </span>
              </div>

              {/* Terminal-style SMS message view */}
              <div
                className="p-3 rounded-3 font-monospace small mb-3"
                style={{
                  background: "#020617",
                  border: "1px solid #1e293b",
                  color: "#38bdf8",
                  lineHeight: "1.6",
                }}
              >
                {smsText}
              </div>

              <div className="row g-2 mb-3">
                <div className="col-7">
                  <label className="text-muted small">Select Violation Type:</label>
                  <select
                    className="form-select form-select-sm"
                    value={offenseType}
                    onChange={(e) => setOffenseType(e.target.value)}
                  >
                    <option value="OVERSPEED (82 km/h in 60 zone)">OVERSPEED (82 km/h)</option>
                    <option value="WRONG-WAY DRIVING (Against traffic flow)">WRONG-WAY DRIVING</option>
                    <option value="OVERWEIGHT AXLE LOAD (18.4 tons on 14t road)">OVERWEIGHT VEHICLE</option>
                    <option value="ILLEGAL VEHICLE LITTERING (PEPA Sec 144)">VEHICLE LITTERING</option>
                    <option value="NO HELMET (Two-Wheeler Safety Gear)">NO HELMET</option>
                  </select>
                </div>
                <div className="col-5">
                  <label className="text-muted small">Penalty Fine (PKR):</label>
                  <input
                    type="text"
                    className="form-control form-control-sm font-monospace"
                    value={fineAmount}
                    onChange={(e) => setFineAmount(e.target.value)}
                  />
                </div>
              </div>

              <button
                type="button"
                className="btn btn-success w-100 py-2 fw-bold d-flex align-items-center justify-content-center gap-2"
                onClick={handleSend}
                disabled={sending}
              >
                {sending ? (
                  <>
                    <span className="spinner-border spinner-border-sm" role="status" />
                    Transmitting via Telecom Gateway...
                  </>
                ) : (
                  <>
                    <FaPaperPlane />
                    Dispatch Automated SMS Citation to Citizen
                  </>
                )}
              </button>
            </div>
          </div>
        </div>

        {/* Real-Time Outgoing Dispatch Logs */}
        <div className="mt-2">
          <div className="d-flex align-items-center gap-2 mb-2">
            <FaHistory className="text-info" />
            <h6 className="mb-0 fw-bold text-white">Recent Gateway Dispatch Audit Trail</h6>
          </div>

          <div className="table-responsive rounded-3 border border-secondary border-opacity-25">
            <table className="table table-hover align-middle mb-0">
              <thead>
                <tr>
                  <th>Dispatch ID</th>
                  <th>Recipient Phone</th>
                  <th>Vehicle Plate</th>
                  <th>Challan Docket</th>
                  <th>Gateway Status</th>
                  <th className="text-end">Timestamp</th>
                </tr>
              </thead>
              <tbody>
                {logs.map((log) => (
                  <tr key={log.id}>
                    <td>
                      <code className="text-info">{log.id}</code>
                    </td>
                    <td>
                      <span className="font-monospace text-success">{log.recipient}</span>
                    </td>
                    <td>
                      <span className="badge bg-dark font-monospace border border-secondary text-info">
                        {log.plate}
                      </span>
                    </td>
                    <td>
                      <code className="text-info fw-bold font-monospace px-2 py-1 rounded" style={{ background: "rgba(2, 132, 199, 0.15)" }}>
                        {log.challanNo}
                      </code>
                    </td>
                    <td>
                      <span className="badge badge-soft-success font-monospace px-3 py-1">
                        <FaCheckCircle className="me-1 text-success" /> {log.status}
                      </span>
                    </td>
                    <td className="text-end text-light font-monospace small">{log.time}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  );
}

export default CitizenSmsGateway;

