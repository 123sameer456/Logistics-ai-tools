import React, { useMemo, useState } from "react";
import { useApi, post, fmtUsd } from "../api.js";
import { PageHeader, Section, Table, Badge, HowItWorks, Progress, Loading, ErrorBox } from "../components/ui.jsx";

export default function InstantQuoter() {
  const { data: lanes, loading, error } = useApi("/api/quoting/lanes");
  const [form, setForm] = useState({ lane_id: 1, container_type: "40FT", cargo_value_usd: 120000, weight_kg: 12000, margin_pct: 12 });
  const [result, setResult] = useState(null);
  const [busy, setBusy] = useState(false);

  const selected = useMemo(() => (lanes || []).find((l) => l.id === Number(form.lane_id)), [lanes, form.lane_id]);
  const isAir = selected?.rate_unit === "per kg";

  const submit = async (e) => {
    e.preventDefault();
    setBusy(true);
    try {
      setResult(await post("/api/quoting/instant-quote", { ...form, lane_id: Number(form.lane_id) }));
    } finally {
      setBusy(false);
    }
  };

  if (loading) return <Loading />;
  if (error) return <ErrorBox msg={error} />;

  return (
    <div>
      <PageHeader
        icon="⚡"
        title="AI Instant Quoter"
        subtitle="Turn a lane + cargo description into a complete, margin-checked quotation in seconds instead of an hour of rate-hunting across carrier PDFs and Excel sheets."
        roi={{ minutes: 45, usd: 30 }}
      />
      <HowItWorks>
        The model anchors on the <b>latest market index rate</b> for the lane, adds your surcharge profile (fuel, THC, docs, insurance, drayage),
        applies your target margin, and scores the final price against the market with a <b>win-probability model</b> trained on historical quote outcomes.
      </HowItWorks>

      <Section title="Build a quote">
        <form className="toolbar" onSubmit={submit}>
          <label className="field grow">
            Lane
            <select className="input" value={form.lane_id} onChange={(e) => setForm({ ...form, lane_id: e.target.value })}>
              {(lanes || []).map((l) => (
                <option key={l.id} value={l.id}>
                  {l.origin_code} → {l.dest_code} ({l.mode})
                </option>
              ))}
            </select>
          </label>
          <label className="field">
            Equipment
            <select className="input" value={form.container_type} onChange={(e) => setForm({ ...form, container_type: e.target.value })} disabled={isAir}>
              {["40FT", "20FT", "40FT HC", "LCL"].map((t) => <option key={t}>{t}</option>)}
            </select>
          </label>
          <label className="field">
            Cargo value (USD)
            <input className="input" type="number" value={form.cargo_value_usd} onChange={(e) => setForm({ ...form, cargo_value_usd: +e.target.value })} />
          </label>
          <label className="field">
            Weight (kg)
            <input className="input" type="number" value={form.weight_kg} onChange={(e) => setForm({ ...form, weight_kg: +e.target.value })} />
          </label>
          <label className="field">
            Target margin %
            <input className="input" type="number" value={form.margin_pct} onChange={(e) => setForm({ ...form, margin_pct: +e.target.value })} style={{ width: 110 }} />
          </label>
          <button className="btn" disabled={busy}>{busy ? "Pricing…" : "Get AI quote"}</button>
        </form>
      </Section>

      {result && !result.error && (
        <div className="grid cols-2">
          <Section title={`Quote — ${result.lane}`}>
            <div className="grid cols-2" style={{ marginBottom: 10 }}>
              <div className="stat blue">
                <div className="label">Your sell price</div>
                <div className="value">{fmtUsd(result.our_price)}</div>
                <div className="sub">{result.mode} · {result.transit_days} days transit · {result.container_type}</div>
              </div>
              <div className="stat">
                <div className="label">Win probability</div>
                <div className="value">{Math.round(result.win_probability * 100)}%</div>
                <Progress pct={result.win_probability * 100} tone={result.win_probability > 0.6 ? "green" : result.win_probability > 0.35 ? "amber" : "red"} />
                <div className="sub" style={{ marginTop: 6 }}>{result.verdict}</div>
              </div>
            </div>
            <div className="kv"><span className="k">Market index (freight line)</span><span className="v">{fmtUsd(result.freight_line)} vs {fmtUsd(result.market_rate)}</span></div>
            <div className="kv"><span className="k">Your cost</span><span className="v">{fmtUsd(result.cost)}</span></div>
            <div className="kv"><span className="k">Manual quoting time avoided</span><span className="v">~45 minutes</span></div>
          </Section>
          <Section title="Rate breakdown">
            <Table
              keyField="label"
              rows={result.breakdown}
              columns={[
                { key: "label", label: "Charge" },
                { key: "amount", label: "Amount", right: true, render: (r) => fmtUsd(r.amount) },
              ]}
            />
          </Section>
        </div>
      )}
      {result?.error && <ErrorBox msg={result.error} />}
    </div>
  );
}
