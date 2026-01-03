// src/hooks/useSimulations.js
import { useEffect, useState, useCallback } from 'react';
import { BASE_URL } from '../consts/config';

export function useSimulations(simulationMethod) {
  const [simulatedMatches, setSimulatedMatches] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const runSimulation = useCallback(async () => {
    if (!simulationMethod || simulationMethod === 'Manual Edit') return [];

    setLoading(true);
    try {
      const response = await fetch(
        `${BASE_URL}/simulate/${simulationMethod}`,
        { method: 'POST' }
      );

      if (!response.ok) {
        const err = await response.json();
        throw new Error(err.detail);
      }

      const data = await response.json();
      setSimulatedMatches(data);
      return data;
    } catch (err) {
      setError(err.message);
      return [];
    } finally {
      setLoading(false);
    }
  }, [simulationMethod]);

  const clearSimulations = useCallback(async () => {
    try {
      await fetch(`${BASE_URL}/delete_simulations`, {
        method: 'POST',
      });
    } finally {
      setSimulatedMatches([]);
    }
  }, []);

  return {
    simulatedMatches,
    runSimulation,
    clearSimulations,
    loading,
    error,
  };
}
