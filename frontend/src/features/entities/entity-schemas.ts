import { z } from "zod";

export const entityIdentitySchema = z.object({
  ontologyClass: z.string().min(1, "请选择本体 Class"),
  ontologyId: z.string().trim().min(1, "请输入本体 ID"),
  name: z.string().trim().min(1, "请输入名称"),
});

const serverManagedFields = new Set([
  "ontologyClass",
  "ontologyId",
  "createdAt",
  "updatedAt",
]);

export function toEntityPatch(
  candidate: Record<string, unknown>,
  original: Record<string, unknown> = {},
): { properties: Record<string, unknown> } {
  const properties = Object.fromEntries(
    Object.entries(candidate).filter(
      ([key, value]) =>
        !serverManagedFields.has(key) &&
        value !== undefined &&
        value !== original[key],
    ),
  );
  return { properties };
}

export type FieldKind =
  | "text"
  | "textarea"
  | "number"
  | "datetime-local"
  | "select"
  | "tags";

export interface EntityField {
  name: string;
  label: string;
  kind: FieldKind;
  options?: string[];
  min?: number;
  max?: number;
}

export const ENTITY_FIELDS: Record<string, EntityField[]> = {
  personnel: [
    { name: "description", label: "说明", kind: "textarea" },
    { name: "emailAddress", label: "邮箱", kind: "text" },
    { name: "technologyStackText", label: "技术栈", kind: "tags" },
    { name: "personnelLevel", label: "人员级别", kind: "text" },
    {
      name: "personnelStatus",
      label: "人员状态",
      kind: "select",
      options: ["Available", "Busy", "OnLeave", "Inactive"],
    },
    {
      name: "weeklyCapacityHours",
      label: "周容量（小时）",
      kind: "number",
      min: 0,
    },
  ],
  projects: [
    { name: "description", label: "说明", kind: "textarea" },
    {
      name: "projectStatus",
      label: "项目状态",
      kind: "select",
      options: ["Planned", "Active", "OnHold", "Completed", "Cancelled"],
    },
    { name: "plannedStartAt", label: "计划开始", kind: "datetime-local" },
    { name: "plannedEndAt", label: "计划结束", kind: "datetime-local" },
    { name: "actualStartAt", label: "实际开始", kind: "datetime-local" },
    { name: "actualEndAt", label: "实际结束", kind: "datetime-local" },
    {
      name: "completionPercentage",
      label: "完成率",
      kind: "number",
      min: 0,
      max: 100,
    },
  ],
  tasks: [
    { name: "description", label: "说明", kind: "textarea" },
    {
      name: "taskStatus",
      label: "任务状态",
      kind: "select",
      options: [
        "Proposed",
        "Planned",
        "InProgress",
        "Blocked",
        "InReview",
        "Completed",
        "Cancelled",
      ],
    },
    {
      name: "priority",
      label: "优先级",
      kind: "select",
      options: ["Low", "Medium", "High", "Critical"],
    },
    { name: "plannedHours", label: "计划工时", kind: "number", min: 0 },
    { name: "actualHours", label: "实际工时", kind: "number", min: 0 },
    {
      name: "completionPercentage",
      label: "完成率",
      kind: "number",
      min: 0,
      max: 100,
    },
    { name: "plannedStartAt", label: "计划开始", kind: "datetime-local" },
    { name: "plannedEndAt", label: "计划结束", kind: "datetime-local" },
    { name: "actualStartAt", label: "实际开始", kind: "datetime-local" },
    { name: "actualEndAt", label: "实际结束", kind: "datetime-local" },
    { name: "dueAt", label: "截止时间", kind: "datetime-local" },
  ],
  artifacts: [
    { name: "description", label: "说明", kind: "textarea" },
    { name: "artifactType", label: "产出类型", kind: "text" },
    { name: "codeLines", label: "代码行", kind: "number", min: 0 },
    {
      name: "codeCoveragePercentage",
      label: "代码覆盖率",
      kind: "number",
      min: 0,
      max: 100,
    },
    { name: "occurredAt", label: "发生时间", kind: "datetime-local" },
  ],
  "work-logs": [
    { name: "description", label: "说明", kind: "textarea" },
    { name: "loggedHours", label: "工时", kind: "number", min: 0, max: 24 },
    { name: "workDate", label: "工作日期", kind: "text" },
    { name: "note", label: "备注", kind: "textarea" },
  ],
};
