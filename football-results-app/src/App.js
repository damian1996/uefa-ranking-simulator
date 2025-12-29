// src/App.js
import React, { useState } from 'react';
import FootballResults from './FootballResults';
import FutureMatches from './FutureMatches';
import Tables from './Tables';
import Rankings from './Rankings';
import CoefficientsRulesTab from './Rules';
import './App.css'; 

function App() {
    // 'results' is the default tab
    const [activeTab, setActiveTab] = useState('results');

    const renderContent = () => {
        switch (activeTab) {
            case 'future':
                return <FutureMatches />;
            case 'results':
                return <FootballResults />;
            case 'tables':
                return <Tables />;
            case 'rankings':
                return <Rankings />;
            case 'rules':
                return <CoefficientsRulesTab />;
            // REMOVE case 'simulate':
            default:
                return <div>Select a tab</div>;
        }
    };

    return (
        <div className="app-container">
            <h1>European Football Stats</h1>

            {/* Tab Navigation (removed Simulate tab) */}
            <div className="tabs-nav">
                <button
                    className={`tab-button ${activeTab === 'results' ? 'active' : ''}`}
                    onClick={() => setActiveTab('results')}
                >
                    Match Results
                </button>
                <button
                    className={`tab-button ${activeTab === 'future' ? 'active' : ''}`}
                    onClick={() => setActiveTab('future')}
                >
                    Future Matches
                </button>
                <button
                    className={`tab-button ${activeTab === 'tables' ? 'active' : ''}`}
                    onClick={() => setActiveTab('tables')}
                >
                    League Phase
                </button>
                <button
                    className={`tab-button ${activeTab === 'rankings' ? 'active' : ''}`}
                    onClick={() => setActiveTab('rankings')}
                >
                    UEFA Rankings
                </button>
                <button
                    className={`tab-button ${activeTab === 'rules' ? 'active' : ''}`}
                    onClick={() => setActiveTab('rules')}
                >
                    Coefficients Rules
                </button>
                {/* REMOVE the Simulate button here */}
            </div>

            {/* Tab Content */}
            {/* <div className="tab-content">
                {renderContent()}
            </div> */}
            <div className="tab-content">
                <div className={`tab-panel ${activeTab === 'results' ? 'active' : 'hidden'}`}>
                <FootballResults />
                </div>
                <div className={`tab-panel ${activeTab === 'future' ? 'active' : 'hidden'}`}>
                <FutureMatches />
                </div>
                <div className={`tab-panel ${activeTab === 'tables' ? 'active' : 'hidden'}`}>
                <Tables />
                </div>
                <div className={`tab-panel ${activeTab === 'rankings' ? 'active' : 'hidden'}`}>
                <Rankings />
                </div>
                <div className={`tab-panel ${activeTab === 'rules' ? 'active' : 'hidden'}`}>
                <CoefficientsRulesTab />
                </div>
            </div>
        </div>
    );
}

export default App;