# Implementation Phases

## Phase 0 - Spec Freeze

Deliverables:
- Contract docs approved
- State machine and error code catalog approved

Exit criteria:
- Team sign-off on v1 contracts

## Phase 1 - Queue and State Core

Deliverables:
- SQLite schema migration/init
- job repository functions
- state transition guardrails

Exit criteria:
- Unit tests for DB and transitions green

## Phase 2 - Trigger Engine

Deliverables:
- filesystem watcher
- periodic reconciler
- readiness gate and claim logic

Exit criteria:
- integration tests for enqueue behavior green

## Phase 3 - Worker Integration

Deliverables:
- adapter around existing scripts
- success/failure terminal handling
- output/rejected movement

Exit criteria:
- end-to-end worker tests green

## Phase 4 - Terminal Status Writer

Deliverables:
- terminal status snapshot builder
- atomic YAML writer
- finalization hooks

Exit criteria:
- status contract tests green

## Phase 5 - Recovery and Hardening

Deliverables:
- stale running job recovery
- retry policy and attempt numbering
- observability events in DB

Exit criteria:
- crash/restart recovery tests green

## Rollback Points

Each phase should merge independently and be reversible by commit range.
Avoid bundling cross-phase changes in one PR.
