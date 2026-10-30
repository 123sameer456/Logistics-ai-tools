"""Base seed data for Sams Logistic AI Tool Hub.

Creates and fills: carriers, customers, lanes, rate_index, quotes,
shipments and a 14-day savings_log history used by the ROI Dashboard.
Seeding is idempotent: it only runs when the tables are empty.
"""
import random
from datetime import datetime, timedelta

random.seed(11)

SCHEMA = """
CREATE TABLE IF NOT EXISTS carriers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL, mode TEXT NOT NULL, scac TEXT, country TEXT,
    reliability REAL, cost_index REAL, transit_factor REAL, contact TEXT
);
CREATE TABLE IF NOT EXISTS customers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL, industry TEXT, country TEXT,
    payment_terms_days INTEGER, on_time_payment_pct REAL, response_rate REAL,
    avg_monthly_shipments INTEGER, outstanding_usd REAL
);
CREATE TABLE IF NOT EXISTS lanes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    origin TEXT, origin_code TEXT, destination TEXT, dest_code TEXT,
    mode TEXT, distance_km INTEGER, transit_days REAL,
    base_rate_usd REAL, rate_unit TEXT
);
CREATE TABLE IF NOT EXISTS rate_index (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    lane_id INTEGER NOT NULL REFERENCES lanes(id),
    month TEXT, market_rate_usd REAL
);
CREATE TABLE IF NOT EXISTS quotes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ref TEXT UNIQUE, customer_id INTEGER NOT NULL REFERENCES customers(id),
    lane_id INTEGER NOT NULL REFERENCES lanes(id),
    mode TEXT, container_type TEXT, cargo_value_usd REAL, rate_usd REAL,
    status TEXT, created_at TEXT, sent_at TEXT, valid_until TEXT, last_touch_days INTEGER
);
CREATE TABLE IF NOT EXISTS shipments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ref TEXT UNIQUE, customer_id INTEGER NOT NULL REFERENCES customers(id),
    lane_id INTEGER NOT NULL REFERENCES lanes(id), carrier_id INTEGER NOT NULL REFERENCES carriers(id),
    mode TEXT, container_type TEXT, status TEXT, etd TEXT, eta TEXT,
    current_location TEXT, progress_pct INTEGER, cargo_value_usd REAL,
    weight_kg REAL, containers INTEGER
);
"""

CARRIERS = [
    ("Meridian Shipping Lines", "ocean", "MERS", "Denmark", 0.94, 1.00, 1.00, "ops@meridian-shipping.com"),
    ("Atlas Container Line", "ocean", "ATCL", "France", 0.91, 0.93, 1.06, "booking@atlascontainer.com"),
    ("Gulf Falcon Marine", "ocean", "GFLK", "UAE", 0.87, 0.86, 1.12, "sales@gulffalcon.ae"),
    ("TransAsia Freight", "ocean", "TRAF", "Singapore", 0.83, 0.82, 1.18, "cs@transasiafreight.sg"),
    ("Emirates SkyCargo", "air", "EKSC", "UAE", 0.96, 1.15, 1.00, "cargo@eksc.ae"),
    ("SkyBridge Airlines Cargo", "air", "SBAC", "Qatar", 0.93, 1.08, 1.04, "aircargo@skybridge.qa"),
    ("PakLink Express", "road", "PKLX", "Pakistan", 0.89, 0.75, 1.02, "dispatch@paklink.pk"),
    ("Crescent Roadways", "road", "CRWR", "Pakistan", 0.85, 0.70, 1.08, "ops@crescentroadways.pk"),
]

CUSTOMERS = [
    ("Apex Electronics", "Consumer Electronics", "Pakistan", 30, 0.94, 0.72, 14, 128400),
    ("Gulf Textiles Mills", "Textiles", "Pakistan", 45, 0.88, 0.64, 22, 96750),
    ("NovaFoods Ltd", "FMCG / Food", "UAE", 21, 0.97, 0.81, 18, 54200),
    ("MediCore Pharma", "Pharmaceuticals", "Germany", 30, 0.99, 0.77, 9, 213800),
    ("Titan Machinery Co", "Industrial Equipment", "USA", 60, 0.76, 0.52, 6, 341500),
    ("UrbanWear Apparel", "Apparel & Footwear", "Pakistan", 35, 0.82, 0.69, 25, 47800),
    ("FreshAgro Exports", "Agri Commodities", "Pakistan", 15, 0.91, 0.58, 31, 18730),
    ("BrightHome Furnishings", "Home & Furniture", "UK", 45, 0.85, 0.61, 11, 76900),
]

