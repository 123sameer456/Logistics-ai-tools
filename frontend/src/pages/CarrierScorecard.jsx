import React, { useState } from "react";
import { useApi, post } from "../api.js";
import { PageHeader, Section, Table, Badge, StatCard, HowItWorks, Progress, Loading, ErrorBox } from "../components/ui.jsx";

export default function CarrierScorecard() {
  const { data, loading, error } = useApi("/api/strategy/carrier-scorecard");
  const [lanes, setLanes] = useState(null);
  const [rec, setRec] = useState(null);
  const [form, setForm] = useState({ lane_id: 2, priority: "cost" });
  const [busy, setBusy] = useState(false);

  const loadLanes = async () => {
    if (!lanes) setLanes(await fetch("/api/quoting/lanes").then((r) => r.json()));
  };
  React.useEffect(() => { loadLanes(); }, []);

  const recommend = async () => {
    setBusy(true);
    try {
      setRec(await post("/api/strategy/carrier-recommend", { lane_id: Number(form.lane_id), priority: form.priority }));
    } finally {
      setBusy(false);
    }
  };

  if (loading) return <Loading />;
  if (error) return <ErrorBox msg={error} />;

  return (
    <div>
      <PageHeader
        icon="🏆"
        title="Carrier Scorecard & Selector"
        subtitle="Stop picking carriers by habit or hallway conversations. Every carrier gets a live scorecard, and every booking gets an AI recommendation tuned to what matters on that shipment."
        roi={{ minutes: 40, usd: 350 }}
      />
      <HowItWorks>
        The scorecard blends <b>reliability (45%)</b>, <b>cost index (30%)</b> and <b>transit factor (25%)</b> into a composite grade.
        The selector re-weights the same dimensions toward your priority — cost, speed or reliability — and explains the choice in plain language.
      </HowItWorks>

      <div className="grid cols-3">
        <StatCard label="Carriers scored" value={data.length} tone="blue" />
        <StatCard label="Top performer" value={data[0]?.name?.split(" ")[0]} sub={`${data[0]?.composite}/100`} tone="green" />
        <StatCard label="Shipments analysed" value={data.reduce((a, c) => a + c.shipments_moved, 0)} />
      </div>

      <Section title="Carrier leaderboard">
        <Table
          keyField="id"
          rows={data}
          columns={[
            { key: "rank", label: "#", render: (c) => <span className="strong">{data.indexOf(c) + 1}</span> },
            { key: "name", label: "Carrier", render: (c) => <span className="strong">{c.name}</span> },
            { key: "mode", label: "Mode" },
            { key: "grade", label: "Grade", render: (c) => <Badge tone={c.grade === "A" ? "green" : c.grade === "B+" ? "blue" : "amber"}>{c.grade}</Badge> },
            { key: "reliability_score", label: "Reliability", render: (c) => <Progress pct={c.reliability_score} tone="green" /> },
            { key: "cost_score", label: "Cost", render: (c) => <Progress pct={c.cost_score} /> },
            { key: "speed_score", label: "Speed", render: (c) => <Progress pct={c.speed_score} tone="amber" /> },
            { key: "shipments_moved", label: "Shipments", right: true },
            { key: "insight", label: "AI insight" },
          ]}
        />
      </Section>

      <Section title="AI carrier selector">
        <div className="toolbar">
          <label className="field grow">
            Lane
            <select className="input" value={form.lane_id} onChange={(e) => setForm({ ...form, lane_id: e.target.value })}>
              {(lanes || []).map((l) => <option key={l.id} value={l.id}>{l.origin_code} → {l.dest_code} ({l.mode})</option>)}
            </select>
          </label>
          <label className="field">
            Priority
            <select className="input" value={form.priority} onChange={(e) => setForm({ ...form, priority: e.target.value })}>
              <option value="cost">Lowest cost</option>
              <option value="speed">Fastest transit</option>
              <option value="reliability">Highest reliability</option>
            </select>
          </label>
          <button className="btn" onClick={recommend} disabled={busy}>{busy ? "Selecting…" : "Get AI recommendation"}</button>
        </div>
        {rec && !rec.error && (
          <div className="grid cols-2" style={{ marginTop: 14, marginBottom: 0 }}>
            <div className="stat green">
              <div className="label">Recommended carrier</div>
              <div className="value">{rec.recommended.name}</div>
              <div className="sub">score {rec.recommended.score}/100 · grade {rec.recommended.grade} · expected transit {rec.expected_transit_days} days</div>
            </div>
            <div>
              <div className="how" style={{ margin: 0 }}>{rec.rationale}</div>
              <div className="kv"><span className="k">Runner-up</span><span className="v">{rec.runner_up.name} ({rec.runner_up.score}/100)</span></div>
            </div>
          </div>
        )}
        {rec?.error && <div className="muted" style={{ marginTop: 10 }}>⚠ {rec.error}</div>}
      </Section>
    </div>
  );
}
