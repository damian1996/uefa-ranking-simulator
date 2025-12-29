// src/Rankings.js
import React, { useEffect, useState, useMemo } from 'react';
import CountryClubs from "./CountryClubs";
import { BASE_URL } from './config';
import './App.css';

const SEASONS = ['2021/22', '2022/23', '2023/24', '2024/25', '2025/26'];


function Rankings() {
    let [rankings, setRankings] = useState([]);
    let [rankingsWithSimulations, setRankingsWithSimulations] = useState([]);
    const [selectedCountry, setSelectedCountry] = useState(null);
    const [selectedLogo, setSelectedLogo] = useState(null);
    let [clubPoints, setClubPoints] = useState({});
    let [clubPointsWithSimulations, setClubPointsWithSimulations] = useState({});
    const [clubLogos, setClubLogos] = useState({});
    const [simulationMode, setSimulationMode] = useState(false);
    
    
    const updateRankings = (data, simMode) => {
        let rankingsData = data.map((item, index) => {
            const sumForYears = (simMode ? item['ratings'] : item['ratings_with_sim']).reduce(
                (sum, scoreStr) => sum + parseFloat(scoreStr), 0);

            return {
                country: item['name'],
                logo: item['logo'], 
                scores: simMode ? item['ratings'] : item['ratings_with_sim'],
                total: sumForYears, // Total as a number for internal sorting
            };
        });
        rankingsData.sort((a, b) => b.total - a.total);
        rankingsData = rankingsData.map((item, index) => ({
            ...item,
            initialRank: index + 1, // This rank is fixed and used for display
            totalDisplay: item.total.toFixed(3)
        }));
        return rankingsData;
    }
 
    useEffect(() => {
        const getRankings = async () => {
            const url = `${BASE_URL}/rankings`;

            try {
                const response = await fetch(url);
                
                if (!response.ok) {
                    const errorDetail = await response.json();
                    throw new Error(errorDetail.detail || `HTTP error! Status: ${response.status}`);
                }

                const data = await response.json();

                const {
                    points_for_clubs,
                    points_for_clubs_with_sim,
                    logos_for_clubs
                } = data.reduce((acc, item) => {
                    acc.points_for_clubs[item.name] = item.clubs_points;
                    acc.points_for_clubs_with_sim[item.name] = item.clubs_points_with_sim;
                    acc.logos_for_clubs[item.name] = item.clubs_logos;
                    return acc;
                }, {
                    points_for_clubs: {},
                    points_for_clubs_with_sim: {},
                    logos_for_clubs: {}
                });
                
                const rankingsData = updateRankings(data, true);
                const rankingsDataWithSimulations = updateRankings(data, false); 

                setRankings(rankingsData);
                setRankingsWithSimulations(rankingsDataWithSimulations);
                setClubPoints(points_for_clubs);
                setClubPointsWithSimulations(points_for_clubs_with_sim);
                setClubLogos(logos_for_clubs);
            } catch (err) {
                console.error("Fetch error: ", err);
            } finally {
            }
        };
        getRankings();
    }, [selectedCountry]);
        
    // State for Sorting: Default sort is 'total' column, descending ('desc')
    const [sortConfig, setSortConfig] = useState({ 
        key: 'total', 
        direction: 'desc' 
    });

    // Sorting Logic: Now sorts by the selected column, but rank remains based on initial sort
    const sortedData = useMemo(() => {
        let sortableItems = (simulationMode ? [...rankingsWithSimulations] : [...rankings]);
        const { key, direction } = sortConfig;

        sortableItems.sort((a, b) => {
            let aValue;
            let bValue;
            
            if (key.startsWith('season-')) {
                const index = parseInt(key.split('-')[1]);
                aValue = parseFloat(a.scores[index]);
                bValue = parseFloat(b.scores[index]);
            } else if (key === 'country') {
                aValue = a.country;
                bValue = b.country;
            } else if (key === 'initialRank') { // Added logic to sort by initial rank
                aValue = a.initialRank;
                bValue = b.initialRank;
            } else {
                aValue = a.total; // 'total' is already a number
                bValue = b.total;
            }

            if (aValue < bValue) {
                return direction === 'asc' ? -1 : 1;
            }
            if (aValue > bValue) {
                return direction === 'asc' ? 1 : -1;
            }
            return 0;
        });

        return sortableItems; // Return the sorted data
    }, [rankings, rankingsWithSimulations, simulationMode, sortConfig]);

    // Handler for Header Clicks
    const requestSort = (key) => {
        let direction = 'asc';
        if (sortConfig.key === key && sortConfig.direction === 'asc') {
            direction = 'desc';
        }
        setSortConfig({ key, direction });
    };

    // Helper to render the sort indicator (arrow)
    const getSortIndicator = (key) => {
        if (sortConfig.key !== key) {
            return ' ';
        }
        return sortConfig.direction === 'asc' ? ' ↑' : ' ↓';
    };

    const toggleSimulationMode = () => {
        setSimulationMode(!simulationMode);
    };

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

            <p>
                Click on any column header to sort the table.{' '}
                <strong>Rank Position</strong> is fixed based on the default Total Points sort.<br />
                Click on any country name to see a list of clubs with their points gathered.
            </p>
            <table className="ranking-table">
                <thead>
                    <tr>
                        {/* Changed the key from 'rank' to 'initialRank' */}
                        <th onClick={() => requestSort('initialRank')}>Rank{getSortIndicator('initialRank')}</th>
                        <th onClick={() => requestSort('country')}>Country{getSortIndicator('country')}</th>
                        {SEASONS.map((season, index) => (
                            <th 
                                key={season}
                                onClick={() => requestSort(`season-${index}`)}
                            >
                                {season}{getSortIndicator(`season-${index}`)}
                            </th>
                        ))}
                        <th 
                            className="total-col"
                            onClick={() => requestSort('total')}
                        >
                            Total Points{getSortIndicator('total')}
                        </th>
                    </tr>
                </thead>
                <tbody>
                    {sortedData.map((data) => (
                        <tr key={data.country}>
                            {/* Display the fixed initialRank */}
                            <td>{data.initialRank}</td>
                            <td 
                                className="country-name clickable" 
                                onClick={() => {
                                    setSelectedCountry(data.country)
                                    setSelectedLogo(data.logo)
                                }}
                            >
                                {data.logo && (
                                    <img
                                        src={`data:image/png;base64,${data.logo}`}
                                        alt={`${data.country} flag`}
                                        className="country-logo"
                                    />
                                )}
                                <span>{data.country}</span>
                            </td>

                            {data.scores.map((score, index) => (
                                <td key={index}>{score}</td>
                            ))}
                            <td className="total-col total-score">{data.totalDisplay}</td>
                        </tr>
                    ))}
                </tbody>
            </table>

            {selectedCountry && selectedLogo && (
                <CountryClubs 
                    country={selectedCountry}
                    countryFlag={selectedLogo}
                    clubPoints={(simulationMode ? clubPointsWithSimulations[selectedCountry] : clubPoints[selectedCountry])}
                    clubsLogos={clubLogos[selectedCountry]}
                    onClose={() => {
                        setSelectedCountry(null)
                        setSelectedLogo(null)
                    }} 
                />
            )}
            
        </div>
    );
}

export default Rankings;