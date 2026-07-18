from datetime import UTC, datetime
from enum import StrEnum
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field

Percentage = Annotated[float, Field(ge=0, le=100)]
NonNegativeFloat = Annotated[float, Field(ge=0)]
NonNegativeInt = Annotated[int, Field(ge=0)]


class LifecycleStatus(StrEnum):
    ACTIVE = "Active"
    ARCHIVED = "Archived"


class PersonnelStatus(StrEnum):
    AVAILABLE = "Available"
    BUSY = "Busy"
    ON_LEAVE = "OnLeave"
    INACTIVE = "Inactive"


class ProjectStatus(StrEnum):
    PLANNED = "Planned"
    ACTIVE = "Active"
    ON_HOLD = "OnHold"
    COMPLETED = "Completed"
    CANCELLED = "Cancelled"


class TaskStatus(StrEnum):
    PROPOSED = "Proposed"
    PLANNED = "Planned"
    IN_PROGRESS = "InProgress"
    BLOCKED = "Blocked"
    IN_REVIEW = "InReview"
    COMPLETED = "Completed"
    CANCELLED = "Cancelled"


class DefectStatus(StrEnum):
    OPEN = "Open"
    CONFIRMED = "Confirmed"
    IN_PROGRESS = "InProgress"
    RESOLVED = "Resolved"
    CLOSED = "Closed"
    REJECTED = "Rejected"


class MilestoneStatus(StrEnum):
    PLANNED = "Planned"
    IN_PROGRESS = "InProgress"
    ACHIEVED = "Achieved"
    MISSED = "Missed"
    CANCELLED = "Cancelled"


class ResourceStatus(StrEnum):
    AVAILABLE = "Available"
    RESERVED = "Reserved"
    UNAVAILABLE = "Unavailable"
    RETIRED = "Retired"


class Priority(StrEnum):
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"
    CRITICAL = "Critical"


class Severity(StrEnum):
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"
    CRITICAL = "Critical"


class InferenceSeverity(StrEnum):
    INFO = "Info"
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"
    CRITICAL = "Critical"


class OntologyModel(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        populate_by_name=True,
        validate_assignment=True,
    )


def utc_now() -> datetime:
    return datetime.now(UTC)
