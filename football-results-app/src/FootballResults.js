// src/FootballResults.js
import React, { useState } from 'react';
import { competitions } from './consts/data';
import { useRounds } from './hooks/useRounds';
import { useMatchesByRound } from './hooks/useMatchesByRound';
import { MatchdayNav } from './components/MatchdayNav';
import { MatchCard } from './components/MatchCard';
import { RoundSelect } from './components/RoundSelect';
import './css/App.css';

function FootballResults() {
  const [selectedCompetition, setSelectedCompetition] = useState(competitions[0]);

  const {
    rounds,
    selectedRound,
    setSelectedRound,
  } = useRounds('past');

  const {
    matchesInMatchday,
    matchDays,
    currentMatchdayIndex,
    setCurrentMatchdayIndex,
    loading,
  } = useMatchesByRound({
    selectedCompetition,
    selectedRound,
    statusFilter: 'FINISHED',
  });

  return (
    <div className="content-panel">
      <h2>European Competition Results</h2>

      <div className="match-controls">
        <div className="control-group">
          <label>Competition:</label>
          <select
            value={selectedCompetition}
            onChange={e => setSelectedCompetition(e.target.value)}
            className="select-dropdown"
          >
            {competitions.map(c => (
              <option key={c} value={c}>{c}</option>
            ))}
          </select>
        </div>

        <RoundSelect
          rounds={rounds}
          value={selectedRound}
          onChange={setSelectedRound}
        />
      </div>

      <MatchdayNav
        matchDays={matchDays}
        currentIndex={currentMatchdayIndex}
        setIndex={setCurrentMatchdayIndex}
        loading={loading}
      />

      <div className="finished-matches">
        {matchesInMatchday.map(match => (
          <MatchCard
            key={match.id}
            match={match}
            scoreContent={`${match.score_home_team} : ${match.score_away_team}`}
          />
        ))}
      </div>
    </div>
  );
}

export default FootballResults;


// // src/FootballResults.js
// import React, { useState, useEffect } from 'react';
// import { 
//     competitions,
//     competitionsMap,
//     roundsMap
// } from './data';
// import { BASE_URL } from './config';
// import './App.css'; 

// const extractMatchday = (dateString) => {
//     const onlyMatchday = dateString.split('T')[0];
//     return onlyMatchday;
// };

// function beautifyDate(dateStr) {
//     const date = new Date(dateStr);
//     return date.getDate() + " " +
//          date.toLocaleString('en-US', { month: 'long' }) +
//          " " + date.getFullYear();
// }


// // --- Main Component ---
// function FootballResults() {
//     const [selectedCompetition, setSelectedCompetition] = useState(competitions[0]);
//     const [rounds, setRounds] = useState([]);
//     const [selectedRound, setSelectedRound] = useState('');
//     const [finishedMatches, setFinishedMatches] = useState([]);
//     const [finishedMatchesInMatchday, setFinishedMatchesInMatchday] = useState([]);
//     const [matchDays, setMatchDays] = useState([]);
//     const [currentMatchdayIndex, setCurrentMatchdayIndex] = useState(0); // Index of the currently viewed date
//     const [loading, setLoading] = useState(false);
//     const [error, setError] = useState(null);

//     // Fetch rounds only once at component mount
//     useEffect(() => {
//         const fetchRounds = async () => {
//             const mode = 'past';
//             const url = `${BASE_URL}/rounds/${mode}`;
//             try {
//                 const response = await fetch(url);
                
//                 if (!response.ok) {
//                     const errorDetail = await response.json();
//                     throw new Error(errorDetail.detail || `HTTP error! Status: ${response.status}`);
//                 }
//                 const data = await response.json(); // expecting a list of round strings
//                 setRounds(data);
//                 setSelectedRound(data[0]); // set first round as default
//             } catch (err) {
//                 console.error("Failed to fetch rounds:", err);
//                 setError(err.message);
//             }
//         };
//         fetchRounds();
//     }, []);

//     // Effect to regenerate the match list whenever competition or round changes
//     useEffect(() => {
//         const getMatches = async () => {
//             setLoading(true);
//             if (!selectedCompetition || !selectedRound) {
//                 return;
//             } 
//             const competitionName = competitionsMap[selectedCompetition];
//             const roundName = roundsMap[selectedRound];
//             const url = `${BASE_URL}/matches/${competitionName}/${roundName}`;

//             try {
//                 const response = await fetch(url);
                
//                 if (!response.ok) {
//                     const errorDetail = await response.json();
//                     throw new Error(errorDetail.detail || `HTTP error! Status: ${response.status}`);
//                 }

//                 const data = await response.json();                
//                 const alreadyFinished = data.filter(item => item.status === 'FINISHED');
//                 setFinishedMatches(alreadyFinished);
//                 // console.log(alreadyFinished);
                
//                 const uniqueDates = Array.from(new Set(alreadyFinished.map(m => extractMatchday(m.date)).sort()));
//                 setMatchDays(uniqueDates);
//                 // Reset to the first matchday
//                 setCurrentMatchdayIndex(0);

//                 const matchesInMatchday = alreadyFinished.filter(item => extractMatchday(item.date) == uniqueDates[0]);
//                 setFinishedMatchesInMatchday(matchesInMatchday);
                