LANES = [
    ("Karachi", "KHI", "Jebel Ali", "JEA", "ocean", 3200, 7, 780, "per FEU"),
    ("Karachi", "KHI", "Hamburg", "HAM", "ocean", 10600, 26, 2480, "per FEU"),
    ("Karachi", "KHI", "New York", "NYC", "ocean", 11900, 30, 3120, "per FEU"),
    ("Karachi", "KHI", "London", "LON", "air", 6300, 2, 3.20, "per kg"),
    ("Shanghai", "SHA", "Los Angeles", "LAX", "ocean", 10400, 16, 2350, "per FEU"),
    ("Shanghai", "SHA", "Hamburg", "HAM", "ocean", 20100, 32, 2860, "per FEU"),
    ("Mundra", "MUN", "New York", "NYC", "ocean", 11200, 28, 2980, "per FEU"),
    ("Jebel Ali", "JEA", "Rotterdam", "RTM", "ocean", 10200, 24, 2340, "per FEU"),
    ("Bangkok", "BKK", "Jebel Ali", "JEA", "ocean", 5600, 12, 1180, "per FEU"),
    ("Hong Kong", "HKG", "Karachi", "KHI", "air", 5100, 2, 2.90, "per kg"),
]

CONTAINER_TYPES = ["20FT", "40FT", "40FT HC", "LCL"]
LOCATIONS_BY_STATUS = {
    "planning": ["Warehouse - Karachi", "Origin warehouse", "Booking confirmed"],
    "in_transit": ["At sea - Arabian Sea", "At sea - Indian Ocean", "Transshipment - Colombo", "At sea - Suez", "Airborne - Dubai hub"],
    "arrived": ["Port Qasim terminal", "Jebel Ali terminal", "Hamburg CTA", "LAX terminal"],
    "customs_hold": ["Customs - Karachi", "Customs - Hamburg", "Customs - Jeddah"],
    "delivered": ["Delivered - consignee", "Delivered - DC"],
    "delayed": ["Congestion - Singapore", "At anchor - Colombo", "Gearbox repair - Rotterdam"],
}

TOOL_SAVINGS = {
    "AI Instant Quoter": (45, 30), "Freight Rate Benchmark": (30, 200),
    "Quote Follow-up Tracker": (15, 150), "AI Document Extractor": (25, 35),
    "HS Code Classifier": (15, 12), "Customs Compliance Checker": (20, 90),
    "Landed Cost Calculator": (18, 25), "Predictive ETA Tracker": (20, 80),
    "Exception & Risk Alerts": (35, 450), "Demurrage & Detention Advisor": (25, 850),
    "AI Email Triage": (60, 45), "Freight Audit Bot": (90, 600),
    "Auto Invoicing Assistant": (50, 120), "AR Payment Risk Predictor": (30, 300),
    "Carrier Scorecard & Selector": (40, 350), "Demand Forecaster": (45, 220),
}
NOTES = [
    "Lane review for {cust}", "Quote {ref} processed", "Shipment {ref} updated",
    "Weekly ops cycle for {cust}", "Auto-run on new event", "{ref} exception resolved",
]


def _d(days_from_now):
    return (datetime.now() + timedelta(days=days_from_now)).strftime("%Y-%m-%d")


def _dt(days_from_now, hour=None):
    h = hour if hour is not None else random.randint(8, 18)
    return (datetime.now() + timedelta(days=days_from_now)).replace(
        hour=h, minute=random.randint(0, 59), second=0, microsecond=0
    ).strftime("%Y-%m-%d %H:%M")


