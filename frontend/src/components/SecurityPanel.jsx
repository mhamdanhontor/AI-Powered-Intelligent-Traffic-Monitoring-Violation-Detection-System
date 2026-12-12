import { useEffect, useState } from "react";
import { FaUserShield, FaHistory, FaMicrochip } from "react-icons/fa";
import api from "../api/api";
import { useAuth } from "../context/AuthContext";

function SecurityPanel() {
  const { user, hasRole } = useAuth();
  const [audit, setAudit] = useState([]);
  const [users, setUsers] = useState([]);
  const [edge, setEdge] = useState(null);
  const [message, setMessage] = useState("");

  const load = async () => {
    try {
      const auditRes = await api.get("/auth/audit", { params: { limit: 40 } });
      setAudit(auditRes.data || []);
      if (hasRole("admin", "auditor")) {
        const usersRes = await api.get("/auth/users");
        setUsers(usersRes.data || []);
      }
    } catch (err) {
      setMessage(err?.response?.data?.detail || "Security APIs require elevated role");
    }
  };

  const runBenchmark = async () => {
    setMessage("Running edge latency benchmark…");
    try {
      const { data } = await api.get("/edge/benchmark", { params: { iterations: 10 } });
      setEdge(data);
      setMessage("Benchmark complete");
    } catch (err) {
      setMessage(err?.response?.data?.detail || "Benchmark failed");
    }
  };

  const exportOnnx = async () => {
    setMessage("Exporting ONNX (may take a minute)…");
    try {
      const { data } = await api.post("/edge/export-onnx", null, { params: { model_name: "yolo11n.pt" } });
      setMessage(data.success ? `ONNX ready: ${data.onnx_path}` : data.error || "Export failed");
    } catch (err) {
      setMessage(err?.response?.data?.detail || "ONNX export failed");
    }
  };

  useEffect(() => {
    load();
  }, []);

  return (
    <div className="row g-4">
      <div className="col-lg-4">
        <div className="card border-0 h-100">
          <div className="card-header d-flex align-items-center gap-2 py-3">
            <FaUserShield className="text-info" />
            <h6 className="mb-0 fw-bold">Session & RBAC</h6>
          </div>
          <div className="card-body">
            <div className="mb-2"><span className="text-secondary small">User</span><div className="fw-bold">{user?.full_name || user?.username}</div></div>
            <div className="mb-2"><span className="text-secondary small">Role</span><div className="badge bg-info text-dark text-uppercase">{user?.role}</div></div>
            <div className="mb-3"><span className="text-secondary small">Email</span><div className="small">{user?.email || "—"}</div></div>
            {hasRole("admin") && (
              <div className="d-flex flex-column gap-2">
                <button className="btn btn-sm btn-outline-info" onClick={runBenchmark}>
                  <FaMicrochip className="me-1" /> Edge Benchmark
                </button>
                <button className="btn btn-sm btn-outline-warning" onClick={exportOnnx}>
                  Export ONNX
                </button>
              </div>
            )}
            {edge && (
              <div className="mt-3 small font-monospace text-secondary">
                FPS={edge.fps} · {edge.ms_per_frame} ms/frame
              </div>
            )}
            {message && <div className="alert alert-secondary mt-3 mb-0 py-2 small">{message}</div>}
          </div>
        </div>
      </div>

      <div className="col-lg-8">
        <div className="card border-0 mb-4">
          <div className="card-header d-flex align-items-center gap-2 py-3">
            <FaHistory className="text-warning" />
            <h6 className="mb-0 fw-bold">Audit Trail</h6>
          </div>
          <div className="card-body p-0" style={{ maxHeight: 320, overflow: "auto" }}>
            <table className="table table-dark table-sm mb-0">
              <thead>
                <tr className="small text-secondary">
                  <th>Time</th>
                  <th>User</th>
                  <th>Action</th>
                  <th>Resource</th>
                  <th>OK</th>
                </tr>
              </thead>
              <tbody>
                {audit.map((a) => (
                  <tr key={a.id}>
                    <td className="small">{a.timestamp}</td>
                    <td className="font-monospace small">{a.username}</td>
                    <td className="small">{a.action}</td>
                    <td className="small text-muted">{a.resource}</td>
                    <td>{a.success ? "✓" : "✗"}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        {users.length > 0 && (
          <div className="card border-0">
            <div className="card-header py-3">
              <h6 className="mb-0 fw-bold">Registered Officers</h6>
            </div>
            <div className="card-body p-0">
              <table className="table table-dark table-sm mb-0">
                <thead>
                  <tr className="small text-secondary">
                    <th>Username</th>
                    <th>Name</th>
                    <th>Role</th>
                    <th>Last Login</th>
                  </tr>
                </thead>
                <tbody>
                  {users.map((u) => (
                    <tr key={u.id}>
                      <td className="font-monospace">{u.username}</td>
                      <td>{u.full_name}</td>
                      <td className="text-uppercase small">{u.role}</td>
                      <td className="small">{u.last_login || "—"}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

export default SecurityPanel;
