from datetime import date
from unittest.mock import Mock

from app.models.commands import WorkLogSubmission
from app.models.entities import WorkLog
from app.services.artifacts import ArtifactService


class ImmediateCoordinator:
    def execute(self, **kwargs):
        return kwargs["graph_write"]()


def test_submit_work_log_validates_hours_and_creates_links(tmp_path) -> None:
    graph = Mock()
    validator = Mock()
    service = ArtifactService(
        graph=graph,
        validator=validator,
        coordinator=ImmediateCoordinator(),
        upload_dir=tmp_path,
        max_upload_bytes=1024,
    )
    submission = WorkLogSubmission(
        workLog=WorkLog(
            ontologyId="WL-1",
            name="coding",
            loggedHours=6,
            workDate=date(2026, 7, 17),
        ),
        personId="P-1",
        taskId="T-1",
        projectId="PRJ-1",
    )

    result = service.submit_work_log(submission, "worklog-1")

    assert result["ontologyClass"] == "WorkLog"
    validator.validate_work_log.assert_called_once_with("P-1", date(2026, 7, 17), 6)
    assert graph.link.call_count == 3
