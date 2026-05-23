# Folder Contract

## Root Paths

- `/data/incoming` : user drop zone
- `/data/outgoing` : successful terminal output
- `/data/rejected` : failed or quarantined terminal output
- `/data/state` : internal SQLite and lock files

## Component Unit

A component unit is one directory under `/data/incoming`:

- `/data/incoming/<component_name>/`

Expected minimum:
- Exactly one root `.fzp` file
- Referenced SVG assets reachable by manifest paths

## Lifecycle

1. User drops `/data/incoming/<component_name>/`.
2. Ingestor discovers and validates readiness.
3. Worker claims and processes the component.
4. On terminal success, move folder to `/data/outgoing/<component_name>/`.
5. On terminal failure/quarantine, move folder to `/data/rejected/<component_name>/`.
6. Final `status.yaml` must exist at folder root after move.

## File Placement Rules

- `status.yaml` location: `<component_root>/status.yaml`
- `status.yaml` must be generated only at terminal completion.
- Temporary file for atomic write: `<component_root>/status.yaml.tmp`
- Lock marker (optional): `<component_root>/.processing.lock`

## Idempotency Rule

A component folder fingerprint is used to avoid duplicate concurrent processing.
Fingerprint inputs should include:
- normalized relative file paths
- file sizes
- file mtimes or checksums
