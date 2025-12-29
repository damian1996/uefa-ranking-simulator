// src/FootballResults.js
import React, { useState, useEffect, useMemo, useCallback } from 'react';
import { 
    competitions,
    competitionsMap,
    roundsMap,
    SIMULATION_OPTIONS,
    SIMULATION_OPTIONS_DB
} from './data';
import { BASE_URL } from './config';
import './App.css'; 


const extractMatchday = (dateString) => {
    const onlyMatchday = dateString.split('T')[0];
    return onlyMatchday;
};

function beautifyDate(dateStr) {
    const date = new Date(dateStr);
    return date.getDate() + " " +
         date.toLocaleString('en-US', { month: 'long' }) +
         " " + date.getFullYear();
}


function FutureMatches() {
    const [selectedCompetition, setSelectedCompetition] = useState(competitions[0]);
    const [rounds, setRounds] = useState([]);
    const [selectedRound, setSelectedRound] = useState(rounds[0]);
    const [upcomingMatches, setUpcomingMatches] = useState([]);
    
    const [matchesInMatchday, setMatchesInMatchday] = useState([]);
    const [matchDays, setMatchDays] = useState([]);
    const [currentMatchdayIndex, setCurrentMatchdayIndex] = useState(0);
    
    const [simulatedMatches, setSimulatedMatches] = useState([]);
    const [simulationMethod, setSimulationMethod] = useState(SIMULATION_OPTIONS[0].value);
    const [showSimulatedResults, setShowSimulatedResults] = useState(false);

    const [loading, setLoading] = useState(false);
    const [error, setError] = useState(null);

    const getSimulations = async () => {
        if(!selectedRound) return;
        
        const competitionName = competitionsMap[selectedCompetition];
        const url = `${BASE_URL}/simulate/${simulationMethod}`;

        try {
            const response = await fetch(url, {
                method: "POST"
            });
            
            if (!response.ok) {
                const errorDetail = await response.json();
                throw new Error(errorDetail.detail || `HTTP error! Status: ${response.status}`);
            }

            const data = await response.json();
            setSimulatedMatches(data);
            setError(null);

            return data;
        } catch (err) {
            console.error("Fetch error: ", err);
            setError(err.message);
        } finally {
        }
    };

    useEffect(() => {
        const fetchRounds = async () => {            
            const mode = 'future';
            const url = `${BASE_URL}/rounds/${mode}`;

            try {
                const response = await fetch(url);
                
                if (!response.ok) {
                    const errorDetail = await response.json();
                    throw new Error(errorDetail.detail || `HTTP error! Status: ${response.status}`);
                }
                const data = await response.json(); // expecting a list of round strings
                setRounds(data);
                setSelectedRound(data[0]); // set first round as default
            } catch (err) {
                console.error("Failed to fetch rounds:", err);
                setError(err.message);
            }
        };

        fetchRounds();
    }, []);

    // Effect to regenerate the match list whenever competition or round changes
    useEffect(() => {
        const getMatches = async () => {
            if(!selectedRound) return;
            setLoading(true);
            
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
                             
                const matches = data.filter(item => item.status === 'UPCOMING');
                setUpcomingMatches(matches);

                const matchDays = Array.from(new Set(matches.map(m => extractMatchday(m.date)).sort()));
                setMatchDays(matchDays);
                setCurrentMatchdayIndex(0);

                const matchesInMatchday = matches.filter(item => extractMatchday(item.date) == matchDays[0]);
                setMatchesInMatchday(matchesInMatchday);

                setError(null);
            } catch (err) {
                console.error("Fetch error: ", err);
                setError(err.message);
            } finally {
                setLoading(false);
            }
        };
        getMatches();
    }, [selectedCompetition, selectedRound]);

    useEffect(() => {
        getSimulations();
    }, [simulationMethod]);

    useEffect(() => {
        const getCorrectMatchdayMatches = async () => {
            try {                
                if (!upcomingMatches.length || !matchDays.length) return;

                const filtered = upcomingMatches.filter(item => extractMatchday(item.date) == matchDays[currentMatchdayIndex]);
                setMatchesInMatchday(filtered);
                
                setError(null);
            } catch (err) {
                console.error("Fetch error: ", err);
                setError(err.message);
            } finally {
                // setLoading(false);
            }
        };
        getCorrectMatchdayMatches();
    }, [upcomingMatches, currentMatchdayIndex, matchDays]);

    useEffect(() => {
        const removeSimulatedMatches = async () => {
            if (!simulatedMatches.length) {
                try {
                    const url = `${BASE_URL}/delete_simulations`;
                    console.log('remove simulated matches');
                    await fetch(url, {
                        method: "POST"
                    });

                } catch (err) {
                    console.error("Fetch error: ", err);
                    setError(err.message);
                }
            }
        }
        removeSimulatedMatches();
    }, [simulatedMatches]);

    // Handler for Manual Score Entry
    const handleScoreChange = useCallback((index, newScore) => {
        setUpcomingMatches(prevMatches => {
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
    const handleSimulate = async () => {
        if (simulationMethod === 'Manual Edit') {
            alert("Select a simulation method (Transfermarkt, Opta, or Randomly) or enter scores manually.");
            return;
        }

        let sims = simulatedMatches;

        if (!simulatedMatches.length) {
            // alert("Simulation is not ready yet. Try again in a moment.");
            sims = await getSimulations();
        }

        setShowSimulatedResults(true);

        const competitionName = competitionsMap[selectedCompetition];
        const roundName = roundsMap[selectedRound];
        // Use the already-loaded simulated matches

        const newUpcomingMatches = sims
        .filter(match =>
            match.competition === competitionName &&
            match.round === roundName
        )
        .map(match => ({
            ...match,
            score: `${match.score_home_team}:${match.score_away_team}`
        }));

        setUpcomingMatches(newUpcomingMatches);

        // const matchesInMatchday = newUpcomingMatches.filter(item => extractMatchday(item.date) == matchDays[setCurrentMatchdayIndex]);
        // setMatchesInMatchday(matchesInMatchday);
    };

    const handleClearSimulation = () => {
        console.log("HEHE");
        setShowSimulatedResults(false);
        setSimulatedMatches([]);
        setUpcomingMatches(prev =>
            prev.map(match => ({
                ...match,
                score: "",
                score_home_team: '-',
                score_away_team: '-'
            }))
        );
    };


    const isSimulationMode = simulationMethod !== 'Manual Edit';

    const matchesToDisplay = showSimulatedResults
    ? simulatedMatches.filter(
        m =>
            m.competition === competitionsMap[selectedCompetition] &&
            m.round === roundsMap[selectedRound]
      )
    : upcomingMatches;

    const goToPreviousMatchday = () => {
        setCurrentMatchdayIndex(prevIndex => Math.max(0, prevIndex - 1));
    };

    const goToNextMatchday = () => {
        setCurrentMatchdayIndex(prevIndex => Math.min(matchDays.length - 1, prevIndex + 1));
    };

    const isFirstMatchday = currentMatchdayIndex === 0;
    const isLastMatchday = currentMatchdayIndex === matchDays.length - 1;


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
                    <label>Simulation Method:</label>
                    <select 
                        value={simulationMethod} 
                        onChange={(e) => setSimulationMethod(SIMULATION_OPTIONS_DB[e.target.value])}
                        className="select-dropdown"
                    >
                        {SIMULATION_OPTIONS.map(option => (
                            <option key={option.value} value={option.value}>{option.label}</option>
                        ))}
                    </select>
                </div>

                {!isSimulationMode ? (
                    <p className="note manual-note">
                        <em>Enter results in the "Home:Away" format (e.g., 2:1) for missing matches below.</em>
                    </p>
                ) : (
                    <div className="simulation-buttons">
                        <button onClick={handleSimulate} className="simulate-button">
                            Run Simulation
                        </button>

                        {/* <button onClick={handleClearSimulation} className="clear-button">
                            Clear Simulation
                        </button> */}
                    </div>
                )}
                <button onClick={handleClearSimulation} className="clear-button">
                    Clear Simulations
                </button>
            </div>

            {/* <h3 className="match-list-heading">
                {selectedCompetition} - {selectedRound}
            </h3> */}
            
            {/* Matchday Navigation Bar */}
            {matchDays.length > 0 && (
                <div className="matchday-nav">
                    
                    <button
                        onClick={goToPreviousMatchday}
                        disabled={isFirstMatchday || loading}
                        className={`nav-btn ${isFirstMatchday || loading ? 'disabled' : ''}`}
                    >
                        Previous
                    </button>

                    <h3 className="matchday-heading">
                        Matchday: {beautifyDate(matchDays[currentMatchdayIndex])}
                    </h3>

                    {/* Matchday Dropdown */}
                    <select
                        className="matchday-dropdown"
                        value={matchDays[currentMatchdayIndex]}
                        onChange={(e) => {
                            const selectedDate = e.target.value;
                            const newIndex = matchDays.indexOf(selectedDate);
                            if (newIndex !== -1) setCurrentMatchdayIndex(newIndex);
                        }}
                    >
                        {matchDays.map((day, i) => (
                            <option key={i} value={day}>
                                {beautifyDate(day)}
                            </option>
                        ))}
                    </select>

                    <button
                        onClick={goToNextMatchday}
                        disabled={isLastMatchday || loading}
                        className={`nav-btn ${isLastMatchday || loading ? 'disabled' : ''}`}
                    >
                        Next
                    </button>

                </div>
            )}

            <div className="simulated-matches">
                {matchesInMatchday.map((match, index) => {
                    const isFinished = match.status === 'FINISHED';
                    
                    const shouldDisplayScore = isFinished || isSimulationMode; // (match.isKnown && isSimulationMode);
                    
                    const safe = (n) => (n === null || n === undefined || n < 0 ? '-' : n);

                    const scoreValue = isFinished
                        ? `${safe(match.score_home_team)} : ${safe(match.score_away_team)}`
                        : (!isSimulationMode
                            ? match.score || ''
                            : `${safe(match.score_home_team)} : ${safe(match.score_away_team)}`
                        );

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
                                    // // The value in the input field will be the score if present, otherwise blank for entry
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
                <strong>Known results are marked with a green border and cannot be changed.</strong>
            </p>
        </div>
    );
}

export default FutureMatches;