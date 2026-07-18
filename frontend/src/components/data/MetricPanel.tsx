import type { ReactNode } from "react";

interface MetricPanelProps {
  label: string;
  value: ReactNode;
  detail?: ReactNode;
  chart?: ReactNode;
  tone?: "default" | "teal" | "risk";
}

export function MetricPanel({
  label,
  value,
  detail,
  chart,
  tone = "default",
}: MetricPanelProps) {
  return (
    <section className={`metric-panel metric-${tone}`}>
      <span>{label}</span>
      <strong>{value}</strong>
      {detail ? <small>{detail}</small> : null}
      {chart ? <div className="metric-chart">{chart}</div> : null}
    </section>
  );
}
