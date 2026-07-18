import { useQueries, useQuery } from "@tanstack/react-query";

import {
  getProjectProgress,
  getTaskRisks,
  getWarnings,
} from "../../api/analytics";
import { listEntities } from "../../api/entities";
import { MetricPanel } from "../../components/data/MetricPanel";
import { FocusPanel } from "./FocusPanel";
import { ProcessingQueue } from "./ProcessingQueue";
import { QuickActions } from "./QuickActions";

export function ManagerWorkbench() {
  const projects = useQuery({
    queryKey: ["projects", 0, 8],
    queryFn: () => listEntities("projects", 0, 8),
  });
  const personnel = useQuery({
    queryKey: ["personnel", 0, 1],
    queryFn: () => listEntities("personnel", 0, 1),
  });
  const risks = useQuery({
    queryKey: ["analytics", "task-risks"],
    queryFn: getTaskRisks,
  });
  const warnings = useQuery({
    queryKey: ["inference", "warnings"],
    queryFn: getWarnings,
  });
  const progressQueries = useQueries({
    queries: (projects.data?.items ?? []).map((project) => ({
      queryKey: ["analytics", "project-progress", project.ontologyId],
      queryFn: () => getProjectProgress(project.ontologyId),
    })),
  });
  const progress = new Map(
    progressQueries
      .map((query) => query.data)
      .filter((item) => item !== undefined)
      .map((item) => [item.projectId, item]),
  );

  return (
    <>
      <div className="workbench-primary-grid">
        <ProcessingQueue
          risks={risks.data}
          warnings={warnings.data}
          loading={risks.isLoading || warnings.isLoading}
        />
        <FocusPanel projects={projects.data?.items ?? []} progress={progress} />
      </div>
      <QuickActions />
      <section className="metric-band">
        <header>
          <span>BACKEND AGGREGATES</span>
          <h2>团队负荷与交付</h2>
        </header>
        <div>
          <MetricPanel label="研发人员" value={personnel.data?.total ?? "—"} />
          <MetricPanel
            label="活动项目"
            value={projects.data?.total ?? "—"}
            tone="teal"
          />
          <MetricPanel
            label="任务风险"
            value={risks.data?.length ?? "—"}
            tone="risk"
          />
          <MetricPanel
            label="负荷预警"
            value={warnings.data?.length ?? "—"}
            tone="risk"
          />
        </div>
      </section>
    </>
  );
}
