import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { X } from "lucide-react";
import { useEffect, useState } from "react";

import { listEntities, patchEntity } from "../../api/entities";
import type { OntologyEntity } from "../../api/types";
import { submitWorkLog } from "../../api/uploads";
import { useRole } from "../../app/role-context";
import { ApiErrorNotice } from "../../components/feedback/ApiErrorNotice";
import { toEntityPatch } from "../entities/entity-schemas";

interface WorkLogDrawerProps {
  open: boolean;
  onClose: () => void;
  entity?: OntologyEntity | null;
}

export function WorkLogDrawer({ open, onClose, entity }: WorkLogDrawerProps) {
  const { role } = useRole();
  const lockedPerson = role.mode === "developer" ? role.personnelId ?? "" : "";
  const [ontologyId, setOntologyId] = useState("");
  const [name, setName] = useState("");
  const [loggedHours, setLoggedHours] = useState("");
  const [workDate, setWorkDate] = useState("");
  const [note, setNote] = useState("");
  const [personId, setPersonId] = useState(lockedPerson);
  const [taskId, setTaskId] = useState("");
  const [projectId, setProjectId] = useState("");
  const editing = Boolean(entity);
  useEffect(() => {
    setOntologyId(entity?.ontologyId ?? "");
    setName(entity?.name ?? "");
    setLoggedHours(String(entity?.loggedHours ?? ""));
    setWorkDate(String(entity?.workDate ?? ""));
    setNote(String(entity?.note ?? ""));
  }, [entity, open]);
  const queryClient = useQueryClient();
  const personnel = useQuery({ queryKey: ["personnel", "worklog-options"], queryFn: () => listEntities("personnel", 0, 200), enabled: open });
  const tasks = useQuery({ queryKey: ["tasks", "worklog-options"], queryFn: () => listEntities("tasks", 0, 200), enabled: open && !editing });
  const projects = useQuery({ queryKey: ["projects", "worklog-options"], queryFn: () => listEntities("projects", 0, 200), enabled: open && !editing });
  const mutation = useMutation({
    mutationFn: () => {
      const workLog = {
        ontologyClass: "WorkLog",
        ontologyId,
        name,
        loggedHours: Number(loggedHours),
        workDate,
        note: note || null,
      };
      if (entity) {
        return patchEntity("work-logs", entity.ontologyId, toEntityPatch(workLog, entity).properties);
      }
      return submitWorkLog({
        workLog,
        personId: lockedPerson || personId,
        taskId,
        projectId,
      });
    },
    onSuccess: async () => {
      await queryClient.invalidateQueries({ queryKey: ["work-logs"] });
      onClose();
    },
  });
  if (!open) {
    return null;
  }
  return (
    <div className="drawer-backdrop">
      <aside className="entity-drawer" aria-label={editing ? "编辑工时" : "填报工时"}>
        <header>
          <div><span>WorkLog</span><h2>{editing ? "编辑工时" : "填报工时"}</h2></div>
          <button type="button" aria-label="关闭" title="关闭" onClick={onClose}><X size={19} /></button>
        </header>
        <form onSubmit={(event) => { event.preventDefault(); mutation.mutate(); }}>
          <label className="field-control"><span>本体 ID</span><input value={ontologyId} disabled={editing} onChange={(event) => setOntologyId(event.target.value)} required /></label>
          <label className="field-control"><span>名称</span><input value={name} onChange={(event) => setName(event.target.value)} required /></label>
          <label className="field-control"><span>工时</span><input type="number" min="0" max="24" step="0.25" value={loggedHours} onChange={(event) => setLoggedHours(event.target.value)} required /></label>
          <label className="field-control"><span>工作日期</span><input type="date" value={workDate} onChange={(event) => setWorkDate(event.target.value)} required /></label>
          <label className="field-control"><span>备注</span><textarea rows={3} value={note} onChange={(event) => setNote(event.target.value)} /></label>
          {!editing ? (
            <>
              <label className="field-control">
                <span>研发人员</span>
                <select aria-label="研发人员" value={lockedPerson || personId} disabled={Boolean(lockedPerson)} onChange={(event) => setPersonId(event.target.value)} required>
                  <option value="">请选择</option>
                  {personnel.data?.items.map((item) => <option key={item.ontologyId} value={item.ontologyId}>{item.name} · {item.ontologyId}</option>)}
                  {lockedPerson && !personnel.data?.items.some((item) => item.ontologyId === lockedPerson) ? <option value={lockedPerson}>{lockedPerson}</option> : null}
                </select>
              </label>
              <label className="field-control"><span>开发任务</span><select value={taskId} onChange={(event) => setTaskId(event.target.value)} required><option value="">请选择</option>{tasks.data?.items.map((item) => <option key={item.ontologyId} value={item.ontologyId}>{item.name} · {item.ontologyId}</option>)}</select></label>
              <label className="field-control"><span>项目</span><select value={projectId} onChange={(event) => setProjectId(event.target.value)} required><option value="">请选择</option>{projects.data?.items.map((item) => <option key={item.ontologyId} value={item.ontologyId}>{item.name} · {item.ontologyId}</option>)}</select></label>
            </>
          ) : null}
          {mutation.error ? <ApiErrorNotice error={mutation.error} action="保存工时" /> : null}
          <footer><button type="button" onClick={onClose}>取消</button><button className="primary-command" type="submit" disabled={mutation.isPending}>保存更改</button></footer>
        </form>
      </aside>
    </div>
  );
}
