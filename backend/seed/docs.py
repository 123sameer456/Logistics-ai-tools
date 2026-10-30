"""Seed data for the Documents & Customs tools."""
import random
from datetime import datetime, timedelta

random.seed(21)

SCHEMA = """
CREATE TABLE IF NOT EXISTS documents (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    doc_type TEXT, doc_ref TEXT, shipment_ref TEXT, customer_name TEXT,
    shipper TEXT, consignee TEXT, container_no TEXT, container_type TEXT,
    weight_kg REAL, pieces INTEGER, cargo_description TEXT, incoterm TEXT,
    pol TEXT, pod TEXT, declared_value_usd REAL, issue_date TEXT
);
CREATE TABLE IF NOT EXISTS hs_codes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    code TEXT UNIQUE, title TEXT, keywords TEXT, duty_pct REAL
);
CREATE TABLE IF NOT EXISTS fx_rates (
    currency TEXT PRIMARY KEY, rate_to_usd REAL
);
CREATE TABLE IF NOT EXISTS compliance_reqs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    mode TEXT, commodity TEXT, doc_name TEXT, mandatory INTEGER
);
CREATE TABLE IF NOT EXISTS shipment_docs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    shipment_ref TEXT, doc_name TEXT, status TEXT, expiry_date TEXT
);
"""

HS_CODES = [
    ("8471.30", "Portable automatic data processing machines (laptops)", "laptop,notebook,computer,tablet,computing", 0.0),
    ("8517.13", "Smartphones / telephony apparatus", "phone,smartphone,mobile,handset,telephony", 0.0),
    ("8518.30", "Headphones and earphones", "headphone,earphone,airbud,audio,headset,speaker", 5.0),
    ("8471.60", "Input/output units (keyboards, monitors)", "keyboard,mouse,monitor,printer,scanner", 0.0),
    ("8544.42", "Electric conductors with connectors (cables)", "cable,charger,adapter,conductor,usb", 2.6),
    ("6109.10", "T-shirts, knitted, of cotton", "tshirt,t-shirt,apparel,knitwear,cotton,garment,clothing", 16.0),
    ("6203.42", "Trousers & breeches, cotton, men's", "trouser,jeans,pant,denim,garment,apparel", 16.6),
    ("6204.62", "Trousers & shorts, cotton, women's", "trouser,shorts,apparel,garment,women", 16.6),
    ("6403.99", "Footwear with leather uppers", "shoe,footwear,sneaker,boot,leather", 8.5),
    ("6302.60", "Terry linen bed/kitchen linen", "towel,bedsheet,linen,home,terry,furnishing", 9.9),
    ("9403.60", "Wooden furniture", "furniture,chair,table,sofa,wooden,home", 0.0),
    ("8215.99", "Cutlery / kitchenware", "cutlery,knife,fork,spoon,kitchenware", 3.1),
    ("0306.17", "Frozen shrimps and prawns", "shrimp,prawn,seafood,frozen,agri,food", 0.0),
    ("0904.11", "Dried chillies / peppers", "chilli,pepper,spice,agri,food,dried", 5.6),
    ("1106.20", "Flours of dried legumes", "flour,legume,lentil,pulse,agri,food", 5.0),
    ("1704.90", "Confectionery / sugar products", "candy,sweet,confectionery,food,chocolate", 12.5),
    ("3004.90", "Medicaments (pharma products)", "medicine,pharma,drug,tablet,capsule,vaccine,medical", 0.0),
    ("9018.90", "Medical devices / instruments", "device,syringe,diagnostic,medical,instrument,surgical", 0.0),
    ("8708.99", "Motor vehicle parts", "auto,part,vehicle,machinery,spare,component", 2.5),
    ("8413.70", "Centrifugal pumps", "pump,machinery,industrial,equipment", 2.9),
    ("8482.10", "Ball bearings", "bearing,machinery,industrial,part", 2.9),
    ("7326.90", "Steel articles / fabricated metal", "steel,metal,fabricated,iron,industrial", 3.5),
    ("3926.90", "Plastic articles", "plastic,polymer,article,synthetic", 5.0),
    ("7108.13", "Gold semi-manufactured", "gold,jewellery,jewelry,precious", 5.0),
]

