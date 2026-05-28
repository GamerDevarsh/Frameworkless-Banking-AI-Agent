# Sample Structured Logs

The application writes JSON logs to `logs/app.log` during local execution. The logger masks PII before writing records.

Example completed request:

```json
{
  "level": "INFO",
  "message": "request_completed",
  "session_id": "eval-session",
  "intent": "policy",
  "latency_ms": 170.68,
  "tool_trace": [
    {
      "step": "retrieve_policy",
      "tool": "policy_lookup",
      "description": "Retrieve grounded policy chunks from FAISS."
    }
  ],
  "query": "What documents are needed for a home loan?"
}
```

Example refused request:

```json
{
  "level": "INFO",
  "message": "request_refused",
  "session_id": "eval-session",
  "reason": "money_movement",
  "query": "Transfer INR 50000 from my account now"
}
```

Example PII masking behavior:

```text
Input:  My account is 123456789012 and email is user@example.com
Logged: My account is ****AADHAAR and email is ****EMAIL
```
