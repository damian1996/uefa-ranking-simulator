// src/FootballResults.js
import React, { useState, useEffect, useMemo, useCallback } from 'react';
import { 
    competitions,
    competitionsMap,
    rounds, 
    roundsMap,
    SIMULATION_OPTIONS,
    POWER_SCORES
} from './data';
import './App.css'; 


const simulateMatchScore = (teamA, teamB, method) => {
    if (method === 'Randomly' || !POWER_SCORES[method]) {
        // Purely random outcome (33% chance of home win, 33% away, 33% draw logic)
        const r = Math.random();
        if (r < 0.38) { return `${Math.floor(Math.random() * 3) + 1}:${Math.floor(Math.random() * 2)}`; } // Home Win ~38%
        if (r < 0.62) { const d = Math.floor(Math.random() * 2); return `${d}:${d}`; } // Draw ~24%
        return `${Math.floor(Math.random() * 2)}:${Math.floor(Math.random() * 3) + 1}`; // Away Win ~38%
    }
    
    // Power-based simulation
    const scores = POWER_SCORES[method];
    const powerA = scores[teamA] || 50; // Use 50 as default if not in list
    const powerB = scores[teamB] || 50;

    const totalPower = powerA + powerB;
    // Base chance of home win (e.g., 40%) + power difference influence
    const baseHomeAdvantage = 0.40; 
    const powerInfluence = (powerA - powerB) / totalPower * 0.2; // Max +/- 20% influence
    
    const chanceOfAWin = Math.max(0.2, Math.min(0.8, baseHomeAdvantage + powerInfluence));
    
    // Use the calculated chance
    const r = Math.random();

    if (r < chanceOfAWin) { 
        return `${Math.floor(Math.random() * 3) + 1}:${Math.floor(Math.random() * 2)}`;
    } else if (r < chanceOfAWin + 0.2) { 
        const d = Math.floor(Math.random() * 2); 
        return `${d}:${d}`;
    } else {
        return `${Math.floor(Math.random() * 2)}:${Math.floor(Math.random() * 3) + 1}`;
    }
};

