"""Finance & Billing tools — Freight Audit Bot, Auto Invoicing Assistant,
AR Payment Risk Predictor."""
from datetime import datetime, timedelta

from fastapi import APIRouter
from pydantic import BaseModel

from .. import db
from ..db import log_savings, one, rows

router = APIRouter(prefix="/api/finance", tags=["finance"])

FUEL_CAP = 0.18  # contract: fuel surcharge max 18% of base freight
PHANTOM = {"equipment imbalance fee", "itf security levy", "late documentation fee", "congestion surcharge"}


@router.get("/audit")
def audit():
    """Line-by-line audit of carrier invoices vs contracted rates."""
    conn = db.get_conn()
    lines = rows(conn.execute("""
        SELECT l.id, l.invoice_no, l.description, l.qty, l.rate_charged, l.rate_contracted, l.unit,
               i.carrier_name, i.shipment_ref
        FROM carrier_invoice_lines l JOIN carrier_invoices i ON i.invoice_no=l.invoice_no
        ORDER BY l.invoice_no, l.id"""))
    conn.close()

    findings = []
    seen = {}
    clean = 0
    for l in lines:
        key = (l["invoice_no"], l["description"], round(l["rate_charged"], 2))
        over = (l["rate_charged"] - l["rate_contracted"]) * l["qty"]
        ftype, evidence = None, None
        if key in seen:
            ftype = "duplicate"
            evidence = f"Same charge appears twice on {l['invoice_no']} ({l['description']}, {l['rate_charged']:.0f})"
        elif l["description"].lower() in PHANTOM and l["rate_contracted"] == 0:
            ftype = "phantom"
            evidence = f"'{l['description']}' is not part of the carrier contract — charge not payable"
        elif l["description"].lower().startswith("fuel") and l["rate_contracted"] and \
                l["rate_charged"] > l["rate_contracted"] * (1 + FUEL_CAP):
            ftype = "surcharge_cap"
            evidence = f"Fuel surcharge {l['rate_charged']:.0f} exceeds the {int(FUEL_CAP*100)}% contract cap ({l['rate_contracted']:.0f})"
        elif l["rate_contracted"] and l["rate_charged"] > l["rate_contracted"] * 1.02:
            ftype = "rate_mismatch"
            evidence = f"Billed {l['rate_charged']:.0f} vs contracted {l['rate_contracted']:.0f} (+{(l['rate_charged']/l['rate_contracted']-1)*100:.1f}%)"
        if ftype:
            findings.append({**l, "finding_type": ftype, "overcharge_usd": round(max(over, l["rate_charged"] * l["qty"] if ftype == "phantom" else over), 2),
                             "evidence": evidence})
        else:
            clean += 1
        seen[key] = True
    findings.sort(key=lambda x: -x["overcharge_usd"])

    per_carrier = {}
    for f in findings:
        per_carrier.setdefault(f["carrier_name"], {"carrier": f["carrier_name"], "findings": 0, "recoverable": 0.0})
        per_carrier[f["carrier_name"]]["findings"] += 1
        per_carrier[f["carrier_name"]]["recoverable"] += f["overcharge_usd"]
    recoverable = sum(f["overcharge_usd"] for f in findings)
    audit_score = round(100 * clean / max(clean + len(findings), 1), 1)

    conn = db.get_conn()
    log_savings(conn, "Freight Audit Bot", 90, 600, f"{len(findings)} findings, ${recoverable:,.0f} recoverable")
    conn.close()
    return {
        "summary": {"lines_audited": clean + len(findings), "findings": len(findings),
                    "recoverable": round(recoverable, 0), "audit_score": audit_score,
                    "per_carrier": sorted(per_carrier.values(), key=lambda x: -x["recoverable"])},
        "findings": findings,
    }


@router.get("/billable")
def billable():
    """Arrived/delivered shipments that have no customer invoice yet."""
    conn = db.get_conn()
    data = rows(conn.execute("""
        SELECT s.ref, s.status, c.name AS customer, c.id AS customer_id, c.country,
               s.cargo_value_usd, l.origin_code || ' → ' || l.dest_code AS lane
        FROM shipments s JOIN customers c ON c.id=s.customer_id JOIN lanes l ON l.id=s.lane_id
        WHERE s.status IN ('arrived','delivered','customs_hold')
          AND s.ref NOT IN (SELECT shipment_ref FROM customer_invoices)"""))
    conn.close()
    return data


class InvoiceRequest(BaseModel):
    shipment_ref: str


