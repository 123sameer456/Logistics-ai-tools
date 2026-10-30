import React from "react";
import { Routes, Route } from "react-router-dom";
import Layout from "./layout/Layout.jsx";
import Dashboard from "./pages/Dashboard.jsx";
import InstantQuoter from "./pages/InstantQuoter.jsx";
import RateBenchmark from "./pages/RateBenchmark.jsx";
import QuoteFollowups from "./pages/QuoteFollowups.jsx";
import DocExtractor from "./pages/DocExtractor.jsx";
import HSClassifier from "./pages/HSClassifier.jsx";
import ComplianceChecker from "./pages/ComplianceChecker.jsx";
import LandedCost from "./pages/LandedCost.jsx";
import ETATracker from "./pages/ETATracker.jsx";
import RiskAlerts from "./pages/RiskAlerts.jsx";
import DDAdvisor from "./pages/DDAdvisor.jsx";
import EmailTriage from "./pages/EmailTriage.jsx";
import FreightAudit from "./pages/FreightAudit.jsx";
import AutoInvoicing from "./pages/AutoInvoicing.jsx";
import ARRisk from "./pages/ARRisk.jsx";
import CarrierScorecard from "./pages/CarrierScorecard.jsx";
import DemandForecast from "./pages/DemandForecast.jsx";

export default function App() {
  return (
    <Layout>
      <Routes>
        <Route path="/" element={<Dashboard />} />
        <Route path="/quoter" element={<InstantQuoter />} />
        <Route path="/benchmark" element={<RateBenchmark />} />
        <Route path="/followups" element={<QuoteFollowups />} />
        <Route path="/doc-extractor" element={<DocExtractor />} />
        <Route path="/hs-classifier" element={<HSClassifier />} />
        <Route path="/compliance" element={<ComplianceChecker />} />
        <Route path="/landed-cost" element={<LandedCost />} />
        <Route path="/eta-tracker" element={<ETATracker />} />
        <Route path="/risk-alerts" element={<RiskAlerts />} />
        <Route path="/dd-advisor" element={<DDAdvisor />} />
        <Route path="/email-triage" element={<EmailTriage />} />
        <Route path="/freight-audit" element={<FreightAudit />} />
        <Route path="/auto-invoice" element={<AutoInvoicing />} />
        <Route path="/ar-risk" element={<ARRisk />} />
        <Route path="/carrier-scorecard" element={<CarrierScorecard />} />
        <Route path="/demand-forecast" element={<DemandForecast />} />
      </Routes>
    </Layout>
  );
}
