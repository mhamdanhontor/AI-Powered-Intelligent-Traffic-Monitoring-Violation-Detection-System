import Layout from "../components/Layout";

import UploadCard from "../components/UploadCard";

import ProgressCard from "../components/ProgressCard";

import StatisticsGrid from "../components/StatisticsGrid";

import useUpload from "../hooks/useUpload";

function Dashboard() {

    const {

        selectedFile,

        setSelectedFile,

        uploadVideo,

        loading,

        progress,

        result,

        statistics,

    } = useUpload();

    return (

        <Layout>

            <h2 className="mb-4">

                AI Traffic Analysis Dashboard

            </h2>

            <UploadCard

                selectedFile={selectedFile}

                setSelectedFile={setSelectedFile}

                uploadVideo={uploadVideo}

                loading={loading}

            />

            <ProgressCard

                loading={loading}

                progress={progress}

            />

            <StatisticsGrid

                statistics={statistics}

            />

            {

                result &&

                <div
                    className="alert alert-success mt-4"
                >

                    Video processed successfully.

                </div>

            }

        </Layout>

    );

}

export default Dashboard;