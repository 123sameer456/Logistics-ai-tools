"""Documents & Customs tools — AI Document Extractor, HS Code Classifier,
Customs Compliance Checker, Landed Cost Calculator."""
import random
import re
from datetime import datetime

from fastapi import APIRouter
from pydantic import BaseModel

from .. import db
from ..db import log_savings, one, rows

router = APIRouter(prefix="/api/documents", tags=["documents"])

FIELDS = ["shipper", "consignee", "container_no", "container_type", "weight_kg",
          "pieces", "cargo_description", "incoterm", "pol", "pod", "declared_value_usd"]


class ExtractRequest(BaseModel):
    doc_type: str = "bill_of_lading"
    doc_id: int | None = None


class HSRequest(BaseModel):
    description: str
    material: str = ""
    use: str = ""


class LandedCostRequest(BaseModel):
    cargo_value_usd: float = 150000
    freight_usd: float = 2600
    hs_code: str = ""
    duty_pct: float | None = None
    units: int = 720
    insurance_pct: float = 0.4
    currency: str = "USD"


@router.get("/samples")
def samples():
    conn = db.get_conn()
    data = rows(conn.execute("SELECT id, doc_type, doc_ref, shipment_ref, customer_name FROM documents"))
    conn.close()
    return data


@router.post("/extract")
def extract(req: ExtractRequest):
    """Simulated Document AI: extracts structured fields with confidence scores."""
    conn = db.get_conn()
    if req.doc_id:
        doc = one(conn.execute("SELECT * FROM documents WHERE id=? AND doc_type=?",
                               (req.doc_id, req.doc_type)))
    else:
        doc = one(conn.execute("SELECT * FROM documents WHERE doc_type=? LIMIT 1", (req.doc_type,)))
    conn.close()
    if not doc:
        return {"error": "no sample document of that type"}

    random.seed(doc["id"] * 7 + FIELDS.index("pol"))
    extracted = {}
    for i, field in enumerate(FIELDS):
        conf = round(random.uniform(0.82, 0.99), 2)
        if i == random.randint(2, len(FIELDS) - 1):
            conf = round(random.uniform(0.55, 0.74), 2)
        extracted[field] = {"value": doc[field], "confidence": conf,
                            "needs_review": conf < 0.75}

    cno = (doc["container_no"] or "").replace("-", "")
    iso_ok = bool(re.fullmatch(r"[A-Z]{4}\d{7}", cno))
    weight_flag = doc["weight_kg"] and doc["weight_kg"] > 26000
    validations = [
        {"check": "Container number format (ISO 6346)", "ok": iso_ok,
         "detail": f"{cno} matches ISO pattern" if iso_ok else f"{cno or '—'} is not a valid ISO container number"},
        {"check": "Declared weight within per-container limit", "ok": not weight_flag,
         "detail": "Weight plausible for equipment type" if not weight_flag else "Weight near/above 26t — verify VGM"},
        {"check": "Incoterm present", "ok": bool(doc["incoterm"]), "detail": f"Incoterm: {doc['incoterm'] or 'missing'}"},
        {"check": "Declared value vs customer history", "ok": True, "detail": "In line with recent shipments"},
    ]
    review_count = sum(1 for f in extracted.values() if f["needs_review"])

    conn = db.get_conn()
    log_savings(conn, "AI Document Extractor", 25, 35, f"{req.doc_type.replace('_', ' ')} {doc['doc_ref']} extracted")
    conn.close()
    return {
        "doc": {"ref": doc["doc_ref"], "type": req.doc_type, "shipment": doc["shipment_ref"],
                "customer": doc["customer_name"], "issue_date": doc["issue_date"]},
        "fields": extracted,
        "validations": validations,
        "needs_human_review": review_count,
        "draft_shipment": {
            "customer": doc["customer_name"], "consignee": doc["consignee"],
            "pol": doc["pol"], "pod": doc["pod"], "container": f"{doc['container_type']} x1",
            "weight_kg": doc["weight_kg"], "pieces": doc["pieces"],
            "declared_value_usd": doc["declared_value_usd"],
            "incoterm": doc["incoterm"], "status": "ready_to_create",
        },
        "savings": {"minutes": 25, "usd": 35},
    }


@router.post("/hs-classify")
def hs_classify(req: HSRequest):
    """Rank HS code candidates for a product description."""
    conn = db.get_conn()
    codes = rows(conn.execute("SELECT * FROM hs_codes"))

    text = f"{req.description} {req.material} {req.use}".lower()
    words = set(re.findall(r"[a-z]+", text))
    singular = {w[:-1] for w in words if w.endswith("s")}
    scored = []
    for c in codes:
        kws = [k.strip() for k in c["keywords"].split(",")]
        exact = sum(1 for k in kws if k in words or k in singular)
        prefix = sum(1 for k in kws if not (k in words or k in singular) and any(w.startswith(k) for w in words))
        hits = exact + 0.7 * prefix
        if hits:
            scored.append((c, hits / len(kws), exact > 0))
    scored.sort(key=lambda x: (-x[1], -x[2]))

    candidates = []
    for c, score, strong in scored[:4]:
        confidence = round(min(0.97, 0.65 + score * 0.35 + (0.1 if strong else 0)), 2)
        candidates.append({
            "code": c["code"], "title": c["title"], "duty_pct": c["duty_pct"],
            "confidence": confidence, "needs_review": confidence < 0.75,
        })
    if not candidates:
        conn.close()
        return {"candidates": [], "message": "No confident match — escalate to a customs specialist."}
    log_savings(conn, "HS Code Classifier", 15, 12, f"Classified '{req.description[:40]}'")
    conn.close()
    return {
        "query": req.description, "candidates": candidates,
        "savings": {"minutes": 15, "usd": 12},
    }


