import { useQuery } from "@tanstack/react-query";
import { useParams } from "react-router-dom";

import {
  getPersonnelEfficiency,
  getPersonnelTrace,
  getPersonnelWorkload,
} from "../../api/analytics";
import { getEntity } from "../../api/entities";
import { MetricPanel } from "../../components/data/MetricPanel";
import { ApiErrorNotice } from "../../components/feedback/ApiErrorNotice";
import { SemanticPath } from "../../components/ontology/SemanticPath";

export function PersonnelDetailPage() {
  const { personnelId = "" } = useParams();
  const person = useQuery({
    queryKey: ["personnel", personnelId],
    queryFn: () => getEntity("personnel", personnelId),
  });
  const workload = useQuery({
    queryKey: ["analytics", "workload", personnelId],
    queryFn: () => getPersonnelWorkload(personnelId),
  });
  const efficiency = useQuery({
    queryKey: ["analytics", "efficiency", personnelId],
    queryFn: () => getPersonnelEfficiency(personnelId),
  });
  const trace = useQuery({
    queryKey: ["analytics", "trace", personnelId],
    queryFn: () => getPersonnelTrace(personnelId),
  });
  if (person.error) {
    return <ApiErrorNotice error={person.error} action="读取人员" />;
  }
  return (
    <div>
      <header className="page-header">
        <div>
          <span>ResearchPersonnel</span>
          <h1>{person.data?.name ?? personnelId}</h1>
        </div>
        <code>{personnelId}</code>
      </header>
      <div className="detail-metrics">
        <MetricPanel label="窗口工时" value={workload.data?.loggedHours ?? "—"} />
        <MetricPanel label="活动任务" value={workload.data?.activeTaskCount ?? "—"} />
        <MetricPanel label="代码行" value={efficiency.data?.codeLines ?? "—"} tone="teal" />
        <MetricPanel label="按时率" value={efficiency.data ? `${efficiency.data.onTimeRate}%` : "—"} />
      </div>
      <section className="detail-section">
        <h2>研发工作追溯</h2>
        <SemanticPath
          nodes={[
            { ontologyId: personnelId, ontologyClass: "ResearchPersonnel", label: person.data?.name ?? personnelId },
            ...(trace.data?.tasks.slice(0, 3).map((task) => ({
              ontologyId: task.ontologyId,
              ontologyClass: String(task.ontologyClass ?? "DevelopmentTask"),
              label: task.name,
            })) ?? []),
          ]}
          relationships={[]}
        />
      </section>
    </div>
  );
}
