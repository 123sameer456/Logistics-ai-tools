import React from "react";
import { useApi, fmtUsd, fmtNum } from "../api.js";
import { PageHeader, StatCard, Section, Table, Badge, Bars, Loading, ErrorBox, Progress } from "../components/ui.jsx";

const STATUS_TONES = {
  in_transit: "blue", delivered: "green", planning: "gray",
  arrived: "green", customs_hold: "amber", delayed: "red",
};

export default function Dashboard() {
  const { data, loading, error } = useApi("/api/dashboard/roi");
  if (loading) return <Loading />;
  if (error) return <ErrorBox msg={error} />;

  const { totals, per_tool, trend, ops } = data;
  const totalHours = per_tool.reduce((a, t) => a + (t.minutes || 0), 0) / 60;

  return (
    <div>
      <PageHeader
        icon="🧭"
        title="ROI Command Center"
        subtitle="One screen for the business case: how many hours and dollars the AI Tool Hub returns every day, across all 16 tools."
      />
      <div className="grid cols-4">
        <StatCard label="Hours saved (14 days)" value={fmtNum(totals.hours_saved, 1)} sub="vs. manual workflows" tone="green" />
        <StatCard label="Cost saved (14 days)" value={fmtUsd(totals.usd_saved)} sub="fees, penalties & leakage avoided" tone="green" />
        <StatCard label="AI runs logged" value={fmtNum(totals.runs)} sub={`${per_tool.length} tools in daily use`} tone="blue" />
        <StatCard label="Cargo in transit" value={fmtUsd(ops.in_transit_value)} sub={`${ops.in_transit_count} active shipments`} />
      </div>

      <Section title="Daily value created (last 14 days)">
        {trend.length > 0 ? (
          <Bars
            data={trend.map((t) => ({ label: (t.d || "").slice(5), value: t.usd }))}
            format={(v) => "$" + Math.round(v / 1000) + "k"}
          />
        ) : (
          <div className="muted">No activity yet — run any tool to start logging value.</div>
        )}
        <div className="muted" style={{ marginTop: 28 }}>
          Total {totalHours.toFixed(0)} hours saved since launch · automation rate {totals.automation_rate}% of runs execute without human touch
          <Progress pct={totals.automation_rate} tone="green" />
        </div>
      </Section>

      <Section title="Value by tool">
        <Table
          keyField="tool"
          rows={per_tool}
          columns={[
            { key: "tool", label: "Tool", render: (t) => <span className="strong">{t.tool}</span> },
            { key: "runs", label: "Runs (all time)", right: true },
            { key: "hours", label: "Hours saved", right: true, render: (t) => fmtNum((t.minutes || 0) / 60, 1) },
            { key: "usd", label: "Cost saved", right: true, render: (t) => fmtUsd(t.usd) },
            {
              key: "share", label: "Share of value", render: (t) => {
                const pct = Math.round(((t.usd || 0) / (per_tool[0].usd || 1)) * 100);
                return <Progress pct={pct} />;
              },
            },
          ]}
        />
      </Section>

      <Section title="Operations snapshot">
        <div className="roi-chips" style={{ marginTop: 0 }}>
          {ops.by_status.map((s) => (
            <Badge key={s.status} tone={STATUS_TONES[s.status] || "gray"}>
              {s.status.replace("_", " ")}: {s.n}
            </Badge>
          ))}
        </div>
      </Section>
    </div>
  );
}
