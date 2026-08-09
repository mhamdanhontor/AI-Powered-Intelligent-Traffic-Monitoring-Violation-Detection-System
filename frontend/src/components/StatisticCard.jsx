function StatisticCard({

    title,

    value,

    color,

}) {

    return (

        <div className="col-md-3">

            <div
                className={`card border-${color} shadow-sm`}
            >

                <div className="card-body text-center">

                    <h6 className="text-secondary">

                        {title}

                    </h6>

                    <h2
                        className={`text-${color}`}
                    >

                        {value}

                    </h2>

                </div>

            </div>

        </div>

    );

}

export default StatisticCard;