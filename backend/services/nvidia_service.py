import asyncio
import json
import os
import re

from openai import OpenAI

from config import settings
from services.signal_engine import get_tier_from_score

SYSTEM_PROMPT = """
You are CURREX-AI, a sovereign currency crisis risk analyst.
You specialize in detecting early warning signals of currency collapses.
Your analysis is used by Forex trading desks and treasury departments.
Respond ONLY with a valid JSON object - no preamble, no markdown.
"""


def build_user_prompt(currency_data: dict) -> str:
    return f"""
Analyze the following multi-signal data for {currency_data['currency_name']} ({currency_data['currency_code']}):
GEOPOLITICAL CONFLICT SIGNALS (GDELT):
- Conflict article volume 48h: {currency_data['conflict_articles_48h']} articles
- Conflict article volume 7d: {currency_data['conflict_articles_7d']} articles
- Average media tone 48h: {currency_data['avg_tone_48h']}
- Top recent headlines: {currency_data.get('top_headlines', [])[:3]}
- Raw conflict intensity score: {currency_data['conflict_intensity_score']}/100
FX MARKET SIGNALS (Yahoo Finance):
- Current rate vs USD: {currency_data['current_rate_vs_usd']}
- 7-day rate of change: {currency_data['roc_7d']}%
- 30-day rate of change: {currency_data['roc_30d']}%
- Annualized volatility: {currency_data['volatility_annualized']*100:.1f}%
- 14-day RSI: {currency_data['rsi_14']}
- Volume spike detected: {currency_data['volume_spike']}
- Raw FX stress score: {currency_data['fx_stress_score']}/100
MACROECONOMIC RESERVE SIGNALS (IMF):
- Foreign reserves (USD bn): {currency_data['reserves_usd_bn']}
- 6-month reserve drawdown: {currency_data['drawdown_6m_pct']}%
- Import coverage: {currency_data['import_coverage_months']} months
- Raw reserve stress score: {currency_data['reserve_stress_score']}/100
PRE-COMPUTED COMPOSITE SCORE: {currency_data['composite_score']}/100
Respond ONLY with JSON containing final_risk_score, collapse_probability_48h, collapse_probability_7d,
risk_tier, top_signals, analyst_narrative, confidence.
"""


client = OpenAI(base_url="https://integrate.api.nvidia.com/v1", api_key=os.getenv("NVIDIA_API_KEY", settings.nvidia_api_key))


async def score_currency_with_nvidia(currency_data: dict) -> dict:
    try:
        response = await asyncio.to_thread(
            client.chat.completions.create,
            model=settings.nvidia_model,
            messages=[{"role": "system", "content": SYSTEM_PROMPT}, {"role": "user", "content": build_user_prompt(currency_data)}],
            temperature=0.1,
            max_tokens=600,
            timeout=30,
        )
        raw = (response.choices[0].message.content or "").strip()
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            match = re.search(r"\{.*\}", raw, re.DOTALL)
            if match:
                return json.loads(match.group())
            raise
    except Exception:
        score = float(currency_data.get("composite_score", 50.0))
        return {
            "final_risk_score": score,
            "collapse_probability_48h": min(score / 200, 1.0),
            "collapse_probability_7d": min(score / 120, 1.0),
            "risk_tier": get_tier_from_score(score),
            "top_signals": [],
            "analyst_narrative": "AI scoring unavailable. Raw signal composite displayed.",
            "confidence": "LOW",
        }


async def score_all_currencies(currencies_data: list[dict]) -> list[dict]:
    sem = asyncio.Semaphore(settings.max_concurrent_nvidia_calls)

    async def score_with_limit(currency: dict) -> dict:
        async with sem:
            return await score_currency_with_nvidia(currency)

    tasks = [score_with_limit(c) for c in currencies_data]
    return await asyncio.gather(*tasks)
