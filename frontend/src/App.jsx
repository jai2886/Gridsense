
import { useState } from "react";
import data from "./data.json";
import Overview from "./Overview";
import Alerts from "./Alerts";
import AlertDetails from "./AlertDetails";
import Settings from "./Settings";
import "./App.css";

function App() {

  const [page, setPage] = useState("Overview");
  const [role, setRole] = useState("Operator");
  const [selectedInverter, setSelectedInverter] = useState("");
  const [alerts, setAlerts] = useState(data.alerts);
  const [selectedAlert, setSelectedAlert] = useState("");

  const [configuration, setConfiguration] = useState({
    interval: "2",
    readings: "3",
    threshold: "15"
  });

  const [users, setUsers] = useState(
    data.roles.map((item, index) => ({
      id: "USR-00" + (index + 1),
      name: item + " Account",
      role: item,
      active: true
    }))
  );

  function openInverterAlerts(id) {

    setSelectedInverter(String(id));
    setPage("Alerts");

  }

  function openAlertDetails(id) {

    setSelectedAlert(id);
    setPage("Details");

  }

  function updateAlert(updatedAlert) {

    setAlerts((previousAlerts) =>
      previousAlerts.map((alert) =>
        alert.id === updatedAlert.id ? updatedAlert : alert
      )
    );

  }

  const currentAlert = alerts.find(
    (alert) => alert.id === selectedAlert
  );

  return (

    <div className="dashboard">

      <aside className="sidebar">

        <div className="brand">

          <h1>Grid<span>Sense</span></h1>

          <p>Solar Monitoring System</p>

        </div>

        <p className="nav-heading">MONITORING</p>

        <nav>

          <button
            className={page === "Overview" ? "active" : ""}
            onClick={() => setPage("Overview")}
          >
            Plant Overview
          </button>

          <button
            className={
              page === "Alerts" || page === "Details"
                ? "active"
                : ""
            }
            onClick={() => {
              setSelectedInverter("");
              setPage("Alerts");
            }}
          >
            Alerts
          </button>

        </nav>

        <p className="nav-heading">SYSTEM</p>

        <nav>

          <button
            className={page === "Settings" ? "active" : ""}
            onClick={() => setPage("Settings")}
          >
            System Settings
          </button>

        </nav>

        <div className="sidebar-footer">

          <p>GridSense v1.0</p>

        </div>

      </aside>

      <main className="main-content">

        <header className="topbar">

          <div>

            <h2>

              {page === "Overview" && "Plant Overview"}
              {page === "Alerts" && "Alerts"}
              {page === "Details" && "Alert Details"}
              {page === "Settings" && "System Settings"}

            </h2>

            <p>
              {data.plant.name} | System {data.plant.systemId}
            </p>

          </div>

          <div className="role-selector">

            <label htmlFor="role">Viewing as</label>

            <select
              id="role"
              value={role}
              onChange={(e) => setRole(e.target.value)}
            >

              {data.roles.map((item) => (

                <option key={item} value={item}>
                  {item}
                </option>

              ))}

            </select>

          </div>

        </header>

        {page === "Overview" && (

          <Overview onInverterClick={openInverterAlerts} />

        )}

        {page === "Alerts" && (

          <Alerts
            alerts={alerts}
            selectedInverter={selectedInverter}
            setSelectedInverter={setSelectedInverter}
            onAlertClick={openAlertDetails}
          />

        )}

        {page === "Details" && currentAlert && (

          <AlertDetails
            key={currentAlert.id}
            alert={currentAlert}
            onBack={() => setPage("Alerts")}
            onUpdate={updateAlert}
          />

        )}

        {page === "Settings" && (

          <Settings
            configuration={configuration}
            setConfiguration={setConfiguration}
            users={users}
            setUsers={setUsers}
          />

        )}

      </main>

    </div>

  );

}

export default App;
