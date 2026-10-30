"""Seed data for the Operations & Tracking tools."""
import random
from datetime import datetime, timedelta

random.seed(31)

SCHEMA = """
CREATE TABLE IF NOT EXISTS risk_alerts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT, alert_type TEXT, severity TEXT, lane_codes TEXT,
    description TEXT, recommended_action TEXT, started TEXT
);
CREATE TABLE IF NOT EXISTS container_dnd (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    container_no TEXT, shipment_ref TEXT, discharge_date TEXT,
    free_days INTEGER, demurrage_per_day REAL, detention_per_day REAL,
    picked_up INTEGER DEFAULT 0
);
CREATE TABLE IF NOT EXISTS emails (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    sender TEXT, sender_name TEXT, subject TEXT, body TEXT, received TEXT
);
"""

ALERTS = [
    ("Port congestion - Singapore", "congestion", "high", "SHA-LAX,SHA-HAM,BKK-JEA",
     "Yard utilisation at Singapore transshipment hub at 94%; vessels facing 2-4 day delays in berthing windows.",
     "Notify affected customers; evaluate transshipment via Tanjung Pelepas for the two most urgent consignments."),
    ("Cyclone warning - Arabian Sea", "weather", "high", "KHI-JEA,KHI-HAM,KHI-NYC",
     "Met department issued cyclone watch for the Arabian Sea corridor; port of Karachi may suspend operations for 24-48h this week.",
     "Pre-pone gate-in for Karachi cargo; update clients on vessel schedule revisions and potential rollovers."),
    ("Customs strike - Hamburg", "customs", "high", "KHI-HAM,SHA-HAM,JEA-RTM",
     "German customs staff are on a 3-day strike; import declarations will queue at Hamburg CTA.",
     "Pre-alert consignees; hold pharma shipments at origin if cold-chain buffer is short."),
    ("Air cargo capacity crunch - HKG", "capacity", "medium", "HKG-KHI",
     "Peak season charter demand out of Hong Kong; belly capacity down 18% week-on-week and rates firming.",
     "Lock block-space for the next 10 days for HKG-KHI shipments; re-rate open quotes."),
    ("Suez transit restrictions", "route", "medium", "KHI-HAM,KHI-NYC,MUN-NYC",
     "Convoy schedules tightened in the Suez Canal; average extra transit of 1-2 days for EU/US East Coast lanes.",
     "Re-adjust promised delivery dates on EU-bound shipments; refresh predictive ETAs."),
    ("Chittagong overweight enforcement", "customs", "low", "SHA-HAM",
     "New weighbridge enforcement on road legs; containers above 24t will be offloaded.",
     "Check VGM status for any CPG-origin consolidation moving this week."),
    ("Port Qasim berth maintenance", "congestion", "medium", "KHI-JEA,KHI-HAM,KHI-NYC",
     "Berth 3 at Port Qasim under maintenance through next week; windows shifted for 2 weekly services.",
     "Re-sequence pickups; warn trucking partners about schedule compression."),
    ("Jebel Ali reefer plug shortage", "equipment", "low", "KHI-JEA,BKK-JEA",
     "Reefer plug occupancy at 88%; new reefer bookings may roll.",
     "Reserve plugs 72h ahead for NovaFoods reefer boxes."),
]

