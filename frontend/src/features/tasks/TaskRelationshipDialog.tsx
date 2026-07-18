import { useMutation, useQuery } from "@tanstack/react-query";
import { X } from "lucide-react";
import { useState } from "react";

import { getOntologyCatalog } from "../../api/ontology";
import {
  createTaskRelationship,
  deleteTaskRelationship,
} from "../../api/tasks";
import { ApiErrorNotice } from "../../components/feedback/ApiErrorNotice";
import { OntologySelect } from "../../components/ontology/OntologySelect";

interface TaskRelationshipDialogProps {
  taskId: string;
  taskClass: string;
  open: boolean;
  onClose: () => void;
  mode?: "create" | "delete";
}

export function TaskRelationshipDialog({
  taskId,
  taskClass,
  open,
  onClose,
  mode = "create",
}: TaskRelationshipDialogProps) {
  const [relationship, setRelationship] = useState("");
  const [objectId, setObjectId] = useState("");
  const catalog = useQuery({
    queryKey: ["ontology", "catalog"],
    queryFn: getOntologyCatalog,
    enabled: open,
  });
  const mutation = useMutation({
    mutationFn: () => {
      const command = {
        subjectId: taskId,
        relationship,
        objectId,
      };
      return mode === "create"
        ? createTaskRelationship(taskId, command)
        : deleteTaskRelationship(taskId, command);
    },
    onSuccess: onClose,
  });
  if (!open) {
    return null;
  }
  return (
    <div className="dialog-backdrop">
      <div className="relationship-dialog" role="dialog" aria-modal="true">
        <header>
          <div>
            <span>ObjectProperty</span>
            <h2>{mode === "create" ? "建立任务关系" : "删除任务关系"}</h2>
          </div>
          <button type="button" aria-label="关闭" title="关闭" onClick={onClose}>
            <X size={18} aria-hidden="true" />
          </button>
        </header>
        {catalog.data ? (
          <OntologySelect
            label="本体关系"
            catalog={catalog.data}
            subjectClass={taskClass}
            value={relationship}
            onChange={setRelationship}
            required
          />
        ) : null}
        <label className="field-control">
          <span>目标实体 ID</span>
          <input
            value={objectId}
            onChange={(event) => setObjectId(event.target.value)}
            required
          />
        </label>
        {mutation.error ? <ApiErrorNotice error={mutation.error} action="保存关系" /> : null}
        <footer>
          <button type="button" onClick={onClose}>取消</button>
          <button
            type="button"
            className={mode === "delete" ? "danger-command" : "primary-command"}
            disabled={!relationship || !objectId || mutation.isPending}
            onClick={() => mutation.mutate()}
          >
            {mode === "create" ? "保存关系" : "删除关系"}
          </button>
        </footer>
      </div>
    </div>
  );
}
