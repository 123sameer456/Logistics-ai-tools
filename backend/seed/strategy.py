"""Seed data for the Strategy & Analytics tools."""
import random

random.seed(51)

SCHEMA = """
CREATE TABLE IF NOT EXISTS lane_volumes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    lane_id INTEGER NOT NULL REFERENCES lanes(id),
    month TEXT, teu REAL
);
"""

# (profile, base teu, monthly trend) — retail gets Q4 bumps, agri peaks Nov-Jan
LANE_PROFILE = {
    1: ("general", 42, 0.010), 2: ("retail", 38, 0.014), 3: ("retail", 30, 0.012),
    4: ("general", 9, 0.008), 5: ("retail", 55, 0.016), 6: ("retail", 48, 0.011),
    7: ("general", 33, -0.024), 8: ("general", 40, -0.016),
    9: ("agri", 22, 0.018), 10: ("pharma", 7, 0.020),
}
MONTHS = ["2025-11", "2025-12", "2026-01", "2026-02", "2026-03", "2026-04",
          "2026-05", "2026-06", "2026-07", "2026-08", "2026-09", "2026-10"]


def seed(conn):
    conn.executescript(SCHEMA)
    if conn.execute("SELECT COUNT(*) FROM lane_volumes").fetchone()[0] > 0:
        return
    for lane_id, (profile, base, trend) in LANE_PROFILE.items():
        for m in MONTHS:
            season = 1.0
            if profile == "retail" and m[5:7] in ("11", "12"):
                season = random.uniform(1.18, 1.32)
            if profile == "agri" and m[5:7] in ("11", "12", "01"):
                season = random.uniform(1.15, 1.28)
            if m == "2026-02":
                season *= 0.88  # lunar new year slowdown on Asia lanes
            growth = 1 + trend * MONTHS.index(m)  # per-lane trend
            conn.execute("INSERT INTO lane_volumes (lane_id, month, teu) VALUES (?,?,?)",
                         (lane_id, m, round(base * season * growth * random.uniform(0.9, 1.1), 1)))
    conn.commit()
