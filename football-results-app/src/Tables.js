// src/Tables.js
import React, { useEffect, useState, useMemo } from 'react';
import { BASE_URL } from './consts/config';
import './css/Tables.css'; 

const LEAGUES = ["Champions League", "Europa League", "Conference League"];
const LEAGUES_TO_SHORTNAMES = {
    "Champions League": "UCL",
    "Europa League": "UEL",
    "Conference League": "UECL"
}

// --- Logo Imports (REPLACE THESE PLACEHOLDERS WITH ACTUAL IMPORTS IN YOUR PROJECT) ---
// Example: import UclLogo from './logos/UCL.png';
const UCL_Logo = './logos/UCL.png'; 
const UEL_Logo = './logos/UEL.png'; 
const UECL_Logo = './logos/UECL.png'; 

const LOGOS = {
    "Champions League": UCL_Logo,
    "Europa League": UEL_Logo,
    "Conference League": UECL_Logo,
};

/**
 * Converts the raw data object for a single league into a sortable array of club objects.
 * This is the initial ranking based on football rules (Points > Goal Diff > Scored).
 */
const formatAndRankData = (clubs) => {
    clubs = clubs.map((club) => ({
        ...club,
        goal_diff: club.scored - club.conceded
    }))
    clubs.sort((a, b) => {
        if (b.points !== a.points) return b.points - a.points;
        if (b.goal_diff !== a.goal_diff) return b.goal_diff - a.goal_diff;
        return b.scored - a.scored;
    });

    return clubs.map((club, index) => ({
        ...club,
        initialRank: index + 1
    }));
};

