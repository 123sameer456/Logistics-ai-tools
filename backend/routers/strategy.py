"""Strategy & Analytics tools — Carrier Scorecard & Selector, Demand Forecaster."""
import statistics

from fastapi import APIRouter
from pydantic import BaseModel

from .. import db
from ..db import log_savings, one, rows

router = APIRouter(prefix="/api/strategy", tags=["strategy"])


def _scores(carriers):
    costs = [c["cost_index"] for c in carriers]
    speeds = [c["transit_factor"] for c in carriers]
    best_cost, best_speed = min(costs), min(speeds)
    out = []
    for c in carriers:
        reliability_score = round(c["reliability"] * 100, 1)
        cost_score = round((best_cost / c["cost_index"]) * 100, 1) if c["cost_index"] else 0
        speed_score = round((best_speed / c["transit_factor"]) * 100, 1)
        out.append({**c, "reliability_score": reliability_score,
                    "cost_score": cost_score, "speed_score": speed_score})
    return out


def _grade(composite):
    return "A" if composite >= 90 else "B+" if composite >= 80 else "B" if composite >= 70 else "C"


@router.get("/carrier-scorecard")
def carrier_scorecard():
    """Weighted scorecard across reliability, cost and speed for every carrier."""
    conn = db.get_conn()
    carriers = rows(conn.execute("SELECT * FROM carriers"))
    moved = {r["carrier_id"]: r["n"] for r in rows(conn.execute(
        "SELECT carrier_id, COUNT(*) n FROM shipments GROUP BY carrier_id"))}
    value = {r["carrier_id"]: r["v"] for r in rows(conn.execute(
        "SELECT carrier_id, SUM(cargo_value_usd) v FROM shipments GROUP BY carrier_id"))}
    conn.close()

    scored = _scores(carriers)
    out = []
    for c in scored:
        composite = round(0.45 * c["reliability_score"] + 0.30 * c["cost_score"] + 0.25 * c["speed_score"], 1)
        insight = {
            "Meridian Shipping Lines": "Premium ocean option — use for high-value European consignments",
            "Atlas Container Line": "Best cost-to-reliability balance on ocean — default choice",
            "Gulf Falcon Marine": "Strong regional Gulf coverage, monitor transit slippage",
            "TransAsia Freight": "Lowest ocean cost — accept only on non-urgent cargo",
            "Emirates SkyCargo": "Gold standard for air; the only choice for pharma cold chain",
            "SkyBridge Airlines Cargo": "Reliable air alternative with competitive rates",
            "PakLink Express": "Efficient domestic trucking backbone",
            "Crescent Roadways": "Economical road option; watch peak-season capacity",
        }.get(c["name"], "Solid performer across the board")
        out.append({**c, "shipments_moved": moved.get(c["id"], 0),
                    "cargo_value_moved": round(value.get(c["id"], 0), 0),
                    "composite": composite, "grade": _grade(composite), "insight": insight})
    out.sort(key=lambda x: -x["composite"])

    conn = db.get_conn()
    log_savings(conn, "Carrier Scorecard & Selector", 40, 350, f"{len(out)} carriers re-scored")
    conn.close()
    return out


class RecommendRequest(BaseModel):
    lane_id: int
    priority: str = "cost"  # cost | speed | reliability
    weight_kg: float = 12000


