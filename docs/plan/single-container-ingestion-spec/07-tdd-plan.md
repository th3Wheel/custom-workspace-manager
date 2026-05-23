# TDD Plan

## Strategy

1. Freeze data contracts first (this spec)
2. Write failing tests for contract behavior
3. Implement minimal code to pass
4. Refactor with green tests

## Test Layers

### Unit Tests

- readiness gate evaluation
- fingerprint generation and dedupe
- state transition enforcement
- terminal `status.yaml` builder
- atomic status writer behavior

### Integration Tests

- watcher + reconciler enqueue behavior in temp dirs
- worker end-to-end success path
- worker end-to-end failure path
- restart recovery handling for stale running jobs

## First Failing Test Set (Order)

1. `test_discover_stable_component_enqueues_job`
2. `test_unstable_component_is_not_enqueued`
3. `test_running_job_does_not_write_status_yaml`
4. `test_terminal_success_writes_status_yaml_once`
5. `test_terminal_failure_writes_status_yaml_with_error_codes`
6. `test_component_folder_moves_to_outgoing_on_success`
7. `test_component_folder_moves_to_rejected_on_failure`
8. `test_restart_recovers_stale_running_job`
9. `test_duplicate_fingerprint_is_not_reenqueued`
10. `test_rerun_creates_new_attempt_and_replaces_terminal_status_snapshot`

## Definition of Done (Testing)

- All unit tests pass
- All integration tests pass
- No contract drift between tests and docs
- CI runs test suites in containerized environment
