function UploadCard({

    selectedFile,

    setSelectedFile,

    uploadVideo,

    loading,

}) {

    return (

        <div className="card shadow-sm">

            <div className="card-body">

                <h4 className="mb-4">

                    Upload Traffic Video

                </h4>

                <input

                    className="form-control"

                    type="file"

                    accept="video/*"

                    onChange={(e) =>
                        setSelectedFile(
                            e.target.files[0]
                        )
                    }

                />

                <button

                    className="btn btn-primary mt-4"

                    onClick={uploadVideo}

                    disabled={loading}

                >

                    {loading
                        ? "Processing..."
                        : "Upload & Process"}

                </button>

            </div>

        </div>

    );

}

export default UploadCard;