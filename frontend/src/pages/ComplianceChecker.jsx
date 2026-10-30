import React from "react";
import { useApi } from "../api.js";
import { PageHeader, Section, Table, Badge, StatCard, HowItWorks, Progress, Loading, ErrorBox } from "../components/ui.jsx";

const RISK_TONE = { high: "red", medium: "amber", low: "green" };

export default function ComplianceChecker() {
  const { data, loading, error } = useApi("/api/documents/compliance");
  if (loading) return <Loading />;
  if (error) return <ErrorBox msg={error} />;
  const { summary, shipments } = data;

  return (
    <div>
      <PageHeader
        icon="✅"
        title="Customs Compliance Checker"
        subtitle="Every active shipment checked against its required document pack — before it reaches the border. Customs holds cost $2-5k per day; most are caused by simple doc gaps."
        roi={{ minutes: 20, usd: 90 }}
      />
      <HowItWorks>
        A rules engine builds the <b>required document pack</b> per lane mode and commodity (pharma needs temperature logs, agri needs phytosanitary certificates),
        checks what is on file, expires anything past its validity, and grades each shipment <b>high / medium / low risk</b> with a prescribed action.
      </HowItWorks>

      <div className="grid cols-3">
        <StatCard label="High risk — act now" value={summary.high} sub="blocked departure or imminent cutoff" tone="red" />
        <StatCard label="Medium risk" value={summary.medium} sub="docs missing, time remains" tone="amber" />
        <StatCard label="Clear for departure" value={summary.low} sub="full valid document pack" tone="green" />
      </div>

      <Section title="Shipment document readiness (worst first)">
        <Table
          keyField="ref"
          rows={shipments}
          columns={[
            { key: "ref", label: "Shipment", render: (s) => <span className="mono strong">{s.ref}</span> },
            { key: "customer", label: "Customer" },
            { key: "lane", label: "Lane" },
            { key: "industry", label: "Commodity" },
            {
              key: "readiness_pct", label: "Readiness",
              render: (s) => (
                <div style={{ minWidth: 130 }}>
                  <Progress pct={s.readiness_pct} tone={s.readiness_pct >= 90 ? "green" : s.readiness_pct >= 60 ? "amber" : "red"} />
                  <span className="muted" style={{ fontSize: 12 }}>{s.readiness_pct}%</span>
                </div>
              ),
            },
            {
              key: "gaps", label: "Gaps",
              render: (s) => (
                <div>
                  {s.missing.map((m) => <Badge key={m} tone="red">{m} missing</Badge>)}{" "}
                  {s.expired.map((m) => <Badge key={m} tone="amber">{m} expired</Badge>)}
                  {s.missing.length + s.expired.length === 0 && <Badge tone="green">Complete</Badge>}
                </div>
              ),
            },
            { key: "risk", label: "Risk", render: (s) => <Badge tone={RISK_TONE[s.risk]}>{s.risk}</Badge> },
            { key: "action", label: "Prescribed action", render: (s) => <span className="strong">{s.action}</span> },
          ]}
        />
      </Section>
    </div>
  );
}
