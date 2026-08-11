import { useState } from "react";

import api from "../api/api";


export default function useUpload() {


    const [selectedFile, setSelectedFile] =
        useState(null);


    const [loading, setLoading] =
        useState(false);


    const [progress, setProgress] =
        useState(0);


    const [result, setResult] =
        useState(null);


    const [statistics, setStatistics] =
        useState(null);


    const [vehicles, setVehicles] =
        useState([]);



    const uploadVideo = async () => {


        if (!selectedFile) {

            return;

        }

        
        const formData =
            new FormData();


        formData.append(
            "file",
            selectedFile
        );


        setLoading(true);

        setProgress(0);

        setResult(null);

        setStatistics(null);

        setVehicles([]);



        try {


            // ============================================
            // Upload + Process Video
            // ============================================

            const response =
                await api.post(

                    "/upload",

                    formData,

                    {

                        headers: {

                            "Content-Type":
                                "multipart/form-data",

                        },


                        onUploadProgress:
                            (event) => {


                                if (!event.total) {

                                    return;

                                }


                                setProgress(

                                    Math.round(

                                        (
                                            event.loaded *
                                            100
                                        ) /
                                        event.total

                                    )

                                );

                            }

                    }

                );


            const data =
                response.data;



const outputPath = data.output_video;

const outputFilename =
    outputPath.split("\\").pop();

const videoUrl =
    `/api/output/${outputFilename}`;

setResult({

    ...data,

    video_url: videoUrl

});



            // ============================================
            // Statistics
            // ============================================

            const violations =
                Array.isArray(
                    data.violations
                )
                    ? data.violations
                    : [];


            setStatistics({

                totalVehicles:

                    data.statistics
                        ?.total_unique_vehicles
                    ??
                    data.vehicles_crossed
                    ??
                    0,


                overspeed:

                    violations.filter(

                        (violation) =>

                            violation.violation_type ===
                            "overspeed"

                    ).length,


                wrongWay:

                    violations.filter(

                        (violation) =>

                            violation.violation_type ===
                            "wrong_way"

                    ).length,


                noHelmet:

                    violations.filter(

                        (violation) =>

                            violation.violation_type ===
                            "no_helmet"

                    ).length,

            });



            // ============================================
            // Load Vehicle Records
            // ============================================

            try {


                const vehicleResponse =
                    await api.get(
                        "/vehicles"
                    );


                const vehicleData =
                    vehicleResponse.data;



                if (
                    Array.isArray(
                        vehicleData
                    )
                ) {

                    setVehicles(
                        vehicleData
                    );

                }


                else if (
                    Array.isArray(
                        vehicleData.vehicles
                    )
                ) {

                    setVehicles(
                        vehicleData.vehicles
                    );

                }


                else {

                    setVehicles([]);

                }


            }

            catch (vehicleError) {


                console.error(

                    "Vehicle records could not be loaded:",

                    vehicleError

                );


                setVehicles([]);

            }


        }


        catch (error) {


            console.error(
                error
            );


            alert(
                "Processing Failed"
            );

        }


        finally {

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

    };

}