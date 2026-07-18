import { useMutation, useQuery } from "@tanstack/react-query";
import { BrainCircuit } from "lucide-react";
import { useState } from "react";

import { listEntities } from "../../api/entities";
import { runInference } from "../../api/inference";
import { getOntologyCatalog } from "../../api/ontology";
import { ApiErrorNotice } from "../../components/feedback/ApiErrorNotice";
import { InferenceResultList } from "./InferenceResultList";

export function InferencePage() {
  const [ruleIds, setRuleIds] = useState<string[]>([]);
  const [scopeIds, setScopeIds] = useState<string[]>([]);
  const [asOf, setAsOf] = useState("");
  const [persist, setPersist] = useState(false);
  const catalog = useQuery({ queryKey: ["ontology", "catalog"], queryFn: getOntologyCatalog });
  const personnel = useQuery({ queryKey: ["personnel", "inference-options"], queryFn: () => listEntities("personnel", 0, 200) });
  const projects = useQuery({ queryKey: ["projects", "inference-options"], queryFn: () => listEntities("projects", 0, 200) });
  const tasks = useQuery({ queryKey: ["tasks", "inference-options"], queryFn: () => listEntities("tasks", 0, 200) });
  const artifacts = useQuery({ queryKey: ["artifacts", "inference-options"], queryFn: () => listEntities("artifacts", 0, 200) });
  const mutation = useMutation({
    mutationFn: () =>
      runInference({
        ruleIds,
        scopeIds,
        asOf: asOf ? new Date(asOf).toISOString() : null,
        persist,
      }),
  });
  const scopeOptions = [
    ...(personnel.data?.items ?? []),
    ...(projects.data?.items ?? []),
    ...(tasks.data?.items ?? []),
    ...(artifacts.data?.items ?? []),
  ];
  return (
    <div>
      <header className="page-header">
        <div><span>SWRL RULE CATALOG</span><h1>推理中心</h1></div>
      </header>
      <div className="system-workspace inference-workspace">
        <form onSubmit={(event) => { event.preventDefault(); mutation.mutate(); }}>
          <fieldset>
            <legend>规则</legend>
            <div className="rule-choice-list">
              {catalog.data?.rules.filter((rule) => rule.enabled).map((rule) => (
                <label key={rule.ruleId}>
                  <input
                    type="checkbox"
                    aria-label={rule.ruleId}
                    checked={ruleIds.includes(rule.ruleId)}
                    onChange={(event) =>
                      setRuleIds((current) =>
                        event.target.checked
                          ? [...current, rule.ruleId]
                          : current.filter((id) => id !== rule.ruleId),
                      )
                    }
                  />
                  <span><code>{rule.ruleId}</code><strong>{rule.mappingKey}</strong><small>{rule.severity} · {rule.windowDays}d</small></span>
                </label>
              ))}
            </div>
          </fieldset>
          <label className="field-control">
            <span>作用实体</span>
            <select multiple value={scopeIds} onChange={(event) => setScopeIds(Array.from(event.target.selectedOptions, (option) => option.value))}>
              {scopeOptions.map((entity) => <option key={entity.ontologyId} value={entity.ontologyId}>{entity.name} · {entity.ontologyId}</option>)}
            </select>
          </label>
          <label className="field-control"><span>评估时间</span><input type="datetime-local" value={asOf} onChange={(event) => setAsOf(event.target.value)} /></label>
          <label className="toggle-control"><input type="checkbox" checked={persist} onChange={(event) => setPersist(event.target.checked)} /><span>持久化推理结果</span></label>
          <button className="primary-command" type="submit" disabled={ruleIds.length === 0 || mutation.isPending}><BrainCircuit size={17} />执行推理</button>
          {mutation.error ? <ApiErrorNotice error={mutation.error} action="执行推理" /> : null}
        </form>
        <section>
          <h2>推理结果</h2>
          <InferenceResultList results={mutation.data ?? []} />
        </section>
      </div>
    </div>
  );
}
