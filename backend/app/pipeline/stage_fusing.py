import asyncio
import time

from app.agents.pricing_analyst_agent import PricingAnalystAgent
from app.forecasting.distribution import fit_and_percentiles
from app.forecasting.trend import forecast_90_days
from app.integrations.base_integration import PriceSampleData
from app.services.sse_publisher import publish

SOURCE_WEIGHTS = {"ebay": 1.0, "swappa": 0.8, "backmarket": 0.7, "amazon": 0.6, "craigslist": 0.5}


def run(run_id: str, profile: dict, samples: list[PriceSampleData]) -> dict:
    publish(run_id, {"type": "stage_update", "stage": "fusing", "status": "started", "ts": time.time()})
    t0 = time.time()

    # Build weighted price list: sold_price counts 3x, listed_price 1x
    weighted_prices: list[float] = []
    for s in samples:
        source_w = SOURCE_WEIGHTS.get(s.source_channel, 0.5)
        if s.sold_price:
            weighted_prices.extend([s.sold_price * source_w] * 3)
        weighted_prices.append(s.listed_price * source_w)

    if not weighted_prices:
        result = {
            "p10": 0, "p25": 0, "p50": 0, "p75": 0, "p90": 0,
            "sample_count": 0,
            "confidence": "low",
            "distribution_params": None,
        }
    else:
        result = fit_and_percentiles(weighted_prices)

    # 90-day forecast
    historical = [s.sold_price or s.listed_price for s in samples if s.sold_price or s.listed_price]
    result["forecast_json"] = forecast_90_days(historical, result["p50"])

    # Grade FMV (async call inside sync context via asyncio.run)
    try:
        agent = PricingAnalystAgent()
        fmv = asyncio.run(agent.run(profile, {k: result[k] for k in ["p10", "p25", "p50", "p75", "p90"]}))
        result.update(fmv)
    except Exception:
        result["grade_a_fmv"] = None
        result["grade_b_fmv"] = None
        result["grade_c_fmv"] = None
        result["bulk_weighted_fmv"] = None

    duration = round(time.time() - t0, 2)
    publish(run_id, {"type": "price_ready", "result": result})
    publish(run_id, {
        "type": "stage_update",
        "stage": "fusing",
        "status": "completed",
        "duration_s": duration,
        "ts": time.time(),
    })

    return result
