import { FaChartBar } from "react-icons/fa";

function Sidebar() {

  return (

    <div
      className="bg-dark text-white p-3"
      style={{
        width: "250px",
        minHeight: "100vh"
      }}
    >

      <h4 className="mb-4">

        Dashboard

      </h4>

      <ul className="nav flex-column">

        <li className="nav-item">

          <span className="nav-link text-white">

            <FaChartBar className="me-2" />

            Dashboard

          </span>

        </li>

      </ul>

    </div>

  );

}

export default Sidebar;