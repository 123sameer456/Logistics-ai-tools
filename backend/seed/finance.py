"""Seed data for the Finance & Billing tools."""
import random
from datetime import datetime, timedelta

random.seed(41)

SCHEMA = """
CREATE TABLE IF NOT EXISTS carrier_invoices (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    invoice_no TEXT UNIQUE, carrier_name TEXT, shipment_ref TEXT, invoice_date TEXT, total_billed REAL
);
CREATE TABLE IF NOT EXISTS carrier_invoice_lines (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    invoice_no TEXT, description TEXT, qty REAL, rate_charged REAL, rate_contracted REAL, unit TEXT
);
CREATE TABLE IF NOT EXISTS milestones (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    shipment_ref TEXT, milestone TEXT, done INTEGER, storage_days INTEGER DEFAULT 0, dnd_days INTEGER DEFAULT 0
);
CREATE TABLE IF NOT EXISTS customer_invoices (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    invoice_no TEXT, shipment_ref TEXT, customer_id INTEGER, amount REAL, issued INTEGER
);
CREATE TABLE IF NOT EXISTS ar_invoices (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    invoice_no TEXT, customer_id INTEGER, amount REAL, due_date TEXT, paid REAL DEFAULT 0
);
"""

# (invoice_no, carrier, shipment_ref, days_ago)
INVOICES = [
    ("CI-MER-88101", "Meridian Shipping Lines", "SAML-26-2003", 12),
    ("CI-MER-88102", "Meridian Shipping Lines", "SAML-26-2012", 9),
    ("CI-ATC-55210", "Atlas Container Line", "SAML-26-2031", 15),
    ("CI-ATC-55211", "Atlas Container Line", "SAML-26-2018", 8),
    ("CI-GFL-33047", "Gulf Falcon Marine", "SAML-26-2025", 11),
    ("CI-GFL-33048", "Gulf Falcon Marine", "SAML-26-2033", 6),
    ("CI-TRA-19082", "TransAsia Freight", "SAML-26-2029", 14),
    ("CI-EKS-77120", "Emirates SkyCargo", "SAML-26-2019", 10),
    ("CI-SBA-44105", "SkyBridge Airlines Cargo", "SAML-26-2016", 7),
    ("CI-PKL-20031", "PakLink Express", "SAML-26-2021", 5),
    ("CI-CRW-11209", "Crescent Roadways", "SAML-26-2014", 13),
    ("CI-ATC-55212", "Atlas Container Line", "SAML-26-2036", 3),
]

# line templates: (description, qty, charged, contracted, unit) — contracted = what the contract says
GOOD_LINES = [
    ("Ocean freight", 1, 2680, 2680, "per FEU"),
    ("Air freight", 1, 5400, 5400, "per shipment"),
    ("Fuel / BAF surcharge", 1, 390, 388, "per FEU"),
    ("Terminal handling origin", 1, 210, 210, "per CTR"),
    ("Terminal handling destination", 1, 195, 195, "per CTR"),
    ("Documentation fee", 1, 65, 65, "per doc"),
]
# planted problems: overcharges, duplicates, phantom charges, surcharge-cap breach
BAD_LINES = [
    ("Ocean freight", 1, 2950, 2680, "per FEU"),                # rate above contract
    ("Equipment imbalance fee", 1, 340, 340, "per CTR"),        # phantom — never contracted
    ("ITF security levy", 1, 120, 0, "per CTR"),                # phantom
    ("Terminal handling origin", 1, 265, 210, "per CTR"),       # inflated
    ("Fuel / BAF surcharge", 1, 470, 388, "per FEU"),           # above 18% cap
    ("Late documentation fee", 1, 180, 0, "per doc"),           # phantom
    ("Container cleaning", 1, 150, 150, "per CTR"),             # will be duplicated below
    ("Congestion surcharge", 1, 220, 0, "per CTR"),             # phantom
]


