import { expect, test } from "@playwright/test";

const suffix = `${Date.now()}-${Math.random().toString(16).slice(2, 8)}`;
const personId = `E2E-PERSON-${suffix}`;
const projectId = `E2E-PROJECT-${suffix}`;
const taskId = `E2E-TASK-${suffix}`;

async function openCreate(
  page: import("@playwright/test").Page,
  path: string,
  command: string,
) {
  await page.goto(path);
  await page.getByRole("button", { name: command }).click();
}

async function fillIdentity(
  page: import("@playwright/test").Page,
  ontologyClass: string,
  ontologyId: string,
  name: string,
) {
  await page.getByLabel("本体 Class").selectOption(ontologyClass);
  await page.getByLabel("本体 ID").fill(ontologyId);
  await page.getByLabel("名称").fill(name);
  await page.getByRole("button", { name: "保存更改" }).click();
  await expect(page.getByText(ontologyId)).toBeVisible();
}

test("manager creates core entities, relationships, and runs inference", async ({
  page,
  request,
}) => {
  try {
    await openCreate(page, "/personnel", "新建人员");
    await fillIdentity(page, "Developer", personId, `E2E 研发人员 ${suffix}`);

    await openCreate(page, "/projects", "新建项目");
    await fillIdentity(page, "ProductProject", projectId, `E2E 项目 ${suffix}`);

    await openCreate(page, "/tasks", "新建任务");
    await fillIdentity(page, "CodingTask", taskId, `E2E 任务 ${suffix}`);

    await page.locator(`a[href="/tasks/${taskId}"]`).click();
    await page.getByRole("button", { name: "建立关系" }).click();
    await page.getByLabel("本体关系").selectOption("belongsToProject");
    await page.getByLabel("目标实体 ID").fill(projectId);
    await page.getByRole("button", { name: "保存关系" }).click();

    await page.getByRole("button", { name: "建立关系" }).click();
    await page.getByLabel("本体关系").selectOption("primaryAssignedTo");
    await page.getByLabel("目标实体 ID").fill(personId);
    await page.getByRole("button", { name: "保存关系" }).click();

    await page.goto("/inference");
    await page
      .getByRole("checkbox", { name: "RDM-R003", exact: true })
      .check();
    await page.getByRole("button", { name: "执行推理" }).click();
    await expect(page.getByText("TaskRiskAssessment").first()).toBeVisible();
  } finally {
    await request.delete(`/v1/tasks/${taskId}`, {
      headers: { "Idempotency-Key": `cleanup-task-${suffix}` },
    });
    await request.delete(`/v1/projects/${projectId}`, {
      headers: { "Idempotency-Key": `cleanup-project-${suffix}` },
    });
    await request.delete(`/v1/personnel/${personId}`, {
      headers: { "Idempotency-Key": `cleanup-person-${suffix}` },
    });
  }
});
