// src/components/RoundSelect.js
export function RoundSelect({ rounds, value, onChange }) {
  return (
    <div className="control-group">
      <label>Round:</label>
      <select
        value={value}
        onChange={e => onChange(e.target.value)}
        className="select-dropdown"
      >
        {rounds.map(round => (
          <option key={round} value={round}>
            {round}
          </option>
        ))}
      </select>
    </div>
  );
}
