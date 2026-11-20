import {
  FaDownload,
  FaDatabase,
  FaFileCsv,
  FaPrint,
  FaFileCode,
  FaFileAlt,
} from "react-icons/fa";

function ReportDownloads({ result, challans = [], vehicles = [] }) {
  if (!result && (!challans || challans.length === 0) && (!vehicles || vehicles.length === 0)) {
    return null;
  }

  const downloadJson = () => {
    const report = {
      system: "SafeTraffic AI Intelligent Enforcement Core v2.0",
      generated_at: new Date().toISOString(),
      evaluation_target: "University Final Year Project (FYP-I / FYP-II)",
      result: result || {},
      challans: challans || [],
      vehicles_monitored: vehicles || [],
    };

    const json = JSON.stringify(report, null, 2);
    const blob = new Blob([json], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = `safetraffic_dossier_${Date.now()}.json`;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    URL.revokeObjectURL(url);
  };

  const downloadCsv = () => {
    const rows = [
      ["Type", "Docket / ID", "Class", "Plate", "Speed", "Weight", "Fine_PKR", "Status", "Timestamp"],
    ];

    if (challans && challans.length > 0) {
      challans.forEach((c) => {
        rows.push([
          "Challan",
          c.challan_no,
          c.vehicle_type || "Vehicle",
          c.plate_number || "N/A",
          "-",
          "-",
          c.fine_amount || 0,
          c.status || "ISSUED",
          `"${c.timestamp || ""}"`,
        ]);
      });
    }

    if (vehicles && vehicles.length > 0) {
      vehicles.forEach((v) => {
        rows.push([
          "Vehicle",
          `#${v.track_id}`,
          v.class_name || v.vehicle_type || "Vehicle",
          v.plate_text || v.number_plate || "N/A",
          v.speed ? Number(v.speed).toFixed(1) : "-",
          v.estimated_weight ? `${v.estimated_weight}t` : "-",
          "-",
          v.overspeed ? "Overspeed" : "Compliant",
          "-",
        ]);
      });
    }

    const csvContent = rows.map((e) => e.join(",")).join("\n");
    const blob = new Blob([csvContent], { type: "text/csv;charset=utf-8;" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = `safetraffic_audit_log_${Date.now()}.csv`;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    URL.revokeObjectURL(url);
  };

  return (
    <div
      className="card shadow-lg mt-4 border-0"
      style={{
        background: "linear-gradient(135deg, rgba(15, 23, 42, 0.9) 0%, rgba(30, 41, 59, 0.8) 100%)",
        border: "1px solid rgba(255, 255, 255, 0.1)",
      }}
    >
      <div className="card-body p-4 d-flex flex-wrap align-items-center justify-content-between gap-3">
        <div className="d-flex align-items-center gap-3">
          <div
            className="p-3 rounded-3 text-info d-flex align-items-center justify-content-center"
            style={{ background: "rgba(56, 189, 248, 0.15)", width: "48px", height: "48px" }}
          >
            <FaDownload className="fs-4" />
          </div>
          <div>
            <h5 className="mb-1 fw-bold text-white">Forensic Audit & Report Exports</h5>
            <small className="text-muted">
              Export deep neural analysis dossiers, SQLite persistent audit database & CSV records for evaluation
            </small>
          </div>
        </div>

        <div className="d-flex gap-2 flex-wrap">
          <button
            type="button"
            className="btn btn-primary d-inline-flex align-items-center gap-2 px-3 py-2"
            onClick={downloadJson}
            style={{ fontSize: "0.85rem" }}
          >
            <FaFileCode /> JSON Dossier
          </button>

          <button
            type="button"
            className="btn btn-outline-info d-inline-flex align-items-center gap-2 px-3 py-2"
            onClick={downloadCsv}
            style={{ fontSize: "0.85rem" }}
          >
            <FaFileCsv /> CSV Export
          </button>

          <a
            href="/api/database/download"
            className="btn btn-outline-secondary text-light d-inline-flex align-items-center gap-2 px-3 py-2"
            style={{ fontSize: "0.85rem" }}
          >
            <FaDatabase /> SQLite DB
          </a>

          <button
            type="button"
            className="btn btn-outline-light d-inline-flex align-items-center gap-2 px-3 py-2"
            onClick={() => window.print()}
            style={{ fontSize: "0.85rem" }}
          >
            <FaPrint /> Print Briefing
          </button>
        </div>
      </div>
    </div>
  );
}

export default ReportDownloads;
