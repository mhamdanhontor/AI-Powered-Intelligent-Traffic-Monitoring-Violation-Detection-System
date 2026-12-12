import {
  FaChartLine,
  FaVideo,
  FaMobileAlt,
  FaFileInvoiceDollar,
  FaExclamationTriangle,
  FaRoad,
  FaCar,
  FaSms,
  FaShieldAlt,
  FaCircle,
  FaMicrochip,
  FaDraftingCompass,
  FaFlask,
  FaChartArea,
  FaFingerprint,
  FaUserShield,
  FaThLarge,
} from "react-icons/fa";

function Sidebar({ activeTab, setActiveTab, challanCount = 0, violationCount = 0 }) {
  const groups = [
    {
      title: "SURVEILLANCE",
      items: [
        { id: "overview", label: "Executive Command", icon: FaChartLine },
        { id: "cctv", label: "CCTV Batch Audit", icon: FaVideo },
        { id: "live", label: "Mobile / Live Feed", icon: FaMobileAlt, isLive: true },
        { id: "multicam", label: "Multi-Camera Grid", icon: FaThLarge },
      ],
    },
    {
      title: "ENFORCEMENT",
      items: [
        { id: "challans", label: "E-Challan Registry", icon: FaFileInvoiceDollar, count: challanCount },
        { id: "violations", label: "Violations Feed", icon: FaExclamationTriangle, count: violationCount },
        { id: "evidence", label: "Evidence Packages", icon: FaFingerprint },
        { id: "potholes", label: "Road Surface Hazards", icon: FaRoad },
        { id: "vehicles", label: "Tracked Fleet", icon: FaCar },
        { id: "sms_gateway", label: "Citizen SMS Gateway", icon: FaSms },
      ],
    },
    {
      title: "RESEARCH & OPS",
      items: [
        { id: "calibration", label: "Homography Calibration", icon: FaDraftingCompass },
        { id: "evaluation", label: "Evaluation Suite", icon: FaFlask },
        { id: "congestion", label: "Congestion Forecast", icon: FaChartArea },
        { id: "security", label: "Security & Audit", icon: FaUserShield },
      ],
    },
  ];

  return (
    <div
      className="d-flex flex-column text-white p-3 border-end sidebar-shell"
      style={{
        width: "290px",
        minWidth: "290px",
        minHeight: "100vh",
        background: "rgba(10, 14, 23, 0.96)",
        borderColor: "rgba(255, 255, 255, 0.08) !important",
      }}
    >
      <div className="d-flex align-items-center gap-3 px-2 py-3 mb-3 border-bottom border-secondary border-opacity-25">
        <div
          className="rounded-3 d-flex align-items-center justify-content-center"
          style={{
            width: "44px",
            height: "44px",
            background: "linear-gradient(135deg, #00f2fe 0%, #4facfe 100%)",
            boxShadow: "0 0 16px rgba(0, 242, 254, 0.35)",
          }}
        >
          <FaShieldAlt className="text-dark fs-4" />
        </div>
        <div>
          <h6 className="mb-0 fw-bold text-white" style={{ letterSpacing: "0.04em" }}>
            SAFE-TRAFFIC AI
          </h6>
          <small className="text-muted d-flex align-items-center gap-1" style={{ fontSize: "0.72rem" }}>
            <FaCircle className="text-success" style={{ fontSize: "0.45rem" }} />
            ITS Core Engine v3.0
          </small>
        </div>
      </div>

      <div className="flex-grow-1 overflow-auto pe-1">
        {groups.map((group) => (
          <div key={group.title} className="mb-3">
            <small
              className="text-uppercase text-secondary fw-bold px-3 mb-2 d-block"
              style={{ fontSize: "0.68rem", letterSpacing: "0.1em" }}
            >
              {group.title}
            </small>
            <ul className="nav nav-pills flex-column gap-1">
              {group.items.map((item) => {
                const Icon = item.icon;
                const isActive = activeTab === item.id;
                return (
                  <li key={item.id} className="nav-item">
                    <button
                      type="button"
                      onClick={() => setActiveTab(item.id)}
                      className={`nav-link w-100 text-start d-flex align-items-center justify-content-between py-2 px-3 rounded-3 border-0 ${
                        isActive ? "text-white fw-bold shadow" : "text-secondary"
                      }`}
                      style={{
                        background: isActive
                          ? "linear-gradient(135deg, rgba(2, 132, 199, 0.6) 0%, rgba(3, 105, 161, 0.4) 100%)"
                          : "transparent",
                        borderLeft: isActive ? "3px solid #00f2fe" : "3px solid transparent",
                        cursor: "pointer",
                      }}
                    >
                      <div className="d-flex align-items-center gap-3">
                        <Icon className={isActive ? "text-info" : "text-secondary"} />
                        <span style={{ fontSize: "0.86rem" }}>{item.label}</span>
                      </div>
                      {item.isLive && (
                        <span className="badge bg-danger rounded-pill px-2 py-1" style={{ fontSize: "0.65rem" }}>
                          LIVE
                        </span>
                      )}
                      {item.count !== undefined && item.count > 0 && (
                        <span className="badge bg-secondary bg-opacity-50 text-white rounded-pill px-2" style={{ fontSize: "0.7rem" }}>
                          {item.count}
                        </span>
                      )}
                    </button>
                  </li>
                );
              })}
            </ul>
          </div>
        ))}
      </div>

      <div
        className="p-3 rounded-3 mt-2"
        style={{
          background: "rgba(15, 23, 42, 0.8)",
          border: "1px solid rgba(255, 255, 255, 0.08)",
          fontSize: "0.74rem",
        }}
      >
        <div className="d-flex align-items-center gap-2 mb-2 text-info fw-bold">
          <FaMicrochip />
          <span>NEURAL PIPELINE SPECS</span>
        </div>
        <div className="text-secondary d-flex justify-content-between mb-1">
          <span>Vision:</span> <strong className="text-white">YOLO11 + ONNX</strong>
        </div>
        <div className="text-secondary d-flex justify-content-between mb-1">
          <span>Tracker:</span> <strong className="text-white">ByteTrack MOT</strong>
        </div>
        <div className="text-secondary d-flex justify-content-between mb-1">
          <span>OCR:</span> <strong className="text-white">PaddleOCR + PK</strong>
        </div>
        <div className="text-secondary d-flex justify-content-between">
          <span>Security:</span> <strong className="text-success">JWT · RBAC · Audit</strong>
        </div>
      </div>
    </div>
  );
}

export default Sidebar;
