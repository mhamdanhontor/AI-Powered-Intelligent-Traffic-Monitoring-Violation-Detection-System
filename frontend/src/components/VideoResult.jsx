import { FaDownload, FaPlayCircle, FaCheckDouble } from "react-icons/fa";

function VideoResult({ result }) {
  if (!result || !result.output_video) {
    return null;
  }

  const filename =
    result.output_filename ||
    result.output_video
      .split("\\")
      .pop()
      .split("/")
      .pop();

  const videoUrl = result.video_url || `/api/output/${encodeURIComponent(filename)}`;

  return (
    <div className="card shadow-lg mb-4 border-0">
      <div className="card-header bg-dark bg-opacity-75 d-flex justify-content-between align-items-center">
        <div className="d-flex align-items-center gap-2">
          <FaPlayCircle className="text-info" />
          <h5 className="mb-0 fw-bold">Neural Annotated Video Player</h5>
        </div>
        <div className="d-flex align-items-center gap-2">
          <span className="badge bg-success bg-opacity-25 text-success border border-success border-opacity-25">
            <FaCheckDouble className="me-1" />
            Encoded: H.264 FastStart
          </span>
        </div>
      </div>

      <div className="card-body p-4">
        {/* Video Player Container */}
        <div
          className="ratio ratio-16x9 rounded-3 overflow-hidden shadow"
          style={{
            border: "1px solid rgba(255, 255, 255, 0.12)",
            background: "#000",
          }}
        >
          <video controls preload="auto" className="w-100 h-100">
            <source src={videoUrl} type="video/mp4" />
            Your browser does not support HTML5 video playback.
          </video>
        </div>

        {/* Video Controls & Telemetry */}
        <div className="d-flex flex-wrap justify-content-between align-items-center gap-3 mt-4 pt-2 border-top border-secondary border-opacity-10">
          <div className="text-secondary small">
            <span>Embedded Visuals:</span>{" "}
            <strong className="text-white">
              Counting Line, Speed Badges, Helmet Status, Overweight Banners, Potholes & Litter Trajectories
            </strong>
          </div>

          <a
            href={videoUrl}
            className="btn btn-outline-info d-flex align-items-center gap-2 px-3 py-2 rounded-3"
            download={`AI_Traffic_Annotated_${filename}`}
          >
            <FaDownload />
            Download Annotated MP4
          </a>
        </div>
      </div>
    </div>
  );
}

export default VideoResult;
