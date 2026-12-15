#!/usr/bin/env python3
"""
lf_trace.py — opt-in Langfuse tracing for the edit-premiere LLM calls.

WHAT: auto-instruments the Anthropic SDK so every client.messages.create(...) in this skill
shows up in Langfuse as a generation — full system prompt, input messages, JSON output, token
counts, latency and cost. That is exactly the view you want for tuning the prompts (SYSTEM_A,
the design-author stack in plan_broll, the fact-check gate, the news judge, brand + rank vision
prompts): see what went in, see what came out, version + replay it.

GROUPING: every LLM call in one reel build is tied to ONE Langfuse SESSION via the shared
REEL_SESSION env var (exported once by make_reel_premiere.sh), so the whole chain across the
separate Python processes — plan_broll -> fetch_news -> review_designs -> verify_brand ->
rank_styles — reads as a single clickable timeline. Each process is tagged with its stage
(the script filename) so you can filter to one step.

SAFE BY DEFAULT: a complete NO-OP unless LANGFUSE_PUBLIC_KEY is set AND the langfuse +
opentelemetry-instrumentation-anthropic packages import. Everything is wrapped so it can NEVER
raise into the host script — if tracing can't start, the pipeline runs exactly as before,
untraced. There is zero added latency on the no-op path.

USE: each LLM-calling script imports this once near the top:  import lf_trace  # noqa
(importing runs init(); it is idempotent, so importing from several modules is fine).

BACKEND: set these in the env (the code is identical for self-hosted vs cloud):
  LANGFUSE_PUBLIC_KEY=pk-lf-...
  LANGFUSE_SECRET_KEY=sk-lf-...
  LANGFUSE_BASE_URL=http://localhost:3001          # self-hosted; or https://us.cloud.langfuse.com
"""
import os
import sys
import atexit

_STARTED = False


def _flush(client):
    try:
        client.flush()
    except Exception:
        pass


def _make_session_processor(SpanProcessor, session, stage):
    """Build an OTel SpanProcessor that stamps the Langfuse session id + stage tag on EVERY span
    at start. Process-global by design: plan_broll authors designs in a ThreadPoolExecutor and a
    contextvar-based approach (propagate_attributes) does NOT cross into worker threads, so the
    parallel design-author calls would lose their session. Stamping in on_start runs in whatever
    thread creates the span, so every call — sequential or parallel — is grouped. Subclasses the
    real SpanProcessor so it satisfies the full OTel hook surface (on_start/on_end/_on_ending/...)."""

    class _SessionStamp(SpanProcessor):
        def on_start(self, span, parent_context=None):
            try:
                span.set_attribute("langfuse.session.id", session)
                if stage:
                    span.set_attribute("langfuse.trace.tags", [stage])
            except Exception:
                pass

        def on_end(self, span):
            pass

        def shutdown(self):
            pass

        def force_flush(self, timeout_millis=30000):
            return True

    return _SessionStamp()


def init():
    """Auto-instrument Anthropic + wire session grouping. Idempotent; exception-proof; no-op
    when LANGFUSE_PUBLIC_KEY is unset or the packages aren't installed."""
    global _STARTED
    if _STARTED:
        return
    _STARTED = True
    if not os.environ.get("LANGFUSE_PUBLIC_KEY"):
        return  # tracing not configured -> silent no-op, pipeline unchanged
    # Capture the prompt/response CONTENT (the whole point). It's on by default in the
    # OpenLLMetry Anthropic instrumentation; set it explicitly so a stray env can't strip it.
    os.environ.setdefault("TRACELOOP_TRACE_CONTENT", "true")
    try:
        from langfuse import get_client
        from opentelemetry.instrumentation.anthropic import AnthropicInstrumentor
        from opentelemetry import trace as otel_trace
        from opentelemetry.sdk.trace import SpanProcessor
    except Exception as e:
        print(f"[lf_trace] langfuse/instrumentation not installed -> untraced ({e})", file=sys.stderr)
        return
    try:
        client = get_client()
        AnthropicInstrumentor().instrument()
        session = os.environ.get("REEL_SESSION") or "adhoc"
        stage = os.path.basename(sys.argv[0] or "python")
        if stage.endswith(".py"):
            stage = stage[:-3]
        tp = otel_trace.get_tracer_provider()
        if hasattr(tp, "add_span_processor"):
            tp.add_span_processor(_make_session_processor(SpanProcessor, session, stage))
        atexit.register(lambda: _flush(client))
        print(f"[lf_trace] Langfuse tracing ON  session={session}  stage={stage}", file=sys.stderr)
    except Exception as e:
        print(f"[lf_trace] tracing init failed -> untraced ({e})", file=sys.stderr)


init()
