import { useState, useEffect } from "react";
import {
  FaClock,
  FaVolumeUp,
  FaVolumeMute,
  FaSearch,
  FaCheckCircle,
  FaSignOutAlt,
  FaUserShield,
} from "react-icons/fa";
import { useAuth } from "../context/AuthContext";

function Navbar({ onSearch, audioEnabled, setAudioEnabled }) {
  const { user, logout } = useAuth();
  const [time, setTime] = useState(new Date().toLocaleTimeString());
  const [date] = useState(
    new Date().toLocaleDateString("en-US", {
      weekday: "short",
      month: "short",
      day: "numeric",
      year: "numeric",
    })
  );

  useEffect(() => {
    const timer = setInterval(() => {
      setTime(new Date().toLocaleTimeString());
    }, 1000);
    return () => clearInterval(timer);
  }, []);

  return (
    <nav
      className="navbar navbar-expand px-4 py-3 border-bottom"
      style={{
        background: "rgba(15, 23, 42, 0.75)",
        backdropFilter: "blur(12px)",
        borderColor: "rgba(255, 255, 255, 0.08) !important",
      }}
    >
      <div className="container-fluid p-0 d-flex justify-content-between align-items-center">
        <div className="d-flex align-items-center gap-3">
          <div className="input-group" style={{ width: "320px" }}>
            <span
              className="input-group-text bg-dark border-secondary text-secondary"
              style={{ borderColor: "rgba(255, 255, 255, 0.12)" }}
            >
              <FaSearch />
            </span>
            <input
              type="text"
              className="form-control"
              placeholder="Search Plate #, Track ID, Offense..."
              onChange={(e) => onSearch && onSearch(e.target.value)}
              style={{ fontSize: "0.85rem" }}
            />
          </div>

          <div
            className="d-none d-lg-flex align-items-center gap-2 px-3 py-1 rounded-pill"
            style={{
              background: "rgba(16, 185, 129, 0.12)",
              border: "1px solid rgba(16, 185, 129, 0.3)",
            }}
          >
            <FaCheckCircle className="text-success" style={{ fontSize: "0.8rem" }} />
            <small className="text-success fw-bold" style={{ fontSize: "0.78rem" }}>
              AI INFERENCE: ONLINE · SECURE SESSION
            </small>
          </div>
        </div>

        <div className="d-flex align-items-center gap-3">
          <button
            type="button"
            className={`btn btn-sm d-flex align-items-center gap-2 px-3 py-2 rounded-3 border ${
              audioEnabled ? "btn-outline-info text-info" : "btn-outline-secondary text-secondary"
            }`}
            onClick={() => setAudioEnabled(!audioEnabled)}
            style={{ borderColor: "rgba(255, 255, 255, 0.15)", fontSize: "0.82rem" }}
            title="Toggle Audio Buzzer on Detected Violations"
          >
            {audioEnabled ? <FaVolumeUp /> : <FaVolumeMute />}
            <span className="d-none d-md-inline">
              {audioEnabled ? "Buzzer Alert: ON" : "Buzzer Alert: OFF"}
            </span>
          </button>

          <div
            className="d-flex align-items-center gap-2 px-3 py-2 rounded-3"
            style={{
              background: "rgba(15, 23, 42, 0.9)",
              border: "1px solid rgba(255, 255, 255, 0.1)",
              fontFamily: "JetBrains Mono, monospace",
            }}
          >
            <FaClock className="text-info" />
            <div className="text-end" style={{ lineHeight: "1.2" }}>
              <div className="fw-bold text-white" style={{ fontSize: "0.85rem" }}>
                {time}
              </div>
              <div className="text-secondary" style={{ fontSize: "0.68rem" }}>
                {date}
              </div>
            </div>
          </div>

          <div
            className="d-flex align-items-center gap-2 px-3 py-2 rounded-3"
            style={{
              background: "rgba(15, 23, 42, 0.9)",
              border: "1px solid rgba(255, 255, 255, 0.1)",
            }}
          >
            <FaUserShield className="text-info" />
            <div className="text-end" style={{ lineHeight: "1.15" }}>
              <div className="fw-bold text-white" style={{ fontSize: "0.8rem" }}>
                {user?.full_name || user?.username || "Officer"}
              </div>
              <div className="text-info text-uppercase" style={{ fontSize: "0.65rem" }}>
                {user?.role || "guest"}
              </div>
            </div>
          </div>

          <button
            type="button"
            className="btn btn-sm btn-outline-secondary text-light"
            onClick={logout}
            title="Secure logout"
          >
            <FaSignOutAlt />
          </button>
        </div>
      </div>
    </nav>
  );
}

export default Navbar;
