import type { PersonnelTrace } from "../../api/analytics";
import { SemanticPath } from "../../components/ontology/SemanticPath";

const groups: Array<[keyof Omit<PersonnelTrace, "personnelId">, string, string]> = [
  ["projects", "项目", "Project"],
  ["tasks", "任务与产出", "DevelopmentTask"],
  ["artifacts", "研发产出", "DevelopmentArtifact"],
  ["defects", "缺陷", "Defect"],
  ["reviews", "评审记录", "ReviewRecord"],
  ["workLogs", "工时记录", "WorkLog"],
];

export function TraceSections({ trace }: { trace: PersonnelTrace }) {
  return (
    <div className="trace-sections">
      {groups.map(([key, label, fallbackClass]) => (
        <section key={key}>
          <header><h2>{label}</h2><span>{trace[key].length}</span></header>
          {trace[key].length ? (
            <SemanticPath
              ariaLabel={label}
              nodes={trace[key].map((entity) => ({
                ontologyId: entity.ontologyId,
                ontologyClass: String(entity.ontologyClass ?? fallbackClass),
                label: entity.name,
              }))}
              relationships={[]}
            />
          ) : <p>没有返回相关实体。</p>}
        </section>
      ))}
    </div>
  );
}