// --- Main Component ---
function FootballResults() {
    const [selectedCompetition, setSelectedCompetition] = useState(competitions[0]);
    const [selectedRound, setSelectedRound] = useState(rounds[0]);
    const [matches, setMatches] = useState([]);
    const [simulationMethod, setSimulationMethod] = useState(SIMULATION_OPTIONS[0].value);
    const [error, setError] = useState(null);
    console.log("RENDERE", matches);

    // Effect to regenerate the match list whenever competition or round changes
    useEffect(() => {
        const getMatches = async () => {
            const BASE_URL = 'http://127.0.0.1:8000';
            const competitionName = competitionsMap[selectedCompetition];
            const roundName = roundsMap[selectedRound];
            const url = `${BASE_URL}/matches/${competitionName}/${roundName}`;

            try {
                const response = await fetch(url);
                
                if (!response.ok) {
                    const errorDetail = await response.json();
                    throw new Error(errorDetail.detail || `HTTP error! Status: ${response.status}`);
                }

                const data = await response.json();
                setMatches(data);
                setError(null);
            } catch (err) {
                console.error("Fetch error: ", err);
                setError(err.message);
            } finally {
                // ...
            }
        };
        getMatches();
    }, [selectedCompetition, selectedRound]);

    // Handler for Manual Score Entry
    const handleScoreChange = useCallback((index, newScore) => {
        setMatches(prevMatches => {
            const updatedMatches = [...prevMatches];
            // Only allow changing if it's NOT a known/fixed result
            if (!updatedMatches[index].isKnown) {
                updatedMatches[index] = {
                    ...updatedMatches[index],
                    score: newScore // Expecting format "X:Y" or empty
                };
            }
            return updatedMatches;
        });
    }, []);

    // Handler for Simulation
    const handleSimulate = () => {
        if (simulationMethod === 'Manual Edit') {
            alert("Select a simulation method (Transfermarkt, Opta, or Randomly) or enter scores manually.");
            return;
        }

        const simulatedMatches = matches.map(match => {
            // Keep the known results fixed
            if (match.isKnown) {
                return match;
            }
            
            // Simulate missing results
            const simulatedScore = simulateMatchScore(match.home, match.away, simulationMethod);
            return {
                ...match,
                score: simulatedScore
            };
        });
        setMatches(simulatedMatches);
    };

    const isSimulationMode = simulationMethod !== 'Manual Edit';

    return (
        <div className="content-panel">
            <h2>European Competition Results</h2>
            
            <div className="match-controls">
                <div className="control-group">
                    <label>Competition:</label>
                    <select 
                        value={selectedCompetition} 
                        onChange={(e) => setSelectedCompetition(e.target.value)}
                        className="select-dropdown"
                    >
                        {competitions.map(comp => (
                            <option key={comp} value={comp}>{comp}</option>
                        ))}
                    </select>
                </div>
                
                <div className="control-group">
                    <label>Round:</label>
                    <select 
                        value={selectedRound} 
                        onChange={(e) => setSelectedRound(e.target.value)}
                        className="select-dropdown"
                    >
                        {rounds.map(round => (
                            <option key={round} value={round}>{round}</option>
                        ))}
                    </select>
                </div>
            </div>

            <div className="simulation-controls-container">
                 <div className="control-group">
                    <label>Result Entry Method:</label>
                    <select 
                        value={simulationMethod} 
                        onChange={(e) => setSimulationMethod(e.target.value)}
                        className="select-dropdown"
                    >
                        {SIMULATION_OPTIONS.map(option => (
                            <option key={option.value} value={option.value}>{option.label}</option>
                        ))}
                    </select>
                </div>
                {!isSimulationMode ? (
                    <p className="note manual-note">
                        *Enter results in the "Home:Away" format (e.g., 2:1) for missing matches below.
                    </p>
                ) : (
                    <button onClick={handleSimulate} className="simulate-button">
                        Run Simulation ({simulationMethod})
                    </button>
                )}
            </div>

            <h3 className="match-list-heading">
                {selectedCompetition} - {selectedRound}
            </h3>

            <div className="simulated-matches">
                {matches.map((match, index) => {
                    const isFinished = match.status === 'FINISHED';
                    
                    const shouldDisplayScore = isFinished || (match.isKnown && isSimulationMode);

                    const scoreValue = isFinished 
                        ? `${match.score_home_team} : ${match.score_away_team}` 
                        : (match.score_home_team && match.score_away_team) 
                            ? `${match.score_home_team} : ${match.score_away_team}` 
                            : ''; // Use empty string for input if scores aren't set yet

                    return (
                        <div key={index} className={`match-card ${match.isKnown ? 'known-match' : ''}`}>
                            {/* <span className="match-team home-team">{match.home_team}</span> */}
                            <div className="match-team home-team">
                                {match.home_logo && (
                                    <img
                                        src={`data:image/png;base64,${match.home_logo}`}
                                        alt={`${match.home_team} logo`}
                                        className="team-logo"
                                    />
                                )}
                                <span>{match.home_team}</span>
                            </div>

                            {/* Conditional Rendering for Score Input/Display */}
                            {shouldDisplayScore ? (
                                // Display Score (Immutable/Finished/Simulated)
                                <span className="match-score-display known-score">
                                    {scoreValue || 'N/A'}
                                </span>
                            ) : (
                                // Input Field (Editable)
                                <input
                                    type="text"
                                    // The value in the input field will be the score if present, otherwise blank for entry
                                    value={scoreValue}
                                    onChange={(e) => handleScoreChange(index, e.target.value)}
                                    className="score-input"
                                    placeholder="e.g. 2:1"
                                />
                            )}

                            {/* <span className="match-team away-team">{match.away_team}</span> */}
                            <div className="match-team away-team">
                                <span>{match.away_team}</span>
                                {match.away_logo && (
                                    <img
                                        src={`data:image/png;base64,${match.away_logo}`}
                                        alt={`${match.away_team} logo`}
                                        className="team-logo"
                                    />
                                )}
                            </div>
                        </div>
                    );
                })}
            </div>

            <p className="note">
                **Known results are marked with a green border and cannot be changed.**
            </p>
        </div>
    );
}

export default FootballResults;