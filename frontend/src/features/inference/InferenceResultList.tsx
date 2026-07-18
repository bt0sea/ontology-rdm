import type { InferenceResult } from "../../api/types";
import { StatusBadge } from "../../components/data/StatusBadge";

export function InferenceResultList({
  results,
}: {
  results: InferenceResult[];
}) {
  if (results.length === 0) {
    return <p className="system-empty">本次推理没有产生结果。</p>;
  }
  return (
    <div className="inference-results">
      {results.map((result, index) => (
        <article key={`${result.ruleId}-${result.subjectId}-${index}`}>
          <header>
            <code>{result.ruleId}</code>
            <StatusBadge value={result.severity} tone="risk" />
          </header>
          <strong>{result.resultClass}</strong>
          <dl>
            <div><dt>目标实体</dt><dd><code>{result.subjectId}</code></dd></div>
            <div><dt>映射键</dt><dd><code>{result.mappingKey}</code></dd></div>
            <div><dt>指标值</dt><dd>{result.value ?? "—"}</dd></div>
            <div><dt>评估窗口</dt><dd><code>{result.evaluationWindow ?? "—"}</code></dd></div>
            <div><dt>持久化实体</dt><dd><code>{result.persistedId ?? "未持久化"}</code></dd></div>
          </dl>
          <div className="evidence-line">
            <span>证据</span>
            {result.evidenceIds.map((id) => <code key={id}>{id}</code>)}
          </div>
        </article>
      ))}
    </div>
  );
}
