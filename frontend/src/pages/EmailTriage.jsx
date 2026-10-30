import React, { useState } from "react";
import { useApi } from "../api.js";
import { PageHeader, Section, Badge, StatCard, HowItWorks, Loading, ErrorBox } from "../components/ui.jsx";

const URGENCY_TONE = { high: "red", medium: "amber", low: "blue" };
const INTENT_TONE = {
  booking_request: "green", quote_request: "blue", document_issue: "amber",
  complaint: "red", customs_query: "amber", tracking_update: "gray",
};

export default function EmailTriage() {
  const [tick, setTick] = useState(0);
  const { data, loading, error } = useApi(`/api/operations/email-triage?t=${tick}`);
  if (loading) return <Loading />;
  if (error) return <ErrorBox msg={error} />;
  const { summary, emails } = data;

  return (
    <div>
      <PageHeader
        icon="📧"
        title="AI Email Triage"
        subtitle="An ops desk receives hundreds of emails a day. The AI reads them all, works out what each one wants, links it to the right shipment or quote, and drafts the reply."
        roi={{ minutes: 60, usd: 45 }}
      />
      <HowItWorks>
        A language model classifies each email into <b>intent</b> (booking, quote, tracking, documents, customs, complaint) and <b>urgency</b>,
        extracts <b>shipment/quote references</b> from the text, and prescribes the next action with a ready-to-send draft reply.
      </HowItWorks>

      <div className="grid cols-4">
        <StatCard label="Urgent" value={summary.high} tone="red" />
        <StatCard label="Medium" value={summary.medium} tone="amber" />
        <StatCard label="Routine" value={summary.low} tone="blue" />
        <StatCard label="Inbox processed" value={emails.length} sub="in under 2 minutes" tone="green" />
      </div>

      <Section title="Triage queue" right={<button className="btn ghost" onClick={() => setTick(tick + 1)}>Re-run AI triage</button>}>
        {emails.map((e) => (
          <div key={e.id} className="card" style={{ margin: "0 0 12px", padding: "14px 18px" }}>
            <div style={{ display: "flex", gap: 8, flexWrap: "wrap", alignItems: "center", marginBottom: 6 }}>
              <Badge tone={URGENCY_TONE[e.urgency]}>{e.urgency} urgency</Badge>
              <Badge tone={INTENT_TONE[e.intent]}>{e.intent.replace(/_/g, " ")}</Badge>
              {e.linked_refs.map((r) => <Badge key={r} tone="gray">🔗 {r}</Badge>)}
              <span className="muted" style={{ marginLeft: "auto", fontSize: 12 }}>{e.sender_name} · {e.received}</span>
            </div>
            <div className="strong">{e.subject}</div>
            <div className="muted" style={{ margin: "4px 0 10px" }}>{e.body}</div>
            <div className="how" style={{ margin: 0 }}>
              <b>AI draft reply — </b>{e.suggested_reply}
            </div>
            <div style={{ marginTop: 10, display: "flex", gap: 8 }}>
              <button className="btn">{e.suggested_action}</button>
              <button className="btn ghost">Open linked shipment</button>
            </div>
          </div>
        ))}
      </Section>
    </div>
  );
}
