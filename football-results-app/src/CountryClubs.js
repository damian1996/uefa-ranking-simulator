// src/CountryClubs.js
import React, { useEffect, useState } from "react";
import "./App.css";
// import "./CountryClubs.css"

export default function CountryClubs({ country, onClose }) {
    const [clubs, setClubs] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);
    console.log('eeggegee', clubs);

    useEffect(() => {
        const fetchClubs = async () => {
            const BASE_URL = "http://127.0.0.1:8000";
            try {
                const res = await fetch(`${BASE_URL}/clubs/${country}`);
                const data = await res.json();
                const uniqueClubs = data.filter((o, index, arr) =>
                    arr.findIndex(item => item.name === o.name) === index
                );
                setClubs(uniqueClubs);
            } catch (err) {
                setError("Failed loading clubs");
            } finally {
                setLoading(false);
            }
        };

        fetchClubs();
    }, [country]);

    useEffect(() => {
        const handleKeyDown = (e) => {
            if (e.key === "Escape") {
                onClose();
            }
        };

        window.addEventListener("keydown", handleKeyDown);

        return () => {
            window.removeEventListener("keydown", handleKeyDown);
        };
    }, [onClose]);

    console.log(clubs);

    return (
        <div className="clubs-modal">
            <div className="clubs-content">
                <h3>{country} Clubs</h3>
                <button className="close-button" onClick={onClose}>✖</button>

                {loading && <p>Loading clubs…</p>}
                {error && <p className="error">{error}</p>}

                <ul className="club-list">
                    {clubs.map((c) => (
                        <li key={c.name} className="club-item">
                            {c.logo_base64 && (
                                <img
                                    src={`data:image/png;base64,${c.logo_base64}`}
                                    alt={c.name}
                                    className="club-logo"
                                />
                            )}
                            <span>{c.name}</span>
                        </li>
                    ))}
                </ul>
            </div>
        </div>
    );
}
