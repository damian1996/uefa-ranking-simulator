import { beautifyDate } from '../utils/date';

export function MatchdayNav({
  matchDays,
  currentIndex,
  setIndex,
  loading,
}) {
  if (!matchDays.length) return null;

  const isFirst = currentIndex === 0;
  const isLast = currentIndex === matchDays.length - 1;

  return (
    <div className="matchday-nav">
      <button
        onClick={() => setIndex(i => Math.max(0, i - 1))}
        disabled={isFirst || loading}
        className={`nav-btn ${isFirst || loading ? 'disabled' : ''}`}
      >
        Previous
      </button>

      <h3 className="matchday-heading">
        Matchday: {beautifyDate(matchDays[currentIndex])}
      </h3>

      <select
        className="matchday-dropdown"
        value={matchDays[currentIndex]}
        onChange={(e) =>
          setIndex(matchDays.indexOf(e.target.value))
        }
      >
        {matchDays.map(day => (
          <option key={day} value={day}>
            {beautifyDate(day)}
          </option>
        ))}
      </select>

      <button
        onClick={() =>
          setIndex(i => Math.min(matchDays.length - 1, i + 1))
        }
        disabled={isLast || loading}
        className={`nav-btn ${isLast || loading ? 'disabled' : ''}`}
      >
        Next
      </button>
    </div>
  );
}
