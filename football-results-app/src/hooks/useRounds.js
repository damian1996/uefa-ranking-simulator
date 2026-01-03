// src/hooks/useRounds.js
import { useEffect, useState } from 'react';
import { BASE_URL } from '../consts/config';

export function useRounds(mode) {
  const [rounds, setRounds] = useState([]);
  const [selectedRound, setSelectedRound] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchRounds = async () => {
      setLoading(true);
      try {
        const response = await fetch(`${BASE_URL}/rounds/${mode}`);
        if (!response.ok) {
          const err = await response.json();
          throw new Error(err.detail);
        }

        const data = await response.json();
        setRounds(data);
        setSelectedRound(data[0] ?? '');
      } catch (err) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    };

    fetchRounds();
  }, [mode]);

  return {
    rounds,
    selectedRound,
    setSelectedRound,
    loading,
    error,
  };
}
