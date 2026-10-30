import React from "react";
import { useApi, fmtUsd } from "../api.js";
import { PageHeader, Section, Table, Badge, StatCard, HowItWorks, Bars, Loading, ErrorBox } from "../components/ui.jsx";

const TONE = { underpriced: "red", competitive: "green", overpriced: "amber", "no data": "gray" };

export default function RateBenchmark() {
  const { data, loading, error } = useApi("/api/quoting/benchmark");
  if (loading) return <Loading />;
  if (error) return <ErrorBox msg={error} />;

  const over = data.filter((d) => d.verdict === "overpriced").length;
  const under = data.filter((d) => d.verdict === "underpriced").length;
  const deltas = data.filter((d) => d.delta_pct != null).map((d) => d.delta_pct);
  const avgDelta = deltas.length ? deltas.reduce((a, b) => a + b, 0) / deltas.length : 0;

  return (
    <div>
      <PageHeader
        icon="📊"
        title="Freight Rate Benchmark"
        subtitle="Every lane, priced against the live market index. Instantly see where you are leaving margin on the table — or pricing yourself out of deals."
        roi={{ minutes: 30, usd: 200 }}
      />
      <HowItWorks>
        Compares your <b>realized sell rates</b> (won + open quotes) against a 6-month <b>market index per lane</b>.
        Verdicts: more than 5% below market = <b>underpriced</b> (margin leak), within ±5% = <b>competitive</b>, above = <b>overpriced</b>.
      </HowItWorks>

      <div className="grid cols-3">
        <StatCard label="Lanes underpriced" value={under} sub="margin leakage — act now" tone="red" />
        <StatCard label="Lanes competitive" value={data.length - over - under} sub="healthy margin position" tone="green" />
        <StatCard label="Avg position vs market" value={`${(avgDelta * 100).toFixed(1)}%`} sub="across all lanes" tone={avgDelta < -0.02 ? "red" : "blue"} />
      </div>

      {data.map((row) => (
        <Section
          key={row.lane}
          title={row.lane}
          right={
            <Badge tone={TONE[row.verdict]}>{row.verdict}{row.delta_pct != null ? ` (${(row.delta_pct * 100).toFixed(1)}%)` : ""}</Badge>
          }
        >
          <div className="grid cols-2" style={{ marginBottom: 0 }}>
            <div>
              <div className="kv"><span className="k">Our average sell rate</span><span className="v">{fmtUsd(row.our_avg)}</span></div>
              <div className="kv"><span className="k">Market rate now</span><span className="v">{fmtUsd(row.market_now)}</span></div>
              <div className="kv">
                <span className="k">Gap per shipment</span>
                <span className="v" style={{ color: row.delta_pct > 0 ? "var(--green)" : "var(--red)" }}>
                  {row.our_avg != null ? fmtUsd(row.our_avg - row.market_now) : "—"}
                </span>
              </div>
            </div>
            {row.history?.length > 0 && (
              <Bars
                data={row.history.map((h) => ({ label: (h.month || "").slice(2), value: h.market_rate_usd }))}
                format={(v) => "$" + Math.round(v).toLocaleString()}
              />
            )}
          </div>
        </Section>
      ))}
      <Table
        keyField="lane"
        rows={data}
        columns={[
          { key: "lane", label: "Lane", render: (r) => <span className="strong">{r.lane}</span> },
          { key: "mode", label: "Mode" },
          { key: "our_avg", label: "Our avg", right: true, render: (r) => fmtUsd(r.our_avg) },
          { key: "market_now", label: "Market now", right: true, render: (r) => fmtUsd(r.market_now) },
          { key: "verdict", label: "Verdict", right: true, render: (r) => <Badge tone={TONE[r.verdict]}>{r.verdict}</Badge> },
        ]}
      />
    </div>
  );
}
