import os
import warnings
from contextlib import nullcontext
from typing import Optional

_INTROSPECTION_CONFIGURED = False
_INTROSPECTION_CLIENT = None


def setup_introspection(service_name: str = "nemoguardrails") -> None:
    """Configure Introspection tracing when credentials are available."""
    global _INTROSPECTION_CONFIGURED

    if _INTROSPECTION_CONFIGURED or not os.getenv("INTROSPECTION_TOKEN"):
        return

    try:
        from introspection_sdk import IntrospectionSpanProcessor
        from opentelemetry import trace
        from opentelemetry.sdk.trace import TracerProvider
        from opentelemetry.trace import NoOpTracerProvider
    except ImportError as exc:
        warnings.warn(
            "INTROSPECTION_TOKEN is set but Introspection tracing dependencies are not installed. "
            "Install nemoguardrails[tracing] to export traces to Introspection.",
            UserWarning,
            stacklevel=2,
        )
        _INTROSPECTION_CONFIGURED = True
        return

    provider = trace.get_tracer_provider()
    if provider is None or isinstance(provider, NoOpTracerProvider):
        provider = TracerProvider()
        trace.set_tracer_provider(provider)

    provider.add_span_processor(IntrospectionSpanProcessor(service_name=service_name))
    _INTROSPECTION_CONFIGURED = True


def introspection_context(
    *,
    conversation_id: Optional[str] = None,
    agent_name: str = "Guardrails Runtime",
):
    """Return a context manager that attaches Introspection GenAI context when available."""
    if not os.getenv("INTROSPECTION_TOKEN"):
        return nullcontext()

    try:
        from introspection_sdk import IntrospectionClient
    except ImportError:
        return nullcontext()

    global _INTROSPECTION_CLIENT
    if _INTROSPECTION_CLIENT is None:
        _INTROSPECTION_CLIENT = IntrospectionClient()

    agent_context = _INTROSPECTION_CLIENT.set_agent(agent_name)
    conversation_context = (
        _INTROSPECTION_CLIENT.set_conversation(conversation_id) if conversation_id else nullcontext()
    )

    class _Context:
        def __enter__(self):
            agent_context.__enter__()
            conversation_context.__enter__()
            return self

        def __exit__(self, exc_type, exc, traceback):
            conversation_context.__exit__(exc_type, exc, traceback)
            agent_context.__exit__(exc_type, exc, traceback)

    return _Context()
