// src/Rankings.js
import React, { useEffect, useState, useMemo } from 'react';
import CountryClubs from "./CountryClubs";
import { uefaCountries } from './data';
import './App.css';

const SEASONS = ['2021/22', '2022/23', '2023/24', '2024/25', '2025/26'];


function Rankings() {
    const [rankings, setRankings] = useState([]);
    const [selectedCountry, setSelectedCountry] = useState(null);

    useEffect(() => {
        const getRankings = async () => {
            const BASE_URL = 'http://127.0.0.1:8000';
            const url = `${BASE_URL}/rankings`;

            try {
                const response = await fetch(url);
                
                if (!response.ok) {
                    const errorDetail = await response.json();
                    throw new Error(errorDetail.detail || `HTTP error! Status: ${response.status}`);
                }

                const data = await response.json();
                let rankingsData = data.map((item, index) => {
                    const sumForYears = item['ratings'].reduce((sum, scoreStr) => sum + parseFloat(scoreStr), 0);

                    return {
                        country: item['name'],
                        logo: item['logo'], 
                        scores: item['ratings'],
                        total: sumForYears // Total as a number for internal sorting
                    };
                });
                rankingsData.sort((a, b) => b.total - a.total);
                rankingsData = rankingsData.map((item, index) => ({
                    ...item,
                    initialRank: index + 1, // This rank is fixed and used for display
                    totalDisplay: item.total.toFixed(3)
                }));
                setRankings(rankingsData);
            } catch (err) {
                console.error("Fetch error: ", err);
            } finally {
                // ...
            }
        };
        getRankings();
    }, []);
    
    // Initial Data Generation: Data is generated and pre-sorted by 'total' descending
    // const initialData = useMemo(() => rankings, []);
    
    // State for Sorting: Default sort is 'total' column, descending ('desc')
    const [sortConfig, setSortConfig] = useState({ 
        key: 'total', 
        direction: 'desc' 
    });

    // Sorting Logic: Now sorts by the selected column, but rank remains based on initial sort
    const sortedData = useMemo(() => {
        let sortableItems = [...rankings];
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
    }, [rankings, sortConfig]);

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

    return (
        <div className="content-panel">
            <h2>🏆 UEFA National Ranking (Last 5 Seasons)</h2>
            <p>
                *Click on any column header to sort the table. **Rank Position** is fixed based on the default Total Points sort.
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
                                onClick={() => setSelectedCountry(data.country)}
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

            {selectedCountry && (
                <CountryClubs 
                    country={selectedCountry} 
                    onClose={() => setSelectedCountry(null)} 
                />
            )}
            
        </div>
    );
}

export default Rankings;