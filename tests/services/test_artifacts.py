from io import BytesIO
from unittest.mock import Mock

from app.models.entities import CodeCommit
from app.services.artifacts import ArtifactService


class ImmediateCoordinator:
    def execute(self, **kwargs):
        return kwargs["graph_write"]()


def test_upload_hashes_file_and_creates_ontology_links(tmp_path) -> None:
    graph = Mock()
    validator = Mock()
    service = ArtifactService(
        graph=graph,
        validator=validator,
        coordinator=ImmediateCoordinator(),
        upload_dir=tmp_path,
        max_upload_bytes=1024,
    )
    metadata = CodeCommit(ontologyId="COMMIT-1", name="commit")

    result = service.upload(
        metadata=metadata,
        stream=BytesIO(b"abc"),
        filename="source.py",
        media_type="text/x-python",
        person_id="P-1",
        task_id="T-1",
        project_id="PRJ-1",
        idempotency_key="upload-1",
    )

    assert result["fileHash"] == "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
    assert (tmp_path / "COMMIT-1-source.py").read_bytes() == b"abc"
    assert graph.link.call_count == 3
    validator.validate_new_subject_relationship.assert_any_call("CodeCommit", "COMMIT-1", "createdBy", "P-1")
    validator.validate_new_subject_relationship.assert_any_call("CodeCommit", "COMMIT-1", "artifactForTask", "T-1")
    validator.validate_new_subject_relationship.assert_any_call("CodeCommit", "COMMIT-1", "belongsToProject", "PRJ-1")
