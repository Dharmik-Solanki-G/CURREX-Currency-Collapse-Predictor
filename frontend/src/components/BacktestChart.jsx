import { useEffect, useMemo, useState } from "react";
import axios from "axios";
import { Line } from "react-chartjs-2";
import { Chart as ChartJS, CategoryScale, LinearScale, PointElement, LineElement, Tooltip, Legend, Filler } from "chart.js";

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, Tooltip, Legend, Filler);
const API_BASE = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

export default function BacktestChart({ defaultCode = "RUB", currencyCodes = [] }) {
  const [code, setCode] = useState(defaultCode);
  const [start, setStart] = useState("2022-01-01");
  const [end, setEnd] = useState("2022-04-01");
  const [rows, setRows] = useState([]);
  useEffect(() => {
    axios.get(`${API_BASE}/api/backtest/${code}?start=${start}&end=${end}`).then((r) => setRows(r.data.backtest_data || [])).catch(() => setRows([]));
  }, [code, start, end]);
  const data = useMemo(() => ({
    labels: rows.map((r) => r.date),
    datasets: [
      { label: "Predicted Risk Score", data: rows.map((r) => r.predicted_score), borderColor: "#ff8c00", backgroundColor: "rgba(255,140,0,0.15)", fill: true, tension: 0.35 },
      { label: "Actual FX Rate Change %", data: rows.map((r) => r.actual_change_pct || 0), borderColor: "#ff1a1a", borderDash: [6, 4], tension: 0.35 }
    ]
  }), [rows]);
  const options = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: { legend: { labels: { color: "#888", font: { family: "IBM Plex Mono", size: 10 } } } },
    scales: {
      x: { ticks: { color: "#555", font: { size: 9 } }, grid: { color: "#1a1a1a" } },
      y: { ticks: { color: "#555", font: { size: 9 } }, grid: { color: "#1a1a1a" } },
    },
  };
  return (
    <div className="backtest-inner">
      <div className="backtest-controls">
        <select value={code} onChange={(e) => setCode(e.target.value)} className="term-input">
          {currencyCodes.map((c) => (
            <option key={c}>{c}</option>
          ))}
        </select>
        <input type="date" value={start} onChange={(e) => setStart(e.target.value)} className="term-input" />
        <input type="date" value={end} onChange={(e) => setEnd(e.target.value)} className="term-input" />
      </div>
      <div className="chart-host">
        <Line data={data} options={options} />
      </div>
    </div>
  );
}
