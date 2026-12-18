from dataclasses import dataclass
from enum import Enum


class RegistrationStatus(str, Enum):
    ENROLLED = "ENROLLED"
    WAITLISTED = "WAITLISTED"
    DROPPED = "DROPPED"


@dataclass(frozen=True)
class Registration:
    course_id: str
    learner_id: str
    status: RegistrationStatus
    waitlist_seq: int | None = None
