// src/components/SimulationControls.js
import { SIMULATION_OPTIONS } from '../consts/data';

export function SimulationControls({ 
  method, 
  onMethodChange, 
  onRun, 
  onClear, 
  loading,
  isSimulationMode 
}) {
  return (
    <div className="simulation-controls-container">
      <div className="control-group">
        <label>Simulation Method:</label>
        <select
          value={method}
          onChange={(e) => onMethodChange(e.target.value)}
          className="select-dropdown"
        >
          {SIMULATION_OPTIONS.map(option => (
            <option key={option.value} value={option.value}>
              {option.label}
            </option>
          ))}
        </select>
      </div>

      {isSimulationMode ? (
        <div className="simulation-buttons">
          <button onClick={onRun} className="simulate-button" disabled={loading}>
            {loading ? 'Simulating...' : 'Run Simulation'}
          </button>
        </div>
      ) : (
        <p className="note manual-note">
          <em>Enter results in the "Home:Away" format manually below.</em>
        </p>
      )}
      
      <button onClick={onClear} className="clear-button">
        Clear Simulations
      </button>
    </div>
  );
}