import { getTierColor } from "../utils/riskColors";

export default function TopRiskPanel({ topRisk, onSelect }) {
  return (
    <div className="panel leaderboard-aside">
      <div className="leaderboard-head amber">■ TOP RISK</div>
      {topRisk.map((c, i) => (
        <div key={c.currency_code} className="leaderboard-row" onClick={() => onSelect(c.currency_code)}>
          <span>{i + 1}</span>
          <span className="amber">{c.currency_code}</span>
          <span>{c.country_name}</span>
          <div className="score-bar-wrap"><div className="score-bar" style={{ width: `${c.final_risk_score}%`, background: getTierColor(c.risk_tier) }} /></div>
          <span style={{ color: getTierColor(c.risk_tier) }}>{c.final_risk_score.toFixed(1)}</span>
        </div>
      ))}
    </div>
  );
}
