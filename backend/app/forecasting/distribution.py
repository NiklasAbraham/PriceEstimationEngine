import numpy as np
from scipy import stats


def fit_and_percentiles(prices: list[float]) -> dict:
    """Fit a lognormal distribution to prices and return percentiles + params."""
    arr = np.array(prices, dtype=float)

    # IQR outlier removal
    q1, q3 = np.percentile(arr, [25, 75])
    iqr = q3 - q1
    arr = arr[(arr >= q1 - 1.5 * iqr) & (arr <= q3 + 1.5 * iqr)]

    shape, loc, scale = stats.lognorm.fit(arr, floc=0)
    p10, p25, p50, p75, p90 = stats.lognorm.ppf([0.1, 0.25, 0.5, 0.75, 0.9], shape, loc, scale)

    confidence = "low" if len(arr) < 5 else ("medium" if len(arr) < 20 else "high")

    return {
        "p10": round(float(p10), 2),
        "p25": round(float(p25), 2),
        "p50": round(float(p50), 2),
        "p75": round(float(p75), 2),
        "p90": round(float(p90), 2),
        "sample_count": len(arr),
        "confidence": confidence,
        "distribution_params": {"dist": "lognormal", "shape": shape, "loc": loc, "scale": scale},
    }
