import pytest

from app.models import RegistrationStatus
from app.registration_service import CourseRegistrationService, RegistrationError


@pytest.fixture
def service():
    return CourseRegistrationService(
        course_id="C101",
        capacity=2,
        prerequisites={
            "L1": True, "L2": True, "L3": True,
            "L4": True, "L5": False, "L6": True,
        },
    )


def test_enroll_when_capacity_available(service):
    assert service.enroll("L1").startswith("Enrolled")
    assert service.get_registration("L1").status == RegistrationStatus.ENROLLED


def test_eligible_learner_joins_waitlist_when_full(service):
    service.enroll("L1")
    service.enroll("L2")
    assert service.enroll("L3").startswith("Waitlisted")
    assert service.get_registration("L3").waitlist_seq == 1


def test_duplicate_enrollment_does_not_create_second_record(service):
    service.enroll("L1")
    result = service.enroll("L1")
    assert result.startswith("Duplicate request")
    assert len([r for r in service.list_registrations() if r.learner_id == "L1"]) == 1


def test_ineligible_learner_cannot_enroll_or_waitlist(service):
    result = service.enroll("L5")
    assert result.startswith("Prerequisite not met")
    assert service.get_registration("L5") is None


def test_drop_promotes_earliest_eligible_waitlisted_learner(service):
    service.enroll("L1")
    service.enroll("L2")
    service.enroll("L3")
    service.enroll("L4")
    result = service.drop("L1")
    assert "Promoted learner L3" in result
    assert service.get_registration("L3").status == RegistrationStatus.ENROLLED
    assert service.get_registration("L4").status == RegistrationStatus.WAITLISTED


def test_ineligible_waitlisted_learner_is_skipped_but_retained(service):
    service.set_prerequisite("L5", True)
    service.enroll("L1")
    service.enroll("L2")
    service.enroll("L5")  # waitlist position 1 while eligible
    service.enroll("L3")  # waitlist position 2
    service.set_prerequisite("L5", False)
    service.drop("L1")
    assert service.get_registration("L5").status == RegistrationStatus.WAITLISTED
    assert service.get_registration("L3").status == RegistrationStatus.ENROLLED


def test_ineligible_learner_cannot_be_promoted(service):
    service.enroll("L1")
    service.enroll("L2")
    service.enroll("L3")
    service.set_prerequisite("L3", False)
    result = service.drop("L1")
    assert "No eligible waitlisted learner" in result
    assert service.get_registration("L3").status == RegistrationStatus.WAITLISTED


def test_drop_non_enrolled_or_repeated_drop_is_rejected(service):
    service.enroll("L1")
    assert service.drop("L1").startswith("Dropped")
    assert service.drop("L1").startswith("Drop rejected")


def test_invalid_learner_id_is_rejected(service):
    with pytest.raises(RegistrationError, match="Learner ID is required"):
        service.enroll(" ")


def test_invalid_course_capacity_is_rejected():
    with pytest.raises(RegistrationError, match="positive integer"):
        CourseRegistrationService("C101", 0, {})


def test_capacity_never_exceeded(service):
    for learner in ("L1", "L2", "L3", "L4"):
        service.enroll(learner)
    enrolled = [
        r for r in service.list_registrations()
        if r.status == RegistrationStatus.ENROLLED
    ]
    assert len(enrolled) == 2


def test_duplicate_waitlist_request_does_not_create_second_entry(service):
    service.enroll("L1")
    service.enroll("L2")
    first = service.enroll("L3")
    second = service.enroll("L3")
    assert first.startswith("Waitlisted")
    assert second.startswith("Duplicate request")
    assert service.get_registration("L3").waitlist_seq == 1
    assert len([r for r in service.list_registrations()
                if r.learner_id == "L3"]) == 1


def test_dropped_learner_can_enroll_again_if_eligible(service):
    service.enroll("L1")
    assert service.drop("L1").startswith("Dropped")
    assert service.enroll("L1").startswith("Enrolled")
    assert service.get_registration("L1").status == RegistrationStatus.ENROLLED


def test_blank_course_id_is_rejected():
    with pytest.raises(RegistrationError, match="Course ID is required"):
        CourseRegistrationService("   ", 2, {})


def test_non_string_course_id_is_rejected():
    with pytest.raises(RegistrationError, match="Course ID is required"):
        CourseRegistrationService(None, 2, {})


def test_boolean_capacity_is_rejected():
    with pytest.raises(RegistrationError, match="positive integer"):
        CourseRegistrationService("C101", True, {})


def test_non_dictionary_prerequisites_are_rejected():
    with pytest.raises(RegistrationError, match="eligibility dictionary"):
        CourseRegistrationService("C101", 2, None)


def test_none_learner_id_is_rejected(service):
    with pytest.raises(RegistrationError, match="Learner ID is required"):
        service.enroll(None)


def test_concurrent_enrollment_never_exceeds_capacity():
    from concurrent.futures import ThreadPoolExecutor

    learner_ids = [f"STU{i:03d}" for i in range(30)]
    eligibility = {learner_id: True for learner_id in learner_ids}
    concurrent_service = CourseRegistrationService("C-CONCURRENT", 5, eligibility)

    with ThreadPoolExecutor(max_workers=15) as executor:
        results = list(executor.map(concurrent_service.enroll, learner_ids))

    registrations = concurrent_service.list_registrations()
    enrolled = [r for r in registrations if r.status == RegistrationStatus.ENROLLED]
    waitlisted = [r for r in registrations if r.status == RegistrationStatus.WAITLISTED]
    sequences = [r.waitlist_seq for r in waitlisted]

    assert len(enrolled) == 5
    assert len(waitlisted) == 25
    assert len(set(sequences)) == 25
    assert all(result.startswith(("Enrolled", "Waitlisted")) for result in results)


def test_waitlist_order_is_preserved_after_skipping_ineligible_learner(service):
    service.set_prerequisite("L5", True)
    service.enroll("L1")
    service.enroll("L2")
    service.enroll("L5")  # first in queue
    service.enroll("L3")  # second in queue
    service.enroll("L4")  # third in queue

    service.set_prerequisite("L5", False)
    service.drop("L1")

    assert service.get_registration("L5").status == RegistrationStatus.WAITLISTED
    assert service.get_registration("L3").status == RegistrationStatus.ENROLLED
    assert service.get_registration("L4").status == RegistrationStatus.WAITLISTED
