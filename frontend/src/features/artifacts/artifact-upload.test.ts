import { buildArtifactFormData } from "../../api/uploads";

it("submits ontology metadata and associations as multipart fields", () => {
  const file = new File(["print('rdm')"], "service.py", {
    type: "text/x-python",
  });
  const form = buildArtifactFormData({
    metadata: {
      ontologyClass: "CodeCommit",
      ontologyId: "COMMIT-1",
      name: "service.py",
    },
    file,
    personId: "P-1",
    taskId: "T-1",
    projectId: "PRJ-1",
  });

  expect(JSON.parse(String(form.get("metadata")))).toMatchObject({
    ontologyClass: "CodeCommit",
    ontologyId: "COMMIT-1",
  });
  expect(form.get("file")).toBe(file);
  expect(form.get("personId")).toBe("P-1");
  expect(form.get("taskId")).toBe("T-1");
  expect(form.get("projectId")).toBe("PRJ-1");
});
