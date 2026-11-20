function ProgressCard({ loading, progress }) {
  if (!loading) return null;

  return (
    <div className="card shadow-lg mb-4 border-info border-opacity-50">
      <div className="card-body p-4">
        <div className="d-flex justify-content-between align-items-center mb-2">
          <div className="d-flex align-items-center gap-2">
            <span className="spinner-grow spinner-grow-sm text-info" role="status"></span>
            <h6 className="mb-0 fw-bold text-white">
              Neural Processing in Progress...
            </h6>
          </div>
          <span className="badge bg-info text-dark font-monospace fw-bold fs-6">
            {progress < 100 ? `Uploading: ${progress}%` : "Inference & Tracking: Active"}
          </span>
        </div>

        {/* Animated Progress Bar */}
        <div className="progress mt-3 rounded-pill" style={{ height: "12px", background: "rgba(15, 23, 42, 0.8)" }}>
          <div
            className="progress-bar progress-bar-striped progress-bar-animated"
            style={{
              width: `${Math.max(5, progress)}%`,
              background: "linear-gradient(90deg, #00f2fe 0%, #4facfe 100%)",
              boxShadow: "0 0 14px rgba(0, 242, 254, 0.6)",
            }}
          ></div>
        </div>

        {/* Processing Sub-Stages Status */}
        <div className="row g-2 mt-3 pt-2 border-top border-secondary border-opacity-10 text-secondary" style={{ fontSize: "0.78rem" }}>
          <div className="col-md-3">
            <span className="text-info fw-bold">✓ 1.</span> YOLO11 Vehicle & Helmet Detection
          </div>
          <div className="col-md-3">
            <span className="text-info fw-bold">✓ 2.</span> ByteTrack Trajectory Mapping
          </div>
          <div className="col-md-3">
            <span className="text-info fw-bold">✓ 3.</span> Pothole, Littering & Overweight Audit
          </div>
          <div className="col-md-3">
            <span className="text-info fw-bold">✓ 4.</span> Automated E-Challan Database Persistence
          </div>
        </div>
      </div>
    </div>
  );
}

export default ProgressCard;
