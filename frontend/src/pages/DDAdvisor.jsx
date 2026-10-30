import React, { useState } from "react";
import { useApi, fmtUsd } from "../api.js";
import { PageHeader, Section, Table, Badge, StatCard, HowItWorks, Progress, Loading, ErrorBox } from "../components/ui.jsx";

export default function DDAdvisor() {
  const [tick, setTick] = useState(0);
  const { data, loading, error } = useApi(`/api/operations/dd-advisor?t=${tick}`);
  if (loading) return <Loading />;
  if (error) return <ErrorBox msg={error} />;
  const { summary, containers } = data;

  return (
    <div>
      <PageHeader
        icon="⏳"
        title="Demurrage & Detention Advisor"
        subtitle="D&D fees are pure leakage — and almost always preventable. The advisor tracks every container's free-day clock and ranks pickups by the money they save."
        roi={{ minutes: 25, usd: 850 }}
      />
      <HowItWorks>
        Per container: <b>free days used vs remaining</b>, escalating <b>demurrage + detention rates</b>, and projected charges if picked up
        today, in 3 days or in 7 days. The urgency ranking tells the yard team exactly which box moves next — and what each day of delay costs.
      </HowItWorks>

      <div className="grid cols-4">
        <StatCard label="Containers on ground" value={summary.containers} tone="blue" />
        <StatCard label="Past free days" value={summary.past_free_days} sub="fees accruing now" tone="red" />
        <StatCard label="Exposure if picked up today" value={fmtUsd(summary.exposure_now)} tone="amber" />
        <StatCard label="Exposure if delayed 7 days" value={fmtUsd(summary.exposure_in_7d)} sub="what inaction costs" tone="red" />
      </div>

      <Section
        title="Pickup priority queue (most expensive delay first)"
        right={<button className="btn ghost" onClick={() => setTick(tick + 1)}>Recompute urgency</button>}
      >
        <Table
          keyField="id"
          rows={containers}
          columns={[
            { key: "container_no", label: "Container", render: (c) => <span className="mono strong">{c.container_no}</span> },
            { key: "shipment_ref", label: "Shipment", render: (c) => <span className="mono">{c.shipment_ref}</span> },
            { key: "customer", label: "Customer" },
            { key: "status", label: "Status", render: (c) => <Badge tone={c.status === "customs_hold" ? "amber" : "gray"}>{c.status.replace("_", " ")}</Badge> },
            {
              key: "clock", label: "Free-day clock",
              render: (c) => {
                const pct = Math.min(100, Math.max(0, (c.days_on_ground / Math.max(c.free_days, 1)) * 100));
                return (
                  <div style={{ minWidth: 130 }}>
                    <Progress pct={pct} tone={c.free_days_remaining < 0 ? "red" : c.free_days_remaining <= 1 ? "amber" : "green"} />
                    <span className="muted" style={{ fontSize: 12 }}>
                      {c.free_days_remaining >= 0 ? `${c.free_days_remaining} free day(s) left` : `${-c.free_days_remaining} day(s) over`}
                    </span>
                  </div>
                );
              },
            },
            { key: "today", label: "If picked up today", right: true, render: (c) => fmtUsd(c.charge_today) },
            { key: "d3", label: "in 3 days", right: true, render: (c) => fmtUsd(c.charge_in_3d) },
            { key: "d7", label: "in 7 days", right: true, render: (c) => <span className="strong" style={{ color: "var(--red)" }}>{fmtUsd(c.charge_in_7d)}</span> },
            {
              key: "action", label: "AI action",
              render: (c) => c.charge_today > 0
                ? <Badge tone="red">Pickup today — stops {fmtUsd(c.charge_in_3d - c.charge_today)} extra fees</Badge>
                : <Badge tone="green">Within free days — schedule normally</Badge>,
            },
          ]}
        />
      </Section>
    </div>
  );
}