//                 setError(null);
//             } catch (err) {
//                 console.error("Fetch error: ", err);
//                 setError(err.message);
//             } finally {
//                 setLoading(false);
//             }
//         };
//         getMatches();
//     }, [selectedCompetition, selectedRound, rounds]);

//     useEffect(() => {
//         const getCorrectMatchdayMatches = async () => {
//             try {                
//                 const matchesInMatchday = finishedMatches.filter(item => extractMatchday(item.date) == matchDays[currentMatchdayIndex]);
//                 setFinishedMatchesInMatchday(matchesInMatchday);
                
//                 setError(null);
//             } catch (err) {
//                 console.error("Fetch error: ", err);
//                 setError(err.message);
//             } finally {
//                 setLoading(false);
//             }
//         };
//         getCorrectMatchdayMatches();
//     }, [currentMatchdayIndex]);


//     const goToPreviousMatchday = () => {
//         setCurrentMatchdayIndex(prevIndex => Math.max(0, prevIndex - 1));
//     };

//     const goToNextMatchday = () => {
//         setCurrentMatchdayIndex(prevIndex => Math.min(matchDays.length - 1, prevIndex + 1));
//     };

//     const isFirstMatchday = currentMatchdayIndex === 0;
//     const isLastMatchday = currentMatchdayIndex === matchDays.length - 1;

//     return (
//         <div className="content-panel">
//             <h2>European Competition Results</h2>
            
//             <div className="match-controls">
//                 <div className="control-group">
//                     <label>Competition:</label>
//                     <select 
//                         value={selectedCompetition} 
//                         onChange={(e) => setSelectedCompetition(e.target.value)}
//                         className="select-dropdown"
//                     >
//                         {competitions.map(comp => (
//                             <option key={comp} value={comp}>{comp}</option>
//                         ))}
//                     </select>
//                 </div>
                
//                 <div className="control-group">
//                     <label>Round:</label>
//                     <select 
//                         value={selectedRound} 
//                         onChange={(e) => setSelectedRound(e.target.value)}
//                         className="select-dropdown"
//                     >
//                         {rounds.map(round => (
//                             <option key={round} value={round}>{round}</option>
//                         ))}
//                     </select>
//                 </div>
//             </div>

//             {/* <h3 className="match-list-heading">
//                 {selectedCompetition} - {selectedRound}
//             </h3> */}

//             {/* Matchday Navigation Bar */}
//             {matchDays.length > 0 && (
//                 <div className="matchday-nav">
                    
//                     <button
//                         onClick={goToPreviousMatchday}
//                         disabled={isFirstMatchday || loading}
//                         className={`nav-btn ${isFirstMatchday || loading ? 'disabled' : ''}`}
//                     >
//                         Previous
//                     </button>

//                     <h3 className="matchday-heading">
//                         Matchday: {beautifyDate(matchDays[currentMatchdayIndex])}
//                     </h3>

//                     {/* Matchday Dropdown */}
//                     <select
//                         className="matchday-dropdown"
//                         value={matchDays[currentMatchdayIndex]}
//                         onChange={(e) => {
//                             const selectedDate = e.target.value;
//                             const newIndex = matchDays.indexOf(selectedDate);
//                             if (newIndex !== -1) setCurrentMatchdayIndex(newIndex);
//                         }}
//                     >
//                         {matchDays.map((day, i) => (
//                             <option key={i} value={day}>
//                                 {beautifyDate(day)}
//                             </option>
//                         ))}
//                     </select>

//                     <button
//                         onClick={goToNextMatchday}
//                         disabled={isLastMatchday || loading}
//                         className={`nav-btn ${isLastMatchday || loading ? 'disabled' : ''}`}
//                     >
//                         Next
//                     </button>

//                 </div>
//             )}

//             <div className="finished-matches">
//                 {/* {finishedMatches.map((match, index) => { */}
//                 {finishedMatchesInMatchday.map((match, index) => {
//                     const isFinished = match.status === 'FINISHED';
                    
//                     const scoreValue = isFinished 
//                         ? `${match.score_home_team} : ${match.score_away_team}` 
//                         : (match.score_home_team && match.score_away_team) 
//                             ? `${match.score_home_team} : ${match.score_away_team}` 
//                             : ''; // Use empty string for input if scores aren't set yet

//                     return (
//                         <div key={index} className={`match-card ${match.isKnown ? 'known-match' : ''}`}>
//                             {/* <span className="match-team home-team">{match.home_team}</span> */}
//                             <div className="match-team home-team">
//                                 {match.home_logo && (
//                                     <img
//                                         src={`data:image/png;base64,${match.home_logo}`}
//                                         alt={`${match.home_team} logo`}
//                                         className="team-logo"
//                                     />
//                                 )}
//                                 <span>{match.home_team}</span>
//                             </div>

//                             {/* Conditional Rendering for Score Input/Display */}
//                             {
//                                 <span className="match-score-display known-score">
//                                     {scoreValue || 'N/A'}
//                                 </span>
//                             }

//                             {/* <span className="match-team away-team">{match.away_team}</span> */}
//                             <div className="match-team away-team">
//                                 <span>{match.away_team}</span>
//                                 {match.away_logo && (
//                                     <img
//                                         src={`data:image/png;base64,${match.away_logo}`}
//                                         alt={`${match.away_team} logo`}
//                                         className="team-logo"
//                                     />
//                                 )}
//                             </div>
//                         </div>
//                     );
//                 })}
//             </div>
//         </div>
//     );
// }

// export default FootballResults;