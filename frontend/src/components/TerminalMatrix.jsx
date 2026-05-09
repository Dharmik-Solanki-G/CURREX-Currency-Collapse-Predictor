import { useMemo, useState } from "react";
import { getTierColor } from "../utils/riskColors";

const COLS = [
  { id: "currency_code", label: "CCY", sort: true },
  { id: "country_name", label: "COUNTRY / ZONE", sort: true },
  { id: "current_rate_vs_usd", label: "RATE/USD", sort: true, num: true },
  { id: "final_risk_score", label: "FINAL", sort: true, num: true },
  { id: "composite_score", label: "RAW", sort: true, num: true },
  { id: "conflict_intensity_score", label: "CONF", sort: true, num: true },
  { id: "fx_stress_score", label: "FX", sort: true, num: true },
  { id: "reserve_stress_score", label: "RSV", sort: true, num: true },
  { id: "collapse_probability_48h", label: "P48H", sort: true, num: true },
  { id: "collapse_probability_7d", label: "P7D", sort: true, num: true },
  { id: "risk_tier", label: "TIER", sort: true },
  { id: "confidence", label: "CONF_AI", sort: true },
];

function fmtPct(x) {
  const n = Number(x);
  if (Number.isNaN(n)) return "—";
  return `${(n * 100).toFixed(0)}`;
}

function fmtNum(x, dec = 1) {
  if (x === undefined || x === null) return "—";
  const n = Number(x);
  if (Number.isNaN(n)) return "—";
  return n.toFixed(dec);
}

/** Yahoo XXXUSD=X style: USD value per 1 unit of foreign currency (varies widely by pair). */
function fmtRate(x) {
  if (x === undefined || x === null) return "—";
  const n = Number(x);
  if (Number.isNaN(n) || n === 0) return "—";
  const a = Math.abs(n);
  if (a >= 1000) return n.toExponential(3);
  if (a >= 1) return n.toFixed(4);
  if (a >= 0.0001) return n.toFixed(6);
  return n.toExponential(4);
}

export default function TerminalMatrix({ currencies, onSelectRow }) {
  const [sortKey, setSortKey] = useState("final_risk_score");
  const [sortDir, setSortDir] = useState("desc");

  const sorted = useMemo(() => {
    const dir = sortDir === "asc" ? 1 : -1;
    const key = sortKey;
    return [...currencies].sort((a, b) => {
      const va = a[key];
      const vb = b[key];
      const na = typeof va === "number" ? va : va != null && va !== "" ? Number(va) : NaN;
      const nb = typeof vb === "number" ? vb : vb != null && vb !== "" ? Number(vb) : NaN;
      if (!Number.isNaN(na) && !Number.isNaN(nb)) return (na - nb) * dir;
      return String(va ?? "").localeCompare(String(vb ?? ""), undefined, { numeric: true }) * dir;
    });
  }, [currencies, sortKey, sortDir]);

  const toggleSort = (id) => {
    if (!COLS.find((c) => c.id === id)?.sort) return;
    if (sortKey === id) setSortDir((d) => (d === "asc" ? "desc" : "asc"));
    else {
      setSortKey(id);
      setSortDir(id === "country_name" || id === "currency_code" ? "asc" : "desc");
    }
  };

  return (
    <div className="matrix-panel">
      <div className="matrix-head">
        <span className="amber">■ UNIVERSE MATRIX</span>
        <span className="dim">CLICK HEADER TO SORT · CLICK ROW FOR DETAIL</span>
      </div>
      <div className="matrix-scroll">
        <table className="term-table">
          <thead>
            <tr>
              {COLS.map((c) => (
                <th
                  key={c.id}
                  className={sortKey === c.id ? "sort-active" : ""}
                  onClick={() => toggleSort(c.id)}
                  title={c.sort ? "Sort" : undefined}
                >
                  {c.label}
                  {sortKey === c.id ? (sortDir === "asc" ? " ▲" : " ▼") : ""}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {sorted.map((row, idx) => {
              const tier = String(row.risk_tier || "").toUpperCase();
              const tc = getTierColor(tier);
              return (
                <tr
                  key={row.currency_code}
                  className={idx % 2 === 0 ? "zebra" : ""}
                  onClick={() => onSelectRow(row.currency_code)}
                  onKeyDown={(e) => {
                    if (e.key === "Enter" || e.key === " ") {
                      e.preventDefault();
                      onSelectRow(row.currency_code);
                    }
                  }}
                  tabIndex={0}
                >
                  <td className="mono-strong amber">{row.currency_code}</td>
                  <td className="clip">{row.country_name}</td>
                  <td className="num rate-cell" title="USD per 1 unit (Yahoo pair)">
                    {fmtRate(row.current_rate_vs_usd)}
                  </td>
                  <td className="num" style={{ color: tc }}>
                    {fmtNum(row.final_risk_score)}
                  </td>
                  <td className="num dim">{fmtNum(row.composite_score)}</td>
                  <td className="num">{fmtNum(row.conflict_intensity_score)}</td>
                  <td className="num">{fmtNum(row.fx_stress_score)}</td>
                  <td className="num">{fmtNum(row.reserve_stress_score)}</td>
                  <td className="num">{fmtPct(row.collapse_probability_48h)}</td>
                  <td className="num">{fmtPct(row.collapse_probability_7d)}</td>
                  <td className="tier-cell" style={{ color: tc }}>
                    {tier}
                  </td>
                  <td className="dim">{row.confidence || "—"}</td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </div>
  );
}
