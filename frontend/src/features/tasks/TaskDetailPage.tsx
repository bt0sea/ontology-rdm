import { useQuery } from "@tanstack/react-query";
import { Link2, Unlink } from "lucide-react";
import { useState } from "react";
import { useParams } from "react-router-dom";

import { getTaskRisks } from "../../api/analytics";
import { getEntity } from "../../api/entities";
import { StatusBadge } from "../../components/data/StatusBadge";
import { ApiErrorNotice } from "../../components/feedback/ApiErrorNotice";
import { TaskRelationshipDialog } from "./TaskRelationshipDialog";

export function TaskDetailPage() {
  const { taskId = "" } = useParams();
  const [relationshipMode, setRelationshipMode] = useState<"create" | "delete" | null>(null);
  const task = useQuery({
    queryKey: ["tasks", taskId],
    queryFn: () => getEntity("tasks", taskId),
  });
  const risks = useQuery({
    queryKey: ["analytics", "task-risks"],
    queryFn: getTaskRisks,
  });
  if (task.error) {
    return <ApiErrorNotice error={task.error} action="读取任务" />;
  }
  const taskRisks = risks.data?.filter((risk) => risk.subjectId === taskId) ?? [];
  const taskClass = String(task.data?.ontologyClass ?? "DevelopmentTask");
  return (
    <div>
      <header className="page-header">
        <div>
          <span>{taskClass}</span>
          <h1>{task.data?.name ?? taskId}</h1>
        </div>
        <div className="page-commands">
          <button type="button" onClick={() => setRelationshipMode("create")}>
            <Link2 size={16} aria-hidden="true" />建立关系
          </button>
          <button type="button" onClick={() => setRelationshipMode("delete")}>
            <Unlink size={16} aria-hidden="true" />删除关系
          </button>
        </div>
      </header>
      <section className="detail-section">
        <h2>任务风险</h2>
        {taskRisks.length ? taskRisks.map((risk) => (
          <div className="risk-line" key={risk.ontologyId}>
            <code>{risk.derivedRuleId}</code>
            <span>{risk.subjectId}</span>
            <StatusBadge value={risk.inferenceSeverity ?? "High"} tone="risk" />
          </div>
        )) : <p>后台当前未返回该任务的风险评估。</p>}
      </section>
      <TaskRelationshipDialog
        taskId={taskId}
        taskClass={taskClass}
        mode={relationshipMode ?? "create"}
        open={relationshipMode !== null}
        onClose={() => setRelationshipMode(null)}
      />
    </div>
  );
}
