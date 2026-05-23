# Scope and Goals

## Scope

This specification covers v1 of automatic ingestion and packaging of component folders in a single container.

Included:
- Folder-based ingestion trigger
- Readiness gate to avoid partial-copy processing
- SQLite-backed queue and event history
- Worker execution using existing normalization and validation scripts
- Terminal-only `status.yaml` generation
- Component folder movement to `outgoing` or `rejected`

## Non-Goals

- Multi-container orchestration
- External queue systems (Redis, RabbitMQ)
- User-facing frontend in v1
- Real-time push notifications in v1
- Parallel distributed workers across multiple nodes

## Assumptions

- Mounted storage is available and writable for input, output, rejected, and state.
- Component input arrives as folders containing one root `.fzp` and referenced assets.
- Existing scripts remain the domain engine and are called by the worker.

## Acceptance Criteria (v1)

1. Dropping a valid component folder into ingestion eventually produces packaged output automatically.
2. Invalid input is moved to rejected automatically with terminal status.
3. No manual trigger is required.
4. System survives restart and resumes discoverable work.
5. No in-flight status file updates are written.
6. A terminal `status.yaml` is present in each completed component folder.
