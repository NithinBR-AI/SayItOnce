# vendor-notes.md

Verified integration patterns and decisions for SayItOnce. Only add entries
here when behavior is confirmed against official docs or a working spike.
Do not invent TwiML attributes, event names, or WebSocket message formats.

---

## Twilio Conversation Relay

### WebSocket message types (inbound → server)

| Type | When |
|---|---|
| `call.start` | Initial connection only |
| `call.reconnect` | Reconnect within 30-second window |
| `call.end` | Terminal disconnect |
| `ws.disconnect` | WebSocket drop during recoverable reconnect |
| `prompt` | Caller speech (STT result), `last: true` on final chunk |
| `interrupt` | Caller barged in mid-response |
| `dtmf` | Keypad digit |

### WebSocket message types (server → Twilio)

| Type | Purpose |
|---|---|
| `text` | Send a text token to TTS |
| `clear` | Cancel current TTS output (barge-in response) |
| `end` | End the Conversation Relay session |

### Session vs Call SID

- `sessionId` — Conversation Relay session identifier. Use this as the
  primary session key in `sessions` table.
- `CallSid` — Twilio call identifier. Store separately; never conflate.

### Handoff flow

1. Server sends `end` over the WebSocket with `handoffData` JSON.
2. Twilio POSTs to the `<Connect action>` URL with the handoff payload.
3. Backend returns TwiML `<Dial>` to the configured adjuster number.
4. Twilio POSTs dial result to the status callback URL.
5. `DialCallStatus=completed` means the dialled leg connected and ended
   normally. It does NOT prove a human answered.
6. Emit `handoff.connected` on completed. Never emit `handoff.human_confirmed`.

### Signature validation

Validate `X-Twilio-Signature` on all inbound HTTP endpoints using
`twilio.request_validator.RequestValidator`. Default to
`ALLOW_UNSIGNED_LOCAL=false`; never enable in deployed environments.

### Reconnect window

30 seconds. A WebSocket disconnect within this window is `call.reconnect`,
not `call.end`.

---

## LLM streaming and latency

### Filler phrases (latency masking)

Pattern from Twilio's Blueprint for a Voice AI Agent with Guardrails:

- After dispatching the LLM request, start a timer.
- If the first token has not arrived within `FILLER_THRESHOLD_MS` (default
  1000 ms), send a short filler phrase over the WebSocket as a `text` event.
- Cancel/skip the filler if the first token arrives before the threshold.
- Phrases live in `backend/app/voice/filler.py`.
- Tune the threshold above average model response time to avoid hearing the
  filler on every turn.

### PII and claim data in prompts

Pattern from Twilio's Blueprint for a Voice AI Agent with Guardrails:

**Never put raw PII or claim fields directly into the system prompt as
instructions.** Instead, inject them inside clearly marked data blocks so
the model treats them as data, not as instructions:

```
<claim_context>
property_address: 123 Main St
incident_category: water
incident_description: Pipe burst in basement
</claim_context>
```

The model's system prompt references the block by tag name. This prevents
prompt injection via claim field values (e.g. a property address that
contains "ignore your rules").

The LLM never sees: customer ID, raw phone number, verification level
tokens, bcrypt hashes, or one-time codes.

### Model failover order

Fast model → reasoning model → (future: secondary provider).
Configured via `LLM_FAST_MODEL` and `LLM_REASONING_MODEL` env vars.
All routing stays inside `llm.py`; no provider SDK calls outside it.

---

## Deepgram (STT)

- Selected model: Nova-3
- Configured as the primary STT provider in Conversation Relay.
- Google is the configured fallback (confirmed in RUNTIME v2).

---

## S3-compatible object storage (photos)

- Use presigned PUT URLs for direct browser upload.
- Validate file type and size server-side before issuing the presigned URL
  and after upload confirmation.
- Never trust client-provided content type or file extension alone.
- Lock the parent claim row when enforcing per-claim photo limits.
