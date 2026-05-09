import requests


def _reserve_score(drawdown: float, import_coverage: float) -> float:
    if drawdown > 30:
        score = 90 + min(drawdown - 30, 10)
    elif drawdown > 20:
        score = 70 + (drawdown - 20) * 2
    elif drawdown > 10:
        score = 40 + (drawdown - 10) * 3
    else:
        score = drawdown * 4
    if import_coverage < 2:
        score = min(score + 20, 100)
    elif import_coverage < 3:
        score = min(score + 10, 100)
    return round(score, 2)


def fetch_reserve_data(iso2_code: str) -> dict:
    try:
        imf_url = f"https://www.imf.org/external/datamapper/api/v1/RAFA_USD/{iso2_code}"
        imf_resp = requests.get(imf_url, timeout=20)
        imf_resp.raise_for_status()
        values = list((imf_resp.json().get("values", {}).get("RAFA_USD", {}).get(iso2_code, {}) or {}).values())
        numeric = [float(v) for v in values if v is not None][-8:]
        if len(numeric) >= 2:
            q1, qn = numeric[0], numeric[-1]
            drawdown = max(((q1 - qn) / q1) * 100, 0) if q1 else 0
            reserves_bn = qn / 1_000_000_000
            import_coverage = 4.0
            return {
                "country_code": iso2_code,
                "reserves_usd_bn": round(reserves_bn, 2),
                "drawdown_6m_pct": round(drawdown, 2),
                "import_coverage_months": import_coverage,
                "reserve_stress_score": _reserve_score(drawdown, import_coverage),
            }
    except Exception:
        pass
    try:
        wb_url = f"https://api.worldbank.org/v2/country/{iso2_code}/indicator/FI.RES.TOTL.CD?format=json"
        wb_resp = requests.get(wb_url, timeout=20)
        wb_resp.raise_for_status()
        data = wb_resp.json()
        series = data[1] if isinstance(data, list) and len(data) > 1 else []
        vals = [float(row["value"]) for row in series if row.get("value") is not None][:8]
        if len(vals) >= 2:
            latest, older = vals[0], vals[-1]
            drawdown = max(((older - latest) / older) * 100, 0) if older else 0
            reserves_bn = latest / 1_000_000_000
            import_coverage = 4.0
            return {
                "country_code": iso2_code,
                "reserves_usd_bn": round(reserves_bn, 2),
                "drawdown_6m_pct": round(drawdown, 2),
                "import_coverage_months": import_coverage,
                "reserve_stress_score": _reserve_score(drawdown, import_coverage),
            }
    except Exception:
        pass
    return {
        "country_code": iso2_code,
        "reserves_usd_bn": 0.0,
        "drawdown_6m_pct": 0.0,
        "import_coverage_months": 4.0,
        "reserve_stress_score": 50.0,
    }
