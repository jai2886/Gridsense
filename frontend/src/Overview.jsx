import data from "./data.json";

function Overview({ onInverterClick }) {
  const inverters = data.inverters;

  const statuses = [
    "Normal",
    "Equipment fault",
    "Suspected cyberattack",
    "Benign environmental change"
  ];

  function getStatusClass(status) {
    if (status === "Normal") return "normal";
    if (status === "Equipment fault") return "fault";
    if (status === "Suspected cyberattack") return "attack";
    return "environmental";
  }

  return (
    <div className="overview">

      <div className="summary-grid">

        <div className="summary-card">
          <p>Total Inverters</p>
          <h2>{inverters.length}</h2>
          <span>Monitored equipment</span>
        </div>

        {statuses.map((status) => (
          <div className="summary-card" key={status}>
            <p>{status}</p>

            <h2 className={getStatusClass(status)}>
              {inverters.filter(
                (item) => item.status === status
              ).length}
            </h2>

            <span>Inverters</span>
          </div>
        ))}

      </div>

      <section className="panel">

        <h3>Plant Information</h3>

        <div className="plant-information">

          <div>
            <p>Plant Name</p>
            <strong>{data.plant.name}</strong>
          </div>

          <div>
            <p>Location</p>
            <strong>{data.plant.location}</strong>
          </div>

          <div>
            <p>Installed Capacity</p>
            <strong>{data.plant.capacity} kW</strong>
          </div>

          <div>
            <p>Inverter Model</p>
            <strong>{data.plant.inverterModel}</strong>
          </div>

        </div>

      </section>

      <section className="panel">

        <div className="section-heading">
          <div>
            <h3>Inverter Status</h3>
            <p>Monitor the status of all 24 solar inverters.</p>
          </div>
        </div>

        <div className="status-legend">
          {statuses.map((status) => (
            <div key={status}>
              <span
                className={`status-dot ${getStatusClass(status)}`}
              ></span>
              {status}
            </div>
          ))}
        </div>

        <div className="inverter-grid">

          {inverters.map((inverter) => (
            <button
              key={inverter.id}
              className={`inverter-card ${getStatusClass(inverter.status)}`}
              onClick={() => onInverterClick(inverter.id)}
            >

              <div className="inverter-heading">

                <strong>
                  Inverter {String(inverter.id).padStart(2, "0")}
                </strong>

                <span
                  className={`status-dot ${getStatusClass(inverter.status)}`}
                ></span>

              </div>

              <p>{inverter.status}</p>

              <span className="inverter-link">
                View alerts →
              </span>

            </button>
          ))}

        </div>

      </section>

    </div>
  );
}

export default Overview;
