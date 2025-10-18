import os
import time
from datetime import datetime
import wrapt

# Only enable tracing if explicitly requested
TRACING_ENABLED = os.getenv("LLM_OBSERVABILITY_ENABLED", "0") == "1"

if TRACING_ENABLED:
    print("=" * 80)
    print("LLM Observability: ENABLED")
    print("=" * 80)


def log_trace(message):
    """Log tracing information with timestamp"""
    if TRACING_ENABLED:
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]
        print(f"[{timestamp}] [TRACE] {message}")


def wrap_openai_chat_completions():
    """Monkeypatch OpenAI chat completions to record token usage"""
    try:
        from openai.resources.chat import completions

        original_create = completions.Completions.create

        @wrapt.decorator
        def traced_create(wrapped, instance, args, kwargs):
            start_time = time.time()

            # Extract model info
            model = kwargs.get('model', 'unknown')
            messages = kwargs.get('messages', [])

            log_trace("OpenAI API Call Started")
            log_trace(f"  Model: {model}")
            log_trace(f"  Messages: {len(messages)} message(s)")

            # Log message details
            for idx, msg in enumerate(messages):
                role = msg.get('role', 'unknown')
                content = msg.get('content', '')
                content_preview = content[:100] + "..." if len(content) > 100 else content
                log_trace(f"    [{idx}] {role}: {content_preview}")

            # Call original function
            response = wrapped(*args, **kwargs)

            # Record metrics
            duration = time.time() - start_time

            # Extract token usage
            usage = response.usage if hasattr(response, 'usage') else None
            if usage:
                log_trace("OpenAI API Call Completed")
                log_trace(f"  Duration: {duration:.3f}s")
                log_trace(f"  Input Tokens: {usage.prompt_tokens}")
                log_trace(f"  Output Tokens: {usage.completion_tokens}")
                log_trace(f"  Total Tokens: {usage.total_tokens}")

                # Calculate estimated cost (approximate pricing for gpt-4o-mini)
                input_cost = usage.prompt_tokens * 0.00015 / 1000  # $0.15 per 1M tokens
                output_cost = usage.completion_tokens * 0.0006 / 1000  # $0.60 per 1M tokens
                total_cost = input_cost + output_cost
                log_trace(f"  Estimated Cost: ${total_cost:.6f}")

            # Log response preview
            if hasattr(response, 'choices') and len(response.choices) > 0:
                content = response.choices[0].message.content
                content_preview = content[:150] + "..." if len(content) > 150 else content
                log_trace(f"  Response: {content_preview}")

            log_trace("-" * 80)

            return response

        completions.Completions.create = traced_create(original_create)
        log_trace("OpenAI chat.completions.create patched successfully")

    except ImportError:
        log_trace("OpenAI library not found, skipping patch")
    except Exception as e:
        log_trace(f"Error patching OpenAI: {e}")


def wrap_requests_session():
    """Monkeypatch requests.Session to record HTTP calls"""
    try:
        import requests

        original_request = requests.Session.request

        @wrapt.decorator
        def traced_request(wrapped, instance, args, kwargs):
            start_time = time.time()

            # Extract request info
            method = args[0] if len(args) > 0 else kwargs.get('method', 'UNKNOWN')
            url = args[1] if len(args) > 1 else kwargs.get('url', 'unknown')

            log_trace("HTTP Request Started")
            log_trace(f"  Method: {method}")
            log_trace(f"  URL: {url}")

            # Call original function
            response = wrapped(*args, **kwargs)

            # Record metrics
            duration = time.time() - start_time

            log_trace("HTTP Request Completed")
            log_trace(f"  Status: {response.status_code}")
            log_trace(f"  Duration: {duration:.3f}s")

            # Log response size if available
            if hasattr(response, 'content'):
                log_trace(f"  Response Size: {len(response.content)} bytes")

            log_trace("-" * 80)

            return response

        requests.Session.request = traced_request(original_request)
        log_trace("requests.Session.request patched successfully")

    except ImportError:
        log_trace("requests library not found, skipping patch")
    except Exception as e:
        log_trace(f"Error patching requests: {e}")


# Apply patches when module is loaded
if TRACING_ENABLED:
    wrap_openai_chat_completions()
    wrap_requests_session()
    print("=" * 80)
    print()
