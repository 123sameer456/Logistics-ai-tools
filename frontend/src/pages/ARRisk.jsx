import React, { useState } from "react";
import { useApi, fmtUsd } from "../api.js";
import { PageHeader, Section, Table, Badge, StatCard, HowItWorks, Progress, Loading, ErrorBox } from "../components/ui.jsx";

const actionTone = (a) => (a.startsWith("Escalate") ? "red" : a.startsWith("Final") ? "amber" : "blue");

export default function ARRisk() {
  const [tick, setTick] = useState(0);
  const { data, loading, error } = useApi(`/api/finance/ar-risk?t=${tick}`);
  if (loading) return <Loading />;
  if (error) return <ErrorBox msg={error} />;
  const { summary, invoices } = data;

  return (
    <div>
      <PageHeader
        icon="💳"
        title="AR Payment Risk Predictor"
        subtitle="Cash-flow problems announce themselves in advance — if you know where to look. The predictor scores every open invoice and tells collections who to call today."
        roi={{ minutes: 30, usd: 300 }}
      />
      <HowItWorks>
        The model blends <b>payment behaviour</b> (on-time %), <b>days overdue</b>, <b>credit terms</b> and the customer's total
        <b> outstanding balance</b> to predict the payment date for each invoice — and ranks the collections queue by risk × exposure.
      </HowItWorks>

      <div className="grid cols-4">
        <StatCard label="Open invoices" value={summary.open_invoices} tone="blue" />
        <StatCard label="Total receivables" value={fmtUsd(summary.total_ar)} />
        <StatCard label="Predicted to pay late" value={fmtUsd(summary.predicted_late_value)} tone="red" />
        <StatCard label="Credit-hold watch" value={summary.credit_watch.length} sub={summary.credit_watch.slice(0, 2).join(", ") || "none"} tone="amber" />
      </div>

      <Section title="Collections priority queue" right={<button className="btn ghost" onClick={() => setTick(tick + 1)}>Re-score receivables</button>}>
        <Table
          keyField="id"
          rows={invoices}
          columns={[
            { key: "invoice_no", label: "Invoice", render: (i) => <span className="mono strong">{i.invoice_no}</span> },
            { key: "customer", label: "Customer" },
            { key: "outstanding", label: "Outstanding", right: true, render: (i) => fmtUsd(i.outstanding) },
            { key: "due_date", label: "Due", render: (i) => <span>{i.due_date}{i.days_overdue > 0 ? <Badge tone="red"> {i.days_overdue}d late</Badge> : null}</span> },
            { key: "predicted_payment_date", label: "AI predicted payment", render: (i) => <span className="strong">{i.predicted_payment_date}</span> },
            {
              key: "risk_score", label: "Risk",
              render: (i) => (
                <div style={{ minWidth: 120 }}>
                  <Progress pct={i.risk_score} tone={i.risk_score > 75 ? "red" : i.risk_score > 50 ? "amber" : "green"} />
                  <span className="muted" style={{ fontSize: 12 }}>{i.risk_score}/100</span>
                </div>
              ),
            },
            { key: "recommended_action", label: "Next action", render: (i) => <Badge tone={actionTone(i.recommended_action)}>{i.recommended_action}</Badge> },
          ]}
        />
      </Section>
    </div>
  );
}
