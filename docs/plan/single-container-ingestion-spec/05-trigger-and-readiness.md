# Trigger and Readiness

## Trigger Source

Trigger is the existence of component folders in `/data/incoming`.
No manual trigger step is required.

## Trigger Mechanism

Use both:

1. Filesystem watcher
- reacts quickly to create/modify events

2. Periodic reconciler
- scans every fixed interval
- repairs missed events and startup recovery gaps

## Readiness Gate

A folder is ready only when all criteria pass:

1. Directory exists and is readable
2. Contains exactly one root `.fzp`
3. Folder content unchanged for `stable_window_seconds`
4. Not already claimed by active job

Recommended defaults:
- `stable_window_seconds = 15`
- `reconcile_interval_seconds = 30`

## Claiming

Before enqueue:
- create DB claim record
- optionally write `.processing.lock`

Claim must be atomic to prevent duplicate job creation.

## Deduplication

Deduplicate by `(component_name, source_fingerprint)` unless force-rerun is requested.

## Startup Behavior

At startup:
- run one full reconciler pass
- enqueue all ready unclaimed folders
- detect stale running jobs and recover per recovery policy
