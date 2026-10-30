import React, { useState } from "react";
import { useApi, fmtUsd } from "../api.js";
import { PageHeader, Section, Table, Badge, StatCard, HowItWorks, Progress, Loading, ErrorBox } from "../components/ui.jsx";

const TONE = { on_time: "green", at_risk: "amber", late: "red" };

export default function ETATracker() {
  const [tick, setTick] = useState(0);
  const { data, loading, error } = useApi(`/api/operations/eta-board?t=${tick}`);
  if (loading) return <Loading />;
  if (error) return <ErrorBox msg={error} />;
  const { summary, shipments } = data;

  return (
    <div>
      <PageHeader
        icon="🚢"
        title="Predictive ETA Tracker"
        subtitle="The AI knows a vessel is slipping before the carrier admits it: progress vs elapsed transit, carrier reliability and status penalties produce a true ETA for every shipment — so your team informs customers first."
        roi={{ minutes: 20, usd: 80 }}
      />
      <HowItWorks>
        For each shipment the model compares <b>elapsed days vs % progress</b> against contracted transit, adds a <b>carrier reliability factor</b>
        and status penalties (customs hold, congestion), then outputs the <b>predicted ETA and delay risk</b> — ranked worst-first.
      </HowItWorks>

      <div className="grid cols-4">
        <StatCard label="Likely on time" value={summary.on_time} tone="green" />
        <StatCard label="At risk" value={summary.at_risk} sub="intervene now" tone="amber" />
        <StatCard label="Late" value={summary.late} sub="proactive customer comms" tone="red" />
        <StatCard label="Avg delay when late" value={`${summary.avg_delay_days}d`} />
      </div>

      <Section
        title="Live ETA board (worst first)"
        right={<button className="btn ghost" onClick={() => setTick(tick + 1)}>Refresh AI prediction</button>}
      >
        <Table
          keyField="ref"
          rows={shipments}
          columns={[
            { key: "ref", label: "Shipment", render: (s) => <span className="mono strong">{s.ref}</span> },
            { key: "customer", label: "Customer" },
            { key: "lane", label: "Lane" },
            { key: "carrier", label: "Carrier" },
            { key: "current_location", label: "Position" },
            { key: "progress", label: "Progress", render: (s) => <Progress pct={s.progress_pct} /> },
            { key: "eta", label: "Contracted", render: (s) => s.eta },
            { key: "predicted", label: "AI predicted", render: (s) => <span className="strong">{s.predicted_eta}</span> },
            { key: "risk", label: "Delay risk", render: (s) => (
              <div style={{ minWidth: 110 }}>
                <Progress pct={s.delay_risk_pct} tone={s.delay_risk_pct < 30 ? "green" : s.delay_risk_pct < 65 ? "amber" : "red"} />
                <span className="muted" style={{ fontSize: 12 }}>{s.delay_risk_pct}%</span>
              </div>
            ) },
            { key: "verdict", label: "Verdict", render: (s) => <Badge tone={TONE[s.verdict]}>{s.verdict.replace("_", " ")}</Badge> },
          ]}
        />
      </Section>
    </div>
  );
}
