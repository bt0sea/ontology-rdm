import { useQuery } from "@tanstack/react-query";
import { useState } from "react";

import { getPersonnelTrace } from "../../api/analytics";
import { listEntities } from "../../api/entities";
import { ApiErrorNotice } from "../../components/feedback/ApiErrorNotice";
import { TraceSections } from "./TraceSections";

export function TracePage() {
  const [personnelId, setPersonnelId] = useState("");
  const personnel = useQuery({ queryKey: ["personnel", "trace-options"], queryFn: () => listEntities("personnel", 0, 200) });
  const trace = useQuery({
    queryKey: ["analytics", "trace", personnelId],
    queryFn: () => getPersonnelTrace(personnelId),
    enabled: Boolean(personnelId),
  });
  return (
    <div>
      <header className="page-header"><div><span>GRAPH TRACE</span><h1>图谱追溯</h1></div></header>
      <label className="trace-personnel field-control">
        <span>研发人员</span>
        <select aria-label="研发人员" value={personnelId} onChange={(event) => setPersonnelId(event.target.value)}>
          <option value="">请选择</option>
          {personnel.data?.items.map((person) => <option key={person.ontologyId} value={person.ontologyId}>{person.name} · {person.ontologyId}</option>)}
        </select>
      </label>
      {trace.error ? <ApiErrorNotice error={trace.error} action="读取追溯" /> : null}
      {trace.data ? <TraceSections trace={trace.data} /> : null}
    </div>
  );
}
