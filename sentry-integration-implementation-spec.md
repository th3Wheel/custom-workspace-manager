
# Sentry Integration — Implementation Specification (Python Serverless, uv‑based)

## 1. Scope and Goals

- Integrate Sentry error tracking into a Python serverless project.
- Ensure deterministic dependency management using **uv**.
- Capture all unhandled exceptions.
- Support optional performance tracing.
- Provide environment and release metadata for observability.

---

## 2. Dependencies and Environment

### 2.1 Dependency Management

- Tool: **uv**
- Required package: `sentry-sdk`

Install:

    uv add sentry-sdk

(Optional extras):

    uv add "sentry-sdk[fastapi]"

### 2.2 Required Environment Variables

- `SENTRY_DSN` — required
- `SENTRY_ENVIRONMENT` — recommended (`local`, `staging`, `production`)
- `SENTRY_RELEASE` — recommended (`my-service@1.2.3`)
- `SENTRY_TRACES_SAMPLE_RATE` — optional (float, e.g., `0.1`)

---

## 3. Module Layout and Initialization

Create a module such as `observability/sentry_integration.py`:

    import os

    import sentry_sdk
    from sentry_sdk.integrations.serverless import serverless_function


    def init_sentry() -> None:
        dsn = os.getenv("SENTRY_DSN")
        if not dsn:
            return

        traces_sample_rate = float(os.getenv("SENTRY_TRACES_SAMPLE_RATE", "0.0"))
        enable_tracing = traces_sample_rate > 0.0

        sentry_sdk.init(
            dsn=dsn,
            environment=os.getenv("SENTRY_ENVIRONMENT", "local"),
            release=os.getenv("SENTRY_RELEASE"),
            enable_tracing=enable_tracing,
            traces_sample_rate=traces_sample_rate,
            send_default_pii=False,
        )


    init_sentry()


    def sentry_serverless(fn):
        return serverless_function(fn)

Design rationale:

- Initialization happens at import time.
- Decorator alias allows future customization without touching handlers.

---

## 4. Handler Integration

In each handler module:

    from observability.sentry_integration import sentry_serverless


    @sentry_serverless
    def handler(event, context):
        ...

Requirements:

- Every deployed handler must be decorated.
- Handler signatures remain unchanged.

---

## 5. Tracing and Production Tuning

### 5.1 Tracing

Enable by setting:

    SENTRY_TRACES_SAMPLE_RATE=0.1

Disable by omitting or setting to `0.0`.

### 5.2 Environment and Release Metadata

Set per deployment:

    SENTRY_ENVIRONMENT=staging
    SENTRY_RELEASE=my-service@1.2.3

---

## 6. Verification and Rollout

### 6.1 Local/Staging Verification

Add a temporary test error:

    @sentry_serverless
    def handler(event, context):
        1 / 0

Steps:

1. Deploy to staging.
2. Invoke once.
3. Confirm event appears in Sentry with correct metadata.
4. Remove test error.

### 6.2 Production Rollout Checklist

- [ ] `uv add sentry-sdk` committed with updated lockfile.
- [ ] `sentry_integration.py` added and imported.
- [ ] All handlers decorated.
- [ ] `SENTRY_DSN` configured.
- [ ] `SENTRY_ENVIRONMENT` and `SENTRY_RELEASE` set.
- [ ] Tracing sampling configured (optional).

---

# Appendix A — Platform‑Specific Deployment Notes

## A.1 Purpose of This Appendix

This appendix provides deployment‑specific guidance for integrating Sentry into
Python‑based serverless environments. The core implementation spec (Sections 1–6)
is platform‑agnostic; this appendix documents the operational and packaging
differences across major serverless platforms.

The goal is not to be exhaustive but to provide a practical, high‑coverage
reference that applies to most real‑world deployments.

---

## A.2 AWS Lambda

### A.2.1 Packaging Models

AWS Lambda supports two primary packaging approaches:

#### Zip‑Based Deployment

- Project code and dependencies must be bundled into a `.zip` archive.
- Dependencies must be vendored into the deployment directory (`python/` for
  layers, root for direct zip).
- `uv` users typically export dependencies only when required:

      uv export --no-hashes > requirements.txt

#### Container Image Deployment

- Lambda can run OCI images up to 10 GB.
- `uv` can be used directly inside the Dockerfile.
- No need for `requirements.txt` unless your build pipeline requires it.

#### Lambda Layers

- Optional mechanism for sharing dependencies across functions.
- Useful if multiple functions share the same Sentry version.

### A.2.2 Dependency Handling

- For zip deployments, dependencies must be installed into the deployment
  directory.
- For container deployments, dependencies are installed during the image build.
- `uv` is recommended for deterministic builds; export only when the platform
  requires a `requirements.txt`.

### A.2.3 Handler Integration Notes

- Lambda handlers follow the `module.function` naming convention.
- The `@sentry_serverless` decorator wraps the handler and captures:
  - unhandled exceptions
  - invocation context
  - cold start metadata
- Cold starts generate separate traces when tracing is enabled.

### A.2.4 Environment Variable Injection

Supported methods:

- Lambda console → Configuration → Environment variables
- AWS SAM → `Globals: Function: Environment:`
- AWS CDK → `function.addEnvironment("SENTRY_DSN", "...")`
- Terraform → `environment { variables = { SENTRY_DSN = "..." } }`

