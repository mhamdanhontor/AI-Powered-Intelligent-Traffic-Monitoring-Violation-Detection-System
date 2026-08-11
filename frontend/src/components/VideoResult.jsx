function VideoResult({ result }) {

    if (!result || !result.output_video) {
        return null;
    }


    const filename =
        result.output_video
            .split("\\")
            .pop()
            .split("/")
            .pop();


    const videoUrl =
        `/api/output/${encodeURIComponent(filename)}`;


    return (

        <div className="card shadow-sm mt-4">

            <div className="card-body">

                <h4 className="mb-3">
                    Processed Video
                </h4>


                <div className="ratio ratio-16x9 bg-dark">

                    <video
                        controls
                        preload="metadata"
                        className="w-100 h-100"
                    >

                        <source
                            src={videoUrl}
                            type="video/mp4"
                        />

                        Your browser does not support
                        video playback.

                    </video>

                </div>


                <div className="mt-3">

                    <a
                        href={videoUrl}
                        className="btn btn-primary"
                        download
                    >
                        Download Processed Video
                    </a>

                </div>

            </div>

        </div>

    );

}


export default VideoResult;