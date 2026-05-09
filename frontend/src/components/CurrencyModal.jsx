import { useEffect, useMemo, useState } from "react";
import axios from "axios";
import RadarChart from "./RadarChart";
import SignalBreakdown from "./SignalBreakdown";
import { getTierColor } from "../utils/riskColors";

const API_BASE = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

function severityClass(sev) {
  const s = String(sev || "").toUpperCase();
  if (s === "HIGH") return "severity-high";
  if (s === "MEDIUM") return "severity-medium";
  return "severity-low";
}

export default function CurrencyModal({ currency, onClose }) {
  const [detail, setDetail] = useState(null);
  const [loading, setLoading] = useState(true);
  const [fetchErr, setFetchErr] = useState(null);

  const code = currency?.currency_code;

  useEffect(() => {
    if (!code) return undefined;
    let cancelled = false;
    setLoading(true);
    setFetchErr(null);
    axios
      .get(`${API_BASE}/api/signals/${code}`, { timeout: 60000 })
      .then((res) => {
        if (!cancelled) setDetail(res.data);
      })
      .catch((e) => {
        if (!cancelled) {
          setDetail(null);
          setFetchErr(e?.response?.data?.detail || e.message || "Failed to load signal detail");
        }
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });
    return () => {
      cancelled = true;
    };
  }, [code]);

  const merged = useMemo(() => {
    if (!currency) return null;
    const d = detail || {};
    const br = d.signal_breakdown || {};
    return {
      currency_code: currency.currency_code,
      currency_name: currency.currency_name,
      country_name: currency.country_name,
      final_risk_score: d.final_risk_score ?? currency.final_risk_score,
      composite_score: d.composite_score ?? currency.composite_score,
      collapse_probability_48h: d.collapse_probability_48h ?? currency.collapse_probability_48h,
      collapse_probability_7d: d.collapse_probability_7d ?? currency.collapse_probability_7d,
      risk_tier: d.risk_tier ?? currency.risk_tier,
      confidence: d.confidence ?? currency.confidence,
      analyst_narrative: d.analyst_narrative ?? currency.analyst_narrative,
      top_signals: d.top_signals ?? currency.top_signals,
      conflict_intensity_score: br.conflict?.score ?? currency.conflict_intensity_score,
      fx_stress_score: br.fx?.score ?? currency.fx_stress_score,
      reserve_stress_score: br.reserve?.score ?? currency.reserve_stress_score,
      scored_at: d.scored_at ?? currency.scored_at,
      signal_breakdown: d.signal_breakdown,
    };
  }, [currency, detail]);

  if (!currency || !merged) return null;

  const tierColor = getTierColor(merged.risk_tier);
  const topSignals = Array.isArray(merged.top_signals) ? merged.top_signals : [];

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal-card modal-card-wide" onClick={(e) => e.stopPropagation()}>
        <div className="modal-header-row">
          <div>
            <span className="modal-code">{merged.currency_code}</span>
            <span className="modal-meta"> {merged.currency_name}</span>
            <span className="modal-meta dim"> · {merged.country_name}</span>
          </div>
          <button type="button" className="modal-close" onClick={onClose} aria-label="Close">
            ✕
          </button>
        </div>

        <div className="modal-subheader">
          <span className="tier-pill" style={{ borderColor: tierColor, color: tierColor }}>
            {merged.risk_tier}
          </span>
          <span className="modal-score">
            AI SCORE <strong>{Number(merged.final_risk_score || 0).toFixed(1)}</strong>
            <span className="dim"> / RAW COMPOSITE {Number(merged.composite_score || 0).toFixed(1)}</span>
          </span>
          <span className="dim">
            CONFIDENCE {(merged.confidence || "—").toString()} · SCORED {merged.scored_at ? new Date(merged.scored_at).toISOString().replace("T", " ").slice(0, 19) : "—"} UTC
          </span>
        </div>

        <div className="prob-grid">
          <div>
            <div className="prob-label">48H COLLAPSE PROB</div>
            <div className="prob-bar">
              <div className="prob-fill" style={{ width: `${Math.min(100, Number(merged.collapse_probability_48h || 0) * 100)}%`, background: "#ff1a1a" }} />
            </div>
            <div className="prob-value">{(Number(merged.collapse_probability_48h || 0) * 100).toFixed(1)}%</div>
          </div>
          <div>
            <div className="prob-label">7D COLLAPSE PROB</div>
            <div className="prob-bar">
              <div className="prob-fill" style={{ width: `${Math.min(100, Number(merged.collapse_probability_7d || 0) * 100)}%`, background: "#ff8c00" }} />
            </div>
            <div className="prob-value">{(Number(merged.collapse_probability_7d || 0) * 100).toFixed(1)}%</div>
          </div>
        </div>

        <section className="ai-section">
          <div className="ai-section-title amber">■ NVIDIA NIM — WHY THIS CURRENCY IS AT RISK</div>
          {loading && <div className="dim">Loading live signal bundle…</div>}
          {fetchErr && !loading && <div className="warn-banner">{String(fetchErr)}</div>}
          {!loading && !fetchErr && (
            <>
              <p className="ai-narrative">{merged.analyst_narrative || "No analyst narrative returned yet. Run a live refresh from the header."}</p>
              {topSignals.length > 0 ? (
                <div className="top-signals">
                  <div className="dim small-caps">Top drivers (model output)</div>
                  <ol className="top-signals-list">
                    {topSignals.slice(0, 5).map((sig, idx) => (
                      <li key={idx} className="top-signal-row">
                        <span className={`severity-badge ${severityClass(sig.severity)}`}>{sig.severity || "—"}</span>
                        <span className="top-signal-name">{sig.signal || "Signal"}</span>
                        <span className="top-signal-detail">{sig.detail || ""}</span>
                      </li>
                    ))}
                  </ol>
                </div>
              ) : (
                <div className="dim">No structured top_signals yet — narrative above reflects the model output when available.</div>
              )}
            </>
          )}
        </section>

        <div className="modal-body-grid">
          <div className="modal-radar">
            <div className="dim small-caps">Signal radar</div>
            <RadarChart conflictScore={merged.conflict_intensity_score} fxScore={merged.fx_stress_score} reserveScore={merged.reserve_stress_score} />
          </div>
          <div className="modal-signals">
            <div className="dim small-caps">Live inputs (GDELT · Yahoo · IMF/WB)</div>
            {loading ? <div className="dim pad">…</div> : <SignalBreakdown breakdown={merged.signal_breakdown} />}
          </div>
        </div>
      </div>
    </div>
  );
}