EMAILS = [
    ("ops.apex@apex-electronics.pk", "Faisal (Apex Electronics)", "Urgent: status of SAML-26-2012 - shipment to Hamburg?",
     "Hi team, our buyer is asking daily for the position of container MSDU-8891023. Can you share the latest ETA and vessel name? If the ETA has moved we need to inform the retail chain today."),
    ("booking@gulftextiles.pk", "Hina (Gulf Textiles Mills)", "Booking request: 2x40FT Karachi to Hamburg, ready Nov 4",
     "Assalam o Alaikum, we need 2x40FT HC for our winter knitwear program, ETD Nov 4 if possible. Please confirm space and send booking confirmation."),
    ("sourcing@novafoods.ae", "Omar (NovaFoods)", "Quote request: reefer Bangkok to Jebel Ali, frozen shrimp",
     "We are planning our Q1 seafood program. Please quote 3x40FT reefer per month, BKK to JEA, temp -18C, 14-day transit requirement."),
    ("customs.desk@samslogistic.com", "Internal - Customs Desk", "Documents missing: SAML-26-2044 (Titan Machinery)",
     "The file for the NYC-bound machinery shipment is missing the Certificate of Origin. Shipment arrives in 4 days - client chasing."),
    ("logistics@urbanwear.pk", "Kamran (UrbanWear)", "RE: Delayed arrival SAML-26-2037 - retail launch impact",
     "This is the second season our cargo has been delayed. The launch is planned around this delivery. Please call me today - we need a recovery plan and compensation discussion."),
    ("importops@medicore.de", "Sandra (MediCore Pharma)", "Temperature log for SAML-26-2019 - customs query",
     "Jebel Ali customs asked for the temperature log annexure for AWB EKSC-2209831. Please send the reefer log with the calibration certificate."),
    ("freight@titanmachinery.com", "Bill (Titan Machinery)", "Where is my shipment? SAML-26-2031 to New York",
     "Trying to plan receiving dock space. Current ETA? Last update showed At sea - Suez a week ago."),
    ("booking@gulftextiles.pk", "Hina (Gulf Textiles Mills)", "Follow-up: insurance certificate SAML-26-2031",
     "Our bank needs the cargo insurance certificate for the LC file this week. Please share at your earliest."),
    ("sales@brighthome.co.uk", "Claire (BrightHome)", "New booking: 1x40FT Jebel Ali to Rotterdam, furniture",
     "Consolidating our Q1 range. 1x40FT of mixed wooden furniture, value ~$76k. Please confirm rate validity and space."),
    ("ops@freshagro.pk", "Asad (FreshAgro Exports)", "Phytosanitary inspection booked - SAML-26-2049",
     "Inspection for the chilli container is done, certificate will be issued tomorrow. Please update the file and confirm vessel cutoff."),
    ("pricing@samslogistic.com", "Internal - Pricing Desk", "Rate check request: KHI-LON airfreight, 1,200kg pharma",
     "MediCore asked for an updated air quote KHI-LHR for 1,200kg next week. Need today's market basis."),
    ("warehouse@samslogistic.com", "Internal - Warehouse", "Detention risk: containers at Port Qasim >5 days",
     "Three containers from SAML-26-2035 and SAML-26-2040 are past 5 days at terminal. Trucking slot requested but not confirmed."),
    ("import@urbanwear.pk", "Kamran (UrbanWear)", "Customs hold on SAML-26-2027 - documents query",
     "Broker says the packing list piece counts do not match the invoice. Need corrected document pack today to avoid demurrage."),
    ("buyer@mediamarkt.de", "Stefan (MediaMarkt consignee)", "Delivery appointment for SAML-26-2012",
     "Our DC can receive between Nov 12-14. Please arrange final mile accordingly and confirm appointment."),
]

INTENT_RULES = [
    ("quote_request", ["quote", "rate", "pricing", "re-rate"]),
    ("booking_request", ["booking", "book", "space", "confirm space", "slot"]),
    ("document_issue", ["document", "certificate", "log", "origin", "packing list", "annexure", "inspection"]),
    ("complaint", ["complain", "compensation", "delayed", "second season", "escalat"]),
    ("customs_query", ["customs", "broker", "hold", "declaration", "duty"]),
    ("tracking_update", ["eta", "status", "where", "position", "delivery appointment", "vessel", "track", "detention", "container"]),
]


def classify_intent(text):
    low = text.lower()
    best, best_hits = "other", 0
    for intent, kws in INTENT_RULES:
        hits = sum(1 for k in kws if k in low)
        if hits > best_hits:
            best, best_hits = intent, hits
    return best


def seed(conn):
    conn.executescript(SCHEMA)
    if conn.execute("SELECT COUNT(*) FROM risk_alerts").fetchone()[0] > 0:
        return

    now = datetime.now()
    for title, atype, sev, lanes, desc, action in ALERTS:
        conn.execute(
            "INSERT INTO risk_alerts (title, alert_type, severity, lane_codes, description, recommended_action, started) VALUES (?,?,?,?,?,?,?)",
            (title, atype, sev, lanes, desc, action,
             (now - timedelta(days=random.randint(0, 6))).strftime("%Y-%m-%d")))

    ships = conn.execute("""
        SELECT ref FROM shipments
        WHERE mode='ocean' AND status IN ('arrived','customs_hold','delayed')""").fetchall()
    for s in ships:
        days_since_discharge = random.randint(2, 14)
        conn.execute(
            "INSERT INTO container_dnd (container_no, shipment_ref, discharge_date, free_days, demurrage_per_day, detention_per_day, picked_up) VALUES (?,?,?,?,?,?,0)",
            (f"MSDU-{random.randint(1000000, 9999999)}", s["ref"],
             (now - timedelta(days=days_since_discharge)).strftime("%Y-%m-%d"),
             random.choice([4, 5, 7]), random.choice([75, 95, 120, 150]), random.choice([60, 85, 110])))

    hours = 4
    for sender, name, subject, body in EMAILS:
        conn.execute(
            "INSERT INTO emails (sender, sender_name, subject, body, received) VALUES (?,?,?,?,?)",
            (sender, name, subject, body,
             (now - timedelta(hours=hours)).strftime("%Y-%m-%d %H:%M")))
        hours += random.randint(2, 7)
    conn.commit()
