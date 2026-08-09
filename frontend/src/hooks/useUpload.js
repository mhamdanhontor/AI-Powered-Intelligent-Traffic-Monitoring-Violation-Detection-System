import { useState } from "react";
import api from "../api/api";

export default function useUpload() {

    const [selectedFile, setSelectedFile] = useState(null);

    const [loading, setLoading] = useState(false);

    const [progress, setProgress] = useState(0);

    const [result, setResult] = useState(null);

    const [statistics, setStatistics] = useState(null);

    const uploadVideo = async () => {

        if (!selectedFile) {
            alert("Please select a video first.");
            return;
        }

        const formData = new FormData();

        formData.append(
            "file",
            selectedFile
        );

        setLoading(true);
        setProgress(0);
        setResult(null);
        setStatistics(null);

        try {

            const response = await api.post(
                "/upload",
                formData,
                {
                    headers: {
                        "Content-Type": "multipart/form-data",
                    },

                    onUploadProgress: (event) => {

                        if (!event.total) {
                            return;
                        }

                        const percent = Math.round(
                            (event.loaded * 100) /
                            event.total
                        );

                        setProgress(percent);
                    },
                }
            );

            const data = response.data;

            console.log(
                "Processing Result:",
                data
            );

            setResult(data);

            const violations = Array.isArray(
                data.violations
            )
                ? data.violations
                : [];

            setStatistics({

                // Total unique vehicles detected
                totalVehicles:
                    data.statistics?.total_unique_vehicles ?? 0,

                // Overspeed violations
                overspeed:
                    violations.filter(
                        (violation) =>
                            violation.violation_type ===
                            "overspeed"
                    ).length,

                // Wrong-way violations
                wrongWay:
                    violations.filter(
                        (violation) =>
                            violation.violation_type ===
                            "wrong_way"
                    ).length,

                // No-helmet violations
                noHelmet:
                    violations.filter(
                        (violation) =>
                            violation.violation_type ===
                            "no_helmet"
                    ).length,

            });

        } catch (error) {

            console.error(
                "Video processing failed:",
                error
            );

            alert(
                "Video processing failed. Check the backend console."
            );

        } finally {

            setLoading(false);

        }
    };

    return {

        selectedFile,

        setSelectedFile,

        uploadVideo,

        loading,

        progress,

        result,

        statistics,

    };
}