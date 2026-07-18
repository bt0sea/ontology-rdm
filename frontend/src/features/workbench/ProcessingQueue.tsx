import { Link } from "react-router-dom";

import type { InferredAssessment } from "../../api/analytics";
import { StatusBadge } from "../../components/data/StatusBadge";
import { EmptyState } from "../../components/feedback/EmptyState";
import { Skeleton } from "../../components/feedback/Skeleton";

interface ProcessingQueueProps {
  risks?: InferredAssessment[];
  warnings?: InferredAssessment[];
  loading: boolean;
}

export function ProcessingQueue({
  risks = [],
  warnings = [],
  loading,
}: ProcessingQueueProps) {
  const items = [...risks, ...warnings].slice(0, 6);
  return (
    <section className="workbench-section processing-queue">
      <header>
        <div>
          <span>INFERENCE QUEUE</span>
          <h2>需要处理</h2>
        </div>
        <strong>{items.length}</strong>
      </header>
      {loading ? <Skeleton lines={4} /> : null}
      {!loading && items.length === 0 ? (
        <EmptyState
          title="当前没有预警"
          description="执行本体推理后，风险与负荷预警将在此出现。"
        />
      ) : null}
      {!loading && items.length > 0 ? (
        <ul>
          {items.map((item) => (
            <li key={item.ontologyId}>
              <div>
                <code>{item.derivedRuleId ?? "INFERENCE"}</code>
                <strong>{item.subjectId ?? item.name}</strong>
              </div>
              <StatusBadge
                value={item.inferenceSeverity ?? "Active"}
                tone="risk"
              />
            </li>
          ))}
        </ul>
      ) : null}
      <Link to="/inference">进入推理中心</Link>
    </section>
  );
}
