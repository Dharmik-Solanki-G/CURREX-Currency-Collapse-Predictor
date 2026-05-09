import { useMemo } from "react";

function tierCount(rows, tier) {
  return rows.filter((r) => String(r.risk_tier || "").toUpperCase() === tier).length;
}

export default function StatsStrip({ currencies, lastUpdated }) {
  const stats = useMemo(() => {
    const n = currencies.length;
    const scores = currencies.map((c) => Number(c.final_risk_score) || 0);
    const avg = n ? scores.reduce((a, b) => a + b, 0) / n : 0;
    const crit = tierCount(currencies, "CRITICAL");
    const high = tierCount(currencies, "HIGH");
    const elev = tierCount(currencies, "ELEVATED");
    const max = n ? Math.max(...scores) : 0;
    const topRow = [...currencies].sort((a, b) => b.final_risk_score - a.final_risk_score)[0];
    return { n, avg, crit, high, elev, max, lead: topRow?.currency_code ?? "—" };
  }, [currencies]);

  const cells = [
    { k: "INSTRUMENTS", v: stats.n },
    { k: "MEAN RISK", v: stats.avg.toFixed(1) },
    { k: "MAX SCORE", v: stats.max.toFixed(1) },
    { k: "LEADER", v: stats.lead },
    { k: "CRITICAL", v: stats.crit, cls: "stat-warn" },
    { k: "HIGH", v: stats.high, cls: "stat-warn2" },
    { k: "ELEVATED", v: stats.elev },
    {
      k: "DATA TS",
      v: lastUpdated ? new Date(lastUpdated).toISOString().replace("T", " ").slice(0, 19) + "Z" : "—",
      wide: true,
    },
  ];

  return (
    <div className="stats-strip" role="region" aria-label="Risk summary">
      {cells.map((c) => (
        <div key={c.k} className={`stat-cell ${c.cls || ""} ${c.wide ? "stat-wide" : ""}`}>
          <span className="stat-k">{c.k}</span>
          <span className="stat-v">{c.v}</span>
        </div>
      ))}
    </div>
  );
}
