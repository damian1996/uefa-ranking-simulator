export function MatchCard({
  match,
  scoreContent,
  editable = false,
  onScoreChange,
}) {
  return (
    <div className={`match-card ${match.isKnown ? 'known-match' : ''}`}>
      <div className="match-team home-team">
        {match.home_logo && (
          <img
            src={`data:image/png;base64,${match.home_logo}`}
            alt={match.home_team}
            className="team-logo"
          />
        )}
        <span>{match.home_team}</span>
      </div>

      {editable ? (
        <input
          type="text"
          value={scoreContent}
          onChange={e => onScoreChange(e.target.value)}
          className="score-input"
          placeholder="e.g. 2:1"
        />
      ) : (
        <span className="match-score-display known-score">
          {scoreContent || 'N/A'}
        </span>
      )}

      <div className="match-team away-team">
        <span>{match.away_team}</span>
        {match.away_logo && (
          <img
            src={`data:image/png;base64,${match.away_logo}`}
            alt={match.away_team}
            className="team-logo"
          />
        )}
      </div>
    </div>
  );
}