def seed(conn):
    conn.executescript(SCHEMA)
    if conn.execute("SELECT COUNT(*) FROM carriers").fetchone()[0] > 0:
        return

    # ---- carriers / customers / lanes -------------------------------------
    for name, mode, scac, country, rel, cost, transit, contact in CARRIERS:
        conn.execute(
            "INSERT INTO carriers (name, mode, scac, country, reliability, cost_index, transit_factor, contact) VALUES (?,?,?,?,?,?,?,?)",
            (name, mode, scac, country, rel, cost, transit, contact))
    for name, industry, country, terms, ontime, resp, monthly, outstanding in CUSTOMERS:
        conn.execute(
            "INSERT INTO customers (name, industry, country, payment_terms_days, on_time_payment_pct, response_rate, avg_monthly_shipments, outstanding_usd) VALUES (?,?,?,?,?,?,?,?)",
            (name, industry, country, terms, ontime, resp, monthly, outstanding))
    for o, oc, dest, dc, mode, dist, days, rate, unit in LANES:
        conn.execute(
            "INSERT INTO lanes (origin, origin_code, destination, dest_code, mode, distance_km, transit_days, base_rate_usd, rate_unit) VALUES (?,?,?,?,?,?,?,?,?)",
            (o, oc, dest, dc, mode, dist, days, rate, unit))

    # ---- market rate index (6 months of history per lane) ------------------
    months = ["2026-05", "2026-06", "2026-07", "2026-08", "2026-09", "2026-10"]
    for lane_id, (o, oc, dest, dc, mode, dist, days, rate, unit) in enumerate(LANES, start=1):
        level = rate
        for m in months:
            drift = random.uniform(-0.07, 0.09)
            level *= 1 + drift
            conn.execute("INSERT INTO rate_index (lane_id, month, market_rate_usd) VALUES (?,?,?)",
                         (lane_id, m, round(level, 2)))

    # ---- quotes -------------------------------------------------------------
    quote_status = (["draft"] * 5) + (["sent"] * 18) + (["won"] * 12) + (["lost"] * 7)
    for i, status in enumerate(quote_status, start=1):
        cust_id = random.randint(1, len(CUSTOMERS))
        lane_row = conn.execute("SELECT id, base_rate_usd, rate_unit FROM lanes WHERE id=?",
                                (random.randint(1, len(LANES)),)).fetchone()
        lane_rate = lane_row["base_rate_usd"]
        unit = lane_row["rate_unit"]
        if unit == "per FEU":
            ctype = random.choice(CONTAINER_TYPES[:4])
            rate = lane_rate * random.uniform(0.9, 1.15) * (0.62 if ctype == "20FT" else 1.0)
            cargo = random.uniform(45000, 320000)
        else:
            ctype = "AIR"
            rate = lane_rate * random.uniform(0.92, 1.2) * random.uniform(400, 2400) / 1000
            cargo = random.uniform(60000, 400000)
        created_days_ago = random.randint(2, 45)
        sent = _dt(-created_days_ago) if status in ("sent", "won", "lost") else None
        conn.execute(
            "INSERT INTO quotes (ref, customer_id, lane_id, mode, container_type, cargo_value_usd, rate_usd, status, created_at, sent_at, valid_until, last_touch_days) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
            (f"Q-26-{1000 + i}", cust_id, lane_row["id"], conn.execute("SELECT mode FROM lanes WHERE id=?", (lane_row["id"],)).fetchone()[0],
             ctype, round(cargo, 2), round(rate, 2), status, _dt(-created_days_ago), sent,
             _d(random.randint(5, 30)) if sent else None,
             random.randint(0, 18) if status == "sent" else 0))

    # ---- shipments -----------------------------------------------------------
    status_pool = (["planning"] * 6) + (["in_transit"] * 22) + (["arrived"] * 8) + \
                  (["customs_hold"] * 4) + (["delivered"] * 10) + (["delayed"] * 4)
    ocean_carriers = [i for i, c in enumerate(CARRIERS, 1) if c[1] == "ocean"]
    air_carriers = [i for i, c in enumerate(CARRIERS, 1) if c[1] == "air"]
    for i, status in enumerate(status_pool, start=1):
        lane_row = conn.execute("SELECT id, mode, transit_days FROM lanes WHERE id=?",
                                (random.randint(1, len(LANES)),)).fetchone()
        mode = lane_row["mode"]
        cid = random.choice(ocean_carriers if mode == "ocean" else air_carriers)
        etd_days = -random.randint(1, 24) if status != "planning" else random.randint(1, 6)
        transit = lane_row["transit_days"] if mode == "ocean" else 2
        eta_days = etd_days + int(transit) + (random.randint(2, 9) if status in ("delayed", "customs_hold") else random.randint(-1, 2))
        progress = {"planning": random.randint(0, 5), "in_transit": random.randint(15, 85),
                    "arrived": 100, "customs_hold": random.randint(60, 100), "delivered": 100,
                    "delayed": random.randint(30, 90)}[status]
        loc = random.choice(LOCATIONS_BY_STATUS[status])
        conn.execute(
            "INSERT INTO shipments (ref, customer_id, lane_id, carrier_id, mode, container_type, status, etd, eta, current_location, progress_pct, cargo_value_usd, weight_kg, containers) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (f"SAML-26-{2000 + i}", random.randint(1, len(CUSTOMERS)), lane_row["id"], cid, mode,
             random.choice(CONTAINER_TYPES[:3]) if mode == "ocean" else "AIR",
             status, _d(etd_days), _d(eta_days), loc, progress,
             round(random.uniform(40000, 450000), 2), round(random.uniform(3000, 24000), 0),
             random.randint(1, 4)))

    # ---- 14 days of savings history (makes the ROI dashboard look alive) ----
    for tool, (minutes, usd) in TOOL_SAVINGS.items():
        runs = random.randint(10, 18)
        for _ in range(runs):
            days_ago = random.randint(0, 13)
            jitter_m = random.uniform(0.7, 1.35)
            note = random.choice(NOTES).format(
                cust=random.choice(CUSTOMERS)[0], ref=f"SAML-26-{random.randint(2000, 2054)}")
            conn.execute(
                "INSERT INTO savings_log (tool, minutes_saved, usd_saved, note, created_at) VALUES (?,?,?,?,?)",
                (tool, round(minutes * jitter_m, 1), round(usd * random.uniform(0.7, 1.3), 2), note, _dt(-days_ago)))

    conn.commit()
