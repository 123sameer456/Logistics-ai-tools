import React, { useState } from "react";
import { post } from "../api.js";
import { PageHeader, Section, Table, Badge, HowItWorks, Progress } from "../components/ui.jsx";

const EXAMPLES = [
  "Wireless noise-cancelling headphones",
  "Frozen shrimp, raw, IQF",
  "Cotton men's denim jeans",
  "Pharmaceutical tablets, paracetamol 500mg",
  "Centrifugal water pumps for irrigation",
];

export default function HSClassifier() {
  const [text, setText] = useState(EXAMPLES[0]);
  const [result, setResult] = useState(null);
  const [busy, setBusy] = useState(false);

  const classify = async (desc) => {
    setBusy(true);
    try {
      setResult(await post("/api/documents/hs-classify", { description: desc }));
    } finally {
      setBusy(false);
    }
  };

  return (
    <div>
      <PageHeader
        icon="🏷️"
        title="HS Code Classifier"
        subtitle="Type what the product is and get ranked HS codes with duty rates in seconds. Fewer misclassifications, fewer customs penalties, faster declarations."
        roi={{ minutes: 15, usd: 12 }}
      />
      <HowItWorks>
        The classifier matches your product text against an <b>HS knowledge base</b> (24 codes seeded for this demo) and returns ranked candidates with
        confidence. Top pick is flagged <b>needs review</b> when confidence is below 75% — the human stays in control.
      </HowItWorks>

      <Section title="Classify a product">
        <div className="toolbar">
          <label className="field grow">
            Product description
            <input className="input" value={text} onChange={(e) => setText(e.target.value)} />
          </label>
          <button className="btn" disabled={busy || !text} onClick={() => classify(text)}>{busy ? "Classifying…" : "Classify"}</button>
        </div>
        <div className="roi-chips" style={{ marginTop: 12 }}>
          {EXAMPLES.map((e) => <button key={e} className="btn ghost" style={{ padding: "4px 12px", fontSize: 12.5 }} onClick={() => { setText(e); classify(e); }}>{e}</button>)}
        </div>
      </Section>

      {result && (
        <Section title={`Candidates for “${result.query}”`}>
          {result.candidates.length === 0 ? (
            <div className="muted">{result.message}</div>
          ) : (
            <Table
              keyField="code"
              rows={result.candidates}
              columns={[
                { key: "code", label: "HS code", render: (c) => <span className="mono strong">{c.code}</span> },
                { key: "title", label: "Description" },
                { key: "duty_pct", label: "Duty", right: true, render: (c) => `${c.duty_pct}%` },
                {
                  key: "confidence", label: "Confidence",
                  render: (c) => (
                    <div style={{ minWidth: 160 }}>
                      <Progress pct={c.confidence * 100} tone={c.confidence >= 0.85 ? "green" : c.confidence >= 0.75 ? "amber" : "red"} />
                      <span className="muted" style={{ fontSize: 12 }}>{Math.round(c.confidence * 100)}%{c.needs_review ? " · needs review" : ""}</span>
                    </div>
                  ),
                },
                { key: "verdict", label: "", render: (c) => (c.code === result.candidates[0].code ? <Badge tone="green">Top pick</Badge> : <Badge tone="gray">alternate</Badge>) },
              ]}
            />
          )}
        </Section>
      )}
    </div>
  );
}
