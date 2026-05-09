import { useCallback, useEffect, useMemo, useState } from "react";
import axios from "axios";

const API_BASE = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

export default function useRiskData() {
  const [currencies, setCurrencies] = useState([]);
  const [lastUpdated, setLastUpdated] = useState(null);
  const [selectedCurrency, setSelectedCurrency] = useState(null);
  const [loading, setLoading] = useState(true);
  const [liveRefreshing, setLiveRefreshing] = useState(false);
  const [error, setError] = useState(null);

  const fetchData = useCallback(async () => {
    try {
      const res = await axios.get(`${API_BASE}/api/currencies`);
      setCurrencies(res.data.currencies || []);
      setLastUpdated(res.data.last_updated || null);
      setError(null);
    } catch (e) {
      setError(e?.message || "Failed to fetch risk data");
    } finally {
      setLoading(false);
    }
  }, []);

  const refreshLive = useCallback(async () => {
    setLiveRefreshing(true);
    setError(null);
    try {
      await axios.post(`${API_BASE}/api/refresh`, {}, { timeout: 900000 });
      await fetchData();
    } catch (e) {
      const msg = e?.response?.data?.detail || e?.message || "Live refresh failed";
      setError(typeof msg === "string" ? msg : JSON.stringify(msg));
    } finally {
      setLiveRefreshing(false);
    }
  }, [fetchData]);

  useEffect(() => {
    fetchData();
    const i = setInterval(fetchData, 5 * 60 * 1000);
    return () => clearInterval(i);
  }, [fetchData]);

  const topRisk = useMemo(
    () => [...currencies].sort((a, b) => b.final_risk_score - a.final_risk_score).slice(0, 5),
    [currencies]
  );

  return {
    currencies,
    topRisk,
    selectedCurrency,
    setSelectedCurrency,
    loading,
    error,
    lastUpdated,
    refresh: fetchData,
    refreshLive,
    liveRefreshing,
  };
}
