import React, { useState } from "react";
import { useApi, fmtUsd } from "../api.js";
import { PageHeader, Section, Table, Badge, StatCard, HowItWorks, Loading, ErrorBox } from "../components/ui.jsx";

const TONE = { rate_mismatch: "amber", duplicate: "red", phantom: "red", surcharge_cap: "amber" };

export default function FreightAudit() {
  const [tick, setTick] = useState(0);
  const { data, loading, error } = useApi(`/api/finance/audit?t=${tick}`);
  if (loading) return <Loading />;
  if (error) return <ErrorBox msg={error} />;
  const { summary, findings } = data;

  return (
    <div>
      <PageHeader
        icon="🔍"
        title="Freight Audit Bot"
        subtitle="Every carrier invoice, checked line-by-line against the contract while your team sleeps. Invoices are paid only after the bot approves them."
        roi={{ minutes: 90, usd: 600 }}
      />
      <HowItWorks>
        The bot matches every invoice line to the <b>contracted rate</b>, detects <b>duplicates</b> (same charge twice on one invoice),
        <b>phantom charges</b> (services never contracted), <b>over-rates</b> and <b>surcharge-cap breaches</b> — each finding is a claim you can recover.
      </HowItWorks>

      <div className="grid cols-4">
        <StatCard label="Lines audited" value={summary.lines_audited} tone="blue" />
        <StatCard label="Findings" value={summary.findings} tone="red" />
        <StatCard label="Recoverable" value={fmtUsd(summary.recoverable)} sub="dispute with carriers now" tone="red" />
        <StatCard label="Audit score" value={`${summary.audit_score}%`} sub="share of lines clean" tone="green" />
      </div>

      <Section title="Recovery by carrier">
        <Table
          keyField="carrier"
          rows={summary.per_carrier}
          columns={[
            { key: "carrier", label: "Carrier", render: (c) => <span className="strong">{c.carrier}</span> },
            { key: "findings", label: "Findings", right: true },
            { key: "recoverable", label: "Recoverable", right: true, render: (c) => <span className="strong" style={{ color: "var(--red)" }}>{fmtUsd(c.recoverable)}</span> },
          ]}
        />
      </Section>

      <Section title="Findings detail" right={<button className="btn ghost" onClick={() => setTick(tick + 1)}>Re-run audit</button>}>
        <Table
          keyField="id"
          rows={findings}
          columns={[
            { key: "type", label: "Type", render: (f) => <Badge tone={TONE[f.finding_type]}>{f.finding_type.replace("_", " ")}</Badge> },
            { key: "invoice_no", label: "Invoice", render: (f) => <span className="mono">{f.invoice_no}</span> },
            { key: "carrier_name", label: "Carrier" },
            { key: "shipment_ref", label: "Shipment", render: (f) => <span className="mono">{f.shipment_ref}</span> },
            { key: "description", label: "Charge" },
            { key: "evidence", label: "Evidence" },
            { key: "overcharge_usd", label: "Claim", right: true, render: (f) => <span className="strong" style={{ color: "var(--red)" }}>{fmtUsd(f.overcharge_usd)}</span> },
          ]}
        />
      </Section>
    </div>
  );
}
