import time
from statistics import mean
import requests


BASE_URL = "https://api.gdeltproject.org/api/v2/doc/doc"


def _fetch(country_name: str, timespan: str) -> list[dict]:
    params = {
        "mode": "artlist",
        "query": f"\"{country_name}\" conflict war sanctions military",
        "maxrecords": 250,
        "format": "json",
        "timespan": timespan,
    }
    resp = requests.get(BASE_URL, params=params, timeout=20)
    resp.raise_for_status()
    payload = resp.json()
    return payload.get("articles", []) if isinstance(payload, dict) else []


def fetch_conflict_data(country_name: str, country_code: str) -> dict:
    try:
        articles_48h = _fetch(country_name, "48h")
        time.sleep(2)
        articles_7d = _fetch(country_name, "7d")
        tones_48h = [float(a.get("tone", 0) or 0) for a in articles_48h]
        tones_7d = [float(a.get("tone", 0) or 0) for a in articles_7d]
        count_48h = len(articles_48h)
        count_7d = len(articles_7d)
        avg_tone_48h = round(mean(tones_48h), 2) if tones_48h else 0.0
        avg_tone_7d = round(mean(tones_7d), 2) if tones_7d else 0.0
        max_articles = 250
        conflict_score = min((count_48h / max_articles) * 100, 100)
        if avg_tone_48h < -5:
            conflict_score = min(conflict_score * 1.4, 100)
        headlines = [a.get("title", "") for a in articles_48h[:5] if a.get("title")]
        return {
            "country_code": country_code,
            "conflict_articles_48h": count_48h,
            "conflict_articles_7d": count_7d,
            "avg_tone_48h": avg_tone_48h,
            "avg_tone_7d": avg_tone_7d,
            "conflict_intensity_score": round(conflict_score, 2),
            "top_headlines": headlines,
        }
    except Exception:
        return {
            "country_code": country_code,
            "conflict_articles_48h": 0,
            "conflict_articles_7d": 0,
            "avg_tone_48h": 0.0,
            "avg_tone_7d": 0.0,
            "conflict_intensity_score": 50.0,
            "top_headlines": [],
        }
