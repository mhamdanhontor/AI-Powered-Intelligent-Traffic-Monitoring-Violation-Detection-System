function ViolationTable({ violations }) {

    if (!violations || violations.length === 0) {

        return (
            <div className="card shadow-sm mt-4">

                <div className="card-body">

                    <h4 className="mb-3">
                        Traffic Violations
                    </h4>

                    <div className="alert alert-success mb-0">
                        No violations detected.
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
                        Traffic Violations
                    </h4>

                    <span className="badge bg-danger">
                        {violations.length} Violations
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
                                    Violation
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
                                    Frame
                                </th>

                                <th>
                                    Time
                                </th>

                                <th>
                                    Details
                                </th>

                            </tr>

                        </thead>


                        <tbody>

                            {violations.map(
                                (violation, index) => {

                                    const type =
                                        violation.violation_type ||
                                        "unknown";

                                    const confidence =
                                        violation.confidence != null
                                            ? (
                                                violation.confidence * 100
                                            ).toFixed(1)
                                            : "N/A";

                                    return (

                                        <tr key={`${type}-${violation.track_id}-${index}`}>

                                            <td>
                                                {index + 1}
                                            </td>

                                            <td>

                                                <span
                                                    className={
                                                        `badge ${getViolationBadge(type)}`
                                                    }
                                                >
                                                    {formatViolationType(type)}
                                                </span>

                                            </td>

                                            <td>
                                                {violation.track_id ?? "N/A"}
                                            </td>

                                            <td>
                                                {violation.vehicle_type || "N/A"}
                                            </td>

                                            <td>
                                                {confidence}%
                                            </td>

                                            <td>
                                                {violation.frame_number ?? "N/A"}
                                            </td>

                                            <td>
                                                {violation.timestamp || "N/A"}
                                            </td>

                                            <td>
                                                <ViolationDetails
                                                    metadata={
                                                        violation.metadata
                                                    }
                                                />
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


/* =========================================================
   Violation Badge
========================================================= */

function getViolationBadge(type) {

    switch (type.toLowerCase()) {

        case "wrong_way":
            return "bg-warning text-dark";

        case "overspeed":
            return "bg-danger";

        case "no_helmet":
            return "bg-danger";

        default:
            return "bg-secondary";
    }
}


/* =========================================================
   Violation Name
========================================================= */

function formatViolationType(type) {

    return type
        .replaceAll("_", " ")
        .replace(/\b\w/g, character =>
            character.toUpperCase()
        );
}


/* =========================================================
   Metadata
========================================================= */

function ViolationDetails({ metadata }) {

    if (
        !metadata ||
        Object.keys(metadata).length === 0
    ) {

        return (
            <span className="text-muted">
                —
            </span>
        );
    }

    return (

        <div>

            {Object.entries(metadata).map(
                ([key, value]) => (

                    <div key={key}>

                        <strong>
                            {formatViolationType(key)}:
                        </strong>{" "}

                        {String(value)}

                    </div>

                )
            )}

        </div>

    );
}


export default ViolationTable;