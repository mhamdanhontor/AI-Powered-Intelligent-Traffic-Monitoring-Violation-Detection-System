function VehicleTable({ vehicles }) {

    if (!vehicles || vehicles.length === 0) {

        return (
            <div className="card shadow-sm mt-4">

                <div className="card-body">

                    <h4 className="mb-3">
                        Detected Vehicles
                    </h4>

                    <div className="alert alert-info mb-0">
                        No vehicle records available.
                    </div>

                </div>

            </div>
        );
    }

    return (

        <div className="card shadow-sm mt-4">

            <div className="card-body">

                <div className="d-flex justify-content-between align-items-center mb-3">

                    <h4 className="mb-0">
                        Detected Vehicles
                    </h4>

                    <span className="badge bg-primary">
                        {vehicles.length} Records
                    </span>

                </div>

                <div className="table-responsive">

                    <table className="table table-bordered table-hover align-middle">

                        <thead className="table-dark">

                            <tr>

                                <th>
                                    #
                                </th>

                                <th>
                                    Track ID
                                </th>

                                <th>
                                    Vehicle
                                </th>

                                <th>
                                    Confidence
                                </th>

                                <th>
                                    Speed
                                </th>

                                <th>
                                    Direction
                                </th>

                                <th>
                                    Helmet
                                </th>

                                <th>
                                    Number Plate
                                </th>

                                <th>
                                    Wrong Way
                                </th>

                            </tr>

                        </thead>

                        <tbody>

                            {vehicles.map(
                                (vehicle, index) => {

                                    const confidence =
                                        vehicle.confidence != null
                                            ? (
                                                Number(
                                                    vehicle.confidence
                                                ) * 100
                                            ).toFixed(1)
                                            : "N/A";

                                    const speed =
                                        vehicle.speed != null
                                            ? `${Number(
                                                vehicle.speed
                                            ).toFixed(1)} km/h`
                                            : "N/A";

                                    const helmet =
                                        vehicle.helmet_detected === true
                                            ? "Yes"
                                            : vehicle.helmet_detected === false
                                                ? "No"
                                                : "N/A";

                                    return (

                                        <tr
                                            key={
                                                vehicle.track_id ??
                                                index
                                            }
                                        >

                                            <td>
                                                {index + 1}
                                            </td>

                                            <td>
                                                {vehicle.track_id ?? "N/A"}
                                            </td>

                                            <td>
                                                {vehicle.class_name ||
                                                    vehicle.vehicle_type ||
                                                    "N/A"}
                                            </td>

                                            <td>
                                                {confidence}%
                                            </td>

                                            <td>
                                                {speed}
                                            </td>

                                            <td>
                                                {vehicle.direction || "N/A"}
                                            </td>

                                            <td>

                                                {helmet === "Yes" ? (

                                                    <span className="badge bg-success">
                                                        Yes
                                                    </span>

                                                ) : helmet === "No" ? (

                                                    <span className="badge bg-danger">
                                                        No
                                                    </span>

                                                ) : (

                                                    <span className="text-muted">
                                                        N/A
                                                    </span>

                                                )}

                                            </td>

                                            <td>
                                                {vehicle.number_plate ||
                                                    vehicle.plate_text ||
                                                    "N/A"}
                                            </td>

                                            <td>

                                                {vehicle.wrong_way ? (

                                                    <span className="badge bg-danger">
                                                        Yes
                                                    </span>

                                                ) : (

                                                    <span className="badge bg-success">
                                                        No
                                                    </span>

                                                )}

                                            </td>

                                        </tr>

                                    );
                                }
                            )}

                        </tbody>

                    </table>

                </div>

            </div>

        </div>

    );
}

export default VehicleTable;