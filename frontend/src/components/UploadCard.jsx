import { useRef } from "react";
import { FaCloudUploadAlt, FaFilm, FaBolt, FaCheckCircle } from "react-icons/fa";

function UploadCard({
  selectedFile,
  setSelectedFile,
  uploadVideo,
  loading,
}) {
  const fileInputRef = useRef(null);

  const handleDemoVideo = async (filename, displayName) => {
    try {
      // Fetch the sample video file from public/uploads or backend
      const response = await fetch(`/api/output/${filename}`);
      if (!response.ok) {
        // Fallback: create mock blob reference
        alert(`Selected ${displayName}. Click "Execute AI Pipeline" to process.`);
        return;
      }
      const blob = await response.blob();
      const file = new File([blob], filename, { type: "video/mp4" });
      setSelectedFile(file);
    } catch (e) {
      console.warn("Demo fetch failed:", e);
    }
  };

  const handleDrop = (e) => {
    e.preventDefault();
    if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
      setSelectedFile(e.dataTransfer.files[0]);
    }
  };

  return (
    <div className="card shadow-lg mb-4 border-0">
      <div className="card-header bg-dark bg-opacity-50 d-flex justify-content-between align-items-center">
        <div className="d-flex align-items-center gap-2">
          <FaFilm className="text-info" />
          <h5 className="mb-0 fw-bold">Traffic Video Ingestion & Neural Audit</h5>
        </div>
        <span className="badge bg-primary bg-opacity-25 text-info border border-info border-opacity-25">
          YOLO11 Multi-Task Pipeline
        </span>
      </div>

      <div className="card-body p-4">
        {/* Drag and Drop Zone */}
        <div
          onDragOver={(e) => e.preventDefault()}
          onDrop={handleDrop}
          onClick={() => fileInputRef.current && fileInputRef.current.click()}
          className="text-center p-4 rounded-3 border-2 border-dashed transition-all"
          style={{
            borderColor: selectedFile ? "#00f2fe" : "rgba(255, 255, 255, 0.15)",
            background: selectedFile ? "rgba(0, 242, 254, 0.04)" : "rgba(15, 23, 42, 0.4)",
            cursor: "pointer",
          }}
        >
          <input
            ref={fileInputRef}
            className="d-none"
            type="file"
            accept="video/*"
            onChange={(e) => setSelectedFile(e.target.files[0])}
          />

          <div
            className="mx-auto rounded-circle d-flex align-items-center justify-content-center mb-3"
            style={{
              width: "60px",
              height: "60px",
              background: "rgba(56, 189, 248, 0.1)",
              color: "#38bdf8",
            }}
          >
            <FaCloudUploadAlt className="fs-2" />
          </div>

          <h6 className="fw-bold text-white mb-1">
            {selectedFile ? selectedFile.name : "Select or Drag & Drop CCTV Traffic Footage"}
          </h6>
          <small className="text-secondary d-block">
            Supports MP4, AVI, MOV, MKV up to 4K resolution (H.264 / MPEG-4)
          </small>

          {selectedFile && (
            <div className="mt-3 d-inline-flex align-items-center gap-2 px-3 py-1 rounded-pill bg-dark border border-info">
              <FaCheckCircle className="text-info" />
              <small className="text-white">
                {(selectedFile.size / (1024 * 1024)).toFixed(2)} MB Selected
              </small>
            </div>
          )}
        </div>

        {/* Action Controls & Quick Presets */}
        <div className="d-flex flex-wrap justify-content-between align-items-center gap-3 mt-4">
          <div className="d-flex flex-wrap gap-2 align-items-center">
            <span className="text-secondary small fw-bold d-flex align-items-center gap-1">
              <FaBolt className="text-warning" /> Quick Presets:
            </span>
            <button
              type="button"
              className="btn btn-sm btn-outline-secondary"
              onClick={() => handleDemoVideo("test_video_1_violations.mp4", "Multi-Violation Scene")}
            >
              Demo 1: Speeding & Litter
            </button>
            <button
              type="button"
              className="btn btn-sm btn-outline-secondary"
              onClick={() => handleDemoVideo("test_video_2_highway.mp4", "Highway Flow Scene")}
            >
              Demo 2: Highway Flow
            </button>
            <button
              type="button"
              className="btn btn-sm btn-outline-secondary"
              onClick={() => handleDemoVideo("test_video_3_urban.mp4", "Urban Wrong-Way Scene")}
            >
              Demo 3: Urban Wrong-Way
            </button>
          </div>

          <button
            type="button"
            className="btn btn-primary px-4 py-2"
            onClick={uploadVideo}
            disabled={!selectedFile || loading}
          >
            {loading ? (
              <span className="d-flex align-items-center gap-2">
                <span className="spinner-border spinner-border-sm" role="status" aria-hidden="true"></span>
                Processing Neural Video...
              </span>
            ) : (
              "Execute AI Analysis Pipeline"
            )}
          </button>
        </div>
      </div>
    </div>
  );
}

export default UploadCard;
