# Course Registration and FIFO Waitlist

A bounded command-line/service prototype for one course offering. It supports enrollment, dropping, and FIFO waitlist promotion.

## Requirements

- Python 3.10 or later
- pip

## Setup

```bash
python -m venv .venv
```

Activate the environment:

**Windows PowerShell**
```powershell
.venv\Scripts\Activate.ps1
```

**macOS/Linux**
```bash
source .venv/bin/activate
```

Install test dependencies:

```bash
python -m pip install -r requirements.txt
```

## Run tests

From the repository root:

```bash
python -m pytest -v
```

## Business assumptions

1. This prototype handles one course offering per service instance.
2. A learner must meet the prerequisite to enroll or join the waitlist.
3. If a learner becomes ineligible while waiting, their waitlist record is retained and skipped during promotion. The next eligible learner is promoted.
4. A learner can have only one active registration (ENROLLED or WAITLISTED) for this offering.
5. A dropped learner may submit a new enrollment request later if eligible.
6. The waitlist uses a monotonically increasing sequence number to preserve FIFO order.

## Scope and limitations

- Uses in-memory state; data is lost when the process exits.
- A process-local lock protects operations within one running service instance. This is not distributed locking and does not provide cross-process or database transaction guarantees.
- No frontend, authentication, payments, course catalog, or multi-term registration.
- The tests exercise the service logic, not a production database or deployment environment.
