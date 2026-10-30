import React, { useState } from "react";
import { useApi } from "../api.js";
import { PageHeader, Section, Table, Badge, StatCard, HowItWorks, Bars, Loading, ErrorBox } from "../components/ui.jsx";

const TONE = { high: "green", medium: "amber", low: "red" };

export default function DemandForecast() {
  const [tick, setTick] = useState(0);
  const { data, loading, error } = useApi(`/api/strategy/demand-forecast?t=${tick}`);
  if (loading) return <Loading />;
  if (error) return <ErrorBox msg={error} />;
  const { summary, lanes, months } = data;

  return (
    <div>
      <PageHeader
        icon="📈"
        title="Demand Forecaster"
        subtitle="Next quarter's volume per lane, projected from your own shipment history — commit capacity and lock rates before the market moves against you."
        roi={{ minutes: 45, usd: 220 }}
      />
      <HowItWorks>
        A time-series model computes each lane's <b>trend</b> and learns its <b>seasonality from last year's Q4</b>, then projects three
        months forward with a confidence band. Lanes with surging forecasts get capacity alerts; softening lanes become renegotiation candidates.
      </HowItWorks>

      <div className="grid cols-4">
        <StatCard label="Lanes forecast" value={summary.lanes} tone="blue" />
        <StatCard label="Next-3-month volume" value={`${Math.round(summary.total_forecast_teu)} TEU`} tone="green" />
        <StatCard label="Hottest lane" value={summary.hottest_lane} sub={`+${summary.hottest_growth}%`} tone="green" />
        <StatCard label="Softest lane" value={summary.weakest_lane} sub={`${summary.weakest_growth}%`} tone="red" />
      </div>

      <Section title={`Forecast TEU by lane (${months.join(" · ")})`} right={<button className="btn ghost" onClick={() => setTick(tick + 1)}>Re-run forecast</button>}>
        <Bars
          data={lanes.slice(0, 8).map((l) => ({ label: l.lane, value: l.forecast_total }))}
          format={(v) => `${Math.round(v)}`}
        />
        <div style={{ height: 22 }} />
      </Section>

      <Section title="Capacity planning actions">
        <Table
          keyField="lane"
          rows={lanes}
          columns={[
            { key: "lane", label: "Lane", render: (l) => <span className="strong">{l.lane}</span> },
            { key: "mode", label: "Mode" },
            { key: "m0", label: months[0], right: true, render: (l) => l.forecast[months[0]] },
            { key: "m1", label: months[1], right: true, render: (l) => l.forecast[months[1]] },
            { key: "m2", label: months[2], right: true, render: (l) => l.forecast[months[2]] },
            {
              key: "growth_pct", label: "Growth", right: true,
              render: (l) => <Badge tone={l.growth_pct > 12 ? "green" : l.growth_pct < -8 ? "red" : "gray"}>{l.growth_pct > 0 ? "+" : ""}{l.growth_pct}%</Badge>,
            },
            { key: "confidence", label: "Confidence", render: (l) => <Badge tone={TONE[l.confidence]}>{l.confidence}</Badge> },
            { key: "recommended_action", label: "Capacity action" },
          ]}
        />
      </Section>
    </div>
  );
}
