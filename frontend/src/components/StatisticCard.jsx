function StatisticCard({ title, value, color = "primary", subtitle = "Live Monitored", icon: Icon }) {
  const colorMap = {
    primary: { border: "#00f2fe", glow: "rgba(0, 242, 254, 0.25)", text: "#38bdf8" },
    danger: { border: "#ef4444", glow: "rgba(239, 68, 68, 0.25)", text: "#f87171" },
    warning: { border: "#f59e0b", glow: "rgba(245, 158, 11, 0.25)", text: "#fbbf24" },
    success: { border: "#10b981", glow: "rgba(16, 185, 129, 0.25)", text: "#34d399" },
    info: { border: "#06b6d4", glow: "rgba(6, 182, 212, 0.25)", text: "#22d3ee" },
    dark: { border: "#a855f7", glow: "rgba(168, 85, 247, 0.25)", text: "#c084fc" },
  };

  const scheme = colorMap[color] || colorMap.primary;

  return (
    <div className="col-xl-3 col-lg-3 col-md-6 col-sm-6">
      <div
        className="card h-100 p-3 position-relative overflow-hidden"
        style={{
          borderBottom: `3px solid ${scheme.border}`,
          boxShadow: `0 8px 24px ${scheme.glow}`,
        }}
      >
        <div className="d-flex justify-content-between align-items-start mb-2">
          <span className="text-secondary fw-semibold text-uppercase" style={{ fontSize: "0.74rem", letterSpacing: "0.08em" }}>
            {title}
          </span>
          {Icon && (
            <div
              className="p-2 rounded-2"
              style={{
                background: "rgba(255, 255, 255, 0.05)",
                color: scheme.text,
              }}
            >
              <Icon style={{ fontSize: "1rem" }} />
            </div>
          )}
        </div>

        <div className="d-flex align-items-baseline gap-2 mt-1">
          <h2 className="mb-0 fw-bold" style={{ color: "#fff", fontSize: "1.9rem", fontFamily: "JetBrains Mono, monospace" }}>
            {value ?? 0}
          </h2>
        </div>

        <div className="mt-2 pt-2 border-top border-secondary border-opacity-10 d-flex justify-content-between align-items-center">
          <small className="text-muted" style={{ fontSize: "0.72rem" }}>
            {subtitle}
          </small>
          <span className="badge rounded-pill" style={{ background: "rgba(255,255,255,0.06)", color: scheme.text, fontSize: "0.65rem" }}>
            Active
          </span>
        </div>
      </div>
    </div>
  );
}

export default StatisticCard;
