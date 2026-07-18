import { useRole } from "../../app/role-context";
import { DeveloperWorkbench } from "./DeveloperWorkbench";
import { ManagerWorkbench } from "./ManagerWorkbench";

export function WorkbenchPage() {
  const { role } = useRole();
  return (
    <div className="workbench-page">
      <header className="page-header">
        <div>
          <span>RDM / LIVE OPERATIONS</span>
          <h1>研发运行中心</h1>
        </div>
        <p>
          {role.mode === "manager"
            ? "组织图谱与推理结果"
            : "个人任务、工时与研发产出"}
        </p>
      </header>
      {role.mode === "manager" ? (
        <ManagerWorkbench />
      ) : (
        <DeveloperWorkbench />
      )}
    </div>
  );
}
