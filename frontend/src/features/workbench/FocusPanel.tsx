import type { ProjectProgress } from "../../api/analytics";
import type { OntologyEntity } from "../../api/types";
import { EmptyState } from "../../components/feedback/EmptyState";

interface FocusPanelProps {
  projects: OntologyEntity[];
  progress: Map<string, ProjectProgress>;
}

export function FocusPanel({ projects, progress }: FocusPanelProps) {
  return (
    <section className="workbench-section focus-panel">
      <header>
        <div>
          <span>PROJECT FOCUS</span>
          <h2>当前项目焦点</h2>
        </div>
      </header>
      {projects.length === 0 ? (
        <EmptyState
          title="暂无活动项目"
          description="创建项目并建立任务归属关系后，这里将显示后端进度。"
        />
      ) : (
        <div className="project-focus-list">
          {projects.slice(0, 5).map((project) => {
            const metric = progress.get(project.ontologyId);
            const percentage = metric?.completionPercentage ?? 0;
            return (
              <article key={project.ontologyId}>
                <div>
                  <strong>{project.name}</strong>
                  <code>{project.ontologyId}</code>
                </div>
                <span>{percentage}%</span>
                <div className="progress-track" aria-label={`${project.name}完成率 ${percentage}%`}>
                  <i style={{ width: `${Math.max(0, Math.min(100, percentage))}%` }} />
                </div>
              </article>
            );
          })}
        </div>
      )}
    </section>
  );
}