@router.post("/carrier-recommend")
def carrier_recommend(req: RecommendRequest):
    """Pick the best carrier for a lane given the priority profile."""
    conn = db.get_conn()
    lane = one(conn.execute("SELECT * FROM lanes WHERE id=?", (req.lane_id,)))
    conn.close()
    if not lane:
        return {"error": "lane not found"}

    weights = {"cost": (0.25, 0.60, 0.15), "speed": (0.25, 0.15, 0.60),
               "reliability": (0.60, 0.20, 0.20)}[req.priority]
    conn = db.get_conn()
    carriers = rows(conn.execute("SELECT * FROM carriers WHERE mode=?", (lane["mode"],)))
    conn.close()
    scored = _scores(carriers)
    for c in scored:
        c["priority_composite"] = round(weights[0] * c["reliability_score"] +
                                        weights[1] * c["cost_score"] +
                                        weights[2] * c["speed_score"], 1)
    scored.sort(key=lambda x: -x["priority_composite"])
    best, second = scored[0], scored[1]
    expected_transit = round(lane["transit_days"] * best["transit_factor"], 1)

    conn = db.get_conn()
    log_savings(conn, "Carrier Scorecard & Selector", 40, 350, f"Carrier recommended for {lane['origin_code']}→{lane['dest_code']}")
    conn.close()
    return {
        "lane": f"{lane['origin']} → {lane['destination']}", "mode": lane["mode"], "priority": req.priority,
        "recommended": {"name": best["name"], "score": best["priority_composite"], "grade": _grade(best["priority_composite"])},
        "runner_up": {"name": second["name"], "score": second["priority_composite"]},
        "expected_transit_days": expected_transit,
        "rationale": (f"Selected for best {req.priority}: {best['name']} scores {best['priority_composite']}/100 on the "
                      f"{req.priority}-weighted profile with {best['reliability']*100:.0f}% reliability "
                      f"and cost index {best['cost_index']:.2f} (1.00 = market base)."),
        "savings": {"minutes": 40, "usd": 350},
    }


@router.get("/demand-forecast")
def demand_forecast():
    """3-month TEU forecast per lane from seeded 12-month history."""
    conn = db.get_conn()
    lanes = rows(conn.execute("SELECT id, origin_code, dest_code, mode FROM lanes"))
    vols = rows(conn.execute("SELECT lane_id, month, teu FROM lane_volumes ORDER BY lane_id, month"))
    conn.close()

    by_lane = {}
    for v in vols:
        by_lane.setdefault(v["lane_id"], []).append(v["teu"])

    # next 3 months after 2026-10
    months = ["2026-11", "2026-12", "2027-01"]

    out = []
    for lane in lanes:
        hist = by_lane.get(lane["id"], [])
        if len(hist) < 4:
            continue
        # seasonality learned from the lane's own Nov/Dec pattern last year
        overall = statistics.mean(hist)
        q4 = min(1.25, statistics.mean(hist[:2]) / max(overall, 1)) if overall else 1.0
        season = {"2026-11": q4, "2026-12": round(q4 * 0.95, 3), "2027-01": 1.0}
        recent = hist[-3:]
        older = hist[-6:-3]
        trend = (statistics.mean(recent) - statistics.mean(older)) / max(statistics.mean(older), 1)
        variance = statistics.pstdev(hist[-6:]) / max(statistics.mean(hist[-6:]), 1)
        base = statistics.mean(hist[-3:])
        forecast = [round(base * season[m] * (1 + trend), 1) for m in months]
        growth_pct = round((statistics.mean(forecast) - base) / max(base, 1) * 100, 1)
        action = ("Book extra capacity — demand surging" if growth_pct > 12 else
                  "Renegotiate rates — demand softening" if growth_pct < -8 else "Capacity steady — hold allocations")
        out.append({**lane, "lane": f"{lane['origin_code']} → {lane['dest_code']}",
                    "history": [round(h, 1) for h in hist],
                    "forecast": dict(zip(months, forecast)),
                    "forecast_total": round(sum(forecast), 1),
                    "growth_pct": growth_pct,
                    "confidence": "high" if variance < 0.15 else "medium" if variance < 0.3 else "low",
                    "recommended_action": action})
    out.sort(key=lambda x: -x["growth_pct"])
    top = out[0] if out else None
    bottom = out[-1] if out else None

    conn = db.get_conn()
    log_savings(conn, "Demand Forecaster", 45, 220, f"3-month forecast built for {len(out)} lanes")
    conn.close()
    return {"summary": {"lanes": len(out),
                        "total_forecast_teu": round(sum(o["forecast_total"] for o in out), 0),
                        "hottest_lane": top["lane"] if top else None,
                        "hottest_growth": top["growth_pct"] if top else 0,
                        "weakest_lane": bottom["lane"] if bottom else None,
                        "weakest_growth": bottom["growth_pct"] if bottom else 0},
            "lanes": out,
            "months": months}
