def compute_composite_score(conflict: float, fx: float, reserve: float) -> float:
    return round(conflict * 0.40 + fx * 0.35 + reserve * 0.25, 2)


def get_tier_from_score(score: float) -> str:
    if score >= 80:
        return "CRITICAL"
    if score >= 60:
        return "HIGH"
    if score >= 40:
        return "ELEVATED"
    if score >= 20:
        return "MODERATE"
    return "LOW"
