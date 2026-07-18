import { useMutation } from "@tanstack/react-query";
import { useState } from "react";
import { Link } from "react-router-dom";

import {
  importIntegrationEvent,
  type IntegrationKind,
} from "../../api/integrations";
import { ApiErrorNotice } from "../../components/feedback/ApiErrorNotice";

export function IntegrationsPage() {
  const [kind, setKind] = useState<IntegrationKind>("git");
  const [text, setText] = useState('{"event_id":"evt-1","event_type":"push"}');
  const [syntaxError, setSyntaxError] = useState("");
  const mutation = useMutation({
    mutationFn: () => {
      try {
        const payload = JSON.parse(text) as Record<string, unknown>;
        setSyntaxError("");
        return importIntegrationEvent(kind, payload);
      } catch {
        setSyntaxError("JSON 语法无效");
        return Promise.reject(new Error("JSON 语法无效"));
      }
    },
  });
  return (
    <div>
      <header className="page-header">
        <div><span>OFFLINE ADAPTERS</span><h1>跨系统导入</h1></div>
        <Link to="/system">返回本体目录</Link>
      </header>
      <div className="system-tabs integration-tabs">
        <button type="button" aria-pressed={kind === "git"} onClick={() => setKind("git")}>Git</button>
        <button type="button" aria-pressed={kind === "jira"} onClick={() => setKind("jira")}>Jira</button>
      </div>
      <form className="integration-form" onSubmit={(event) => { event.preventDefault(); mutation.mutate(); }}>
        <label className="field-control"><span>事件 JSON</span><textarea aria-label="事件 JSON" rows={16} value={text} onChange={(event) => setText(event.target.value)} /></label>
        <button className="primary-command" type="submit">导入 {kind === "git" ? "Git" : "Jira"} 事件</button>
        {syntaxError ? <p className="form-error">{syntaxError}</p> : null}
        {mutation.error && !syntaxError ? <ApiErrorNotice error={mutation.error} action="导入事件" /> : null}
      </form>
      {mutation.data ? <pre className="integration-result">{JSON.stringify(mutation.data, null, 2)}</pre> : null}
    </div>
  );
}
