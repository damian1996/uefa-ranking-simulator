import React, { useState } from 'react';
import FootballResults from './FootballResults';
import FutureMatches from './FutureMatches';
import Tables from './Tables';
import Rankings from './Rankings';
import CoefficientsRulesTab from './Rules';
import './css/App.css';

const TABS = [
    { id: 'results', label: 'Match Results', component: FootballResults },
    { id: 'future', label: 'Future Matches', component: FutureMatches },
    { id: 'tables', label: 'League Phase', component: Tables },
    { id: 'rankings', label: 'UEFA Rankings', component: Rankings },
    { id: 'rules', label: 'Coefficients Rules', component: CoefficientsRulesTab },
];

function App() {
    const [activeTab, setActiveTab] = useState('results');

    return (
        <div className="app-container">
            <h1>European Football Stats</h1>

            {/* Tab Navigation */}
            <div className="tabs-nav">
                {TABS.map(({ id, label }) => (
                    <button
                        key={id}
                        className={`tab-button ${activeTab === id ? 'active' : ''}`}
                        onClick={() => setActiveTab(id)}
                    >
                        {label}
                    </button>
                ))}
            </div>

            {/* Tab Content */}
            <div className="tab-content">
                {TABS.map(({ id, component: Component }) => (
                    <div
                        key={id}
                        className={`tab-panel ${activeTab === id ? 'active' : 'hidden'}`}
                    >
                        <Component />
                    </div>
                ))}
            </div>
        </div>
    );
}

export default App;