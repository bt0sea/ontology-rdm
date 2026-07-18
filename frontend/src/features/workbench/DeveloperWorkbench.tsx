import { useQuery } from "@tanstack/react-query";

import {
  getPersonnelEfficiency,
  getPersonnelTrace,
  getPersonnelWorkload,
} from "../../api/analytics";
import { MetricPanel } from "../../components/data/MetricPanel";
import { EmptyState } from "../../components/feedback/EmptyState";
import { useRole } from "../../app/role-context";
import { QuickActions } from "./QuickActions";

export function DeveloperWorkbench() {
  const { role } = useRole();
  const personnelId = role.mode === "developer" ? role.personnelId : null;
  const workload = useQuery({
    queryKey: ["analytics", "workload", personnelId],
    queryFn: () => getPersonnelWorkload(personnelId ?? ""),
    enabled: Boolean(personnelId),
  });
  const efficiency = useQuery({
    queryKey: ["analytics", "efficiency", personnelId],
    queryFn: () => getPersonnelEfficiency(personnelId ?? ""),
    enabled: Boolean(personnelId),
  });
  const trace = useQuery({
    queryKey: ["analytics", "trace", personnelId],
    queryFn: () => getPersonnelTrace(personnelId ?? ""),
    enabled: Boolean(personnelId),
  });

  if (!personnelId) {
    return (
      <EmptyState
        title="请选择研发人员"
        description="在顶部选择已有 ResearchPersonnel 实例以进入个人工作台。"
      />
    );
  }

  return (
    <>
      <div className="developer-focus-grid">
        <section className="workbench-section personal-tasks">
          <header>
            <div>
              <span>PERSONAL TRACE</span>
              <h2>我的任务</h2>
            </div>
            <strong>{trace.data?.tasks.length ?? 0}</strong>
          </header>
          {trace.data?.tasks.length ? (
            <ul>
              {trace.data.tasks.slice(0, 6).map((task) => (
                <li key={task.ontologyId}>
                  <span>{task.name}</span>
                  <code>{String(task.taskStatus ?? task.ontologyId)}</code>
                </li>
              ))}
            </ul>
          ) : (
            <EmptyState
              title="没有关联任务"
              description="任务通过本体负责人关系关联后将在这里显示。"
            />
          )}
        </section>
        <section className="personal-metrics">
          <MetricPanel
            label="本周工时"
            value={workload.data?.loggedHours ?? "—"}
            detail="小时"
            tone={workload.data?.overloaded ? "risk" : "teal"}
          />
          <MetricPanel
            label="活动任务"
            value={workload.data?.activeTaskCount ?? "—"}
          />
          <MetricPanel
            label="交付任务"
            value={efficiency.data?.deliveredTasks ?? "—"}
          />
          <MetricPanel
            label="平均覆盖率"
            value={
              efficiency.data ? `${efficiency.data.averageCoverage}%` : "—"
            }
            tone="teal"
          />
        </section>
      </div>
      <QuickActions />
    </>
  );
}
