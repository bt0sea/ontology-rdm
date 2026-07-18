import { useQuery } from "@tanstack/react-query";

import { apiRequest } from "../../api/client";
import type { OntologyEntity, PageResponse } from "../../api/types";
import { useRole } from "../../app/role-context";

export function RoleSwitcher() {
  const { role, setMode, setPersonnelId } = useRole();
  const personnel = useQuery({
    queryKey: ["personnel", "role-switcher"],
    queryFn: () => apiRequest<PageResponse<OntologyEntity>>("/v1/personnel?offset=0&limit=200"),
    enabled: role.mode === "developer",
  });

  return (
    <div className="role-control" aria-label="当前角色">
      <div className="segmented-control">
        <button
          type="button"
          aria-pressed={role.mode === "manager"}
          onClick={() => setMode("manager")}
        >
          管理者
        </button>
        <button
          type="button"
          aria-pressed={role.mode === "developer"}
          onClick={() => setMode("developer")}
        >
          研发人员
        </button>
      </div>
      {role.mode === "developer" ? (
        <div className="personnel-context">
          <label>
            <span>当前研发人员</span>
            <select
              aria-label="当前研发人员"
              value={role.personnelId ?? ""}
              onChange={(event) => setPersonnelId(event.target.value)}
            >
              <option value="">请选择人员</option>
              {personnel.data?.items.map((person) => (
                <option key={person.ontologyId} value={person.ontologyId}>
                  {person.name} · {person.ontologyId}
                </option>
              ))}
            </select>
          </label>
          {!role.personnelId ? <p>请选择人员以进入个人工作台</p> : null}
        </div>
      ) : null}
    </div>
  );
}
