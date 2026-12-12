import { useEffect, useState } from "react";
import { FaChartArea } from "react-icons/fa";
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  CartesianGrid,
} from "recharts";
import api from "../api/api";

function CongestionPanel() {
  const [forecast, setForecast] = useState(null);
  const [error, setError] = useState("");

  const load = async () => {
    try {
      const { data } = await api.get("/congestion/forecast", { params: { horizon: 8 } });
      setForecast(data);
    } catch (err) {
      setError(err?.response?.data?.detail || "Unable to load forecast");
    }
  };

  useEffect(() => {
    load();
    const t = setInterval(load, 8000);
    return () => clearInterval(t);
  }, []);

  const chartData = [
    ...(forecast?.history || []).map((h, i) => ({
      label: `H${i}`,
      count: h.vehicle_count,
      type: "history",
    })),
    ...(forecast?.predictions || []).map((p, i) => ({
      label: `F${i + 1}`,
      count: p,
      type: "forecast",
    })),
  ];

  return (
    <div className="card border-0 mb-4">
      <div className="card-header d-flex justify-content-between align-items-center py-3">
        <div className="d-flex align-items-center gap-2">
          <FaChartArea className="text-success" />
          <h6 className="mb-0 fw-bold">Predictive Congestion Analytics</h6>
        </div>
        <button className="btn btn-sm btn-outline-info" onClick={load}>
          Refresh
        </button>
      </div>
      <div className="card-body">
        {error && <div className="alert alert-warning py-2 small">{error}</div>}
        <div className="d-flex gap-3 flex-wrap mb-3 small">
          <span className="badge bg-secondary">Trend: {forecast?.trend || "—"}</span>
          <span className="badge bg-warning text-dark">Peak risk: {forecast?.peak_hour_risk || "—"}</span>
          <span className="badge bg-info text-dark">Method: {forecast?.method || "—"}</span>
        </div>
        <div style={{ width: "100%", height: 260 }}>
          <ResponsiveContainer>
            <LineChart data={chartData}>
              <CartesianGrid stroke="rgba(255,255,255,0.08)" />
              <XAxis dataKey="label" stroke="#64748b" />
              <YAxis stroke="#64748b" />
              <Tooltip
                contentStyle={{ background: "#0f172a", border: "1px solid #334155" }}
              />
              <Line type="monotone" dataKey="count" stroke="#00f2fe" strokeWidth={2} dot={false} />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  );
}

export default CongestionPanel;
