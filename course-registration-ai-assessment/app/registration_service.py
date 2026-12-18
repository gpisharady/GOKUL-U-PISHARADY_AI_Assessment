from threading import RLock

from app.models import Registration, RegistrationStatus


class RegistrationError(ValueError):
    """Raised when a registration request is invalid."""


class CourseRegistrationService:
    """
    Minimal, in-memory implementation for one course offering.

    Policy:
    - A learner must satisfy the prerequisite to enroll or join the waitlist.
    - If a waitlisted learner is ineligible when a seat opens, retain their
      waitlist record and continue scanning for the next eligible learner.
    - A learner can have only one active registration per course.
    """

    def __init__(self, course_id: str, capacity: int, prerequisites: dict[str, bool]):
        if not isinstance(course_id, str) or not course_id.strip():
            raise RegistrationError("Course ID is required.")
        if isinstance(capacity, bool) or not isinstance(capacity, int) or capacity <= 0:
            raise RegistrationError("Capacity must be a positive integer.")
        if not isinstance(prerequisites, dict):
            raise RegistrationError("Prerequisites must be provided as a learner eligibility dictionary.")

        self.course_id = course_id
        self.capacity = capacity
        self.prerequisites = dict(prerequisites)
        self._registrations: dict[str, Registration] = {}
        self._next_waitlist_seq = 1
        self._lock = RLock()

    def enroll(self, learner_id: str) -> str:
        with self._lock:
            self._validate_learner_id(learner_id)
            existing = self._registrations.get(learner_id)
            if existing and existing.status in (
                RegistrationStatus.ENROLLED,
                RegistrationStatus.WAITLISTED,
            ):
                return f"Duplicate request: learner {learner_id} is already {existing.status.value.lower()}."

            if not self._is_eligible(learner_id):
                return f"Prerequisite not met: learner {learner_id} cannot enroll or join the waitlist."

            if self._enrolled_count() < self.capacity:
                self._registrations[learner_id] = Registration(
                    self.course_id, learner_id, RegistrationStatus.ENROLLED
                )
                self._assert_invariants()
                return f"Enrolled: learner {learner_id} in course {self.course_id}."

            self._registrations[learner_id] = Registration(
                self.course_id,
                learner_id,
                RegistrationStatus.WAITLISTED,
                self._next_waitlist_seq,
            )
            self._next_waitlist_seq += 1
            self._assert_invariants()
            return f"Waitlisted: learner {learner_id} (position {self._registrations[learner_id].waitlist_seq})."

    def drop(self, learner_id: str) -> str:
        with self._lock:
            self._validate_learner_id(learner_id)
            existing = self._registrations.get(learner_id)
            if not existing or existing.status != RegistrationStatus.ENROLLED:
                return f"Drop rejected: learner {learner_id} is not currently enrolled."

            self._registrations[learner_id] = Registration(
                self.course_id, learner_id, RegistrationStatus.DROPPED
            )
            promoted = self._promote_next_eligible()
            self._assert_invariants()
            if promoted:
                return f"Dropped: learner {learner_id}. Promoted learner {promoted}."
            return f"Dropped: learner {learner_id}. No eligible waitlisted learner to promote."

    def _promote_next_eligible(self) -> str | None:
        waiting = sorted(
            (r for r in self._registrations.values()
             if r.status == RegistrationStatus.WAITLISTED),
            key=lambda r: r.waitlist_seq,
        )
        for registration in waiting:
            if self._is_eligible(registration.learner_id):
                self._registrations[registration.learner_id] = Registration(
                    self.course_id,
                    registration.learner_id,
                    RegistrationStatus.ENROLLED,
                )
                return registration.learner_id
        return None

    def set_prerequisite(self, learner_id: str, met: bool) -> None:
        with self._lock:
            self._validate_learner_id(learner_id)
            self.prerequisites[learner_id] = bool(met)

    def get_registration(self, learner_id: str) -> Registration | None:
        with self._lock:
            return self._registrations.get(learner_id)

    def list_registrations(self) -> list[Registration]:
        with self._lock:
            return sorted(
                self._registrations.values(),
                key=lambda r: (
                    0 if r.status == RegistrationStatus.ENROLLED else
                    1 if r.status == RegistrationStatus.WAITLISTED else 2,
                    r.waitlist_seq if r.waitlist_seq is not None else 0,
                    r.learner_id,
                ),
            )

    def _is_eligible(self, learner_id: str) -> bool:
        return self.prerequisites.get(learner_id, False)

    def _enrolled_count(self) -> int:
        return sum(
            r.status == RegistrationStatus.ENROLLED
            for r in self._registrations.values()
        )

    @staticmethod
    def _validate_learner_id(learner_id: str) -> None:
        if not isinstance(learner_id, str) or not learner_id.strip():
            raise RegistrationError("Learner ID is required.")

    def _assert_invariants(self) -> None:
        enrolled = self._enrolled_count()
        assert enrolled <= self.capacity, "Enrollment exceeds course capacity."
        active = [
            r.learner_id for r in self._registrations.values()
            if r.status in (RegistrationStatus.ENROLLED, RegistrationStatus.WAITLISTED)
        ]
        assert len(active) == len(set(active)), "Duplicate active registrations detected."
        waiting_sequences = [
            r.waitlist_seq for r in self._registrations.values()
            if r.status == RegistrationStatus.WAITLISTED
        ]
        assert all(seq is not None for seq in waiting_sequences)
        assert len(waiting_sequences) == len(set(waiting_sequences))
