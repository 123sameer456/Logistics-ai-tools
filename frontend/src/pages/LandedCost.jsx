import React, { useState } from "react";
import { post, fmtUsd, fmtNum } from "../api.js";
import { PageHeader, Section, Table, StatCard, HowItWorks } from "../components/ui.jsx";

export default function LandedCost() {
  const [form, setForm] = useState({ hs_code: "8518.30", cargo_value_usd: 150000, freight_usd: 2600, units: 720, insurance_pct: 0.4, currency: "PKR" });
  const [result, setResult] = useState(null);
  const [busy, setBusy] = useState(false);

  const calc = async (e) => {
    e.preventDefault();
    setBusy(true);
    try {
      setResult(await post("/api/documents/landed-cost", form));
    } finally {
      setBusy(false);
    }
  };

  return (
    <div>
      <PageHeader
        icon="🧮"
        title="Landed Cost Calculator"
        subtitle="The true cost of goods at your warehouse door: product + freight + duty + insurance + fees, in any currency, per unit. Quote import deals with confidence."
        roi={{ minutes: 18, usd: 25 }}
      />
      <HowItWorks>
        Paste an <b>HS code</b> (or leave blank for a default 5%) and the calculator pulls the <b>duty rate</b>, adds freight, insurance, clearing and handling,
        and converts everything with <b>seeded FX rates</b> (USD / PKR / EUR / AED) — the multi-currency reality of Gulf and Pakistan trade lanes.
      </HowItWorks>

      <Section title="Cost inputs">
        <form className="toolbar" onSubmit={calc}>
          <label className="field">
            HS code
            <input className="input" value={form.hs_code} onChange={(e) => setForm({ ...form, hs_code: e.target.value })} style={{ width: 110 }} />
          </label>
          <label className="field">
            Product value (USD)
            <input className="input" type="number" value={form.cargo_value_usd} onChange={(e) => setForm({ ...form, cargo_value_usd: +e.target.value })} style={{ width: 130 }} />
          </label>
          <label className="field">
            Freight (USD)
            <input className="input" type="number" value={form.freight_usd} onChange={(e) => setForm({ ...form, freight_usd: +e.target.value })} style={{ width: 110 }} />
          </label>
          <label className="field">
            Units
            <input className="input" type="number" value={form.units} onChange={(e) => setForm({ ...form, units: +e.target.value })} style={{ width: 90 }} />
          </label>
          <label className="field">
            Display currency
            <select className="input" value={form.currency} onChange={(e) => setForm({ ...form, currency: e.target.value })}>
              {["USD", "PKR", "EUR", "AED"].map((c) => <option key={c}>{c}</option>)}
            </select>
          </label>
          <button className="btn" disabled={busy}>{busy ? "Calculating…" : "Calculate landed cost"}</button>
        </form>
      </Section>

      {result && !result.error && (
        <div className="grid cols-2">
          <Section title={`Landed cost build-up (${result.display_currency})`}>
            <Table
              keyField="label"
              rows={result.breakdown_usd}
              columns={[
                { key: "label", label: "Component" },
                { key: "amount", label: "USD", right: true, render: (r) => fmtUsd(r.amount) },
                { key: "conv", label: result.display_currency, right: true, render: (r) => fmtNum(r.amount / result.fx_rate, 0) },
              ]}
            />
            <div className="kv" style={{ marginTop: 10 }}><span className="k">FX rate used</span><span className="v">1 USD = {result.fx_rate} {result.display_currency}</span></div>
          </Section>
          <div>
            <div className="grid cols-2">
              <StatCard label="Total landed cost" value={fmtUsd(result.total_usd)} sub={`${fmtNum(result.total_converted, 0)} ${result.display_currency}`} tone="blue" />
              <StatCard label="Per-unit landed cost" value={fmtUsd(result.per_unit_usd)} sub={`${fmtNum(result.per_unit_converted, 2)} ${result.display_currency} / unit`} tone="green" />
            </div>
            <Section title="Why this wins deals">
              <div className="muted">
                Import teams used to build this in spreadsheets, currency by currency, and still got it wrong on duty.
                The AI version re-uses the <b>HS classification from the previous tool</b> — classification, duty and landed cost become one continuous flow,
                and the quote goes out the same day.
              </div>
            </Section>
          </div>
        </div>
      )}
      {result?.error && <div className="card">⚠ {result.error}</div>}
    </div>
  );
}
