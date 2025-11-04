// src/App.js
import React, { useState } from 'react';
import FootballResults from './FootballResults';
import Rankings from './Rankings';
import './App.css'; 
// import SimulateResults from './SimulateResults'; <-- REMOVE THIS IMPORT

function App() {
    // 'results' is the default tab
    const [activeTab, setActiveTab] = useState('results');

    const renderContent = () => {
        switch (activeTab) {
            case 'results':
                return <FootballResults />;
            case 'rankings':
                return <Rankings />;
            // REMOVE case 'simulate':
            default:
                return <div>Select a tab</div>;
        }
    };

    return (
        <div className="app-container">
            <h1>Football Data Hub</h1>

            {/* Tab Navigation (removed Simulate tab) */}
            <div className="tabs-nav">
                <button
                    className={`tab-button ${activeTab === 'results' ? 'active' : ''}`}
                    onClick={() => setActiveTab('results')}
                >
                    Match Results
                </button>
                <button
                    className={`tab-button ${activeTab === 'rankings' ? 'active' : ''}`}
                    onClick={() => setActiveTab('rankings')}
                >
                    UEFA Rankings
                </button>
                {/* REMOVE the Simulate button here */}
            </div>

            {/* Tab Content */}
            <div className="tab-content">
                {renderContent()}
            </div>
        </div>
    );
}

export default App;