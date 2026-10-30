"""ROI Command Center — aggregates the value created by every AI tool."""
from fastapi import APIRouter

from .. import db
from ..db import rows

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])


@router.get("/roi")
def roi():
    conn = db.get_conn()
    totals = rows(conn.execute("""
        SELECT COUNT(*) runs, SUM(minutes_saved) minutes, SUM(usd_saved) usd
        FROM savings_log WHERE created_at >= datetime('now', '-14 days')"""))[0]
    per_tool = rows(conn.execute("""
        SELECT tool, COUNT(*) runs, ROUND(SUM(minutes_saved),0) minutes,
               ROUND(SUM(usd_saved),0) usd
        FROM savings_log GROUP BY tool ORDER BY usd DESC"""))
    trend = rows(conn.execute("""
        SELECT date(created_at) d, ROUND(SUM(minutes_saved),0) minutes,
               ROUND(SUM(usd_saved),0) usd
        FROM savings_log WHERE created_at >= datetime('now', '-13 days')
        GROUP BY date(created_at) ORDER BY d"""))
    automation = rows(conn.execute("""
        SELECT ROUND(100.0 * SUM(CASE WHEN note LIKE 'Auto-run%' THEN 1 ELSE 0 END) / COUNT(*), 1) a
        FROM savings_log"""))[0]["a"]
    ops = rows(conn.execute("""
        SELECT status, COUNT(*) n FROM shipments GROUP BY status"""))
    in_transit_value = rows(conn.execute("""
        SELECT ROUND(SUM(cargo_value_usd),0) v, COUNT(*) n FROM shipments
        WHERE status IN ('in_transit','delayed','customs_hold')"""))[0]
    conn.close()
    return {
        "totals": {
            "hours_saved": round((totals["minutes"] or 0) / 60.0, 1),
            "usd_saved": round(totals["usd"] or 0, 0),
            "runs": totals["runs"] or 0,
            "automation_rate": automation or 0,
        },
        "per_tool": per_tool,
        "trend": trend,
        "ops": {"by_status": ops, "in_transit_value": in_transit_value["v"] or 0,
                "in_transit_count": in_transit_value["n"] or 0},
    }
