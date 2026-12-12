import { useState, useEffect, useRef } from "react";
import Layout from "../components/Layout";
import UploadCard from "../components/UploadCard";
import ProgressCard from "../components/ProgressCard";
import StatisticsGrid from "../components/StatisticsGrid";
import VideoResult from "../components/VideoResult";
import ReportDownloads from "../components/ReportDownloads";
import useUpload from "../hooks/useUpload";
import ViolationTable from "../components/ViolationTable";
import VehicleTable from "../components/VehicleTable";
import ChallanTable from "../components/ChallanTable";
import PotholeTable from "../components/PotholeTable";
import LiveStreamCard from "../components/LiveStreamCard";
import AnalyticsCharts from "../components/AnalyticsCharts";
import CitizenSmsGateway from "../components/CitizenSmsGateway";
import CalibrationPanel from "../components/CalibrationPanel";
import EvaluationPanel from "../components/EvaluationPanel";
import CongestionPanel from "../components/CongestionPanel";
import MultiCameraPanel from "../components/MultiCameraPanel";
import EvidencePanel from "../components/EvidencePanel";
import SecurityPanel from "../components/SecurityPanel";
import {
  FaVideo,
  FaFileInvoiceDollar,
  FaCheckCircle,
} from "react-icons/fa";

function Dashboard() {
  const [activeTab, setActiveTab] = useState("overview");
  const [searchQuery, setSearchQuery] = useState("");
  const [audioEnabled, setAudioEnabled] = useState(false);
  const prevViolationCount = useRef(0);

  const {
    selectedFile,
    setSelectedFile,
    uploadVideo,
    loading,
    progress,
    result,
    statistics,
    vehicles,
    challans,
    potholes,
    violations,
    fetchInitialData,
  } = useUpload();

  const violationList = (violations && violations.length > 0) ? violations : (result?.violations || []);
  const challanList = challans || [];
  const vehicleList = vehicles || [];
  const potholeList = potholes || [];

  // Polling hook to keep dashboard live with mobile camera / database updates
  useEffect(() => {
    const timer = setInterval(() => {
      fetchInitialData();
    }, 2500);
    return () => clearInterval(timer);
  }, []);

  // Dual-tone buzzer synthesizer via Web Audio API
  const playAlertBuzzer = () => {
    if (!audioEnabled) return;
    try {
      const AudioCtx = window.AudioContext || window.webkitAudioContext;
      if (!AudioCtx) return;
      const ctx = new AudioCtx();
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();

      osc.type = "sawtooth";
      osc.frequency.setValueAtTime(800, ctx.currentTime);
      osc.frequency.exponentialRampToValueAtTime(1400, ctx.currentTime + 0.15);

      gain.gain.setValueAtTime(0.2, ctx.currentTime);
      gain.gain.exponentialRampToValueAtTime(0.01, ctx.currentTime + 0.3);

      osc.connect(gain);
      gain.connect(ctx.destination);

      osc.start();
      osc.stop(ctx.currentTime + 0.3);
    } catch {
      // AudioContext policy blocked or unsupported
    }
  };

  // Trigger sound when new violations appear
  useEffect(() => {
    if (violationList.length > prevViolationCount.current) {
      playAlertBuzzer();
    }
    prevViolationCount.current = violationList.length;
  }, [violationList.length, audioEnabled]);

  return (
    <Layout
      activeTab={activeTab}
      setActiveTab={setActiveTab}
      challanCount={challanList.length}
      violationCount={violationList.length}
      onSearch={(q) => setSearchQuery(q)}
      audioEnabled={audioEnabled}
      setAudioEnabled={setAudioEnabled}
    >
      {/* Dynamic Module Sub-Header */}
      <div className="d-flex justify-content-between align-items-center mb-4 flex-wrap gap-3">
        <div>
          <div className="d-flex align-items-center gap-2 mb-1">
            <span className="badge bg-info text-dark font-monospace text-uppercase" style={{ fontSize: "0.72rem" }}>
              FYP BUILD 3.0 · SECURE
            </span>
            <span className="text-secondary small font-monospace">• MULTI-MODULE ITS</span>
          </div>
          <h2 className="mb-1 text-white fw-bold tracking-tight">
            {activeTab === "overview" && "Executive Command Center"}
            {activeTab === "cctv" && "CCTV Video Batch Processing & Forensics"}
            {activeTab === "live" && "Real-Time Mobile Camera / RTSP Surveillance"}
            {activeTab === "multicam" && "Multi-Camera City Command Grid"}
            {activeTab === "challans" && "Automated E-Challan Issuance Registry"}
            {activeTab === "violations" && "Traffic Infractions & Hazard Intelligence"}
            {activeTab === "evidence" && "Tamper-Evident Evidence Vault"}
            {activeTab === "potholes" && "Road Surface Health & Crater Telemetry"}
            {activeTab === "vehicles" && "Tracked Vehicles Fleet & Speed Telemetry"}
            {activeTab === "sms_gateway" && "Citizen Notification & Excise Integration"}
            {activeTab === "calibration" && "Homography Speed Calibration Lab"}
            {activeTab === "evaluation" && "Formal Evaluation & Benchmark Suite"}
            {activeTab === "congestion" && "Predictive Congestion Analytics"}
            {activeTab === "security" && "Security, RBAC & Audit Control"}
          </h2>
          <p className="text-muted mb-0 small">
            YOLO11 · ByteTrack · Homography Speed · ALPR · Red-Light · Triple-Riding · Near-Miss · Evidence Hash · JWT RBAC
          </p>
        </div>

        {/* Quick Mode Jump Pill Buttons */}
        <div className="d-flex align-items-center gap-2 flex-wrap">
          <button
            type="button"
            className={`btn btn-sm d-flex align-items-center gap-2 px-3 py-2 rounded-3 border ${
              activeTab === "cctv" ? "btn-primary text-white" : "btn-outline-secondary text-light"
            }`}
            onClick={() => setActiveTab("cctv")}
          >
            <FaVideo /> CCTV Batch
          </button>
          <button
            type="button"
            className={`btn btn-sm d-flex align-items-center gap-2 px-3 py-2 rounded-3 border ${
              activeTab === "live" ? "btn-danger text-white shadow" : "btn-outline-secondary text-light"
            }`}
            onClick={() => setActiveTab("live")}
          >
            <span className="pulse-live" /> Mobile Live
          </button>
        </div>
      </div>

      {/* =========================================================================
          TAB 1: EXECUTIVE COMMAND OVERVIEW
          ========================================================================= */}
      {activeTab === "overview" && (
        <div className="fade-in">
          {/* Key KPI Cards */}
          <StatisticsGrid statistics={statistics} />

          {/* Graphical Analytics Charts (Recharts) */}
          <AnalyticsCharts statistics={statistics} vehicles={vehicleList} />
          <CongestionPanel />

          {/* Quick CCTV Upload Action Card directly on Overview */}
          <div className="row g-4 mt-1">
            <div className="col-12 col-xl-7">
              <UploadCard
                selectedFile={selectedFile}
                setSelectedFile={setSelectedFile}
                uploadVideo={uploadVideo}
                loading={loading}
              />
              <ProgressCard loading={loading} progress={progress} />
              <VideoResult result={result} />
            </div>

            <div className="col-12 col-xl-5">
              {/* Mini Recent Challans Feed */}
              <div className="card h-100 border-0" style={{ background: "var(--bg-card)" }}>
                <div className="card-header d-flex justify-content-between align-items-center py-3">
                  <div className="d-flex align-items-center gap-2">
                    <FaFileInvoiceDollar className="text-warning fs-5" />
                    <h6 className="mb-0 fw-bold text-white">Latest Citations Issued</h6>
                  </div>
                  <button
                    type="button"
                    className="btn btn-sm btn-link text-info p-0 text-decoration-none"
                    onClick={() => setActiveTab("challans")}
                  >
                    View All ({challanList.length}) →
                  </button>
                </div>
                <div className="card-body p-3">
                  {challanList.length === 0 ? (
                    <div className="text-center py-4 text-muted small">
                      <FaCheckCircle className="text-success fs-3 mb-2 d-block mx-auto" />
                      No citations recorded in current session. Run a demo video to trigger automated tickets.
                    </div>
                  ) : (
                    <div className="d-flex flex-column gap-2">
                      {challanList.slice(0, 5).map((ch, idx) => (
                        <div
                          key={idx}
                          className="p-2 rounded-3 d-flex justify-content-between align-items-center"
                          style={{ background: "rgba(255, 255, 255, 0.03)", border: "1px solid rgba(255, 255, 255, 0.05)" }}
                        >
                          <div>
                            <span className="font-monospace fw-bold text-info small d-block">
                              {ch.challan_no}
                            </span>
                            <small className="text-muted">
                              {ch.plate_number && ch.plate_number !== "UNKNOWN" ? ch.plate_number : "Target Vehicle"} •{" "}
                              {(ch.violation_type || "").replace("_", " ").toUpperCase()}
                            </small>
                          </div>
                          <div className="text-end">
                            <span className="text-danger fw-bold font-monospace small d-block">
                              PKR {Number(ch.fine_amount || 0).toLocaleString()}
                            </span>
                            <small className="text-warning" style={{ fontSize: "0.68rem" }}>
                              {ch.status || "ISSUED"}
                            </small>
                          </div>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              </div>
            </div>
          </div>

          {/* Quick Summary Tables */}
          <ViolationTable violations={violationList} />
          <ChallanTable challans={challanList} />
          <ReportDownloads result={result} challans={challanList} vehicles={vehicleList} />
        </div>
      )}

      {/* =========================================================================
          TAB 2: CCTV BATCH PROCESSING
          ========================================================================= */}
      {activeTab === "cctv" && (
        <div className="fade-in">
          <UploadCard
            selectedFile={selectedFile}
            setSelectedFile={setSelectedFile}
            uploadVideo={uploadVideo}
            loading={loading}
          />
          <ProgressCard loading={loading} progress={progress} />

          {result && (
            <div
              className="alert d-flex align-items-center justify-content-between mt-4 py-3 px-4"
              style={{
                background: "rgba(16, 185, 129, 0.15)",
                border: "1px solid rgba(16, 185, 129, 0.4)",
                borderRadius: "12px",
              }}
            >
              <div className="d-flex align-items-center gap-3">
                <FaCheckCircle className="text-success fs-4" />
                <div>
                  <strong className="text-white d-block">Inference Pipeline Successfully Completed!</strong>
                  <small className="text-muted">
                    Telemetry bounding boxes, tracking vectors, OCR plate crops, and citations compiled.
                  </small>
                </div>
              </div>
              <span className="badge bg-success font-monospace px-3 py-2">
                {result.violations?.length || 0} Infractions Recorded
              </span>
            </div>
          )}

          <VideoResult result={result} />
          <StatisticsGrid statistics={statistics} />
          <ViolationTable violations={violationList} />
          <ChallanTable challans={challanList} />
          <PotholeTable potholes={potholeList} />
          <VehicleTable vehicles={vehicleList} />
          <ReportDownloads result={result} challans={challanList} vehicles={vehicleList} />
        </div>
      )}

      {/* =========================================================================
          TAB 3: MOBILE LIVE STREAM / RTSP FEED
          ========================================================================= */}
      {activeTab === "live" && (
        <div className="fade-in">
          <LiveStreamCard />
          <ChallanTable challans={challanList} />
          <ViolationTable violations={violationList} />
        </div>
      )}

      {/* =========================================================================
          TAB 4: E-CHALLAN REGISTRY
          ========================================================================= */}
      {activeTab === "challans" && (
        <div className="fade-in">
          <ChallanTable challans={challanList} />
          <CitizenSmsGateway challans={challanList} />
        </div>
      )}

      {/* =========================================================================
          TAB 5: VIOLATIONS FEED
          ========================================================================= */}
      {activeTab === "violations" && (
        <div className="fade-in">
          <ViolationTable violations={violationList} />
        </div>
      )}

      {/* =========================================================================
          TAB 6: ROAD SURFACE HAZARDS / POTHOLES
          ========================================================================= */}
      {activeTab === "potholes" && (
        <div className="fade-in">
          <PotholeTable potholes={potholeList} />
        </div>
      )}

      {/* =========================================================================
          TAB 7: TRACKED VEHICLES FLEET
          ========================================================================= */}
      {activeTab === "vehicles" && (
        <div className="fade-in">
          <VehicleTable vehicles={vehicleList} />
        </div>
      )}

      {/* =========================================================================
          TAB 8: CITIZEN SMS & EXCISE GATEWAY
          ========================================================================= */}
      {activeTab === "sms_gateway" && (
        <div className="fade-in">
          <CitizenSmsGateway challans={challanList} />
        </div>
      )}

      {activeTab === "multicam" && (
        <div className="fade-in">
          <MultiCameraPanel />
        </div>
      )}

      {activeTab === "evidence" && (
        <div className="fade-in">
          <EvidencePanel />
        </div>
      )}

      {activeTab === "calibration" && (
        <div className="fade-in">
          <CalibrationPanel />
        </div>
      )}

      {activeTab === "evaluation" && (
        <div className="fade-in">
          <EvaluationPanel />
        </div>
      )}

      {activeTab === "congestion" && (
        <div className="fade-in">
          <CongestionPanel />
        </div>
      )}

      {activeTab === "security" && (
        <div className="fade-in">
          <SecurityPanel />
        </div>
      )}
    </Layout>
  );
}

export default Dashboard;
