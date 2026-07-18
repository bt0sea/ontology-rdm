import { useRole } from "../../app/role-context";
import { EntityListPage } from "../entities/EntityListPage";

export function TasksPage() {
  const { role } = useRole();
  return (
    <EntityListPage
      title="开发任务"
      singular="任务"
      resource="tasks"
      topClass="DevelopmentTask"
      detailBase="/tasks"
      allowWrite={role.mode === "manager"}
    />
  );
}
