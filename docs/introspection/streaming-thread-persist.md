# Streaming thread continuations do not persist completed turns

## Summary

**Context:** The OpenAI-compatible chat endpoint supports thread continuation by loading saved messages for a `thread_id` and appending the latest turn after non-streaming generation.

**Problem:** The streaming path reads saved thread history but returns the stream before any thread-store update happens.

**Impact:** A client can receive a successful streamed response, then send a follow-up on the same thread and resume without the streamed turn in context.

**Recommendation:** Reject `thread_id` when `stream=true` until the runtime can safely persist completed streamed turns, or wrap the stream so the final assistant text is captured and written after successful completion.

## Evidence

- `nemoguardrails/server/api.py` loads saved thread messages before both streaming and non-streaming branches.
- The streaming branch returns a `StreamingResponse` immediately.
- The datastore update runs only in the non-streaming branch after `generate_async` returns.
- `tests/server/test_threads.py` verifies continuation for non-streaming requests but does not cover streaming thread persistence.

## Options

| Option | What changes | Pros | Cons |
| ------ | ------------ | ---- | ---- |
| A | Reject requests that combine `thread_id` and `stream=true`. | Small, safe, makes the unsupported state explicit. | Removes a useful API combination until a fuller implementation lands. |
| B | Wrap the streaming iterator, accumulate assistant chunks, and write the turn after a successful stream. | Preserves the current API shape. | Must define behavior for client disconnects, mid-stream errors, metadata chunks, and output-rail interruption. |
| C | Store a pending streamed turn and finalize or mark failed at stream end. | Most recoverable for partial failures. | Requires a richer datastore contract than simple get/set. |

## Recommended Plan

1. Start with Option A if compatibility risk is urgent: return a clear 422 error for `thread_id` plus streaming.
2. If streaming thread support is required, implement Option B with explicit tests for successful stream completion, mid-stream failure, and client cancellation semantics.
3. Add coverage next to the existing thread tests so non-streaming and streaming continuation cannot drift again.

## Acceptance Criteria

- [ ] Issue is linked to this PR.
- [ ] Runtime no longer accepts successful streamed thread turns that are not persisted.
- [ ] Tests cover the selected behavior for `thread_id` with `stream=true`.
