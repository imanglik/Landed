import pandas as pd

AMENITIES = ["nightlife", "restaurants", "grocery", "metro"]


def normalize(series, higher_is_better=True):
    """Scale a column to 0-1. Missing values get a neutral 0.5."""
    low, high = series.min(), series.max()
    if pd.isna(low) or high == low:
        return pd.Series(0.5, index=series.index)
    scaled = (series - low) / (high - low)
    if not higher_is_better:
        scaled = 1 - scaled
    return scaled.fillna(0.5)


def score_areas(df, weights, target_age):
    """Return df with a 0-100 match score, best matches first."""
    scored = df.copy()
    scored["affordability"] = normalize(scored["median_rent"], higher_is_better=False)
    scored["income"] = normalize(scored["median_income"])
    age_gap = (scored["median_age"] - target_age).abs()
    scored["age_match"] = normalize(age_gap, higher_is_better=False)
    for amenity in AMENITIES:
        scored[amenity + "_score"] = normalize(scored[amenity])

    total_weight = sum(weights.values())
    if total_weight == 0:
        scored["score"] = 0.0
        return scored

    weighted = sum(scored[factor] * weight for factor, weight in weights.items())
    scored["score"] = (weighted / total_weight * 100).round(1)
    return scored.sort_values("score", ascending=False)