function Tables() {
    const [allRankings, setAllRankings] = useState(null);
    const [allRankingsWithSims, setAllRankingsWithSims] = useState(null);
    const [selectedLeague, setSelectedLeague] = useState(LEAGUES_TO_SHORTNAMES[LEAGUES[0]]);
    const [simulationMode, setSimulationMode] = useState(false);
    const [isLoading, setIsLoading] = useState(false);
    
    const [sortConfig, setSortConfig] = useState({ 
        key: 'initialRank', 
        direction: 'asc' 
    });

    const requestSort = (key) => {
        let direction = 'desc'; 
        
        if (sortConfig.key === key && sortConfig.direction === 'desc') {
            direction = 'asc';
        } 
        
        if (key === 'club_name' && sortConfig.key !== key) {
             direction = 'asc';
        }

        setSortConfig({ key, direction });
    };

    const getSortIndicator = (key) => {
        if (sortConfig.key !== key) {
            return '';
        }
        return sortConfig.direction === 'asc' ? ' ↑' : ' ↓';
    };


    useEffect(() => {
        const getRankings = async () => {
            setIsLoading(true);
            
            const url = `${BASE_URL}/league_tables`;

            try {
                const response = await fetch(url);
                
                if (!response.ok) {
                    const errorDetail = await response.json();
                    throw new Error(errorDetail.detail || `HTTP error! Status: ${response.status}`);
                }

                const data = await response.json();

                setAllRankings(data[0]);
                setAllRankingsWithSims(data[1]);
            } catch (err) {
                console.error("Fetch error: ", err);
            } finally {
                setIsLoading(false);
            }
        };
        getRankings();
    }, []);

    const sortedLeagueData = useMemo(() => {
        if (!allRankings) return [];
        const rawData = (simulationMode ? allRankingsWithSims[selectedLeague] || {} : allRankings[selectedLeague] || {});
        let sortableItems = formatAndRankData(rawData); 

        const { key, direction } = sortConfig;
        
        if (key === 'initialRank') {
             if (direction === 'desc') {
                return sortableItems.reverse();
             }
             return sortableItems;
        }

        sortableItems.sort((a, b) => {
            let aValue = a[key];
            let bValue = b[key];

            if (typeof aValue === 'string') {
                aValue = aValue.toUpperCase(); 
                bValue = bValue.toUpperCase();
            }

            if (aValue < bValue) {
                return direction === 'asc' ? -1 : 1;
            }
            if (aValue > bValue) {
                return direction === 'asc' ? 1 : -1;
            }
            return 0;
        });

        return sortableItems;
    }, [allRankings, allRankingsWithSims, simulationMode, selectedLeague, sortConfig]);

    const getMatchHistoryStyle = (result) => {
        switch (result) {
            case 'W': return { backgroundColor: '#4caf50', color: 'white' }; 
            case 'D': return { backgroundColor: '#ff9800', color: 'white' }; 
            case 'L': return { backgroundColor: '#f44336', color: 'white' }; 
            default: return {};
        }
    };
    
    const toggleSimulationMode = () => {
        setSimulationMode(!simulationMode);
    };

    if (isLoading) {
        return <div className="loading-state">Loading rankings...</div>;
    }

    if (!allRankings) {
        return <div className="error-state">Failed to load rankings data.</div>;
    }

    return (
        <div className="content-panel">
            <div className="title-row" style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
                <h2>🏆 UEFA National Ranking</h2>

                <button 
                    className="sim-toggle-btn"
                    onClick={toggleSimulationMode}
                    style={{
                        padding: '6px 12px',
                        fontSize: '14px',
                        cursor: 'pointer',
                        borderRadius: '8px'
                    }}
                >
                    {simulationMode ? 'Show Current Results' : 'Show Current + Simulated Results'}
                </button>
            </div>
            {/* <h2 style={{ marginBottom: '16px' }}>🏆 Club Group Stage Rankings</h2> */}

            {/* League Switcher Buttons with Logos */}
            <div className="league-switcher" style={{ display: 'flex', gap: '8px', marginBottom: '20px' }}>
                {LEAGUES.map(league => (
                    <button
                        key={league}
                        onClick={() => setSelectedLeague(LEAGUES_TO_SHORTNAMES[league])}
                        style={{
                            padding: '10px 15px',
                            cursor: 'pointer',
                            borderRadius: '6px',
                            border: `2px solid ${selectedLeague === league ? '#007bff' : '#ccc'}`,
                            backgroundColor: selectedLeague === league ? '#e9f5ff' : 'white',
                            fontWeight: selectedLeague === league ? 'bold' : 'normal',
                            display: 'flex',
                            alignItems: 'center',
                            gap: '8px',
                        }}
                    >
                        {/* Image element for the logo */}
                        <img 
                            // NOTE: Replace LOGOS[league] with your actual imported image variable 
                            // (e.g., if league is 'Champions League', use UclLogo imported earlier)
                            src={LOGOS[league]} 
                            alt={`${league} logo`}
                            style={{ height: '20px' }}
                        />
                        {league}
                    </button>
                ))}
            </div>

            {/* Ranking Table */}
            <table className="ranking-table club-ranking-table">
                <thead>
                    <tr>
                        <th 
                            title="Rank"
                            style={{ width: '40px', cursor: 'pointer' }}
                            onClick={() => requestSort('initialRank')}
                        >
                            {getSortIndicator('initialRank')} 
                        </th> 
                        <th 
                            title="Club Name"
                            style={{ textAlign: 'left', cursor: 'pointer' }}
                            onClick={() => requestSort('club_name')}
                        >
                            Club{getSortIndicator('club_name')}
                        </th>
                        <th title="Matches Played" onClick={() => requestSort('played')} style={{ cursor: 'pointer' }}>
                            P{getSortIndicator('played')}
                        </th>
                        <th title="Won" onClick={() => requestSort('win')} style={{ cursor: 'pointer' }}>
                            W{getSortIndicator('win')}
                        </th>
                        <th title="Drawn" onClick={() => requestSort('draw')} style={{ cursor: 'pointer' }}>
                            D{getSortIndicator('draw')}
                        </th>
                        <th title="Lost" onClick={() => requestSort('loss')} style={{ cursor: 'pointer' }}>
                            L{getSortIndicator('loss')}
                        </th>
                        <th title="Goals Scored" onClick={() => requestSort('scored')} style={{ cursor: 'pointer' }}>
                            Scored{getSortIndicator('scored')}
                        </th>
                        <th title="Goals Conceded" onClick={() => requestSort('conceded')} style={{ cursor: 'pointer' }}>
                            Conceded{getSortIndicator('conceded')}
                        </th>
                        <th title="Goal Difference" onClick={() => requestSort('goal_diff')} style={{ cursor: 'pointer' }}>
                            Goal diff{getSortIndicator('goal_diff')}
                        </th>
                        <th onClick={() => requestSort('points')} style={{ cursor: 'pointer' }}>
                            Points{getSortIndicator('points')}
                        </th>
                        <th title="Form Guide">Form Guide</th>
                    </tr>
                </thead>
                <tbody>
                    {sortedLeagueData.map((club, index) => (
                        <tr key={club.club_name}>
                            <td>{club.initialRank}</td>
                            <td className="club-name">
                                {club.logo && (
                                    <img
                                        src={`data:image/png;base64,${club.logo}`}
                                        alt={`${club.club_name} logo`}
                                        className="club-logo"
                                        style={{ marginRight: '8px' }}
                                    />
                                )}
                                <span>{club.club_name}</span>
                            </td>

                            <td>{club.played}</td>
                            <td>{club.win}</td>
                            <td>{club.draw}</td>
                            <td>{club.loss}</td>
                            <td>{club.scored}</td>
                            <td>{club.conceded}</td>
                            <td>{club.goal_diff}</td>
                            <td style={{ fontWeight: 'bold' }}>{club.points}</td>

                            <td style={{ display: 'flex', gap: '2px', justifyContent: 'center' }}>
                                {[...club.matches_history].reverse().map(([result, str_result], index) => (
                                    <span
                                        key={index}
                                        className="form-result"
                                        data-tip={str_result}
                                        // className="form-result"
                                        // title={str_result} // <<< tooltip here
                                        style={{
                                            ...getMatchHistoryStyle(result),
                                            borderRadius: '50%',
                                            width: '20px',
                                            height: '20px',
                                            display: 'inline-flex',
                                            alignItems: 'center',
                                            justifyContent: 'center',
                                            fontSize: '10px',
                                            cursor: 'pointer'
                                        }}
                                    >
                                        {result}
                                    </span>
                                ))}
                            </td>
                        </tr>
                    ))}
                </tbody>
            </table>
        </div>
    );
}

export default Tables;