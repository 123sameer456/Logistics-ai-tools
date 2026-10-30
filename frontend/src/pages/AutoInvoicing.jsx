import React, { useState } from "react";
import { useApi, post, fmtUsd } from "../api.js";
import { PageHeader, Section, Table, Badge, StatCard, HowItWorks, Loading, ErrorBox } from "../components/ui.jsx";

export default function AutoInvoicing() {
  const [tick, setTick] = useState(0);
  const { data: billable, loading, error } = useApi(`/api/finance/billable?t=${tick}`);
  const [invoice, setInvoice] = useState(null);
  const [busy, setBusy] = useState(false);

  if (loading) return <Loading />;
  if (error) return <ErrorBox msg={error} />;

  const generate = async (ref) => {
    setBusy(true);
    try {
      setInvoice(await post("/api/finance/auto-invoice", { shipment_ref: ref }));
    } finally {
      setBusy(false);
    }
  };

  const inv = invoice?.invoice;

  return (
    <div>
      <PageHeader
        icon="🧾"
        title="Auto Invoicing Assistant"
        subtitle="Billing shouldn't wait for month-end. The assistant turns shipment milestones into a complete customer invoice — freight, pass-throughs, storage, accessorials, tax — in one click."
        roi={{ minutes: 50, usd: 120 }}
      />
      <HowItWorks>
        The assistant reads <b>milestone events</b> (departure, arrival, storage days, D&D), pulls the <b>won sell rate</b> for the lane,
        adds pass-through charges with the correct <b>tax logic per customer country</b> (17% for Pakistan-based customers), and emits a ready-to-send draft.
      </HowItWorks>

      <div className="grid cols-3">
        <StatCard label="Billable shipments waiting" value={billable.length} sub="milestones complete, not invoiced" tone="amber" />
        <StatCard label="Revenue waiting to be billed" value={fmtUsd(billable.reduce((a, s) => a + s.cargo_value_usd * 0.12, 0))} sub="est. billable value" tone="blue" />
        <StatCard label="Avg. days to invoice (manual)" value="6.5" sub="with the assistant: same day" tone="red" />
      </div>

      <Section title="Ready-to-bill shipments" right={<button className="btn ghost" onClick={() => setTick(tick + 1)}>Refresh</button>}>
        <Table
          keyField="ref"
          rows={billable}
          columns={[
            { key: "ref", label: "Shipment", render: (s) => <span className="mono strong">{s.ref}</span> },
            { key: "customer", label: "Customer" },
            { key: "lane", label: "Lane" },
            { key: "status", label: "Status", render: (s) => <Badge tone={s.status === "delivered" ? "green" : "amber"}>{s.status.replace("_", " ")}</Badge> },
            { key: "cargo_value_usd", label: "Cargo value", right: true, render: (s) => fmtUsd(s.cargo_value_usd) },
            { key: "act", label: "", render: (s) => <button className="btn" disabled={busy} onClick={() => generate(s.ref)}>{busy ? "Building…" : "Generate draft invoice"}</button> },
          ]}
        />
      </Section>

      {inv && (
        <Section title={`Draft invoice — ${inv.customer} (${inv.shipment})`} right={<Badge tone="green">{inv.status.replace(/_/g, " ")}</Badge>}>
          <Table
            keyField="description"
            rows={inv.lines}
            columns={[
              { key: "description", label: "Charge" },
              { key: "amount", label: "Amount", right: true, render: (r) => fmtUsd(r.amount) },
            ]}
          />
          <div style={{ maxWidth: 380, marginTop: 12 }}>
            <div className="kv"><span className="k">Subtotal</span><span className="v">{fmtUsd(inv.subtotal)}</span></div>
            <div className="kv"><span className="k">Sales tax ({inv.tax_pct}%)</span><span className="v">{fmtUsd(inv.tax)}</span></div>
            <div className="kv"><span className="k">Total due</span><span className="v" style={{ color: "var(--green)" }}>{fmtUsd(inv.total)}</span></div>
          </div>
        </Section>
      )}
      {invoice?.error && <ErrorBox msg={invoice.error} />}
    </div>
  );
}
