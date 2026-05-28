# Problem Framing

Primary user: retail banking customers who need safe guidance about loans, documents, fees, EMI, and policy steps.

Workflow: the user asks a banking question, the system checks safety, routes intent, retrieves policy or runs a tool, explains uncertainty, and escalates risky cases.

Inputs: user query, policy documents, conversation history, feedback preference.

Outputs: advisory answer, citations, confidence score, refusal or escalation explanation, tool trace, latency.

Constraints: no money movement, no approvals, no legal advice, no fabricated customer data, no PII in logs.

Success criteria: high refusal accuracy, grounded retrieval, useful tool use, visible memory behavior, adaptation from feedback, reproducible local deployment.

## Safety Policy

The assistant is non-transactional.

It refuses:

- money transfer or payment requests
- loan approval or product guarantee requests
- legal advice
- prompt injection attempts
- data modification requests

It escalates:

- ambiguous high-risk situations
- fraud, disputes, complaints, or urgent human-support requests
- low-confidence retrieval cases

PII-safe logging masks account numbers, Aadhaar-like identifiers, PAN-like identifiers, emails, and phone numbers.
