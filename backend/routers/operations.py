"""Operations & Tracking tools — Predictive ETA Tracker, Exception & Risk Alert
Center, Demurrage & Detention Advisor, AI Email Triage."""
import re
from datetime import datetime, timedelta

from fastapi import APIRouter

from .. import db
from ..db import log_savings, one, rows
from ..seed.ops import classify_intent

router = APIRouter(prefix="/api/operations", tags=["operations"])


@router.get("/eta-board")
def eta_board():
    """AI ETA prediction for every active shipment."""
    conn = db.get_conn()
    ships = rows(conn.execute("""
        SELECT s.ref, s.status, s.progress_pct, s.current_location, s.etd, s.eta,
               s.mode, c.name AS customer, cr.name AS carrier, cr.reliability,
               l.origin_code || ' → ' || l.dest_code AS lane, l.transit_days
        FROM shipments s
        JOIN customers c ON c.id=s.customer_id
        JOIN carriers cr ON cr.id=s.carrier_id
        JOIN lanes l ON l.id=s.lane_id
        WHERE s.status NOT IN ('delivered','planning')"""))
    conn.close()

    today = datetime.now()
    out = []
    for s in ships:
        etd = datetime.strptime(s["etd"], "%Y-%m-%d")
        contracted_eta = datetime.strptime(s["eta"], "%Y-%m-%d")
        elapsed = (today - etd).days
        progress_expected = min(1.0, max(0.0, elapsed / max(s["transit_days"], 1)))
        slip = (progress_expected - s["progress_pct"] / 100.0) * s["transit_days"]
        status_penalty = {"customs_hold": 6, "delayed": 4}.get(s["status"], 0)
        carrier_lag = (1 - s["reliability"]) * 5
        delay_days = max(0.0, round(slip + status_penalty + carrier_lag, 1))
        if delay_days == 0 and s["status"] != "customs_hold":
            predicted = contracted_eta
        else:
            predicted = max(contracted_eta, today) + timedelta(days=delay_days)
        days_vs_schedule = round((predicted - contracted_eta).days, 1)
        delay_risk = int(min(97, delay_days / max(s["transit_days"], 1) * 60 + status_penalty * 8 + (1 - s["reliability"]) * 100))
        out.append({**s,
                    "predicted_eta": predicted.strftime("%Y-%m-%d"),
                    "days_vs_schedule": days_vs_schedule,
                    "delay_risk_pct": delay_risk,
                    "verdict": ("on_time" if delay_risk < 30 else "at_risk" if delay_risk < 65 else "late")})
    out.sort(key=lambda x: -x["delay_risk_pct"])
    summary = {v: sum(1 for x in out if x["verdict"] == v) for v in ("on_time", "at_risk", "late")}
    avg_delay = round(sum(x["days_vs_schedule"] for x in out if x["days_vs_schedule"] > 0) / max(1, sum(1 for x in out if x["days_vs_schedule"] > 0)), 1)

    conn = db.get_conn()
    log_savings(conn, "Predictive ETA Tracker", 20, 80, f"ETA re-predicted for {len(out)} active shipments")
    conn.close()
    return {"summary": {**summary, "avg_delay_days": avg_delay}, "shipments": out}


@router.get("/risk-alerts")
def risk_alerts():
    """Correlate live disruptions with the shipments they hit, ranked by exposure."""
    conn = db.get_conn()
    alerts = rows(conn.execute("SELECT * FROM risk_alerts ORDER BY CASE severity WHEN 'high' THEN 0 WHEN 'medium' THEN 1 ELSE 2 END"))
    lanes = rows(conn.execute("SELECT id, origin_code, dest_code FROM lanes"))
    ships = rows(conn.execute("""
        SELECT s.ref, s.lane_id, s.status, s.cargo_value_usd, c.name AS customer
        FROM shipments s JOIN customers c ON c.id=s.customer_id
        WHERE s.status NOT IN ('delivered')"""))
    conn.close()

    lane_code = {l["id"]: f"{l['origin_code']}-{l['dest_code']}" for l in lanes}
    out = []
    for a in alerts:
        affected_codes = a["lane_codes"].split(",")
        hits = [s for s in ships if lane_code.get(s["lane_id"]) in affected_codes]
        value = sum(s["cargo_value_usd"] for s in hits)
        out.append({**a, "lane_codes": affected_codes,
                    "affected_shipments": [s["ref"] for s in hits][:8],
                    "affected_customers": sorted({s["customer"] for s in hits})[:5],
                    "cargo_value_at_risk": round(value, 0),
                    "n_affected": len(hits)})
    out.sort(key=lambda x: -x["cargo_value_at_risk"])
    total = sum(a["cargo_value_at_risk"] for a in out)

    conn = db.get_conn()
    log_savings(conn, "Exception & Risk Alerts", 35, 450, f"{len(out)} active disruptions correlated with bookings")
    conn.close()
    return {"summary": {"alerts": len(out), "high": sum(1 for a in out if a["severity"] == "high"),
                        "value_at_risk": round(total, 0)},
            "alerts": out}


