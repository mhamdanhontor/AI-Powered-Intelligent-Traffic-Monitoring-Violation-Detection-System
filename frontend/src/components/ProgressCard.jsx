function ProgressCard({

    loading,

    progress,

}) {

    if (!loading) return null;

    return (

        <div className="card mt-4">

            <div className="card-body">

                <h5>

                    Upload Progress

                </h5>

                <div className="progress mt-3">

                    <div

                        className="progress-bar"

                        style={{

                            width: `${progress}%`

                        }}

                    >

                        {progress}%

                    </div>

                </div>

            </div>

        </div>

    );

}

export default ProgressCard;