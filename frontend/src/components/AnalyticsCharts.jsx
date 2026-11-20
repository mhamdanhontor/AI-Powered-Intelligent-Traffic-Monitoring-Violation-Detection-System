import {
    PieChart, Pie, Cell, Tooltip, Legend, ResponsiveContainer,
    BarChart, Bar, XAxis, YAxis, CartesianGrid
} from "recharts";

const COLORS = [
    "#dc3545", // Red - Overspeed
    "#ffc107", // Yellow - Wrong Way
    "#fd7e14", // Orange - No Helmet
    "#6f42c1", // Purple - Overweight
    "#20c997", // Teal - Pothole
    "#343a40", // Dark - Littering
];

function AnalyticsCharts({ statistics, vehicles }) {
    if (!statistics && (!vehicles || vehicles.length === 0)) {
        return null;
    }

    // Prepare Violation Pie Data
    const violationData = [
        { name: "Overspeed", value: statistics?.overspeed || 0 },
        { name: "Wrong Way", value: statistics?.wrongWay || 0 },
        { name: "No Helmet", value: statistics?.noHelmet || 0 },
        { name: "Overweight", value: statistics?.overweight || 0 },
        { name: "Potholes", value: statistics?.pothole || 0 },
        { name: "Littering", value: statistics?.littering || 0 },
    ].filter(item => item.value > 0);

    // Prepare Vehicle Class Breakdown Bar Data
    const classCounts = {};
    if (vehicles && vehicles.length > 0) {
        vehicles.forEach(v => {
            const cls = (v.class_name || v.vehicle_type || "Other").toUpperCase();
            classCounts[cls] = (classCounts[cls] || 0) + 1;
        });
    }

    const vehicleData = Object.entries(classCounts).map(([cls, count]) => ({
        class: cls,
        count: count,
    }));

    return (
        <div className="card shadow-sm mt-4">
            <div className="card-header bg-dark text-white d-flex justify-content-between align-items-center">
                <h5 className="mb-0">📊 Smart City Traffic Analytics & Violation Insights</h5>
                <span className="badge bg-primary">AI Telemetry</span>
            </div>

            <div className="card-body">
                <div className="row g-4">
                    {/* Violation Distribution Pie Chart */}
                    <div className="col-lg-6">
                        <h6 className="fw-bold text-center text-muted mb-3">Violation Incident Distribution</h6>
                        {violationData.length > 0 ? (
                            <div style={{ height: 280 }}>
                                <ResponsiveContainer width="100%" height="100%">
                                    <PieChart>
                                        <Pie
                                            data={violationData}
                                            cx="50%"
                                            cy="50%"
                                            innerRadius={60}
                                            outerRadius={95}
                                            paddingAngle={4}
                                            dataKey="value"
                                            label={({ name, percent }) => `${name} (${(percent * 100).toFixed(0)}%)`}
                                        >
                                            {violationData.map((entry, index) => (
                                                <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                                            ))}
                                        </Pie>
                                        <Tooltip formatter={(value) => [`${value} Incidents`, "Count"]} />
                                        <Legend verticalAlign="bottom" height={36} />
                                    </PieChart>
                                </ResponsiveContainer>
                            </div>
                        ) : (
                            <div className="text-center text-muted py-5">
                                No violations recorded yet to plot chart.
                            </div>
                        )}
                    </div>

                    {/* Vehicle Classification Bar Chart */}
                    <div className="col-lg-6">
                        <h6 className="fw-bold text-center text-muted mb-3">Vehicle Class Distribution</h6>
                        {vehicleData.length > 0 ? (
                            <div style={{ height: 280 }}>
                                <ResponsiveContainer width="100%" height="100%">
                                    <BarChart data={vehicleData} margin={{ top: 10, right: 20, left: 0, bottom: 20 }}>
                                        <CartesianGrid strokeDasharray="3 3" />
                                        <XAxis dataKey="class" />
                                        <YAxis allowDecimals={false} />
                                        <Tooltip />
                                        <Bar dataKey="count" fill="#0d6efd" radius={[4, 4, 0, 0]} name="Vehicles" />
                                    </BarChart>
                                </ResponsiveContainer>
                            </div>
                        ) : (
                            <div className="text-center text-muted py-5">
                                No vehicle classification telemetry recorded yet.
                            </div>
                        )}
                    </div>
                </div>
            </div>
        </div>
    );
}

export default AnalyticsCharts;
