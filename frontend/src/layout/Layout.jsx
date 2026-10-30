import React from "react";
import { NavLink } from "react-router-dom";

const NAV = [
  {
    title: "Overview",
    items: [{ to: "/", label: "ROI Dashboard", dot: "#1a56db" }],
  },
  {
    title: "Quoting & Pricing",
    items: [
      { to: "/quoter", label: "AI Instant Quoter" },
      { to: "/benchmark", label: "Freight Rate Benchmark" },
      { to: "/followups", label: "Quote Follow-up Tracker" },
    ],
  },
  {
    title: "Documents & Customs",
    items: [
      { to: "/doc-extractor", label: "AI Document Extractor" },
      { to: "/hs-classifier", label: "HS Code Classifier" },
      { to: "/compliance", label: "Customs Compliance Checker" },
      { to: "/landed-cost", label: "Landed Cost Calculator" },
    ],
  },
  {
    title: "Operations & Tracking",
    items: [
      { to: "/eta-tracker", label: "Predictive ETA Tracker" },
      { to: "/risk-alerts", label: "Exception & Risk Alerts" },
      { to: "/dd-advisor", label: "Demurrage & Detention Advisor" },
      { to: "/email-triage", label: "AI Email Triage" },
    ],
  },
  {
    title: "Finance & Billing",
    items: [
      { to: "/freight-audit", label: "Freight Audit Bot" },
      { to: "/auto-invoice", label: "Auto Invoicing Assistant" },
      { to: "/ar-risk", label: "AR Payment Risk Predictor" },
    ],
  },
  {
    title: "Strategy & Analytics",
    items: [
      { to: "/carrier-scorecard", label: "Carrier Scorecard & Selector" },
      { to: "/demand-forecast", label: "Demand Forecaster" },
    ],
  },
];

export default function Layout({ children }) {
  return (
    <div className="app">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-logo">SL</div>
          <div>
            <div className="brand-name">Sams Logistic</div>
            <div className="brand-sub">AI Tool Hub</div>
          </div>
        </div>
        {NAV.map((section) => (
          <div className="nav-section" key={section.title}>
            <div className="nav-title">{section.title}</div>
            {section.items.map((item) => (
              <NavLink
                key={item.to}
                to={item.to}
                end={item.to === "/"}
                className={({ isActive }) => `nav-link${isActive ? " active" : ""}`}
              >
                <span className="nav-dot" style={item.dot ? { background: item.dot } : undefined} />
                {item.label}
              </NavLink>
            ))}
          </div>
        ))}
      </aside>
      <main className="main">{children}</main>
    </div>
  );
}
