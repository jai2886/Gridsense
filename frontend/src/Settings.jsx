
import { useState } from "react";
import data from "./data.json";

function Settings({ configuration, setConfiguration, users, setUsers }) {

  const [message, setMessage] = useState("");
  const [testType, setTestType] = useState("Equipment fault");
  const [inverter, setInverter] = useState("7");
  const [seed, setSeed] = useState("42");
  const [testResult, setTestResult] = useState("");

  function saveSettings(e) {

    e.preventDefault();
    setMessage("System configuration saved.");

  }

  function updateConfiguration(name, value) {

    setConfiguration((previous) => ({
      ...previous,
      [name]: value
    }));

    setMessage("");

  }

  function changeRole(id, role) {

    setUsers((previous) =>
      previous.map((user) =>
        user.id === id ? { ...user, role: role } : user
      )
    );

  }

  function changeUserStatus(id) {

    setUsers((previous) =>
      previous.map((user) =>
        user.id === id
          ? { ...user, active: !user.active }
          : user
      )
    );

  }

  function runTest(e) {

    e.preventDefault();

    setTestResult(
      testType +
      " test scenario prepared for Inverter " +
      inverter +
      " using seed " +
      seed +
      "."
    );

  }

  return (

    <div className="settings-page">

      <section className="panel">

        <div className="section-heading">

          <h3>System Configuration</h3>

          <p>
            Manage monitoring intervals and alert detection settings.
          </p>

        </div>

        <form onSubmit={saveSettings}>

          <div className="settings-grid">

            <div className="filter-group">

              <label htmlFor="interval">
                Dashboard Update Interval (seconds)
              </label>

              <input
                id="interval"
                type="number"
                min="1"
                required
                value={configuration.interval}
                onChange={(e) =>
                  updateConfiguration("interval", e.target.value)
                }
              />

            </div>

            <div className="filter-group">

              <label htmlFor="readings">
                Consecutive Abnormal Readings
              </label>

              <input
                id="readings"
                type="number"
                min="1"
                required
                value={configuration.readings}
                onChange={(e) =>
                  updateConfiguration("readings", e.target.value)
                }
              />

            </div>

            <div className="filter-group">

              <label htmlFor="threshold">
                Array Output Deviation Threshold (%)
              </label>

              <input
                id="threshold"
                type="number"
                min="0"
                max="100"
                step="0.1"
                required
                value={configuration.threshold}
                onChange={(e) =>
                  updateConfiguration("threshold", e.target.value)
                }
              />

            </div>

          </div>

          <button className="primary-button" type="submit">
            Save Configuration
          </button>

          {message && (
            <p className="settings-message" role="status">
              {message}
            </p>
          )}

        </form>

      </section>

      <section className="panel">

        <div className="section-heading">

          <h3>User Management</h3>

          <p>Manage users, assigned roles and account status.</p>

        </div>

        <div className="table-container">

          <table className="alert-table">

            <thead>

              <tr>
                <th>User ID</th>
                <th>Name</th>
                <th>Role</th>
                <th>Status</th>
                <th>Action</th>
              </tr>

            </thead>

            <tbody>

              {users.map((user) => (

                <tr key={user.id}>

                  <td>{user.id}</td>

                  <td>{user.name}</td>

                  <td>

                    <div className="filter-group">

                      <select
                        aria-label={"Role for " + user.name}
                        value={user.role}
                        onChange={(e) =>
                          changeRole(user.id, e.target.value)
                        }
                      >

                        {data.roles.map((role) => (

                          <option key={role} value={role}>
                            {role}
                          </option>

                        ))}

                      </select>

                    </div>

                  </td>

                  <td>

                    <span className={
                      user.active ? "normal" : "fault"
                    }>

                      {user.active ? "Active" : "Inactive"}

                    </span>

                  </td>

                  <td>

                    <button
                      className="secondary-button"
                      onClick={() => changeUserStatus(user.id)}
                    >

                      {user.active ? "Deactivate" : "Activate"}

                    </button>

                  </td>

                </tr>

              ))}

            </tbody>

          </table>

        </div>

      </section>

      <section className="panel">

        <div className="section-heading">

          <h3>Test Mode</h3>

          <p>
            Configure simulated abnormal inverter conditions
            for system testing.
          </p>

        </div>

        <form onSubmit={runTest}>

          <div className="settings-grid">

            <div className="filter-group">

              <label htmlFor="test-type">Test Scenario</label>

              <select
                id="test-type"
                value={testType}
                onChange={(e) => {
                  setTestType(e.target.value);
                  setTestResult("");
                }}
              >

                <option>Equipment fault</option>
                <option>Suspected cyberattack</option>
                <option>Benign environmental change</option>

              </select>

            </div>

            <div className="filter-group">

              <label htmlFor="test-inverter">Inverter</label>

              <select
                id="test-inverter"
                value={inverter}
                onChange={(e) => {
                  setInverter(e.target.value);
                  setTestResult("");
                }}
              >

                {data.inverters.map((item) => (

                  <option key={item.id} value={item.id}>
                    Inverter {item.id}
                  </option>

                ))}

              </select>

            </div>

            <div className="filter-group">

              <label htmlFor="seed">Random Seed</label>

              <input
                id="seed"
                type="number"
                min="0"
                required
                value={seed}
                onChange={(e) => {
                  setSeed(e.target.value);
                  setTestResult("");
                }}
              />

            </div>

          </div>

          <button className="primary-button" type="submit">
            Prepare Test
          </button>

          {testResult && (

            <div className="settings-message" role="status">
              {testResult}
            </div>

          )}

        </form>

      </section>

    </div>

  );

}

export default Settings;
