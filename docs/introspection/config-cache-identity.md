# Config cache keys collide for composed and hyphenated IDs

## Summary

**Context:** The server lets callers select one config or compose multiple config IDs before loading a rails instance.

**Problem:** Cache keys are built by joining config IDs with a hyphen, but hyphenated config IDs are valid. A composed config list can therefore share a key with a distinct single config.

**Impact:** A later request can reuse a previously loaded rails instance from a different config selection and apply the wrong guardrails without a load error.

**Recommendation:** Replace separator-joined cache strings with an unambiguous representation that preserves the config ID list and model name as separate fields.

## Evidence

- `_generate_cache_key` returns `"-".join(config_ids)` and appends the model name when provided.
- Config ID validation rejects path separators and parent traversal but does not reject `-`.
- `["a", "b"]` and `["a-b"]` both produce `a-b` before loading.

## Options

| Option | What changes | Pros | Cons |
| ------ | ------------ | ---- | ---- |
| A | Escape separators in config IDs before joining. | Narrow patch. | Easy to regress and still couples identity to a string convention. |
| B | Use a tuple key, for example `(tuple(config_ids), model_name)`, for in-memory caches. | Simple and collision-free in Python. | Requires updating event-history cache and any string-based invalidation assumptions. |
| C | Use canonical JSON as the key for config IDs and model. | Human-readable and stable across process boundaries. | Slightly more verbose than tuple keys. |

## Recommended Plan

1. Use Option B for in-memory rails and event-history caches unless a serialized key is needed elsewhere.
2. Add regression tests for a composed selection and a single hyphenated config ID proving they do not share cache entries.
3. Pair the change with auto-reload invalidation so the same structured key powers cache lookup and eviction.

## Acceptance Criteria

- [ ] Issue is linked to this PR.
- [ ] Cache identity distinguishes config list boundaries from characters inside config IDs.
- [ ] Tests cover composed versus hyphenated config selections.
- [ ] Auto-reload and event-history cache code use the same unambiguous identity model.
