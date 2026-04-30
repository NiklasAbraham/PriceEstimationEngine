from datetime import date, timedelta

import numpy as np


def forecast_90_days(historical_prices: list[float], base_price: float) -> list[dict]:
    """Produce a 90-day forward price forecast.

    Uses Holt-Winters exponential smoothing when >= 14 data points are available.
    Falls back to a flat forecast with wide confidence intervals on sparse data.
    """
    today = date.today()

    if len(historical_prices) < 14:
        return _flat_forecast(today, base_price, wide_ci=True)

    try:
        from statsmodels.tsa.holtwinters import ExponentialSmoothing
        import pandas as pd

        series = pd.Series(historical_prices)
        model = ExponentialSmoothing(series, trend="add", seasonal=None)
        fit = model.fit(optimized=True)
        forecast = fit.forecast(90)

        std = float(np.std(historical_prices))
        points = []
        for i, pred in enumerate(forecast):
            d = today + timedelta(days=i + 1)
            points.append({
                "date": d.isoformat(),
                "price": round(float(pred), 2),
                "lower": round(float(pred) - 1.5 * std, 2),
                "upper": round(float(pred) + 1.5 * std, 2),
            })
        return points
    except Exception:
        return _flat_forecast(today, base_price, wide_ci=False)


def _flat_forecast(today: date, base_price: float, wide_ci: bool) -> list[dict]:
    ci_width = base_price * (0.25 if wide_ci else 0.10)
    return [
        {
            "date": (today + timedelta(days=i + 1)).isoformat(),
            "price": round(base_price, 2),
            "lower": round(base_price - ci_width, 2),
            "upper": round(base_price + ci_width, 2),
        }
        for i in range(90)
    ]
