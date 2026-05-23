# State Machine

## States

- `queued`
- `running`
- `succeeded` (terminal)
- `failed` (terminal)
- `quarantined` (terminal)

## Transition Rules

Allowed:
- `queued -> running`
- `running -> succeeded`
- `running -> failed`
- `running -> quarantined`

Forbidden:
- any transition out of terminal states
- `queued -> terminal` without `running`
- `running -> queued`

## Stage Taxonomy

Stages recorded in `job_events.stage`:
- `discover`
- `readiness`
- `claim`
- `normalize`
- `validate`
- `bundle`
- `publish`
- `finalize`

## Movement Rules

- Move to outgoing only on `succeeded`
- Move to rejected on `failed` or `quarantined`
- Write terminal `status.yaml` before folder move, or immediately after move in same transaction boundary

## Crash Recovery Rule

On startup, recover jobs where:
- `status = 'running'` and heartbeat is stale

Recovery action options:
1. mark as failed with `WORKER_CRASH_RECOVERED`
2. requeue as new attempt with incremented `attempt_number`

v1 default:
- requeue as new attempt and append recovery event