@router.get("/compliance")
def compliance():
    """Doc-pack readiness for every active shipment, worst first."""
    conn = db.get_conn()
    ships = rows(conn.execute("""
        SELECT s.ref, s.mode, s.status, s.etd, c.name AS customer, c.industry,
               l.origin_code || ' → ' || l.dest_code AS lane
        FROM shipments s JOIN customers c ON c.id=s.customer_id JOIN lanes l ON l.id=s.lane_id
        WHERE s.status != 'delivered'"""))
    docs = rows(conn.execute("SELECT shipment_ref, doc_name, status, expiry_date FROM shipment_docs"))

    by_ship = {}
    for d in docs:
        by_ship.setdefault(d["shipment_ref"], {})[d["doc_name"]] = d

    out = []
    today = datetime.now()
    for s in ships:
        required = ["Commercial Invoice", "Air Waybill" if s["mode"] == "air" else "Bill of Lading",
                    "Packing List", "Certificate of Origin"]
        if s["industry"] == "Pharmaceuticals":
            required.append("Temperature Log")
        if s["industry"] == "Agri Commodities":
            required.append("Phytosanitary Certificate")
        have = by_ship.get(s["ref"], {})
        missing = [r for r in required if r not in have]
        expired = [k for k, v in have.items() if v["status"] == "expired"]
        mandatory_missing = [m for m in missing if m not in ("Certificate of Origin", "Cargo Insurance Certificate")]
        days_to_etd = (datetime.strptime(s["etd"], "%Y-%m-%d") - today).days
        departing_soon = 0 <= days_to_etd <= 3
        risk = ("high" if mandatory_missing and (s["status"] == "customs_hold" or departing_soon)
                else "medium" if (mandatory_missing or expired) else "low")
        readiness = round(100 * (len(required) - len(missing) - len(expired)) / max(len(required), 1))
        out.append({**s, "required": required, "missing": missing, "expired": expired,
                    "readiness_pct": max(readiness, 0), "risk": risk,
                    "action": ("Block departure — obtain missing docs" if risk == "high" else
                               "Request documents before vessel cutoff" if missing else
                               "Clear for departure")})
    out.sort(key=lambda x: {"high": 0, "medium": 1, "low": 2}[x["risk"]])
    summary = {r: sum(1 for x in out if x["risk"] == r) for r in ("high", "medium", "low")}
    log_savings(conn, "Customs Compliance Checker", 20, 90, f"{summary['high']} high-risk shipments flagged")
    conn.close()
    return {"summary": summary, "shipments": out}


@router.post("/landed-cost")
def landed_cost(req: LandedCostRequest):
    """Multi-currency landed cost build-up."""
    conn = db.get_conn()
    duty_pct = req.duty_pct
    hs_title = None
    if duty_pct is None and req.hs_code:
        hs = one(conn.execute("SELECT * FROM hs_codes WHERE code LIKE ?", (f"{req.hs_code}%",)))
        if hs:
            duty_pct, hs_title = hs["duty_pct"], hs["title"]
    fx = one(conn.execute("SELECT rate_to_usd FROM fx_rates WHERE currency=?", (req.currency,)))
    conn.close()
    if fx is None:
        return {"error": f"Unknown currency {req.currency}"}

    duty_pct = duty_pct if duty_pct is not None else 5.0
    duty = round(req.cargo_value_usd * duty_pct / 100, 2)
    insurance = round(req.cargo_value_usd * req.insurance_pct / 100, 2)
    clearing, handling = 150, 210
    total_usd = req.cargo_value_usd + req.freight_usd + duty + insurance + clearing + handling
    per_unit = round(total_usd / max(req.units, 1), 2)
    rate = fx["rate_to_usd"]
    conv = lambda v: round(v / rate, 2)

    conn = db.get_conn()
    log_savings(conn, "Landed Cost Calculator", 18, 25, f"Landed cost built ({req.currency})")
    conn.close()
    return {
        "breakdown_usd": [
            {"label": f"Product cost{' — ' + hs_title if hs_title else ''}", "amount": round(req.cargo_value_usd, 2)},
            {"label": f"Freight", "amount": round(req.freight_usd, 2)},
            {"label": f"Import duty ({duty_pct}%)", "amount": duty},
            {"label": f"Insurance ({req.insurance_pct}%)", "amount": insurance},
            {"label": "Customs clearing fee", "amount": clearing},
            {"label": "Port handling & docs", "amount": handling},
        ],
        "total_usd": round(total_usd, 2),
        "per_unit_usd": per_unit,
        "display_currency": req.currency,
        "total_converted": conv(total_usd),
        "per_unit_converted": conv(per_unit),
        "fx_rate": rate,
        "savings": {"minutes": 18, "usd": 25},
    }
