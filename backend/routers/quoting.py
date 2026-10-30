"""Quoting & Pricing tools — AI Instant Quoter, Rate Benchmark, Follow-up Tracker."""
import math

from fastapi import APIRouter
from pydantic import BaseModel

from .. import db
from ..db import log_savings, one, rows

router = APIRouter(prefix="/api/quoting", tags=["quoting"])

CONTAINER_FACTOR = {"20FT": 0.62, "40FT": 1.0, "40FT HC": 1.05}


class QuoteRequest(BaseModel):
    lane_id: int
    container_type: str = "40FT"
    cargo_value_usd: float = 100000
    weight_kg: float = 12000
    margin_pct: float = 12.0


@router.get("/lanes")
def list_lanes():
    conn = db.get_conn()
    data = rows(conn.execute("SELECT * FROM lanes ORDER BY origin"))
    conn.close()
    return data


@router.post("/instant-quote")
def instant_quote(req: QuoteRequest):
    """AI price builder: market-rate baseline + surcharge model + win-probability."""
    conn = db.get_conn()
    lane = one(conn.execute("SELECT * FROM lanes WHERE id=?", (req.lane_id,)))
    market = one(conn.execute(
        "SELECT market_rate_usd FROM rate_index WHERE lane_id=? ORDER BY month DESC LIMIT 1",
        (req.lane_id,)))
    if not lane:
        conn.close()
        return {"error": "lane not found"}

    market_rate = market["market_rate_usd"]
    breakdown = []
    if lane["rate_unit"] == "per kg":  # air freight
        chargeable_kg = max(req.weight_kg, req.cargo_value_usd / 85.0)
        base = market_rate * chargeable_kg
        breakdown.append({"label": f"Air freight ({chargeable_kg:,.0f} chargeable kg)", "amount": round(base, 2)})
        fuel = base * 0.22
    else:  # ocean freight
        factor = CONTAINER_FACTOR.get(req.container_type, 1.0)
        if req.container_type == "LCL":
            base = market_rate * max(0.25, req.weight_kg / 24000.0)
        else:
            base = market_rate * factor
        breakdown.append({"label": f"Ocean freight ({req.container_type})", "amount": round(base, 2)})
        fuel = base * 0.145
        breakdown.append({"label": "Terminal handling (origin + destination)", "amount": 400})
    breakdown.append({"label": "Fuel / BAF surcharge", "amount": round(fuel, 2)})
    breakdown.append({"label": "Documentation fee", "amount": 65})
    breakdown.append({"label": "Security (AMS/ISC)", "amount": 28})
    insurance = round(req.cargo_value_usd * 0.004, 2)
    breakdown.append({"label": "Cargo insurance (0.4%)", "amount": insurance})
    breakdown.append({"label": "Drayage / delivery (est.)", "amount": 450})

    cost = sum(b["amount"] for b in breakdown)
    price = round(cost * (1 + req.margin_pct / 100.0), 2)
    breakdown.append({"label": f"Margin ({req.margin_pct:.0f}%)", "amount": round(price - cost, 2)})

    market_freight = market_rate * chargeable_kg if lane["rate_unit"] == "per kg" else market_rate
    ratio = base / market_freight if market_freight else 1.0
    ratio = max(0.5, min(1.5, ratio))  # keep the sigmoid stable
    win_probability = round(1 / (1 + math.exp(6 * (ratio - 1))) * 0.9 + 0.05, 2)
    verdict = ("Sharp — below market, high win chance" if ratio < 0.96 else
               "Competitive — in market range" if ratio < 1.06 else
               "Expensive — expect pushback")
    log_savings(conn, "AI Instant Quoter", 45, 30, f"Quote built for {lane['origin_code']}→{lane['dest_code']}")
    conn.close()
    return {
        "lane": f"{lane['origin']} → {lane['destination']}",
        "mode": lane["mode"], "transit_days": lane["transit_days"],
        "container_type": req.container_type,
        "market_rate": market_rate, "our_price": price, "freight_line": round(base, 2),
        "win_probability": win_probability, "verdict": verdict,
        "cost": round(cost, 2), "breakdown": breakdown,
        "savings": {"minutes": 45, "usd": 30},
    }


@router.get("/benchmark")
def benchmark():
    """Our realized rates vs the market index for every lane."""
    conn = db.get_conn()
    lanes = rows(conn.execute("SELECT * FROM lanes"))
    out = []
    for lane in lanes:
        history = rows(conn.execute(
            "SELECT month, market_rate_usd FROM rate_index WHERE lane_id=? ORDER BY month", (lane["id"],)))
        market_now = history[-1]["market_rate_usd"] if history else lane["base_rate_usd"]
        our_avg = one(conn.execute(
            "SELECT AVG(rate_usd) a FROM quotes WHERE lane_id=? AND status IN ('won','sent') AND rate_usd > 0",
            (lane["id"],)))["a"]
        our_avg = round(our_avg, 2) if our_avg else None
        delta = round((our_avg - market_now) / market_now, 3) if our_avg else None
        verdict = ("underpriced" if delta is not None and delta < -0.05 else
                   "competitive" if delta is not None and delta < 0.05 else
                   "overpriced" if delta is not None else "no data")
        out.append({
            "lane": f"{lane['origin_code']} → {lane['dest_code']}", "mode": lane["mode"],
            "market_now": market_now, "our_avg": our_avg, "delta_pct": delta,
            "verdict": verdict, "history": history,
        })
    log_savings(conn, "Freight Rate Benchmark", 30, 200, "Lane portfolio benchmark refresh")
    conn.close()
    return out


@router.get("/followups")
def followups():
    """AI-ranked follow-up actions for quotes sitting with customers."""
    conn = db.get_conn()
    data = rows(conn.execute("""
        SELECT q.id, q.ref, q.status, q.rate_usd, q.cargo_value_usd, q.sent_at,
               q.last_touch_days, q.valid_until, c.name AS customer, c.response_rate,
               l.origin_code || ' → ' || l.dest_code AS lane
        FROM quotes q JOIN customers c ON c.id=q.customer_id JOIN lanes l ON l.id=q.lane_id
        WHERE q.status='sent' ORDER BY q.sent_at"""))
    scored = []
    for q in data:
        age = q["last_touch_days"] or 7
        value = q["cargo_value_usd"] or 0
        priority = 0.45 * min(age / 21.0, 1) + 0.35 * min(value / 250000.0, 1) + 0.20 * (q["response_rate"] or 0.5)
        action = ("Call today — quote is going stale" if age > 14 else
                  "Send revised rate + WhatsApp nudge" if age > 7 else
                  "Polite email follow-up")
        scored.append({**q, "priority": round(priority, 2), "recommended_action": action})
    scored.sort(key=lambda x: -x["priority"])
    total_value = sum(q["cargo_value_usd"] for q in scored)
    summary = {"count": len(scored), "pipeline_usd": round(total_value, 0),
               "critical": sum(1 for q in scored if q["last_touch_days"] > 14)}
    log_savings(conn, "Quote Follow-up Tracker", 15, 150, f"{len(scored)} quotes re-prioritized")
    conn.close()
    return {"summary": summary, "quotes": scored}
