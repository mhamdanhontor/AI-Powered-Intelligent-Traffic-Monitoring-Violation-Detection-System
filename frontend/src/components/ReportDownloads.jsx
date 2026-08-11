function ReportDownloads({ result }) {

    if (!result) {
        return null;
    }

    const downloadJson = () => {

        const report = {
            message: result.message,

            uploaded_video:
                result.uploaded_video,

            statistics:
                result.statistics,

            vehicles_crossed:
                result.vehicles_crossed,

            speed_estimation:
                result.speed_estimation,

            violations:
                result.violations,

            output_video:
                result.output_video,
        };

        const json = JSON.stringify(
            report,
            null,
            4
        );

        const blob = new Blob(
            [json],
            {
                type: "application/json"
            }
        );

        const url =
            URL.createObjectURL(blob);

        const link =
            document.createElement("a");

        link.href = url;

        link.download =
            "traffic_analysis_report.json";

        document.body.appendChild(link);

        link.click();

        document.body.removeChild(link);

        URL.revokeObjectURL(url);
    };

    return (
        <div className="card shadow-sm mt-4">

            <div className="card-body">

                <h4 className="mb-3">
                    Reports & Downloads
                </h4>

                <div className="d-flex gap-2 flex-wrap">

                    <button
                        type="button"
                        className="btn btn-success"
                        onClick={downloadJson}
                    >
                        Download JSON Report
                    </button>

                    <a
                        href="/api/database/download"
                        className="btn btn-secondary"
                    >
                        Download SQLite Database
                    </a>

                </div>

            </div>

        </div>
    );
}

export default ReportDownloads;