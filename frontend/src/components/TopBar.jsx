import { useEffect, useState } from "react";

export default function TopBar({ topRisk, currenciesCount, lastUpdated, onRefresh, onLiveRefresh, liveRefreshing }) {
  const [utcNow, setUtcNow] = useState(new Date());
  useEffect(() => {
    const t = setInterval(() => setUtcNow(new Date()), 1000);
    return () => clearInterval(t);
  }, []);
  return (
    <header className="topbar">
      <div className="topbar-row">
        <div><span className="amber">CURREX</span> | CURRENCY COLLAPSE PREDICTOR</div>
        <div>{utcNow.toISOString().replace("T", " ").slice(0, 19)} UTC</div>
        <div className="topbar-actions">
          <span>{currenciesCount} CURRENCIES · LAST {lastUpdated ? new Date(lastUpdated).toISOString().replace("T", " ").slice(11, 19) : "--:--:--"} UTC</span>
          <span className="dim">UI</span>
          <button type="button" className="btn-ghost" onClick={onRefresh} disabled={liveRefreshing}>
            SYNC
          </button>
          <span className="dim">|</span>
          <span className="amber">LIVE</span>
          <button type="button" className="btn-live" onClick={onLiveRefresh} disabled={liveRefreshing} title="GDELT + Yahoo + IMF/WB + NVIDIA (several minutes)">
            {liveRefreshing ? "INGEST…" : "REFRESH LIVE DATA"}
          </button>
        </div>
      </div>
      <div className="ticker">
        <div className="ticker-track">
          {topRisk.map((x) => `${x.currency_code} ${x.final_risk_score?.toFixed?.(1) ?? x.final_risk_score} ${x.risk_tier}`).join("  |  ")}
        </div>
      </div>
    </header>
  );
}
