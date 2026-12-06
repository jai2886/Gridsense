
import { useState } from "react";
import { Line } from "react-chartjs-2";

import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend
} from "chart.js";

ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend
);

function AlertDetails({ alert, onBack, onUpdate }) {

  const [note, setNote] = useState("");
  const [confirmedCause, setConfirmedCause] = useState(
    alert.confirmedCause || ""
  );

  const difference = alert.measured - alert.expected;
  const isClosed = alert.status === "Closed";

  function getStatusClass(label) {
    if (label === "Equipment fault") return "fault";
    if (label === "Suspected cyberattack") return "attack";
    return "environmental";
  }

  function acknowledgeAlert() {

    if (isClosed) return;

    onUpdate({
      ...alert,
      status: "Acknowledged"
    });
  }

  function assignAlert(team) {

    if (isClosed) return;

    onUpdate({
      ...alert,
      assignedTo: team
    });
  }

  function addNote() {

    if (note.trim() === "" || isClosed) return;

    onUpdate({
      ...alert,
      notes: [...alert.notes, note.trim()]
    });

    setNote("");
  }

  function saveConfirmedCause() {

    if (confirmedCause.trim() === "" || isClosed) return;

    onUpdate({
      ...alert,
      confirmedCause: confirmedCause.trim()
    });
  }

  function closeAlert() {

    if (isClosed || !alert.confirmedCause) return;

    const confirmed = window.confirm(
      "Are you sure you want to close this alert?"
    );

    if (!confirmed) return;

    onUpdate({
      ...alert,
      status: "Closed"
    });
  }

  const chartData = {

    labels: alert.chart.times,

    datasets: [

      {
        label: "Measured Power (kW)",
        data: alert.chart.measured,
        borderColor: "#f87171",
        backgroundColor: "#f87171",
        tension: 0.2
      },

      {
        label: "Expected Power (kW)",
        data: alert.chart.expected,
        borderColor: "#38bdf8",
        backgroundColor: "#38bdf8",
        borderDash: [5, 5],
        tension: 0.2
      }

    ]

  };

  const chartOptions = {

    responsive: true,
    maintainAspectRatio: false,

    plugins: {

      legend: {
        labels: {
          color: "#cbd5e1"
        }
      }

    },

    scales: {

      x: {

        ticks: {
          color: "#94a3b8"
        },

        grid: {
          color: "#253247"
        },

        title: {
          display: true,
          text: "Time",
          color: "#94a3b8"
        }

      },

      y: {

        beginAtZero: true,

        ticks: {
          color: "#94a3b8"
        },

        grid: {
          color: "#253247"
        },

        title: {
          display: true,
          text: "Power (kW)",
          color: "#94a3b8"
        }

      }

    }

  };

  return (

    <div className="alert-details">

      <button
        className="secondary-button back-button"
        onClick={onBack}
      >
        ← Back to Alerts
      </button>

      <section className="panel">

        <div className="detail-header">

          <div>

            <p className="detail-id">{alert.id}</p>

            <h2>{alert.title}</h2>

            <p className={getStatusClass(alert.label)}>
              {alert.label}
            </p>

          </div>

          <span className="workflow-status">
            {alert.status}
          </span>

        </div>

        <div className="plant-information">

          <div>
            <p>Affected Inverters</p>
            <strong>{alert.inverters.join(", ")}</strong>
          </div>

          <div>
            <p>Date</p>
            <strong>{alert.date}</strong>
          </div>

          <div>
            <p>Started At</p>
            <strong>{alert.startTime}</strong>
          </div>

          <div>
            <p>Detected At</p>
            <strong>{alert.detectedTime}</strong>
          </div>

        </div>

      </section>

      <section className="panel">

        <h3>1. What Happened?</h3>

        <div className="measurement-grid">

          <div className="measurement-card">

            <p>Measured Power</p>

            <h2>
              {alert.measured.toFixed(1)} {alert.unit}
            </h2>

          </div>

          <div className="measurement-card">

            <p>Expected Power</p>

            <h2>
              {alert.expected.toFixed(1)} {alert.unit}
            </h2>

          </div>

          <div className="measurement-card">

            <p>Difference from Expected</p>

            <h2 className={getStatusClass(alert.label)}>

              {difference > 0 ? "+" : ""}

              {difference.toFixed(1)} {alert.unit}

            </h2>

          </div>

        </div>

        <h4>Measured vs Expected Power</h4>

        <div className="chart-container">

          <Line data={chartData} options={chartOptions} />

        </div>

      </section>

      <section className="panel">

        <h3>2. Why Was This Alert Generated?</h3>

        <p className="explanation">
          {alert.explanation}
        </p>

        <h4>Failed Physics Checks</h4>

        <div className="failed-checks">

          {alert.failedChecks.map((check) => (

            <div className="failed-check" key={check}>

              <span>{check}</span>

              <strong>Failed</strong>

            </div>

          ))}

        </div>

      </section>

      <section className="panel">

        <h3>3. What Should You Do Next?</h3>

        <div className="recommendation">
          {alert.recommendation}
        </div>

        <div className="alert-actions">

          <button
            className="primary-button"
            onClick={acknowledgeAlert}
            disabled={alert.status !== "Open"}
          >

            {isClosed
              ? "Alert Closed"
              : alert.status === "Acknowledged"
              ? "Acknowledged"
              : "Acknowledge Alert"}

          </button>

          <div className="filter-group">

            <label htmlFor="assignment">Assign To</label>

            <select
              id="assignment"
              value={alert.assignedTo}
              onChange={(e) => assignAlert(e.target.value)}
              disabled={isClosed}
            >

              <option>Unassigned</option>
              <option>Maintenance Team</option>
              <option>Security Team</option>

            </select>

          </div>

        </div>

      </section>

      <section className="panel">

        <h3>Investigation Notes</h3>

        <textarea
          className="note-input"
          aria-label="Investigation notes"
          placeholder="Enter investigation notes..."
          value={note}
          onChange={(e) => setNote(e.target.value)}
          rows="4"
          disabled={isClosed}
        />

        <button
          className="primary-button"
          onClick={addNote}
          disabled={isClosed || note.trim() === ""}
        >
          Add Note
        </button>

        <div className="notes-list">

          {alert.notes.length === 0 && (

            <p className="alert-description">
              No investigation notes added yet.
            </p>

          )}

          {alert.notes.map((item, index) => (

            <div className="saved-note" key={index}>
              {item}
            </div>

          ))}

        </div>

      </section>

      <section className="panel">

        <h3>Confirmed Cause</h3>

        <p className="explanation">
          Record the actual cause of this alert after
          completing the investigation.
        </p>

        <textarea
          className="note-input"
          aria-label="Confirmed cause"
          placeholder="Enter the confirmed cause..."
          value={confirmedCause}
          onChange={(e) => setConfirmedCause(e.target.value)}
          rows="3"
          disabled={isClosed}
        />

        <button
          className="primary-button"
          onClick={saveConfirmedCause}
          disabled={isClosed || confirmedCause.trim() === ""}
        >
          Save Confirmed Cause
        </button>

        <div className="notes-list">

          {alert.confirmedCause ? (

            <div className="saved-note">

              <strong>Saved Confirmed Cause</strong>

              <p>{alert.confirmedCause}</p>

            </div>

          ) : (

            <p className="alert-description">
              No confirmed cause recorded yet.
            </p>

          )}

        </div>

      </section>

      <section className="panel">

        <h3>Close Alert</h3>

        <p className="explanation">

          {isClosed
            ? "This alert has been closed."
            : "Close this alert once the investigation is complete and the confirmed cause has been saved."}

        </p>

        <button
          className="primary-button"
          onClick={closeAlert}
          disabled={
            isClosed ||
            !alert.confirmedCause ||
            confirmedCause.trim() !== alert.confirmedCause
          }
        >

          {isClosed ? "Alert Closed" : "Close Alert"}

        </button>

      </section>

    </div>

  );

}

export default AlertDetails;
