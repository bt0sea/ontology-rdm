import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";

import { ApiError } from "../../api/client";
import type { OntologyCatalog } from "../../api/types";
import { DataTable } from "../data/DataTable";
import { ApiErrorNotice } from "./ApiErrorNotice";
import { ConfirmDialog } from "./ConfirmDialog";
import { OntologySelect } from "../ontology/OntologySelect";
import { SemanticPath } from "../ontology/SemanticPath";

const catalog = {
  namespace: "https://w3id.org/rdm/ontology#",
  topLevelClasses: ["DevelopmentTask"],
  topLevelClassCount: 1,
  businessClassCount: 2,
  dataPropertyCount: 0,
  objectPropertyCount: 2,
  ruleCount: 0,
  enabledRuleCount: 0,
  classes: [
    {
      name: "CodingTask",
      iri: "#CodingTask",
      parents: ["DevelopmentTask"],
      topClass: "DevelopmentTask",
      label: "编码任务",
      unionMembers: [],
    },
    {
      name: "DevelopmentTask",
      iri: "#DevelopmentTask",
      parents: [],
      topClass: "DevelopmentTask",
      label: "开发任务",
      unionMembers: [],
    },
  ],
  objectProperties: [
    {
      name: "primaryAssignedTo",
      iri: "#primaryAssignedTo",
      domain: "DevelopmentTask",
      range: "ResearchPersonnel",
      inverse: "primaryResponsibleFor",
      functional: true,
      irreflexive: false,
    },
    {
      name: "createdBy",
      iri: "#createdBy",
      domain: "DevelopmentArtifact",
      range: "ResearchPersonnel",
      inverse: "createdArtifact",
      functional: false,
      irreflexive: false,
    },
  ],
  dataProperties: [],
  rules: [],
} satisfies OntologyCatalog;

it("renders ontology-compatible choices and semantic paths", () => {
  render(
    <>
      <OntologySelect
        label="关系"
        catalog={catalog}
        subjectClass="CodingTask"
        value=""
        onChange={vi.fn()}
      />
      <SemanticPath
        nodes={[
          { ontologyId: "TASK-1", ontologyClass: "CodingTask", label: "实现接口" },
          { ontologyId: "P-1", ontologyClass: "Developer", label: "张工" },
        ]}
        relationships={["primaryAssignedTo"]}
      />
    </>,
  );

  expect(screen.getByRole("option", { name: "primaryAssignedTo" })).toBeVisible();
  expect(screen.queryByRole("option", { name: "createdBy" })).not.toBeInTheDocument();
  expect(screen.getByText("TASK-1")).toBeVisible();
  expect(
    within(screen.getByLabelText("本体语义路径")).getByText(
      "primaryAssignedTo",
    ),
  ).toBeVisible();
});

it("shows ontology error identifiers and supports confirmed commands", async () => {
  const onConfirm = vi.fn();
  const error = new ApiError(409, {
    message: "单人仅允许一个主任务",
    ontologyTerm: "primaryAssignedTo",
    axiomOrRuleId: "AXIOM-SINGLE-ACTIVE-PRIMARY",
  });
  render(
    <>
      <ApiErrorNotice error={error} />
      <ConfirmDialog
        open
        title="删除关系"
        description="删除后图谱关联将立即更新。"
        confirmLabel="删除关系"
        onCancel={vi.fn()}
        onConfirm={onConfirm}
      />
    </>,
  );

  expect(screen.getByText("AXIOM-SINGLE-ACTIVE-PRIMARY")).toBeVisible();
  expect(screen.getByText("primaryAssignedTo")).toBeVisible();
  await userEvent.click(screen.getByRole("button", { name: "删除关系" }));
  expect(onConfirm).toHaveBeenCalledOnce();
});

it("keeps table dimensions stable while showing an empty result", () => {
  render(
    <DataTable
      ariaLabel="任务列表"
      columns={[{ key: "name", header: "名称", render: (row) => row.name }]}
      rows={[] as Array<{ ontologyId: string; name: string }>}
      rowKey={(row) => row.ontologyId}
      emptyTitle="暂无任务"
      emptyDescription="创建任务后将在这里显示。"
    />,
  );

  expect(screen.getByRole("table", { name: "任务列表" })).toBeVisible();
  expect(screen.getByText("暂无任务")).toBeVisible();
});
