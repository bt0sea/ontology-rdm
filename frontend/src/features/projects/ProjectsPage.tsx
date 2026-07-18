import { useRole } from "../../app/role-context";
import { EntityListPage } from "../entities/EntityListPage";

export function ProjectsPage() {
  const { role } = useRole();
  return (
    <EntityListPage
      title="项目"
      singular="项目"
      resource="projects"
      topClass="Project"
      detailBase="/projects"
      allowWrite={role.mode === "manager"}
    />
  );
}
