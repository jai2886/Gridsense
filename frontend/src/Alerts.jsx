
import { useState } from "react";
import data from "./data.json";

function Alerts({ alerts, selectedInverter, setSelectedInverter, onAlertClick }) {

  const [label, setLabel] = useState("");
  const [status, setStatus] = useState("");

  function getStatusClass(label) {
    if (label === "Equipment fault") return "fault";
    if (label === "Suspected cyberattack") return "attack";
    return "environmental";
  }

  const filteredAlerts = alerts.filter((alert) => {

    const matchesLabel =
      label === "" || alert.label === label;

    const matchesInverter =
      selectedInverter === "" ||
      alert.inverters.includes(Number(selectedInverter));

    const matchesStatus =
      status === "" || alert.status === status;

    return matchesLabel && matchesInverter && matchesStatus;
  });

  function clearFilters() {
    setLabel("");
    setSelectedInverter("");
    setStatus("");
  }

  function exportCSV() {

    const headings = [
      "Alert ID",
      "Alert Type",
      "Description",
      "Inverter",
      "Date",
      "Start Time",
      "Detected Time",
      "Measured Value",
      "Expected Value",
      "Unit",
      "Status",
      "Assigned To",
      "Explanation",
      "Confirmed Cause"
    ];

    const rows = filteredAlerts.map((alert) => [
      alert.id,
      alert.label,
      alert.title,
      alert.inverters.join(", "),
      alert.date,
      alert.startTime,
      alert.detectedTime,
      alert.measured,
      alert.expected,
      alert.unit,
      alert.status,
      alert.assignedTo,
      alert.explanation,
      alert.confirmedCause || ""
    ]);

    function formatValue(value) {
      let text = String(value ?? "");

      if (/^[=+\-@\t\r]/.test(text)) {
        text = "'" + text;
      }

      return '"' + text.replace(/"/g, '""') + '"';
    }

    const csv = [headings, ...rows]
      .map((row) => row.map(formatValue).join(","))
      .join("\r\n");

    const file = new Blob(["\uFEFF", csv], {
      type: "text/csv;charset=utf-8;"
    });

    const url = URL.createObjectURL(file);
    const link = document.createElement("a");

    link.href = url;
    link.download = "GridSense_Alert_Report.csv";

    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);

    URL.revokeObjectURL(url);
  }

  return (

    <div className="alerts-page">

      <section className="panel">

        <div className="section-heading">
          <h3>Alert Management</h3>
          <p>Review and investigate detected inverter abnormalities.</p>
        </div>

        <div className="alert-filters">

          <div className="filter-group">

            <label htmlFor="alert-type">Alert Type</label>

            <select
              id="alert-type"
              value={label}
              onChange={(e) => setLabel(e.target.value)}
            >
              <option value="">All alert types</option>
              <option>Equipment fault</option>
              <option>Suspected cyberattack</option>
              <option>Benign environmental change</option>
            </select>

          </div>

          <div className="filter-group">

            <label htmlFor="inverter">Inverter</label>

            <select
              id="inverter"
              value={selectedInverter}
              onChange={(e) => setSelectedInverter(e.target.value)}
            >
              <option value="">All inverters</option>

              {data.inverters.map((inverter) => (
                <option key={inverter.id} value={inverter.id}>
                  Inverter {inverter.id}
                </option>
              ))}

            </select>

          </div>

          <div className="filter-group">

            <label htmlFor="alert-status">Status</label>

            <select
              id="alert-status"
              value={status}
              onChange={(e) => setStatus(e.target.value)}
            >
              <option value="">All statuses</option>
              <option>Open</option>
              <option>Acknowledged</option>
              <option>Closed</option>
            </select>

          </div>

          <button
            className="secondary-button"
            onClick={clearFilters}
          >
            Clear Filters
          </button>

          <button
            className="primary-button"
            onClick={exportCSV}
            disabled={filteredAlerts.length === 0}
          >
            Export CSV
          </button>

        </div>

      </section>

      <section className="panel">

        <div className="section-heading">
          <h3>Detected Alerts ({filteredAlerts.length})</h3>
          <p>Displaying the newest alerts first.</p>
        </div>

        <div className="table-container">

          <table className="alert-table">

            <thead>

              <tr>
                <th>Alert ID</th>
                <th>Alert Type</th>
                <th>Inverter</th>
                <th>Detected At</th>
                <th>Status</th>
                <th>Action</th>
              </tr>

            </thead>

            <tbody>

              {filteredAlerts.map((alert) => (

                <tr key={alert.id}>

                  <td>{alert.id}</td>

                  <td>

                    <div className={getStatusClass(alert.label)}>
                      {alert.label}
                    </div>

                    <p className="alert-description">
                      {alert.title}
                    </p>

                  </td>

                  <td>{alert.inverters.join(", ")}</td>

                  <td>

                    {alert.date}

                    <p className="alert-description">
                      {alert.detectedTime}
                    </p>

                  </td>

                  <td>

                    <span className="workflow-status">
                      {alert.status}
                    </span>

                  </td>

                  <td>

                    <button
                      className="primary-button"
                      onClick={() => onAlertClick(alert.id)}
                    >
                      View Details
                    </button>

                  </td>

                </tr>

              ))}

              {filteredAlerts.length === 0 && (

                <tr>

                  <td colSpan="6" className="empty-state">
                    No alerts found for the selected filters.
                  </td>

                </tr>

              )}

            </tbody>

          </table>

        </div>

      </section>

    </div>

  );

}

export default Alerts;
