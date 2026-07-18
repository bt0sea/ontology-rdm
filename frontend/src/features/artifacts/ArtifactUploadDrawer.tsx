import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { X } from "lucide-react";
import { useState } from "react";

import { listEntities } from "../../api/entities";
import { getOntologyCatalog } from "../../api/ontology";
import { uploadArtifact } from "../../api/uploads";
import { useRole } from "../../app/role-context";
import { ApiErrorNotice } from "../../components/feedback/ApiErrorNotice";
import { OntologySelect } from "../../components/ontology/OntologySelect";

interface ArtifactUploadDrawerProps {
  open: boolean;
  onClose: () => void;
}

export function ArtifactUploadDrawer({
  open,
  onClose,
}: ArtifactUploadDrawerProps) {
  const { role } = useRole();
  const lockedPerson =
    role.mode === "developer" ? role.personnelId ?? "" : "";
  const [ontologyClass, setOntologyClass] = useState("CodeCommit");
  const [ontologyId, setOntologyId] = useState("");
  const [name, setName] = useState("");
  const [personId, setPersonId] = useState(lockedPerson);
  const [taskId, setTaskId] = useState("");
  const [projectId, setProjectId] = useState("");
  const [file, setFile] = useState<File | null>(null);
  const queryClient = useQueryClient();
  const catalog = useQuery({
    queryKey: ["ontology", "catalog"],
    queryFn: getOntologyCatalog,
    enabled: open,
  });
  const personnel = useQuery({
    queryKey: ["personnel", "upload-options"],
    queryFn: () => listEntities("personnel", 0, 200),
    enabled: open,
  });
  const tasks = useQuery({
    queryKey: ["tasks", "upload-options"],
    queryFn: () => listEntities("tasks", 0, 200),
    enabled: open,
  });
  const projects = useQuery({
    queryKey: ["projects", "upload-options"],
    queryFn: () => listEntities("projects", 0, 200),
    enabled: open,
  });
  const mutation = useMutation({
    mutationFn: () => {
      if (!file) {
        throw new Error("请选择文件");
      }
      return uploadArtifact({
        metadata: { ontologyClass, ontologyId, name },
        file,
        personId: lockedPerson || personId,
        taskId,
        projectId,
      });
    },
    onSuccess: async () => {
      await queryClient.invalidateQueries({ queryKey: ["artifacts"] });
      onClose();
    },
  });
  if (!open) {
    return null;
  }
  return (
    <div className="drawer-backdrop">
      <aside className="entity-drawer" aria-label="上传产出">
        <header>
          <div><span>DevelopmentArtifact</span><h2>上传产出</h2></div>
          <button type="button" aria-label="关闭" title="关闭" onClick={onClose}><X size={19} /></button>
        </header>
        <form onSubmit={(event) => { event.preventDefault(); mutation.mutate(); }}>
          {catalog.data ? (
            <OntologySelect
              label="本体 Class"
              catalog={catalog.data}
              topClass="DevelopmentArtifact"
              value={ontologyClass}
              onChange={setOntologyClass}
              required
            />
          ) : null}
          <label className="field-control"><span>本体 ID</span><input value={ontologyId} onChange={(event) => setOntologyId(event.target.value)} required /></label>
          <label className="field-control"><span>名称</span><input value={name} onChange={(event) => setName(event.target.value)} required /></label>
          <label className="field-control">
            <span>研发人员</span>
            <select aria-label="研发人员" value={lockedPerson || personId} disabled={Boolean(lockedPerson)} onChange={(event) => setPersonId(event.target.value)} required>
              <option value="">请选择</option>
              {personnel.data?.items.map((item) => <option key={item.ontologyId} value={item.ontologyId}>{item.name} · {item.ontologyId}</option>)}
            </select>
          </label>
          <label className="field-control">
            <span>开发任务</span>
            <select value={taskId} onChange={(event) => setTaskId(event.target.value)} required>
              <option value="">请选择</option>
              {tasks.data?.items.map((item) => <option key={item.ontologyId} value={item.ontologyId}>{item.name} · {item.ontologyId}</option>)}
            </select>
          </label>
          <label className="field-control">
            <span>项目</span>
            <select value={projectId} onChange={(event) => setProjectId(event.target.value)} required>
              <option value="">请选择</option>
              {projects.data?.items.map((item) => <option key={item.ontologyId} value={item.ontologyId}>{item.name} · {item.ontologyId}</option>)}
            </select>
          </label>
          <label className="field-control"><span>文件</span><input aria-label="文件" type="file" onChange={(event) => setFile(event.target.files?.[0] ?? null)} required /></label>
          {mutation.error ? <ApiErrorNotice error={mutation.error} action="上传产出" /> : null}
          <footer><button type="button" onClick={onClose}>取消</button><button className="primary-command" type="submit" disabled={mutation.isPending}>上传产出</button></footer>
        </form>
      </aside>
    </div>
  );
}
