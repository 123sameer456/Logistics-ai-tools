# Sams Logistic AI Tool Hub

A client-demo web application of **16 AI + automation mini-tools** for supply chain, logistics and freight-forwarding companies — not an ERP. Every tool targets one specific pain point (manual data entry, slow quoting, blind spots in tracking, billing leakage, fee surprises) and quantifies the **time and money it saves**. All data is pre-seeded and realistic, so every screen is presentation-ready.

## Quick start (Windows)

Double-click **`start-demo.bat`** — it starts the backend and frontend and opens the browser.

Manual start:

```powershell
# 1. Backend (first time: pip install -r requirements.txt)
python -m uvicorn backend.main:app --port 8000

# 2. Frontend (first time: cd frontend && npm.cmd install)
cd frontend
npm.cmd run dev
```

Open http://localhost:5173 — API docs at http://localhost:8000/docs

## The 17 tabs

| # | Tool | Pain it kills |
|---|------|----------------|
| 1 | ROI Command Center | Proves the business case: hours + dollars saved across all tools |
| 2 | AI Instant Quoter | Quoting that takes 45 min → 10 seconds, with win-probability |
| 3 | Freight Rate Benchmark | Margin leaks: your rates vs market index per lane |
| 4 | Quote Follow-up Tracker | Quotes dying silently in customer inboxes |
| 5 | AI Document Extractor | Retyping B/Ls and invoices (25 min/doc) |
| 6 | HS Code Classifier | Customs misclassification risk |
| 7 | Customs Compliance Checker | Expensive customs holds from missing docs |
| 8 | Landed Cost Calculator | Spreadsheet landed costing, multi-currency |
| 9 | Predictive ETA Tracker | Finding out about delays from the customer |
| 10 | Exception & Risk Alert Center | Disruptions detected late, no recommended action |
| 11 | Demurrage & Detention Advisor | D&D fee leakage on containers |
| 12 | AI Email Triage | Ops inbox overload (60 min/day saved) |
| 13 | Freight Audit Bot | Overpaying carrier invoices |
| 14 | Auto Invoicing Assistant | Slow month-end billing |
| 15 | AR Payment Risk Predictor | Cash-flow surprises from late payers |
| 16 | Carrier Scorecard & Selector | Carrier selection by gut feel |
| 17 | Demand Forecaster | Booking capacity after the market spiked |

## Tech

- **Backend:** Python FastAPI + SQLite3 (`backend/`), auto-creates and seeds `backend/data/hub.db` on first run
- **Frontend:** React 18 + Vite (`frontend/`), professional light theme, no UI framework
- **AI:** deterministic heuristic/scoring models on seeded data — no API keys, works fully offline for demos

## Demo tips

- Start on the **ROI Dashboard** to set the business case, then walk tools 2 → 17 by pain point.
- Every tool header shows the per-run saving; every AI action is logged to the dashboard in real time.
- Interactive moments that land well: build a quote (tool 2), extract a document (tool 5), pick up a flagged container (tool 11), generate a draft invoice (tool 14).