DOC_SAMPLES = [
    ("bill_of_lading", "B/L MSCU-8891023", "SAML-26-2012", "Apex Electronics", "Apex Electronics (Karachi)", "MediaMarkt Europe BV", "MSDU-8891023", "40FT", 18400, 720, "Consumer electronics - laptops", "FOB", "Karachi", "Hamburg", 286000),
    ("commercial_invoice", "INV-APEX-2026-114", "SAML-26-2012", "Apex Electronics", "Apex Electronics (Karachi)", "MediaMarkt Europe BV", "MSDU-8891023", "40FT", 18400, 720, "Consumer electronics - laptops", "FOB", "Karachi", "Hamburg", 286000),
    ("packing_list", "PL-APEX-2026-114", "SAML-26-2012", "Apex Electronics", "Apex Electronics (Karachi)", "MediaMarkt Europe BV", "MSDU-8891023", "40FT", 18400, 720, "Consumer electronics - laptops", "FOB", "Karachi", "Hamburg", 286000),
    ("bill_of_lading", "B/L GFLK-4451029", "SAML-26-2031", "Gulf Textiles Mills", "Gulf Textiles Mills Ltd", "HighStreet Apparel GmbH", "GFLK-4451029", "40FT HC", 19750, 980, "Cotton t-shirts & denim trousers", "CFR", "Karachi", "Hamburg", 92400),
    ("commercial_invoice", "INV-GTM-7741", "SAML-26-2031", "Gulf Textiles Mills", "Gulf Textiles Mills Ltd", "HighStreet Apparel GmbH", "GFLK-4451029", "40FT HC", 19750, 980, "Cotton t-shirts & denim trousers", "CFR", "Karachi", "Hamburg", 92400),
    ("bill_of_lading", "B/L EKSC-2209831", "SAML-26-2019", "MediCore Pharma", "MediCore Pharma GmbH", "MediCare Gulf FZE", "EKSC-2209831", "AIR", 2350, 64, "Pharmaceuticals - temperature controlled", "CIP", "Karachi", "Jebel Ali", 412000),
    ("packing_list", "PL-MCP-0331", "SAML-26-2019", "MediCore Pharma", "MediCore Pharma GmbH", "MediCare Gulf FZE", "EKSC-2209831", "AIR", 2350, 64, "Pharmaceuticals - temperature controlled", "CIP", "Karachi", "Jebel Ali", 412000),
    ("bill_of_lading", "B/L ATCL-7730145", "SAML-26-2027", "UrbanWear Apparel", "UrbanWear Apparel Co", "StreetStyle Retail Ltd", "ATCL-7730145", "20FT", 12800, 540, "Fashion apparel & footwear", "FOB", "Karachi", "London", 76800),
    ("commercial_invoice", "INV-UWA-5520", "SAML-26-2027", "UrbanWear Apparel", "UrbanWear Apparel Co", "StreetStyle Retail Ltd", "ATCL-7730145", "20FT", 12800, 540, "Fashion apparel & footwear", "FOB", "Karachi", "London", 76800),
]

REQS = [
    ("ocean", "general", "Commercial Invoice", 1), ("ocean", "general", "Packing List", 1),
    ("ocean", "general", "Bill of Lading", 1), ("ocean", "general", "Certificate of Origin", 1),
    ("ocean", "general", "Cargo Insurance Certificate", 0),
    ("ocean", "Pharmaceuticals", "Temperature Log", 1),
    ("ocean", "Agri Commodities", "Phytosanitary Certificate", 1),
    ("air", "general", "Commercial Invoice", 1), ("air", "general", "Air Waybill", 1),
    ("air", "general", "Packing List", 1), ("air", "general", "Certificate of Origin", 0),
    ("air", "Pharmaceuticals", "Temperature Log", 1),
]

REQUIRED_DOCS = {
    "ocean": ["Commercial Invoice", "Packing List", "Bill of Lading", "Certificate of Origin"],
    "air": ["Commercial Invoice", "Air Waybill", "Packing List"],
}


def seed(conn):
    conn.executescript(SCHEMA)
    if conn.execute("SELECT COUNT(*) FROM documents").fetchone()[0] > 0:
        return

    for dtype, ref, sref, cust, shipper, consignee, cno, ctype, kg, pcs, desc, inco, pol, pod, val in DOC_SAMPLES:
        conn.execute(
            "INSERT INTO documents (doc_type, doc_ref, shipment_ref, customer_name, shipper, consignee, container_no, container_type, weight_kg, pieces, cargo_description, incoterm, pol, pod, declared_value_usd, issue_date) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (dtype, ref, sref, cust, shipper, consignee, cno, ctype, kg, pcs, desc, inco, pol, pod, val,
             (datetime.now() - timedelta(days=random.randint(3, 30))).strftime("%Y-%m-%d")))

    for code, title, kw, duty in HS_CODES:
        conn.execute("INSERT INTO hs_codes (code, title, keywords, duty_pct) VALUES (?,?,?,?)", (code, title, kw, duty))
    for cur, rate in [("USD", 1.0), ("PKR", 278.5), ("EUR", 0.92), ("AED", 3.67)]:
        conn.execute("INSERT INTO fx_rates (currency, rate_to_usd) VALUES (?,?)", (cur, rate))
    for mode, commodity, doc, mandatory in REQS:
        conn.execute("INSERT INTO compliance_reqs (mode, commodity, doc_name, mandatory) VALUES (?,?,?,?)",
                     (mode, commodity, doc, mandatory))

    # per-shipment doc packs: mostly present, some missing/expired
    ships = conn.execute("SELECT ref, mode, status FROM shipments WHERE status != 'delivered'").fetchall()
    for s in ships:
        cust_row = conn.execute(
            "SELECT c.industry FROM shipments sh JOIN customers c ON c.id=sh.customer_id WHERE sh.ref=?",
            (s["ref"],)).fetchone()
        commodity = cust_row["industry"] if cust_row else "general"
        required = list(REQUIRED_DOCS.get(s["mode"], REQUIRED_DOCS["ocean"]))
        if commodity == "Pharmaceuticals":
            required.append("Temperature Log")
        if commodity == "Agri Commodities":
            required.append("Phytosanitary Certificate")
        roll = random.random()
        if s["status"] == "customs_hold":
            n_missing = random.randint(1, 2)
        else:
            n_missing = 0 if roll < 0.55 else (1 if roll < 0.85 else 2)
        missing = set(random.sample(required, n_missing)) if n_missing else set()
        for doc in required:
            if doc in missing:
                continue
            expired = random.random() < 0.08
            conn.execute(
                "INSERT INTO shipment_docs (shipment_ref, doc_name, status, expiry_date) VALUES (?,?,?,?)",
                (s["ref"], doc, "expired" if expired else "valid",
                 (datetime.now() - timedelta(days=random.randint(1, 20))).strftime("%Y-%m-%d") if expired else
                 (datetime.now() + timedelta(days=random.randint(30, 300))).strftime("%Y-%m-%d")))
    conn.commit()
