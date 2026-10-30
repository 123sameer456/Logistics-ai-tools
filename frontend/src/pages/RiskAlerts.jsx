import React, { useState } from "react";
import { useApi, fmtUsd } from "../api.js";
import { PageHeader, Section, Badge, StatCard, HowItWorks, Loading, ErrorBox } from "../components/ui.jsx";

const TONE = { high: "red", medium: "amber", low: "green" };

export default function RiskAlerts() {
  const [tick, setTick] = useState(0);
  const { data, loading, error } = useApi(`/api/operations/risk-alerts?t=${tick}`);
  if (loading) return <Loading />;
  if (error) return <ErrorBox msg={error} />;
  const { summary, alerts } = data;

  return (
    <div>
      <PageHeader
        icon="🚨"
        title="Exception & Risk Alert Center"
        subtitle="Disruptions spotted while they are still cheap to fix. Each alert is correlated with your live bookings and ranked by the cargo value it puts at risk."
        roi={{ minutes: 35, usd: 450 }}
      />
      <HowItWorks>
        The monitor watches <b>congestion, weather, customs, capacity and route events</b>, matches them against lane codes on active shipments,
        and quantifies <b>cargo value at risk</b> — so the team works the biggest exposure first, not the loudest email.
      </HowItWorks>

      <div className="grid cols-3">
        <StatCard label="Active disruptions" value={summary.alerts} tone="blue" />
        <StatCard label="High severity" value={summary.high} sub="act within hours" tone="red" />
        <StatCard label="Cargo value at risk" value={fmtUsd(summary.value_at_risk)} tone="amber" />
      </div>

      {alerts.map((a) => (
        <Section
          key={a.id}
          title={a.title}
          right={
            <div className="roi-chips" style={{ marginTop: 0 }}>
              <Badge tone={TONE[a.severity]}>{a.severity} severity</Badge>
              <Badge tone="gray">{a.n_affected} shipments hit</Badge>
              <Badge tone="blue">{fmtUsd(a.cargo_value_at_risk)} at risk</Badge>
            </div>
          }
        >
          <div style={{ maxWidth: 900 }}>
            <div>{a.description}</div>
            <div className="kv"><span className="k">AI recommended action</span><span className="v">{a.recommended_action}</span></div>
            <div className="kv"><span className="k">Customers to notify</span><span className="v">{a.affected_customers.join(", ") || "—"}</span></div>
            <div className="kv"><span className="k">Affected shipments</span><span className="v mono" style={{ fontSize: 12 }}>{a.affected_shipments.join(", ") || "—"}</span></div>
          </div>
        </Section>
      ))}
      <div style={{ textAlign: "right" }}>
        <button className="btn ghost" onClick={() => setTick(tick + 1)}>Refresh AI scan</button>
      </div>
    </div>
  );
}
