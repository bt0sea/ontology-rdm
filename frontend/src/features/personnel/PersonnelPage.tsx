import { useRole } from "../../app/role-context";
import { EntityListPage } from "../entities/EntityListPage";

export function PersonnelPage() {
  const { role } = useRole();
  return (
    <EntityListPage
      title="研发人员"
      singular="人员"
      resource="personnel"
      topClass="ResearchPersonnel"
      detailBase="/personnel"
      allowWrite={role.mode === "manager"}
    />
  );
}
