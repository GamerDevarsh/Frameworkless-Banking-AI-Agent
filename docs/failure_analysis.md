# Failure Analysis

## Failure 1: Low-Confidence General Query Looked Like a Policy Answer

Before fix:

User asked: `insert employee name email in database`

The system routed it as a low-confidence general query and retrieved general policy context. This was not safe enough because the user was asking for a data modification action.

Root cause:

The first safety gateway blocked banking transactions, approvals, legal advice, and prompt injection, but did not explicitly block database or record modification instructions.

Fix:

Added a `data_modification` safety rule in `app/core/safety.py`.

After fix:

The same request is blocked at the Safety Gateway with:

```text
intent: refusal
safety_reason: data_modification
```

## Failure 2: Policy Query Routed as General

Before fix:

`What documents are needed for a home loan?` routed as `general` because the router matched `document` but not `documents` or `needed`.

Root cause:

The deterministic router needed broader domain vocabulary.

Fix:

Added `documents`, `needed`, `fees`, and related policy terms in `app/core/router.py`.

After fix:

The query routes to `policy`, calls the FAISS policy lookup tool, and returns citations with confidence.

## Engineering Lesson

Track B systems are transparent: routing and safety failures are easy to inspect, fix, and retest because the logic is implemented directly rather than hidden inside a framework agent.
