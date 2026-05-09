function pct(v) {
  if (v === null || v === undefined || Number.isNaN(Number(v))) return "—";
  return `${Number(v).toFixed(1)}`;
}

function Metric({ label, value }) {
  return (
    <div className="signal-metric">
      <span className="signal-metric-label">{label}</span>
      <span className="signal-metric-value">{value}</span>
    </div>
  );
}

export default function SignalBreakdown({ breakdown }) {
  if (!breakdown) return <div className="dim">No breakdown loaded.</div>;
  const c = breakdown.conflict || {};
  const f = breakdown.fx || {};
  const r = breakdown.reserve || {};
  const headlines = Array.isArray(c.top_headlines) ? c.top_headlines.filter(Boolean).slice(0, 5) : [];

  return (
    <div className="signal-breakdown">
      <div className="signal-block">
        <div className="signal-block-title amber">▸ GEOPOLITICAL / GDELT</div>
        <Metric label="Conflict intensity" value={`${pct(c.score)} / 100`} />
        <Metric label="Articles (48h)" value={c.articles_48h != null ? String(c.articles_48h) : "—"} />
        <Metric label="Articles (7d)" value={c.articles_7d != null ? String(c.articles_7d) : "—"} />
        <Metric label="Avg tone 48h" value={c.avg_tone_48h != null ? pct(c.avg_tone_48h) : "—"} />
        <Metric label="Avg tone 7d" value={c.avg_tone_7d != null ? pct(c.avg_tone_7d) : "—"} />
        {headlines.length > 0 && (
          <div className="headlines">
            <div className="headlines-title">Recent headlines</div>
            <ul>
              {headlines.map((h, i) => (
                <li key={i}>{h}</li>
              ))}
            </ul>
          </div>
        )}
      </div>

      <div className="signal-block">
        <div className="signal-block-title amber">▸ FX / YAHOO FINANCE</div>
        <Metric label="FX stress" value={`${pct(f.score)} / 100`} />
        <Metric label="Rate vs USD" value={f.current_rate_vs_usd != null ? String(f.current_rate_vs_usd) : "—"} />
        <Metric label="ROC 7d %" value={f.roc_7d != null ? pct(f.roc_7d) : "—"} />
        <Metric label="ROC 30d %" value={f.roc_30d != null ? pct(f.roc_30d) : "—"} />
        <Metric label="RSI (14)" value={f.rsi != null ? pct(f.rsi) : "—"} />
        <Metric label="Ann. volatility" value={f.volatility != null ? pct(Number(f.volatility) * 100) + "%" : "—"} />
        <Metric label="Volume spike" value={f.volume_spike === true ? "YES" : f.volume_spike === false ? "NO" : "—"} />
      </div>

      <div className="signal-block">
        <div className="signal-block-title amber">▸ RESERVES / IMF→WB</div>
        <Metric label="Reserve stress" value={`${pct(r.score)} / 100`} />
        <Metric label="Reserves (USD bn)" value={r.reserves_usd_bn != null ? pct(r.reserves_usd_bn) : "—"} />
        <Metric label="Drawdown (~6m) %" value={r.drawdown_pct != null ? pct(r.drawdown_pct) : "—"} />
        <Metric label="Import coverage (mo)" value={r.coverage_months != null ? pct(r.coverage_months) : "—"} />
      </div>
    </div>
  );
}