def seed(conn):
    conn.executescript(SCHEMA)
    if conn.execute("SELECT COUNT(*) FROM carrier_invoices").fetchone()[0] > 0:
        return

    now = datetime.now()
    for inv, carrier, sref, days in INVOICES:
        conn.execute(
            "INSERT INTO carrier_invoices (invoice_no, carrier_name, shipment_ref, invoice_date, total_billed) VALUES (?,?,?,?,?)",
            (inv, carrier, sref, (now - timedelta(days=days)).strftime("%Y-%m-%d"), 0))

    # build lines: mostly clean, ~35% problematic; one deliberate duplicate
    for i, (inv, carrier, sref, days) in enumerate(INVOICES):
        lines = random.sample(GOOD_LINES, k=random.randint(3, 5))
        if i % 2 == 0:
            lines.append(random.choice(BAD_LINES))
        if i % 3 == 0:
            lines.append(random.choice(BAD_LINES))
        cleaned = []
        for desc, qty, charged, contracted, unit in lines:
            jitter = 1.0
            if desc.startswith("Ocean") or desc.startswith("Air"):
                jitter = random.uniform(0.96, 1.05)
            cleaned.append((inv, desc, qty, round(charged * jitter, 2), contracted, unit))
        # duplicate one line on selected invoices (classic audit finding)
        if i in (0, 4, 7) and cleaned:
            first = cleaned[0]
            cleaned.append((inv, first[1], first[2], first[3], first[4], first[5]))
        for inv_no, desc, qty, charged, contracted, unit in cleaned:
            conn.execute(
                "INSERT INTO carrier_invoice_lines (invoice_no, description, qty, rate_charged, rate_contracted, unit) VALUES (?,?,?,?,?,?)",
                (inv_no, desc, qty, charged, contracted, unit))
        total = sum(c[3] * c[2] for c in cleaned)
        conn.execute("UPDATE carrier_invoices SET total_billed=? WHERE invoice_no=?", (round(total, 2), inv))

    # milestones for arrived/delivered/in-terminal shipments
    ships = conn.execute("""
        SELECT ref, status, lane_id FROM shipments
        WHERE status IN ('arrived','delivered','customs_hold')""").fetchall()
    ms_all = ["Gate-in at origin", "Export declaration filed", "Vessel departed", "Transshipment complete", "Vessel arrived", "Import declaration filed", "Out-gated from terminal"]
    for s in ships:
        upto = {"arrived": 5, "delivered": 7, "customs_hold": 5}[s["status"]]
        for j, m in enumerate(ms_all[:upto]):
            conn.execute("INSERT INTO milestones (shipment_ref, milestone, done, storage_days, dnd_days) VALUES (?,?,?,0,0)",
                         (s["ref"], m, 1))
        storage = random.randint(0, 6) if s["status"] in ("arrived", "customs_hold") else random.randint(0, 2)
        dnd = random.randint(0, 4) if s["status"] in ("customs_hold",) else 0
        conn.execute("INSERT INTO milestones (shipment_ref, milestone, done, storage_days, dnd_days) VALUES (?,?,0,?,?)",
                     (s["ref"], "Storage at terminal", storage, dnd))

    # some shipments already invoiced
    for s in ships:
        if random.random() < 0.35:
            conn.execute("INSERT INTO customer_invoices (invoice_no, shipment_ref, customer_id, amount, issued) VALUES (?,?,?,?,1)",
                         (f"SAML-INV-{random.randint(5000, 5999)}", s["ref"], 1, 0))

    # AR open invoices
    ar_status = []
    for i in range(20):
        cust = random.randint(1, 8)
        amount = random.choice([4800, 7350, 11200, 16800, 22400, 31500, 47900, 66200, 88400])
        overdue = random.random() < 0.45
        due = now + timedelta(days=random.randint(-35, 25))
        conn.execute(
            "INSERT INTO ar_invoices (invoice_no, customer_id, amount, due_date, paid) VALUES (?,?,?,?,?)",
            (f"AR-{7000 + i}", cust, amount, due.strftime("%Y-%m-%d"),
             round(amount * random.uniform(0, 0.4), 2) if overdue and random.random() < 0.5 else 0))
        ar_status.append(1)
    conn.commit()
