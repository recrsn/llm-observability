# LLM Observability

Example monitoring for LLM API calls and HTTP requests without modifying application code.

## Running the Example

1. Copy the example environment file:
```bash
cp .env.example .env
```

2. Add your OpenAI API key to `.env`:
```
OPENAI_API_KEY=your_openai_api_key_here
```

### Running WITHOUT observability (normal execution)

```bash
uv run main.py
```

Output:
```
Sending request to OpenAI agent...

Agent response: The capital of France is Paris.
```

### Running WITH observability (traced execution)

```bash
uv run ./tracer.sh main.py
```

Output should be similar to:
```
================================================================================
LLM Observability: ENABLED
================================================================================
[2025-01-15 10:30:45.123] [TRACE] OpenAI API Call Started
[2025-01-15 10:30:45.123] [TRACE]   Model: gpt-5-mini
[2025-01-15 10:30:45.123] [TRACE]   Messages: 2 message(s)
[2025-01-15 10:30:45.123] [TRACE]     [0] system: You are a helpful assistant.
[2025-01-15 10:30:45.123] [TRACE]     [1] user: What is the capital of France?
Sending request to OpenAI agent...
[2025-01-15 10:30:46.153] [TRACE] OpenAI API Call Completed
[2025-01-15 10:30:46.153] [TRACE]   Duration: 1.030s
[2025-01-15 10:30:46.153] [TRACE]   Input Tokens: 24
[2025-01-15 10:30:46.153] [TRACE]   Output Tokens: 7
[2025-01-15 10:30:46.153] [TRACE]   Total Tokens: 31
[2025-01-15 10:30:46.153] [TRACE]   Estimated Cost: $0.000008
[2025-01-15 10:30:46.153] [TRACE]   Response: The capital of France is Paris.
[2025-01-15 10:30:46.153] [TRACE] --------------------------------------------------------------------------------

Agent response: The capital of France is Paris.
```

## How It Works

The observability system uses Python's `sitecustomize.py` mechanism with `wrapt` to monkeypatch:

1. **OpenAI API** (`openai.resources.chat.completions.Completions.create`)
   - Intercepts chat completion requests
   - Records token usage (prompt_tokens, completion_tokens, total_tokens)
   - Calculates estimated costs
   - Logs request/response details

2. **HTTP Requests** (`requests.Session.request`)
   - Tracks HTTP method, URL, status code
   - Measures request duration
   - Records response size

The `tracer.sh` script:
- Sets `PYTHONPATH` to include the project directory
- Enables observability via `LLM_OBSERVABILITY_ENABLED=1` environment variable
- Runs your Python application with `uv run python`