### A.2.5 Observability Considerations

- Timeouts: Sentry may not flush events if the function times out abruptly.
- Memory sizing: More memory = more CPU = faster Sentry flush.
- Cold starts: Tracing can reveal cold start duration if enabled.

---

## A.3 Google Cloud Functions

### A.3.1 1st‑Gen vs 2nd‑Gen Differences

#### 1st‑Gen

- Single‑request concurrency.
- Buildpacks handle dependency installation.
- Requires `requirements.txt`.

#### 2nd‑Gen

- Runs on Cloud Run infrastructure.
- Supports concurrency >1.
- Can use Dockerfile or buildpacks.

### A.3.2 Packaging and Deployment

- For buildpack deployments, export dependencies:

      uv export --no-hashes > requirements.txt

- For Dockerfile deployments, use `uv` directly inside the container.

### A.3.3 Handler Integration Notes

- Entry point is defined via `--entry-point` or `function.json`.
- Context object differs from AWS; Sentry still captures exceptions normally.

### A.3.4 Observability Considerations

- Autoscaling can generate many short‑lived instances.
- Cold starts occur but are generally faster than AWS Lambda.
- Concurrency (2nd‑gen) affects tracing: multiple requests may share a process.

---

## A.4 Google Cloud Run

### A.4.1 Container‑Only Deployment

Cloud Run always uses containers. Typical Dockerfile pattern:

    FROM python:3.12-slim
    RUN pip install uv
    COPY . /app
    WORKDIR /app
    RUN uv sync --frozen
    CMD ["python", "main.py"]

### A.4.2 Concurrency Model

- Cloud Run defaults to concurrency 80.
- Multiple requests may run in the same container simultaneously.
- Sentry tracing will reflect concurrent spans.

### A.4.3 Environment Variable Injection

- Cloud Run console → Variables & Secrets
- Terraform → `template { spec { containers { env { ... } } } }`
- YAML service definitions → `env:` block

### A.4.4 Observability Considerations

- Startup probes may delay Sentry initialization.
- Long‑running containers allow Sentry to batch events more efficiently.

---

## A.5 Azure Functions

### A.5.1 Python Worker Model

Azure Functions uses a Python worker process that loads your function code.
Decorators work normally, but:

- The worker may reuse the same process across invocations.
- Cold starts occur when the worker is recycled.

### A.5.2 Packaging and Deployment

- Azure Functions requires a `requirements.txt` file.
- Export from `uv`:

      uv export --no-hashes > requirements.txt

- Directory structure must follow:

      FunctionApp/
        MyFunction/
          __init__.py
          function.json
        requirements.txt
        host.json

### A.5.3 Handler Integration Notes

- The handler signature depends on trigger type:
  - HTTP
  - Timer
  - Queue
  - Event Hub
- Decorators wrap the function entrypoint in `__init__.py`.

### A.5.4 Observability Considerations

- Cold starts vary based on hosting plan.
- Logging pipeline differs from AWS/GCP; Sentry captures exceptions but not
  Azure‑specific logs unless manually forwarded.

---

## A.6 Cloudflare Workers (Python/WASM Runtimes)

### A.6.1 Runtime Limitations

Cloudflare Workers do not run CPython. Python support is via WASM runtimes,
which means:

- No native `serverless_function` decorator.
- Some Sentry features (e.g., profiling) are unavailable.

### A.6.2 Alternative Instrumentation

Use manual initialization:

    import sentry_sdk

    sentry_sdk.init(
        dsn=...,
        traces_sample_rate=...,
    )

Wrap fetch handlers manually:

    async def handle_request(request):
        try:
            ...
        except Exception as e:
            sentry_sdk.capture_exception(e)
            raise

### A.6.3 Deployment Notes

- Configure environment variables in `wrangler.toml`.
- Use `vars = { SENTRY_DSN = "..." }`.

---

## A.7 Generic Container‑Based Serverless Runtimes

### A.7.1 Dockerfile Pattern

A typical pattern using `uv`:

    FROM python:3.12-slim
    RUN pip install uv
    COPY . /app
    WORKDIR /app
    RUN uv sync --frozen
    CMD ["python", "main.py"]

### A.7.2 Environment Variable Injection

Supported by: Kubernetes, Knative, OpenFaaS, Fly.io, Railway, Nomad,
Docker Swarm. All follow the same pattern:

    env:
      - name: SENTRY_DSN
        value: "..."

### A.7.3 Observability Considerations

- Long‑running containers allow Sentry to flush events reliably.
- Concurrency affects tracing: multiple requests may share the same process.
- Graceful shutdown hooks should flush Sentry before exit.

---

## A.8 Future Platforms

This appendix is intentionally extensible. When adding new platforms:

- Follow the structure of A.2–A.7.
- Document packaging, environment variables, handler behavior, and observability.
- Avoid duplicating core logic from Sections 1–6.

---

## Appendix A Summary

Appendix A provides platform‑specific deployment guidance for integrating Sentry
into Python serverless environments. It supplements the universal implementation
spec with practical notes for AWS Lambda, GCP Cloud Functions, Cloud Run, Azure
Functions, Cloudflare Workers, and generic container‑based runtimes.

This structure ensures the core spec remains clean while giving you a flexible,
extensible place to document platform quirks and operational considerations.