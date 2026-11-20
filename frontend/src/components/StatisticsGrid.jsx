import StatisticCard from "./StatisticCard";
import {
  FaCar,
  FaTachometerAlt,
  FaDirections,
  FaHardHat,
  FaWeightHanging,
  FaRoad,
  FaTrashAlt,
  FaFileInvoiceDollar,
} from "react-icons/fa";

function StatisticsGrid({ statistics }) {
  if (!statistics) return null;

  return (
    <div className="row g-3 mb-4">
      <StatisticCard
        title="Fleet Detected"
        value={statistics.totalVehicles}
        color="primary"
        subtitle="Unique Tracked IDs"
        icon={FaCar}
      />
      <StatisticCard
        title="Overspeeding"
        value={statistics.overspeed}
        color="danger"
        subtitle="Speed Limit Infractions"
        icon={FaTachometerAlt}
      />
      <StatisticCard
        title="Wrong-Way"
        value={statistics.wrongWay}
        color="warning"
        subtitle="Directional Non-Compliance"
        icon={FaDirections}
      />
      <StatisticCard
        title="No Helmet"
        value={statistics.noHelmet}
        color="danger"
        subtitle="Rider Safety Violations"
        icon={FaHardHat}
      />
      <StatisticCard
        title="Overweight Cargo"
        value={statistics.overweight || 0}
        color="danger"
        subtitle="Pavement Load Exceedance"
        icon={FaWeightHanging}
      />
      <StatisticCard
        title="Road Potholes"
        value={statistics.pothole || 0}
        color="warning"
        subtitle="Infrastructure Hazards"
        icon={FaRoad}
      />
      <StatisticCard
        title="Vehicle Littering"
        value={statistics.littering || 0}
        color="dark"
        subtitle="Environmental Waste Offenses"
        icon={FaTrashAlt}
      />
      <StatisticCard
        title="E-Challans Issued"
        value={statistics.totalChallans || 0}
        color="info"
        subtitle={statistics.totalFines ? `PKR ${Number(statistics.totalFines).toLocaleString()} Penalties` : "Citations Generated"}
        icon={FaFileInvoiceDollar}
      />
    </div>
  );
}

export default StatisticsGrid;
