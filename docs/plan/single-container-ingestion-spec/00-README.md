# Single-Container Ingestion and Packaging Spec

Status: Draft v1
Owner: custom-workspace-manager
Date: 2026-05-22

## Purpose

Define the v1 architecture and contracts for automatic component ingestion, validation, and packaging in one container.

Key constraints:
- One container only
- Automatic trigger from input folder presence
- Live state in database
- Terminal-only component-local status file (`status.yaml`)
- Contract-first, then TDD implementation

## Document Map

1. `01-scope-and-goals.md`
   - Scope, non-goals, assumptions, acceptance criteria
2. `02-folder-contract.md`
   - Mounted paths and folder lifecycle
3. `03-data-contracts.md`
   - SQLite schema and `status.yaml` schema
4. `04-state-machine.md`
   - Job states and valid transitions
5. `05-trigger-and-readiness.md`
   - Watcher + reconciler and readiness gate
6. `06-error-codes.md`
   - Stable error code catalog
7. `07-tdd-plan.md`
   - Test-first plan and initial failing tests
8. `08-implementation-phases.md`
   - Phased delivery and rollback points

## v1 Principles

- Component folders are the unit of work.
- The system auto-detects work; no user action beyond drop is required.
- Processing progress is stored only in SQLite.
- `status.yaml` is written once per terminal attempt and stored in the component folder.
- Output and rejected folders contain complete component snapshots with terminal status.
