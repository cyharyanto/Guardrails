# Auto-reload misses model-qualified rails caches

## Summary

**Context:** The server caches loaded rails instances so repeated chat requests do not reload configuration from disk.

**Problem:** The chat endpoint caches entries by config selection plus model name, but the auto-reload watcher evicts only the bare config ID derived from the changed file path.

**Impact:** Operators can edit a rail configuration and see the watcher react while normal chat traffic continues using an old cached rails instance.

**Recommendation:** Treat cache identity and reload invalidation as one contract: use a structured cache key and evict every cached entry whose config selection includes the changed config.

## Evidence

- `_generate_cache_key` includes `model_name` when the chat endpoint loads rails.
- `/v1/chat/completions` always passes the request model into `_get_rails`.
- The watcher computes only the first path component and deletes that exact key from the cache.
- The event-history cache is saved under the same bare key, so preserving history must be updated alongside eviction.

## Options

| Option | What changes | Pros | Cons |
| ------ | ------------ | ---- | ---- |
| A | Keep the current string keys but delete every key that starts with the changed config pattern. | Smallest patch. | Still brittle with composed configs and separator ambiguity. |
| B | Introduce a structured cache-key helper that stores config IDs and model separately, plus an invalidation predicate. | Fixes model-qualified and composed entries together. | Requires touching cache, reload, and event-history cache code. |
| C | Disable cache reuse when auto-reload is enabled. | Simple correctness guarantee. | Higher latency and does not address cache-key ambiguity outside reload mode. |

## Recommended Plan

1. Implement Option B together with the cache-key collision fix so cache creation and invalidation share the same representation.
2. Add tests that load a config with a model-qualified cache key, simulate a file change under that config, and verify the stale instance is evicted.
3. Preserve event-history cache only for entries invalidated by the same structured key.

## Acceptance Criteria

- [ ] Issue is linked to this PR.
- [ ] Auto-reload evicts model-qualified and composed cache entries affected by the changed config.
- [ ] Event-history cache preservation still maps to the correct replacement rails instance.
- [ ] Regression tests cover model-qualified cache eviction.
