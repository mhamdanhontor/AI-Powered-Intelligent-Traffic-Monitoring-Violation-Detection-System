import Layout from "../components/Layout";

import UploadCard from "../components/UploadCard";

import ProgressCard from "../components/ProgressCard";

import StatisticsGrid from "../components/StatisticsGrid";

import VideoResult from "../components/VideoResult";

import ReportDownloads from "../components/ReportDownloads";

import useUpload from "../hooks/useUpload";

import ViolationTable from "../components/ViolationTable";

import VehicleTable from "../components/VehicleTable";


function Dashboard() {

const {
    selectedFile,
    setSelectedFile,
    uploadVideo,
    loading,
    progress,
    result,
    statistics,
    vehicles,
} = useUpload();


    return (

        <Layout>

            <h2 className="mb-4">
                AI Traffic Analysis Dashboard
            </h2>


            {/* ==========================================
                Upload
            ========================================== */}

            <UploadCard

                selectedFile={
                    selectedFile
                }

                setSelectedFile={
                    setSelectedFile
                }

                uploadVideo={
                    uploadVideo
                }

                loading={
                    loading
                }

            />


            {/* ==========================================
                Processing Progress
            ========================================== */}

            <ProgressCard

                loading={
                    loading
                }

                progress={
                    progress
                }

            />


            {/* ==========================================
                Statistics
            ========================================== */}

            <StatisticsGrid

                statistics={
                    statistics
                }

            />


            {/* ==========================================
                Success Message
            ========================================== */}

            {
                result && (

                    <div
                        className="alert alert-success mt-4"
                    >

                        Video processed successfully.

                    </div>

                )
            }


            {/* ==========================================
                Processed Video
            ========================================== */}

            <VideoResult

                result={
                    result
                }

            />
{/* ==========================================
    Violations
========================================== */}
            <ViolationTable
                violations={
                    result?.violations
                }
            />

{/* ==========================================
    Detected Vehicles
========================================== */}

<VehicleTable
    vehicles={vehicles}
/>


            {/* ==========================================
                Reports
            ========================================== */}

            <ReportDownloads

                result={
                    result
                }

            />

        </Layout>

    );
}


export default Dashboard;