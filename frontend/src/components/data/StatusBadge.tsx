interface StatusBadgeProps {
  value: string;
  tone?: "default" | "success" | "warning" | "risk";
}

export function StatusBadge({ value, tone = "default" }: StatusBadgeProps) {
  return <span className={`status-badge status-${tone}`}>{value}</span>;
}
