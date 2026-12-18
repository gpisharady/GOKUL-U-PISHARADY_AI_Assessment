# AI-Assisted Engineering Usage Record
## Project: Course Registration and FIFO Waitlist

This record tracks actual AI-assisted activities in this project. It distinguishes generated suggestions from checks that have actually been run. Update the verification status whenever additional work is completed.

## 1. AI tools

| Tool | Use |
|---|---|
| ChatGPT (GPT-6) | Requirement analysis, architecture discussion, code generation/review, test planning, and documentation |
| Python | Running the application tests |
| Pytest | Automated test execution |
| Visual Studio Code | Intended local editing environment |

## 2. Prompt and activity log

### Activity 1 — Assessment analysis

**User prompt:** "Analyse ad tell me what to do? can we implement this using mainframe? Also, can we implement using mainframe? if yes how can we add it in git hub repo"

**AI response summary:** Analysed the assessment as a bounded course enrollment, drop, and FIFO waitlist-promotion feature. Explained a possible COBOL/DB2 implementation and proposed a GitHub repository structure.

**Decision:** Mainframe was considered feasible, but not selected for the first prototype because the assessment allows a minimal in-memory service when no starter project is supplied.

**Files/decisions informed:** Initial architecture and technology choice.

**Verification:** Compared the proposed scope with the assessment PDF.

### Activity 2 — Language selection

**User prompt:** "One more thing, this assessment is for checking AI prompt knowlege, so will it be fine, if I use python, even though I do not know python"

**AI response summary:** Compared Python and COBOL/DB2 and recommended Python for a small, testable prototype, provided the developer reviews and understands the generated code.

**Decision:** Accepted Python with an in-memory store and pytest.

**Files/decisions informed:** Project structure, `requirements.txt`, and design approach.

**Verification:** Checked against the assessment's allowance for a small service or CLI prototype with in-memory storage.

### Activity 3 — Initial implementation request

**User prompt:** "Let us start building the project."

**AI response summary:** Generated the initial Python service, data model, pytest tests, README, design specification, AI usage record, and limitations document. The first implementation included enrollment, drop, eligibility checks, duplicate prevention, FIFO promotion, and a process-local re-entrant lock.

**Decision:** Used as an initial draft, not treated as production-ready or independently verified merely because it was generated.

**Files affected:** `app/models.py`, `app/registration_service.py`, `tests/test_registration_service.py`, `requirements.txt`, `README.md`, `docs/DESIGN.md`, `docs/AI_USAGE.md`, and `docs/LIMITATIONS.md`.

**Verification:** The initial test suite was executed in the project-generation environment. The initial run reported 11 passing tests. Local execution by the candidate remains necessary.

### Activity 4 — Requirements gap review

**User prompt:** "Does this zip have all the requirements mentioned in the document?"

**AI response summary:** Compared the project against the assessment and identified the need for stronger concurrency testing, expanded invalid-input coverage, actual AI-use evidence, and a final review.

**Decision:** Accepted the identified gaps as follow-up work.

**Files/decisions informed:** Test plan, AI usage record, and project completion checklist.

**Verification:** Compared the gap list with the assessment acceptance criteria and deliverables.

### Activity 5 — AI usage documentation

**User prompt:** "Give me this."

**AI response summary:** Drafted a structured AI usage record containing prompt summaries, decisions, affected files, and verification status.

**Decision:** Used as the basis for this document. Claims were kept separate from pending verification.

**Files affected:** `docs/AI_USAGE.md`.

**Verification:** This record was updated to include the actual prompts visible in the project conversation.

### Activity 6 — Code review and additional tests

**User prompt:** "Please proceed."

**AI response summary:** Continued the previously agreed work: reviewed input validation and test coverage, strengthened constructor validation, added tests for duplicate waitlist requests, re-enrollment after dropping, malformed inputs, and concurrent enrollment, and improved waitlist-policy test coverage.

**Decision:** Changes were applied to the working project. They remain subject to candidate review and local execution.

**Files affected:** `app/registration_service.py`, `tests/test_registration_service.py`, and `docs/AI_USAGE.md`.

**Verification:** Record the actual test command, date, pass/fail count, and any environment details after running the suite locally.

## 3. AI suggestion decisions

| Suggestion | Decision | Reason |
|---|---|---|
| Use Python for the prototype | Accepted | Keeps the bounded implementation simple |
| Use an in-memory store | Accepted | Explicitly permitted if no starter project is supplied |
| Separate enrollment, drop, and promotion behavior | Accepted | Maps to the required business operations |
| Use monotonically increasing waitlist sequence numbers | Accepted | Supports FIFO ordering |
| Retain and skip a learner who becomes ineligible while waiting | Accepted as the documented policy | Makes the eligibility policy explicit and consistent |
| Use a process-local lock | Accepted with limitation documented | Serializes calls within one service instance only |
| Add a dedicated concurrency test | Accepted | Provides evidence for the in-process synchronization behavior |
| Add a CLI | Deferred | Not required by the assessment; tests exercise the service boundary |

## 4. Verification evidence

### Test command

```bash
python -m pytest -v
```

### Latest test result

**Status:** Pending candidate's local execution.

**Environment:** Record Python version and operating system after local execution.

**Result:** Record the exact number of passed, failed, and skipped tests. Do not claim a pass unless the command completes successfully.

### Manual review checklist

- [ ] I can explain the enrollment flow.
- [ ] I can explain how FIFO sequence numbers are assigned.
- [ ] I can explain why ineligible waitlisted learners are retained and skipped.
- [ ] I reviewed duplicate enrollment and repeated-drop behavior.
- [ ] I reviewed the locking behavior and understand its process-local limitation.
- [ ] I ran the complete test suite locally.
- [ ] I investigated and fixed or documented every failing test.
- [ ] I can explain each test and what defect it is intended to catch.

## 5. Human review and responsibility

AI-generated code is a starting point. Before submission, the developer must inspect the source, understand the control flow, verify the acceptance criteria, run the tests, and decide whether each implementation choice is appropriate.

The final submission should include the actual test output and any corrections made during review. No claim of independent verification should be made solely because AI generated a test or reported a result.

## 6. Known limitations

- State is held in memory and is lost when the process exits.
- The lock coordinates threads sharing one service instance; it does not coordinate multiple processes or machines.
- The project does not include a production database, frontend, authentication, payments, or deployment.
- Prerequisite status is supplied to the service rather than retrieved from an external academic system.

See `docs/LIMITATIONS.md` and `docs/DESIGN.md` for additional detail.
