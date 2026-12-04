"""
Latency masking filler phrases.

While the LLM is generating a response, Conversation Relay can be sent a
short filler utterance so the caller hears something instead of silence.
The filler is sent only if the first token from the LLM has not arrived
within FILLER_THRESHOLD_MS milliseconds.

Pattern sourced from Twilio's Blueprint for a Voice AI Agent with Guardrails.
"""

import random

FILLER_THRESHOLD_MS = 1000

FILLER_PHRASES = [
    "Just a moment.",
    "Let me check that for you.",
    "One second.",
    "Sure, give me just a second.",
    "Let me pull that up.",
]


def get_filler() -> str:
    return random.choice(FILLER_PHRASES)
