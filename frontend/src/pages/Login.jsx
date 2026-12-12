import { useState } from "react";
import { FaShieldAlt, FaLock, FaUser, FaSatelliteDish } from "react-icons/fa";
import { useAuth } from "../context/AuthContext";

function Login() {
  const { login, loading, error } = useAuth();
  const [username, setUsername] = useState("admin");
  const [password, setPassword] = useState("Admin@Traffic2026");

  const onSubmit = async (e) => {
    e.preventDefault();
    await login(username.trim(), password);
  };

  return (
    <div className="login-shell">
      <div className="login-backdrop" />
      <div className="login-panel fade-in">
        <div className="d-flex align-items-center gap-3 mb-4">
          <div className="login-badge">
            <FaShieldAlt />
          </div>
          <div>
            <h1 className="login-brand mb-0">SAFE-TRAFFIC AI</h1>
            <p className="text-muted mb-0 small">
              Intelligent Enforcement Command Center · FYP Build 3.0
            </p>
          </div>
        </div>

        <form onSubmit={onSubmit} className="d-flex flex-column gap-3">
          <div>
            <label className="form-label text-secondary small">Officer ID</label>
            <div className="input-group">
              <span className="input-group-text bg-dark border-secondary text-info">
                <FaUser />
              </span>
              <input
                className="form-control bg-dark text-white border-secondary"
                value={username}
                onChange={(e) => setUsername(e.target.value)}
                autoComplete="username"
                required
              />
            </div>
          </div>
          <div>
            <label className="form-label text-secondary small">Access Key</label>
            <div className="input-group">
              <span className="input-group-text bg-dark border-secondary text-info">
                <FaLock />
              </span>
              <input
                type="password"
                className="form-control bg-dark text-white border-secondary"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                autoComplete="current-password"
                required
              />
            </div>
          </div>

          {error && (
            <div className="alert alert-danger py-2 mb-0" style={{ fontSize: "0.85rem" }}>
              {error}
            </div>
          )}

          <button
            type="submit"
            className="btn btn-info fw-bold text-dark py-2"
            disabled={loading}
          >
            {loading ? "Authenticating…" : "Enter Command Center"}
          </button>
        </form>

        <div className="mt-4 p-3 rounded-3" style={{ background: "rgba(15,23,42,0.7)", border: "1px solid rgba(255,255,255,0.08)" }}>
          <div className="d-flex align-items-center gap-2 text-info small fw-bold mb-2">
            <FaSatelliteDish /> Demo Credentials
          </div>
          <div className="small text-secondary font-monospace">
            admin / Admin@Traffic2026<br />
            officer / Officer@Traffic2026<br />
            viewer / Viewer@Traffic2026<br />
            auditor / Auditor@Traffic2026
          </div>
        </div>
      </div>
    </div>
  );
}

export default Login;
