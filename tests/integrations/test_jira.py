import json
from pathlib import Path

import pytest

from app.integrations.jira import UnsupportedJiraIssueType, map_jira_event


def load_issue() -> dict:
    return json.loads(Path("tests/fixtures/jira_issue.json").read_text())


def test_story_maps_to_requirement_task_and_assignment() -> None:
    batch = map_jira_event(load_issue())

    classes = {entity.ontology_class for entity in batch.entities}
    assert classes == {"ProductProject", "Developer", "RequirementTask"}
    assert any(command.relationship.value == "assignedTo" for command in batch.relationships)
    assert any(command.relationship.value == "belongsToProject" for command in batch.relationships)


def test_unknown_jira_type_is_rejected() -> None:
    payload = load_issue()
    payload["issue"]["type"] = "Spreadsheet"

    with pytest.raises(UnsupportedJiraIssueType):
        map_jira_event(payload)
