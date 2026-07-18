import { expect, test } from "@playwright/test";

const suffix = `${Date.now()}-${Math.random().toString(16).slice(2, 8)}`;
const personId = `E2E-DEV-${suffix}`;
const projectId = `E2E-DEV-PROJECT-${suffix}`;
const taskId = `E2E-DEV-TASK-${suffix}`;
const workLogId = `E2E-WL-${suffix}`;
const artifactId = `E2E-COMMIT-${suffix}`;

test.beforeAll(async ({ request }) => {
  await request.post("/v1/personnel", {
    headers: { "Idempotency-Key": `setup-person-${suffix}` },
    data: {
      ontologyClass: "Developer",
      ontologyId: personId,
      name: `E2E Developer ${suffix}`,
    },
  });
  await request.post("/v1/projects", {
    headers: { "Idempotency-Key": `setup-project-${suffix}` },
    data: {
      ontologyClass: "ProductProject",
      ontologyId: projectId,
      name: `E2E Developer Project ${suffix}`,
    },
  });
  await request.post("/v1/tasks", {
    headers: { "Idempotency-Key": `setup-task-${suffix}` },
    data: {
      ontologyClass: "CodingTask",
      ontologyId: taskId,
      name: `E2E Developer Task ${suffix}`,
    },
  });
  for (const [relationship, objectId] of [
    ["belongsToProject", projectId],
    ["primaryAssignedTo", personId],
  ]) {
    await request.post(`/v1/tasks/${taskId}/relationships`, {
      headers: { "Idempotency-Key": `setup-${relationship}-${suffix}` },
      data: { subjectId: taskId, relationship, objectId },
    });
  }
});

test.afterAll(async ({ request }) => {
  for (const [resource, id] of [
    ["artifacts", artifactId],
    ["work-logs", workLogId],
    ["tasks", taskId],
    ["projects", projectId],
    ["personnel", personId],
  ]) {
    await request.delete(`/v1/${resource}/${id}`, {
      headers: { "Idempotency-Key": `cleanup-${resource}-${suffix}` },
    });
  }
});

test("developer records work and uploads a code artifact", async ({ page }) => {
  await page.goto("/");
  await page.getByRole("button", { name: "研发人员" }).click();
  await page.getByLabel("当前研发人员").selectOption(personId);

  await page.goto("/work-logs/new");
  await expect(page.getByLabel("研发人员", { exact: true })).toBeDisabled();
  await expect(page.getByLabel("研发人员", { exact: true })).toHaveValue(
    personId,
  );
  await page.getByLabel("本体 ID").fill(workLogId);
  await page.getByLabel("名称").fill("实现本体前端");
  await page
    .getByRole("spinbutton", { name: "工时", exact: true })
    .fill("4");
  await page.getByLabel("工作日期").fill("2026-07-17");
  await page.getByLabel("开发任务").selectOption(taskId);
  await page.getByLabel("项目").selectOption(projectId);
  await page.getByRole("button", { name: "保存更改" }).click();
  await expect(page.getByText(workLogId)).toBeVisible();

  await page.goto("/artifacts");
  await page.getByRole("button", { name: "上传产出" }).click();
  await page.getByLabel("本体 Class").selectOption("CodeCommit");
  await page.getByLabel("本体 ID").fill(artifactId);
  await page.getByLabel("名称").fill("e2e-service.py");
  await page.getByLabel("开发任务").selectOption(taskId);
  await page.getByLabel("项目").selectOption(projectId);
  await page.getByLabel("文件").setInputFiles({
    name: "e2e-service.py",
    mimeType: "text/x-python",
    buffer: Buffer.from("print('ontology rdm')\n"),
  });
  await page
    .getByRole("complementary", { name: "上传产出" })
    .getByRole("button", { name: "上传产出" })
    .click();
  await expect(page.getByText(artifactId)).toBeVisible();

  await page.goto(`/personnel/${personId}`);
  await expect(
    page.getByRole("heading", { name: `E2E Developer ${suffix}` }),
  ).toBeVisible();
  await expect(page.getByText("研发工作追溯")).toBeVisible();
});
