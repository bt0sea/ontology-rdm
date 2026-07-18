import { useMutation, useQuery } from "@tanstack/react-query";
import { useState } from "react";
import { Link } from "react-router-dom";

import {
  getOntologyCatalog,
  validateOntologyPayload,
} from "../../api/ontology";
import { ApiErrorNotice } from "../../components/feedback/ApiErrorNotice";

export function OntologyPage() {
  const [tab, setTab] = useState<"classes" | "properties" | "rules" | "validate">("classes");
  const [ontologyClass, setOntologyClass] = useState("CodingTask");
  const [propertiesText, setPropertiesText] = useState('{"ontologyId":"TASK-1","name":"任务"}');
  const [syntaxError, setSyntaxError] = useState("");
  const catalog = useQuery({ queryKey: ["ontology", "catalog"], queryFn: getOntologyCatalog });
  const validation = useMutation({
    mutationFn: () => {
      try {
        setSyntaxError("");
        const properties = JSON.parse(propertiesText) as Record<string, unknown>;
        return validateOntologyPayload({ ontologyClass, properties, relationships: [] });
      } catch {
        setSyntaxError("JSON 语法无效");
        return Promise.reject(new Error("JSON 语法无效"));
      }
    },
  });
  return (
    <div>
      <header className="page-header">
        <div><span>OWL / METADATA</span><h1>本体目录</h1></div>
        <Link className="primary-command" to="/system/integrations">Git / Jira 集成</Link>
      </header>
      <div className="catalog-stats">
        <span>Class <strong>{catalog.data?.businessClassCount ?? "—"}</strong></span>
        <span>ObjectProperty <strong>{catalog.data?.objectPropertyCount ?? "—"}</strong></span>
        <span>DataProperty <strong>{catalog.data?.dataPropertyCount ?? "—"}</strong></span>
        <span>SWRL <strong>{catalog.data?.enabledRuleCount ?? "—"}</strong></span>
      </div>
      <div className="system-tabs">
        {(["classes", "properties", "rules", "validate"] as const).map((item) => (
          <button key={item} type="button" aria-pressed={tab === item} onClick={() => setTab(item)}>{item}</button>
        ))}
      </div>
      {catalog.error ? <ApiErrorNotice error={catalog.error} action="读取本体目录" /> : null}
      {tab === "classes" ? <div className="catalog-list">{catalog.data?.classes.map((item) => <article key={item.name}><code>{item.name}</code><strong>{item.label ?? item.name}</strong><span>{item.topClass ?? (item.unionMembers.length ? `union(${item.unionMembers.join(", ")})` : "辅助类")}</span></article>)}</div> : null}
      {tab === "properties" ? <div className="catalog-list">{catalog.data?.objectProperties.map((item) => <article key={item.name}><code>{item.name}</code><strong>{item.domain} → {item.range}</strong><span>inverse: {item.inverse}</span></article>)}</div> : null}
      {tab === "rules" ? <div className="catalog-list">{catalog.data?.rules.map((item) => <article key={item.ruleId}><code>{item.ruleId}</code><strong>{item.mappingKey}</strong><span>{item.severity} · threshold {item.threshold}</span></article>)}</div> : null}
      {tab === "validate" ? (
        <form className="validation-form" onSubmit={(event) => { event.preventDefault(); validation.mutate(); }}>
          <label className="field-control"><span>本体 Class</span><select value={ontologyClass} onChange={(event) => setOntologyClass(event.target.value)}>{catalog.data?.classes.filter((item) => item.topClass).map((item) => <option key={item.name}>{item.name}</option>)}</select></label>
          <label className="field-control"><span>属性 JSON</span><textarea rows={10} value={propertiesText} onChange={(event) => setPropertiesText(event.target.value)} /></label>
          <button className="primary-command" type="submit">校验本体数据</button>
          {syntaxError ? <p className="form-error">{syntaxError}</p> : null}
          {validation.data ? <pre>{JSON.stringify(validation.data, null, 2)}</pre> : null}
        </form>
      ) : null}
    </div>
  );
}
