import { BrainCircuit, Clock3, ListPlus, Upload } from "lucide-react";
import { Link } from "react-router-dom";

const actions = [
  { label: "新建任务", to: "/tasks?create=1", icon: ListPlus },
  { label: "填报工时", to: "/work-logs/new", icon: Clock3 },
  { label: "上传产出", to: "/artifacts?upload=1", icon: Upload },
  { label: "执行推理", to: "/inference", icon: BrainCircuit },
];

export function QuickActions() {
  return (
    <nav className="quick-actions" aria-label="快捷操作">
      {actions.map(({ label, to, icon: Icon }) => (
        <Link key={label} to={to}>
          <Icon size={18} aria-hidden="true" />
          <span>{label}</span>
        </Link>
      ))}
    </nav>
  );
}
