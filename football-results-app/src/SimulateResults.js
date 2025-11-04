// src/SimulateResults.js
import React, { useState } from 'react';
import { footballClubsData } from './data';
import './App.css'; 

// Pre-defined dummy "power scores" for demonstration
const POWER_SCORES = {
    'Transfermarkt Team Values': {
        'Legia Warszwa': 50.0, // Example value (millions)
        'Lech Poznan': 65.0,
        'Rakow': 40.0,
    },
    'Opta Power Ranking': {
        'Legia Warszwa': 75.0, // Example value (ranking score)
        'Lech Poznan': 85.0,
        'Rakow': 60.0,
    }
};

const SIMULATION_OPTIONS = [
    { value: 'Transfermarkt Team Values', label: 'Transfermarkt Team Values' },
    { value: 'Opta Power Ranking', label: 'Opta Power Ranking' },
    { value: 'Randomly', label: 'Randomly' },
];

// Helper function to simulate a match score (e.g., 2:1) based on a chance parameter
const simulateScore = (chanceOfHomeWin) => {
    const r = Math.random();

    if (r < chanceOfHomeWin) {
        // Home Win (e.g., 2:1, 1:0)
        return `${Math.floor(Math.random() * 3) + 1}:${Math.floor(Math.random() * 2)}`;
    } else if (r < chanceOfHomeWin + 0.2) { 
        // Draw (e.g., 1:1, 0:0) - 20% chance
        const drawScore = Math.floor(Math.random() * 2);
        return `${drawScore}:${drawScore}`;
    } else {
        // Away Win (e.g., 0:2, 1:3)
        return `${Math.floor(Math.random() * 2)}:${Math.floor(Math.random() * 3) + 1}`;
    }
};

function SimulateResults() {
    const [selectedMethod, setSelectedMethod] = useState(SIMULATION_OPTIONS[0].value);
    const [simulatedResults, setSimulatedResults] = useState([]);
    
    // Clubs for simulation (using the keys from the original data)
    const clubs = Object.keys(footballClubsData);

    const handleSimulate = () => {
        const results = [];
        
        // Simple simulation: Legia vs Lech (Home vs Away)
        const teamA = clubs[0]; // Legia
        const teamB = clubs[1]; // Lech
        
        let resultA;
        let resultB;

        if (selectedMethod === 'Randomly') {
            // Purely random outcome
            resultA = simulateScore(0.33); // Equal chance for all outcomes
            resultB = simulateScore(0.33);
        } else {
            // Power-based simulation (e.g., Transfermarkt or Opta)
            const scores = POWER_SCORES[selectedMethod];
            const powerA = scores[teamA];
            const powerB = scores[teamB];
            
            // Calculate chance of Home Win (Team A is "Home")
            // Simple model: Higher power means higher chance of winning
            const totalPower = powerA + powerB;
            const chanceOfAWin = powerA / totalPower * 0.7; // Factor to keep it less than 100%
            
            // Simulating a hypothetical match: Team A vs Team B
            resultA = simulateScore(chanceOfAWin); 

            // Simulating another hypothetical match: Team B vs Team A
            const chanceOfBWin = powerB / totalPower * 0.7;
            resultB = simulateScore(chanceOfBWin); 
        }

        results.push({ match: `${teamA} vs ${teamB}`, score: resultA, method: selectedMethod });
        results.push({ match: `${teamB} vs ${teamA}`, score: resultB, method: selectedMethod });

        setSimulatedResults(results);
    };

    return (
        <div className="content-panel">
            <h2>Simulate Missing Results</h2>
            <p>Select a method to generate a hypothetical match result based on the chosen strategy:</p>

            <div className="simulation-controls">
                <label htmlFor="simulation-method" style={{fontWeight: 'bold', marginRight: '10px'}}>
                    Simulation Method:
                </label>
                <select 
                    id="simulation-method" 
                    value={selectedMethod} 
                    onChange={(e) => setSelectedMethod(e.target.value)}
                    className="select-dropdown"
                >
                    {SIMULATION_OPTIONS.map(option => (
                        <option key={option.value} value={option.value}>
                            {option.label}
                        </option>
                    ))}
                </select>
                <button onClick={handleSimulate} className="simulate-button">
                    Simulate Match
                </button>
            </div>
            
            {/* Display Simulated Results */}
            {simulatedResults.length > 0 && (
                <div className="simulated-output">
                    <h3>Simulated Matches ({selectedMethod})</h3>
                    {simulatedResults.map((res, index) => (
                        <div key={index} className="simulated-result-item">
                            <span className="match-name">{res.match}:</span> 
                            <span className="match-score">{res.score}</span>
                        </div>
                    ))}
                    <p style={{ marginTop: '15px', color: '#666' }}>
                        *This is a simplified simulation based on hypothetical match-up and scores.
                    </p>
                </div>
            )}
        </div>
    );
}

export default SimulateResults;