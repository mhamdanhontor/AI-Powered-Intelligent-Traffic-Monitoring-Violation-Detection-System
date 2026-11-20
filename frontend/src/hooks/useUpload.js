import { useState, useEffect } from "react";
import api from "../api/api";

export default function useUpload() {
    const [selectedFile, setSelectedFile] = useState(null);
    const [loading, setLoading] = useState(false);
    const [progress, setProgress] = useState(0);
    const [result, setResult] = useState(null);
    const [statistics, setStatistics] = useState(null);
    const [vehicles, setVehicles] = useState([]);
    const [challans, setChallans] = useState([]);
    const [potholes, setPotholes] = useState([]);
    const [violations, setViolations] = useState([]);

    // Fetch initial historical telemetry on load
    const fetchInitialData = async () => {
        try {
            const [statRes, vehRes, chRes, potRes, vioRes] = await Promise.allSettled([
                api.get("/statistics"),
                api.get("/vehicles"),
                api.get("/challans"),
                api.get("/potholes"),
                api.get("/violations"),
            ]);

            if (statRes.status === "fulfilled" && statRes.value.data) {
                const s = statRes.value.data;
                setStatistics({
                    totalVehicles: s.total_vehicles ?? 0,
                    overspeed: s.overspeed ?? 0,
                    wrongWay: s.wrong_way ?? 0,
                    noHelmet: s.no_helmet ?? 0,
                    overweight: s.overweight ?? 0,
                    pothole: s.pothole ?? 0,
                    littering: s.littering ?? 0,
                    totalChallans: s.total_challans ?? 0,
                    totalFines: s.total_fines ?? 0,
                });
            }

            if (vehRes.status === "fulfilled" && vehRes.value.data) {
                const v = vehRes.value.data;
                if (Array.isArray(v)) setVehicles(v);
                else if (Array.isArray(v.vehicles)) setVehicles(v.vehicles);
            }

            if (chRes.status === "fulfilled" && chRes.value.data) {
                if (Array.isArray(chRes.value.data.challans)) {
                    setChallans(chRes.value.data.challans);
                }
            }

            if (potRes.status === "fulfilled" && potRes.value.data) {
                if (Array.isArray(potRes.value.data.potholes)) {
                    setPotholes(potRes.value.data.potholes);
                }
            }

            if (vioRes.status === "fulfilled" && vioRes.value.data) {
                if (Array.isArray(vioRes.value.data.violations)) {
                    setViolations(vioRes.value.data.violations);
                } else if (Array.isArray(vioRes.value.data)) {
                    setViolations(vioRes.value.data);
                }
            }
        } catch (e) {
            console.warn("Initial data hydration failed:", e);
        }
    };

    useEffect(() => {
        fetchInitialData();
    }, []);

    const uploadVideo = async () => {
        if (!selectedFile) {
            return;
        }

        const formData = new FormData();
        formData.append("file", selectedFile);

        setLoading(true);
        setProgress(0);

        try {
            const response = await api.post("/upload", formData, {
                timeout: 0, // No timeout limit for video processing
                headers: {
                    "Content-Type": "multipart/form-data",
                },
                onUploadProgress: (event) => {
                    if (!event.total) return;
                    setProgress(Math.round((event.loaded * 100) / event.total));
                },
            });

            const data = response.data;
            const outputPath = data.output_video || "";
            const outputFilename =
                data.output_filename ||
                outputPath.split(/[/\\]/).pop() ||
                "processed.mp4";

            const videoUrl = data.video_url || `/api/output/${outputFilename}`;

            setResult({
                ...data,
                video_url: videoUrl,
            });

            const violations = Array.isArray(data.violations) ? data.violations : [];

            const totalFines = violations.reduce(
                (sum, v) => sum + (Number(v.fine_amount) || 0),
                0
            );

            setStatistics({
                totalVehicles:
                    data.statistics?.total_unique_vehicles ??
                    data.vehicles_crossed ??
                    0,
                overspeed: violations.filter((v) => v.violation_type === "overspeed").length,
                wrongWay: violations.filter((v) => v.violation_type === "wrong_way").length,
                noHelmet: violations.filter((v) => v.violation_type === "no_helmet").length,
                overweight: violations.filter((v) => v.violation_type === "overweight").length,
                pothole: violations.filter((v) => v.violation_type === "pothole").length,
                littering: violations.filter((v) => v.violation_type === "littering").length,
                totalChallans: (data.challans || []).length || violations.filter((v) => v.challan_id).length,
                totalFines: totalFines,
            });

            if (Array.isArray(data.challans) && data.challans.length > 0) {
                setChallans(data.challans);
            }
            if (Array.isArray(data.violations) && data.violations.length > 0) {
                setViolations(data.violations);
            }
            if (Array.isArray(data.potholes) && data.potholes.length > 0) {
                setPotholes(data.potholes);
            }

            // Refresh vehicles, challans, and violations from database
            try {
                const vehicleResponse = await api.get("/vehicles");
                const vData = vehicleResponse.data;
                if (Array.isArray(vData)) {
                    setVehicles(vData);
                } else if (Array.isArray(vData.vehicles)) {
                    setVehicles(vData.vehicles);
                }
            } catch (err) {
                console.warn("Could not fetch /vehicles:", err);
            }

            try {
                const chResponse = await api.get("/challans");
                if (chResponse.data && Array.isArray(chResponse.data.challans)) {
                    setChallans(chResponse.data.challans);
                }
            } catch (err) {
                console.warn("Could not fetch /challans:", err);
            }

            try {
                const vioResponse = await api.get("/violations");
                if (vioResponse.data && Array.isArray(vioResponse.data.violations)) {
                    setViolations(vioResponse.data.violations);
                }
            } catch (err) {
                console.warn("Could not fetch /violations:", err);
            }
        } catch (error) {
            console.error("Upload/Processing failed:", error);
            const msg = error.response?.data?.detail || error.message || "Video processing failed. Please check backend logs.";
            alert(`Processing Notice: ${msg}`);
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
        vehicles,
        challans,
        potholes,
        violations,
        fetchInitialData,
    };
}
