import React from "react";
import { useApi, fmtUsd } from "../api.js";
import { PageHeader, Section, Table, Badge, StatCard, HowItWorks, Progress, Loading, ErrorBox } from "../components/ui.jsx";

const actionTone = (q) => (q.last_touch_days > 14 ? "red" : q.last_touch_days > 7 ? "amber" : "blue");

export default function QuoteFollowups() {
  const { data, loading, error } = useApi("/api/quoting/followups");
  if (loading) return <Loading />;
  if (error) return <ErrorBox msg={error} />;

  const { summary, quotes } = data;

  return (
    <div>
      <PageHeader
        icon="📞"
        title="Quote Follow-up Tracker"
        subtitle="Quotes die silently in inboxes. This tool ranks every open quote by how much revenue is at risk and tells your team exactly who to call first."
        roi={{ minutes: 15, usd: 150 }}
      />
      <HowItWorks>
        The priority score blends <b>days since last touch</b> (45%), <b>deal value at stake</b> (35%) and the customer's
        <b> historical response rate</b> (20%), then prescribes the next best action — call, revised rate, or email.
      </HowItWorks>

      <div className="grid cols-3">
        <StatCard label="Open quotes with customer" value={summary.count} tone="blue" />
        <StatCard label="Pipeline at stake" value={fmtUsd(summary.pipeline_usd)} tone="green" />
        <StatCard label="Going stale (>14 days)" value={summary.critical} sub="call these today" tone="red" />
      </div>

      <Section title="AI-ranked follow-up queue">
        <Table
          keyField="id"
          rows={quotes}
          columns={[
            { key: "ref", label: "Quote", render: (q) => <span className="mono strong">{q.ref}</span> },
            { key: "customer", label: "Customer" },
            { key: "lane", label: "Lane" },
            { key: "value", label: "Value", right: true, render: (q) => fmtUsd(q.cargo_value_usd) },
            {
              key: "age", label: "Idle", right: true,
              render: (q) => <span>{q.last_touch_days}d</span>,
            },
            {
              key: "priority", label: "Priority",
              render: (q) => <Progress pct={q.priority * 100} tone={q.priority > 0.66 ? "red" : q.priority > 0.4 ? "amber" : ""} />,
            },
            {
              key: "action", label: "AI next best action",
              render: (q) => <Badge tone={actionTone(q)}>{q.recommended_action}</Badge>,
            },
          ]}
        />
      </Section>
    </div>
  );
}
