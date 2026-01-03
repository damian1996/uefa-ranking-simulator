// src/CountryClubs.js
import React, { useEffect, useRef } from "react";
import './css/App.css';
import "./css/CountryClubs.css";

export default function CountryClubs({ country, countryFlag, clubPoints, clubsLogos, onClose }) {
    const panelRef = useRef(null);

    /* Close on ESC */
    useEffect(() => {
        const handleKey = (e) => {
            if (e.key === "Escape") {
                onClose();
            }
        };
        window.addEventListener("keydown", handleKey);

        return () => window.removeEventListener("keydown", handleKey);
    }, [onClose]);


    /* Close when clicking outside */
    useEffect(() => {
        const handleClickOutside = (e) => {
            if (panelRef.current && !panelRef.current.contains(e.target)) {
                onClose();
            }
        };
        document.addEventListener("mousedown", handleClickOutside);

        return () => document.removeEventListener("mousedown", handleClickOutside);
    }, [onClose]);


    if (!clubPoints) return null;

    return (
        <div className="clubs-overlay">
            <div className="clubs-container" ref={panelRef}>
                
                <button className="clubs-close-btn" onClick={onClose}>
                    ✕
                </button>

                <h3
                className="clubs-title"
                style={{
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',   // <-- centers horizontally
                    gap: '8px',
                    backgroundColor: '#f0f0f0',
                    padding: '4px 8px',
                    borderRadius: '4px'
                }}
                >
                {countryFlag && (
                    <img
                    src={`data:image/png;base64,${countryFlag}`}
                    alt={`${country} flag`}
                    style={{
                        width: '28px',
                        height: '20px',
                        objectFit: 'contain',
                        backgroundColor: 'transparent'
                    }}
                    />
                )}
                {country} — Clubs & Points
                </h3>

                

                <div className="clubs-list">
                    {Object.entries(clubPoints).map(([club, points]) => {
                        const logo = clubsLogos?.[club];
                        return (
                            <div key={club} className="club-card">
                                <div className="club-logo">
                                    {logo ? (
                                        <img
                                            src={`data:image/png;base64,${logo}`}
                                            alt={`${club} logo`}
                                            style={{ width: "32px", height: "32px", objectFit: "contain" }}
                                        />
                                    ) : (
                                        <div className="club-logo-placeholder">No Logo</div>
                                    )}
                                </div>

                                <div className="club-name">{club}</div>

                                <div className="club-points">{points.toFixed(3)}</div>
                            </div>
                        );
                    })}
                </div>
            </div>
        </div>
    );
}