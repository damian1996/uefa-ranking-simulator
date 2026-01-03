// src/hooks/useMatchesByRound.js
import { useEffect, useState } from 'react';
import { extractMatchday } from '../utils/date';
import { BASE_URL } from '../consts/config';
import { competitionsMap, roundsMap } from '../consts/data';

export function useMatchesByRound({
  selectedCompetition,
  selectedRound,
  statusFilter, // 'FINISHED' | 'UPCOMING'
}) {
  const [matches, setMatches] = useState([]);
  const [matchesInMatchday, setMatchesInMatchday] = useState([]);
  const [matchDays, setMatchDays] = useState([]);
  const [currentMatchdayIndex, setCurrentMatchdayIndex] = useState(0);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  // Fetch matches
  useEffect(() => {
    if (!selectedRound) return;

    const fetchMatches = async () => {
        setLoading(true);
        try {
          const competitionName = competitionsMap[selectedCompetition];
          const roundName = roundsMap[selectedRound];
          const url = `${BASE_URL}/matches/${competitionName}/${roundName}`;

          const response = await fetch(url);
          if (!response.ok) {
              const err = await response.json();
              throw new Error(err.detail);
          }

          const data = await response.json();
          const filtered = data.filter(m => m.status === statusFilter);

          // ✅ ALWAYS reset state
          setMatches(filtered);

          if (filtered.length === 0) {
              setMatchDays([]);
              setMatchesInMatchday([]);
              setCurrentMatchdayIndex(0);
              return;
          }

          const days = Array.from(
              new Set(filtered.map(m => extractMatchday(m.date)))
          ).sort();

          setMatchDays(days);
          setCurrentMatchdayIndex(0);
        } catch (err) {
          setError(err.message);
        } finally {
          setLoading(false);
        }
    };

    fetchMatches();
  }, [selectedCompetition, selectedRound, statusFilter]);

  // Update matches in selected matchday
  useEffect(() => {
    if (!matches.length || !matchDays.length) return;

    const day = matchDays[currentMatchdayIndex];
    setMatchesInMatchday(
        matches.filter(m => extractMatchday(m.date) === day)
    );
  }, [matches, matchDays, currentMatchdayIndex]);

  return {
    matches,
    matchesInMatchday,
    matchDays,
    currentMatchdayIndex,
    setCurrentMatchdayIndex,
    loading,
    error,
  };
}