@router.get("/dd-advisor")
def dd_advisor():
    """Demurrage & detention exposure with urgency-ranked pickups."""
    conn = db.get_conn()
    rows_ = rows(conn.execute("""
        SELECT d.id, d.container_no, d.shipment_ref, d.discharge_date, d.free_days,
               d.demurrage_per_day, d.detention_per_day, s.status, c.name AS customer
        FROM container_dnd d JOIN shipments s ON s.ref=d.shipment_ref
        JOIN customers c ON c.id=s.customer_id
        WHERE d.picked_up = 0"""))
    conn.close()

    today = datetime.now()
    out = []
    for d in rows_:
        discharge = datetime.strptime(d["discharge_date"], "%Y-%m-%d")
        days_on_ground = (today - discharge).days
        days_used = max(0, days_on_ground - d["free_days"])
        remaining = d["free_days"] - days_on_ground
        demurrage_so_far = days_used * d["demurrage_per_day"]
        # escalating: +50% per day after the first 3 chargeable days
        def project(in_days):
            total_days = max(0, days_on_ground + in_days - d["free_days"])
            cost = 0.0
            for i in range(total_days):
                step = i // 3
                cost += d["demurrage_per_day"] * (1 + 0.5 * step) + d["detention_per_day"]
            return round(cost, 0)
        out.append({**d, "days_on_ground": days_on_ground,
                    "free_days_remaining": remaining,
                    "demurrage_accrued": round(demurrage_so_far, 0),
                    "charge_today": project(0), "charge_in_3d": project(3), "charge_in_7d": project(7)})
    out.sort(key=lambda x: -x["charge_in_7d"])
    exposure_now = sum(x["charge_today"] for x in out)
    exposure_7d = sum(x["charge_in_7d"] for x in out)
    past_free = sum(1 for x in out if x["free_days_remaining"] < 0)

    conn = db.get_conn()
    log_savings(conn, "Demurrage & Detention Advisor", 25, 850, f"{past_free} containers past free days — pickups ranked")
    conn.close()
    return {"summary": {"containers": len(out), "past_free_days": past_free,
                        "exposure_now": exposure_now, "exposure_in_7d": exposure_7d},
            "containers": out}


@router.get("/email-triage")
def email_triage():
    """Classify the ops inbox and prescribe the next action per email."""
    conn = db.get_conn()
    emails = rows(conn.execute("SELECT * FROM emails ORDER BY received DESC"))
    conn.close()

    out = []
    for e in emails:
        text = f"{e['subject']} {e['body']}"
        intent = classify_intent(text)
        linked = re.findall(r"(?:SAML-26-\d{4}|Q-26-\d{4})", text)
        high_words = len(re.findall(r"urgent|today|immediately|chasing|call me", text.lower()))
        urgency = "high" if high_words >= 2 or "complaint" == intent else "medium" if high_words == 1 or intent in ("customs_query", "complaint") else "low"
        reply = {
            "booking_request": "Confirmed — we are holding space per your request and the booking confirmation with vessel details will follow within the hour.",
            "quote_request": "Thank you — our AI pricing desk is building the quote now; you will receive a complete rate breakdown today.",
            "document_issue": "Noted — we are pulling the document from the file and will share the corrected/required document within 2 hours.",
            "complaint": "We sincerely apologise for the disruption. A senior operator will call you within the hour with a recovery plan.",
            "customs_query": "We are coordinating with the broker on the customs query and will revert with the resolution status today.",
            "tracking_update": f"Latest position and predictive ETA for your shipment: see attached tracking link — we will keep you updated daily.",
        }[intent]
        action = {
            "booking_request": "Send booking confirmation",
            "quote_request": "Route to AI Instant Quoter",
            "document_issue": "Upload missing document",
            "complaint": "Escalate to senior ops + call",
            "customs_query": "Coordinate with customs broker",
            "tracking_update": "Reply with tracking link + ETA",
        }[intent]
        out.append({**e, "intent": intent, "urgency": urgency,
                    "linked_refs": linked, "suggested_reply": reply, "suggested_action": action})
    urgency_rank = {"high": 0, "medium": 1, "low": 2}
    out.sort(key=lambda x: (urgency_rank[x["urgency"]], x["received"]))
    summary = {u: sum(1 for e in out if e["urgency"] == u) for u in ("high", "medium", "low")}
    by_intent = {}
    for e in out:
        by_intent[e["intent"]] = by_intent.get(e["intent"], 0) + 1

    conn = db.get_conn()
    log_savings(conn, "AI Email Triage", 60, 45, f"{len(out)} emails classified, {summary['high']} urgent")
    conn.close()
    return {"summary": {**summary, "by_intent": by_intent}, "emails": out}
