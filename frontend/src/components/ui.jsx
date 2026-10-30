import React from "react";
import { fmtUsd } from "../api.js";

export function PageHeader({ title, icon, subtitle, roi }) {
  return (
    <div className="page-head">
      <h1>
        {icon && <span>{icon}</span>}
        {title}
      </h1>
      {subtitle && <p className="subtitle">{subtitle}</p>}
      {roi && (
        <div className="roi-chips">
          <span className="chip">⏱ ~{roi.minutes} min saved per run</span>
          <span className="chip blue">💰 ~{fmtUsd(roi.usd)} saved per run</span>
        </div>
      )}
    </div>
  );
}

export function StatCard({ label, value, sub, tone = "" }) {
  return (
    <div className={`stat ${tone}`}>
      <div className="label">{label}</div>
      <div className="value">{value}</div>
      {sub && <div className="sub">{sub}</div>}
    </div>
  );
}

export function Section({ title, right, children }) {
  return (
    <div className="card">
      <div className="section-head">
        <h3 className="section-title">{title}</h3>
        {right}
      </div>
      {children}
    </div>
  );
}

export function Badge({ tone = "gray", children }) {
  return <span className={`badge ${tone}`}>{children}</span>;
}

export function HowItWorks({ children }) {
  return (
    <div className="how">
      <b>How the AI works — </b>
      {children}
    </div>
  );
}

export function Table({ columns, rows, keyField = "id" }) {
  if (!rows || rows.length === 0) return <div className="muted">No records.</div>;
  return (
    <div className="table-wrap">
      <table className="tbl">
        <thead>
          <tr>
            {columns.map((c) => (
              <th key={c.key} className={c.right ? "right" : ""}>{c.label}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((r, i) => (
            <tr key={r[keyField] != null ? r[keyField] : i}>
              {columns.map((c) => (
                <td key={c.key} className={c.right ? "right" : ""}>
                  {c.render ? c.render(r) : r[c.key]}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

export function Progress({ pct, tone = "" }) {
  const p = Math.max(0, Math.min(100, pct || 0));
  return (
    <div className={`progress ${tone}`}>
      <div style={{ width: `${p}%` }} />
    </div>
  );
}

export function Bars({ data, format = (v) => v, labelKey = "label", valueKey = "value" }) {
  const max = Math.max(...data.map((d) => d[valueKey]), 1);
  return (
    <div className="bars">
      {data.map((d, i) => (
        <div key={i} className={`bar ${i === data.length - 1 ? "hot" : ""}`}
             style={{ height: `${Math.max(6, (d[valueKey] / max) * 100)}%` }}>
          <span>{format(d[valueKey])}</span>
          <em>{d[labelKey]}</em>
        </div>
      ))}
    </div>
  );
}

export function Loading() {
  return <div className="center-page">Loading…</div>;
}

export function ErrorBox({ msg }) {
  return <div className="center-page">⚠ {msg}</div>;
}