@router.post("/auto-invoice")
def auto_invoice(req: InvoiceRequest):
    """Generate a draft customer invoice from shipment milestones + sell rates."""
    conn = db.get_conn()
    ship = one(conn.execute("""
        SELECT s.ref, s.customer_id, s.mode, s.container_type, s.lane_id, c.name AS customer, c.country,
               l.origin_code || ' → ' || l.dest_code AS lane, l.base_rate_usd, l.rate_unit
        FROM shipments s JOIN customers c ON c.id=s.customer_id JOIN lanes l ON l.id=s.lane_id
        WHERE s.ref=?""", (req.shipment_ref,)))
    if not ship:
        conn.close()
        return {"error": "shipment not found"}
    ms = one(conn.execute("SELECT SUM(storage_days) s, SUM(dnd_days) d FROM milestones WHERE shipment_ref=?", (req.shipment_ref,)))
    quote = one(conn.execute("""
        SELECT q.rate_usd FROM quotes q WHERE q.customer_id=? AND q.lane_id=? AND q.status='won'
        ORDER BY q.sent_at DESC LIMIT 1""", (ship["customer_id"], ship["lane_id"])))
    conn.close()

    rate = quote["rate_usd"] if quote else ship["base_rate_usd"]
    lines = []
    if ship["rate_unit"] == "per kg":
        lines.append(("Air freight", round(rate, 2)))
    else:
        lines.append((f"Ocean freight ({ship['container_type']})", round(rate, 2)))
    lines.append(("Terminal handling (pass-through)", 400))
    lines.append(("Documentation fee", 65))
    storage = int(ms["s"] or 0) if ms else 0
    dnd = int(ms["d"] or 0) if ms else 0
    if storage > 2:
        lines.append((f"Storage {storage} days @ $12/day", round((storage - 2) * 12, 2)))
    if dnd > 0:
        lines.append((f"Demurrage/detention {dnd} days", round(dnd * 95, 2)))
    lines.append(("Fuel surcharge (14.5%)", round(rate * 0.145, 2)))

    subtotal = sum(a for _, a in lines)
    tax_pct = 17 if ship["country"] == "Pakistan" else 0
    tax = round(subtotal * tax_pct / 100, 2)
    total = round(subtotal + tax, 2)

    conn = db.get_conn()
    log_savings(conn, "Auto Invoicing Assistant", 50, 120, f"Draft invoice built for {req.shipment_ref}")
    conn.close()
    return {
        "invoice": {
            "customer": ship["customer"], "shipment": ship["ref"], "lane": ship["lane"],
            "mode": ship["mode"], "tax_pct": tax_pct,
            "lines": [{"description": d, "amount": a} for d, a in lines],
            "subtotal": subtotal, "tax": tax, "total": total,
            "status": "ready_to_send",
        },
        "savings": {"minutes": 50, "usd": 120},
    }


@router.get("/ar-risk")
def ar_risk():
    """Predict which open invoices will pay late, ranked by collection priority."""
    conn = db.get_conn()
    invoices = rows(conn.execute("""
        SELECT a.id, a.invoice_no, a.amount, a.paid, a.due_date, c.id AS customer_id, c.name AS customer,
               c.on_time_payment_pct, c.payment_terms_days, c.outstanding_usd
        FROM ar_invoices a JOIN customers c ON c.id=a.customer_id"""))
    conn.close()

    today = datetime.now()
    out = []
    for a in invoices:
        outstanding = a["amount"] - (a["paid"] or 0)
        if outstanding <= 0:
            continue
        due = datetime.strptime(a["due_date"], "%Y-%m-%d")
        days_over = (today - due).days
        # predicted days late: weighted payment behaviour model
        base_late = (1 - a["on_time_payment_pct"]) * 45
        overdue_factor = max(0, days_over) * 0.6
        balance_factor = min(15, a["outstanding_usd"] / 40000)
        predicted_days_late = round(max(-3, base_late + overdue_factor + balance_factor - (3 if a["on_time_payment_pct"] > 0.9 else 0)), 1)
        predicted_date = due + timedelta(days=max(0, predicted_days_late)) if predicted_days_late > 0 else due
        risk = int(min(98, max(0, predicted_days_late) * 1.6 + (1 - a["on_time_payment_pct"]) * 40 + (1 if days_over > 0 else 0) * 10))
        action = ("Escalate to credit hold" if risk > 75 else
                  "Final notice — promise-of-payment call" if risk > 50 or days_over > 10 else
                  "Friendly reminder at due date" if risk > 25 else "Standard dunning cycle")
        out.append({**a, "outstanding": round(outstanding, 2), "days_overdue": max(0, days_over),
                    "predicted_days_late": predicted_days_late,
                    "predicted_payment_date": (predicted_date.strftime("%Y-%m-%d") if isinstance(predicted_date, datetime) else str(predicted_date)),
                    "risk_score": risk, "recommended_action": action})
    out.sort(key=lambda x: (-x["risk_score"], -x["outstanding"]))
    total_ar = sum(x["outstanding"] for x in out)
    late_risk = sum(x["outstanding"] for x in out if x["risk_score"] > 50)
    watch = sorted({x["customer"] for x in out if x["risk_score"] > 75})

    conn = db.get_conn()
    log_savings(conn, "AR Payment Risk Predictor", 30, 300, f"{len(out)} open invoices scored, {len(watch)} credit-hold watch")
    conn.close()
    return {"summary": {"open_invoices": len(out), "total_ar": round(total_ar, 0),
                        "predicted_late_value": round(late_risk, 0), "credit_watch": watch},
            "invoices": out}
