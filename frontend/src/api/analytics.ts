import { apiRequest } from "./client";
import type { OntologyEntity } from "./types";

export interface PersonnelWorkload {
  personnelId: string;
  windowStart?: string;
  windowEnd?: string;
  loggedHours: number;
  activeTaskCount: number;
  activePrimaryTaskCount: number;
  overloaded: boolean;
}

export interface PersonnelEfficiency {
  personnelId: string;
  codeLines: number;
  fixedDefects: number;
  deliveredTasks: number;
  averageCoverage: number;
  onTimeRate: number;
}

export interface PersonnelTrace {
  personnelId: string;
  projects: OntologyEntity[];
  tasks: OntologyEntity[];
  artifacts: OntologyEntity[];
  defects: OntologyEntity[];
  reviews: OntologyEntity[];
  workLogs: OntologyEntity[];
}

export interface ProjectProgress {
  projectId: string;
  taskCount: number;
  completedTaskCount: number;
  completionPercentage: number;
  [property: string]: unknown;
}

export interface InferredAssessment extends OntologyEntity {
  subjectId?: string;
  derivedRuleId?: string;
  inferenceSeverity?: string;
  evidenceIds?: string[];
  evaluationWindow?: string;
}

export function getPersonnelWorkload(
  personnelId: string,
): Promise<PersonnelWorkload> {
  return apiRequest(
    `/v1/analytics/personnel/${encodeURIComponent(personnelId)}/workload`,
  );
}

export function getPersonnelEfficiency(
  personnelId: string,
): Promise<PersonnelEfficiency> {
  return apiRequest(
    `/v1/analytics/personnel/${encodeURIComponent(personnelId)}/efficiency`,
  );
}

export function getPersonnelTrace(
  personnelId: string,
): Promise<PersonnelTrace> {
  return apiRequest(
    `/v1/analytics/personnel/${encodeURIComponent(personnelId)}/trace`,
  );
}

export function getProjectProgress(
  projectId: string,
): Promise<ProjectProgress> {
  return apiRequest(
    `/v1/analytics/projects/${encodeURIComponent(projectId)}/progress`,
  );
}

export function getTaskRisks(): Promise<InferredAssessment[]> {
  return apiRequest("/v1/analytics/tasks/risks");
}

export function getWarnings(): Promise<InferredAssessment[]> {
  return apiRequest("/v1/inference/warnings");
}
