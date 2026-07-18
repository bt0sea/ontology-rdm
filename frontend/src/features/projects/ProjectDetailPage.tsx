import { useQuery } from "@tanstack/react-query";
import { useParams } from "react-router-dom";

import { getProjectProgress } from "../../api/analytics";
import { getEntity } from "../../api/entities";
import { MetricPanel } from "../../components/data/MetricPanel";
import { ApiErrorNotice } from "../../components/feedback/ApiErrorNotice";

export function ProjectDetailPage() {
  const { projectId = "" } = useParams();
  const project = useQuery({
    queryKey: ["projects", projectId],
    queryFn: () => getEntity("projects", projectId),
  });
  const progress = useQuery({
    queryKey: ["analytics", "project-progress", projectId],
    queryFn: () => getProjectProgress(projectId),
  });
  if (project.error) {
    return <ApiErrorNotice error={project.error} action="读取项目" />;
  }
  return (
    <div>
      <header className="page-header">
        <div>
          <span>Project</span>
          <h1>{project.data?.name ?? projectId}</h1>
        </div>
        <code>{projectId}</code>
      </header>
      <div className="detail-metrics">
        <MetricPanel label="关联任务" value={progress.data?.taskCount ?? "—"} />
        <MetricPanel label="完成任务" value={progress.data?.completedTaskCount ?? "—"} tone="teal" />
        <MetricPanel label="项目完成率" value={progress.data ? `${progress.data.completionPercentage}%` : "—"} />
      </div>
    </div>
  );
}
