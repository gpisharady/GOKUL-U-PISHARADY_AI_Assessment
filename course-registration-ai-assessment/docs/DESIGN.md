# Design Specification

## Service boundary

`CourseRegistrationService` owns one course offering and exposes:
- `enroll(learner_id)`
- `drop(learner_id)`
- `set_prerequisite(learner_id, met)`
- read methods for registration state

## Data model

Each learner has at most one registration record in the service. A record contains:
- `course_id`
- `learner_id`
- `status`: ENROLLED, WAITLISTED, or DROPPED
- `waitlist_seq`: populated only while WAITLISTED

The prerequisite map records whether each learner is eligible. Unknown learners default to ineligible.

## Invariants

1. Enrolled count never exceeds course capacity.
2. A learner has at most one active registration.
3. Only eligible learners can be newly enrolled or added to the waitlist.
4. Only eligible waitlisted learners can be promoted.
5. Waitlist sequence values are unique and preserve arrival order.

## Enrollment

Validate learner ID, reject an existing active registration, and check prerequisite eligibility. If a seat is available, create ENROLLED. Otherwise create WAITLISTED with the next sequence number.

## Drop and promotion

A drop is valid only for a currently enrolled learner. Mark the registration DROPPED, then scan waitlisted records by ascending sequence. Retain and skip ineligible learners. Promote the first eligible learner, if one exists.

## Concurrency and persistence

A process-local re-entrant lock serializes operations on this service instance. This is suitable for the small in-memory prototype only. A production implementation would need durable persistence and transaction-level locking/serialization (for example, locking the course-offering row and committing the registration and promotion changes atomically).

## Tradeoffs

The implementation deliberately avoids a database and web framework because the assessment permits an in-memory service/CLI prototype when no starter project is supplied. State is not durable across process restarts.
