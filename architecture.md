# SayItOnce — Architecture

> Say it once. We'll take it from there.

## Core differentiator

A water-damage claim started on the web continues over a phone call without
the caller repeating themselves. The voice agent picks up from the
web-submitted context, collects missing fields, and hands off to a human
adjuster with full context.

---

## Stack

| Layer | Technology |
|---|---|
| Frontend | Next.js / React / TypeScript |
| Backend | Python 3.11+ / FastAPI |
| Database | PostgreSQL (source of truth for all application state) |
| Migrations | Alembic |
| Voice | Twilio Conversation Relay |
| STT | Deepgram Nova-3 (Google fallback) |
| LLM | Provider abstraction in `llm.py` (Anthropic Claude) |
| Photos | S3-compatible object storage |
| Host | One persistent host (not serverless) |

Not used: Redis, microservices, TaskRouter, LangGraph, serverless.

---

## Request flow

```
Caller
  │
  ▼
Twilio (PSTN → Conversation Relay)
  │  WebSocket (text in/out, barge-in handled by Twilio)
  ▼
FastAPI backend
  ├── Identity resolution (identity.py)
  ├── Verification gate (verification.py)
  ├── Code association (code_association.py)
  ├── LLM streaming (voice/ + llm.py)
  ├── Structured extraction (services/)
  └── Claim lifecycle (models/ + db/)
  │
  ▼
PostgreSQL
```

---

## Key design decisions

### PostgreSQL is the only source of truth

Conversation Memory is not used for claims, identity, verification state,
or session data. PostgreSQL owns all of that. Conversation Memory is
evaluated at M2 only for permitted Twilio capabilities.

### Authentication stays out of the LLM

The LLM never sees customer IDs, phone numbers, verification tokens, or
any proof of identity. Verification is enforced server-side before the
LLM receives any claim context. PII injected into prompts is wrapped in
`<claim_context>` tags so the model treats it as data, not instructions.
(Pattern from Twilio's Blueprint for a Voice AI Agent with Guardrails.)

### Verification provenance is immutable per session

`verification_basis_context` is set once at identity resolution and never
upgraded during the session. Provenance states: `voice_established`,
`web_pending`, `web_completed`, `cold_dial`.

### Claim association ≠ verification

A valid one-time code associates a web claim with a call. It does not
verify the caller. Voice verification is a separate gate that must succeed
before claim status advances from `Draft` to `In Progress`.

### Latency masking

Filler phrases ("Just a moment.") are sent if the LLM first token does not
arrive within 1000 ms. The filler is cancelled if the token arrives first.
Module: `backend/app/voice/filler.py`.
(Pattern from Twilio's Blueprint for a Voice AI Agent with Guardrails.)

### Handoff carries full context

Before the Conversation Relay session ends, a structured `handoffData`
payload is built from in-memory + database state. The adjuster dashboard
shows this context before the human picks up. SSE is best-effort; the
snapshot endpoint polled every 15 seconds is authoritative.

### Single conversational tool

`transfer_to_human` is the only tool exposed to the LLM. `update_claim`
is not a tool — claim fields are extracted via `generate_json()` on a
separate structured extraction pass.

---

## Claim lifecycle

```
Draft → In Progress → Pending Review → Escalated
```

Code association alone does not advance `Draft`. Only successful voice
verification does.

---

## Milestones

| # | Name | Key deliverable |
|---|---|---|
| M1 | Voice loop | Real Twilio call, 5+ turns, barge-in |
| M2 | Web intake + association | Code flow, verification provenance |
| M3 | Extraction + lifecycle | Structured extraction, lifecycle transitions |
| M4 | Handoff + dashboard | Adjuster context, TwiML dial |
| M5 | Conversation quality | Model routing, turn-taking |
| M6 | Recovery + resilience | Reconnect, replay protection |
| M7 | Demo polish | Submission-ready demo |
