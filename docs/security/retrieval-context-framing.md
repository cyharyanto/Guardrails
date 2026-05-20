# Retrieval context data-only framing plan

## Problem

Retrieved chunks are currently joined as plain text and inserted into task prompts as relevant context. That makes attacker-influenced chunks look too much like prompt instructions when a deployment indexes untrusted documents.

## Recommended fix

1. Add a shared retrieval-context formatter that wraps each chunk with provenance, trust level, and explicit data-only language.
2. Escape markdown fence delimiters and known prompt/transcript markers before chunks are rendered into model-facing prompts.
3. Replace direct uses of `relevant_chunks` and `context.relevant_chunks` in bundled task prompts with the formatted value.
4. Keep `relevant_chunks_sep` available for actions that need raw chunk boundaries, but ensure model-facing prompts consume only the formatted value.
5. Add regression tests covering a retrieved chunk that contains markdown fence breaks and instruction-looking text.

## Open questions

- Whether the formatter should preserve source metadata in the existing `KnowledgeBase` chunk shape or add an optional metadata field for custom retrieval actions.
- Whether deployments that already override prompts should receive the formatted value through a new context key during a deprecation window.
