import React, { useState } from "react";
import { api, post, fmtUsd } from "../api.js";
import { PageHeader, Section, Table, Badge, HowItWorks, Loading } from "../components/ui.jsx";

const confBadge = (f) =>
  f.needs_review ? <Badge tone="red">{Math.round(f.confidence * 100)}% — review</Badge>
    : f.confidence >= 0.9 ? <Badge tone="green">{Math.round(f.confidence * 100)}%</Badge>
    : <Badge tone="amber">{Math.round(f.confidence * 100)}%</Badge>;

export default function DocExtractor() {
  const [docType, setDocType] = useState("bill_of_lading");
  const [samples, setSamples] = useState(null);
  const [result, setResult] = useState(null);
  const [busy, setBusy] = useState(false);

  const loadSamples = async (type) => {
    setDocType(type);
    setResult(null);
    setSamples(await api("/api/documents/samples"));
  };

  const extract = async (docId) => {
    setBusy(true);
    try {
      setResult(await post("/api/documents/extract", { doc_type: docType, doc_id: docId || null }));
    } finally {
      setBusy(false);
    }
  };

  return (
    <div>
      <PageHeader
        icon="📄"
        title="AI Document Extractor"
        subtitle="Pick a Bill of Lading, commercial invoice or packing list and watch Document AI turn it into structured, validated data — no retyping, no transcription errors, ready to create the shipment."
        roi={{ minutes: 25, usd: 35 }}
      />
      <HowItWorks>
        The extraction model reads the document and returns every field with a <b>confidence score</b>; anything below 75% is flagged for human review.
        An ISO 6346 container check and plausibility validations run automatically, and a <b>draft shipment</b> is generated for one-click creation.
      </HowItWorks>

      <Section title="1. Choose a document type">
        <div className="toolbar">
          <label className="field">
            Document type
            <select className="input" value={docType} onChange={(e) => loadSamples(e.target.value)}>
              <option value="bill_of_lading">Bill of Lading</option>
              <option value="commercial_invoice">Commercial Invoice</option>
              <option value="packing_list">Packing List</option>
            </select>
          </label>
          <button className="btn ghost" onClick={() => loadSamples(docType)}>Load sample documents</button>
        </div>
        {samples && (
          <div style={{ marginTop: 12 }}>
            <Table
              keyField="id"
              rows={samples}
              columns={[
                { key: "doc_ref", label: "Document", render: (d) => <span className="mono">{d.doc_ref}</span> },
                { key: "shipment_ref", label: "Shipment", render: (d) => <span className="mono">{d.shipment_ref}</span> },
                { key: "customer_name", label: "Customer" },
                { key: "act", label: "", render: (d) => <button className="btn" disabled={busy} onClick={() => extract(d.id)}>{busy ? "Extracting…" : "Extract with AI"}</button> },
              ]}
            />
          </div>
        )}
      </Section>

      {busy && <Loading />}
      {result && !busy && (
        <div className="grid cols-2">
          <Section title={`Extracted fields — ${result.doc.ref}`} right={result.needs_human_review > 0 ? <Badge tone="amber">{result.needs_human_review} field(s) need review</Badge> : <Badge tone="green">High confidence</Badge>}>
            <Table
              keyField="label"
              rows={Object.entries(result.fields).map(([label, f]) => ({ label, ...f, value: String(f.value) }))}
              columns={[
                { key: "label", label: "Field" },
                { key: "value", label: "Extracted value", render: (r) => <span className="strong">{r.value}</span> },
                { key: "conf", label: "Confidence", render: (r) => confBadge(r) },
              ]}
            />
          </Section>
          <div>
            <Section title="Auto validations">
              <Table
                keyField="check"
                rows={result.validations}
                columns={[
                  { key: "check", label: "Check" },
                  { key: "ok", label: "Result", render: (v) => (v.ok ? <Badge tone="green">Pass</Badge> : <Badge tone="red">Fix</Badge>) },
                  { key: "detail", label: "Detail" },
                ]}
              />
            </Section>
            <Section title="Draft shipment — ready to create" right={<Badge tone="green">{result.draft_shipment.status.replace(/_/g, " ")}</Badge>}>
              {["customer", "consignee", "pol", "pod", "container", "weight_kg", "pieces", "incoterm"].map((k) => (
                <div className="kv" key={k}>
                  <span className="k">{k.replace(/_/g, " ")}</span>
                  <span className="v">{String(result.draft_shipment[k])}</span>
                </div>
              ))}
              <div className="kv"><span className="k">declared value</span><span className="v">{fmtUsd(result.draft_shipment.declared_value_usd)}</span></div>
            </Section>
          </div>
        </div>
      )}
      {!result && !busy && <div className="card muted">Load the sample documents, then extract one to see the AI in action.</div>}
    </div>
  );
}
