import StatisticCard from "./StatisticCard";

function StatisticsGrid({

    statistics,

}) {

    if (!statistics)
        return null;

    return (

        <div className="row mt-4">

            <StatisticCard

                title="Vehicles"

                value={statistics.totalVehicles}

                color="primary"

            />

            <StatisticCard

                title="Overspeed"

                value={statistics.overspeed}

                color="danger"

            />

            <StatisticCard

                title="Wrong Way"

                value={statistics.wrongWay}

                color="warning"

            />

            <StatisticCard

                title="No Helmet"

                value={statistics.noHelmet}

                color="success"

            />

        </div>

    );

}

export default StatisticsGrid;