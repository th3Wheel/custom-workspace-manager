
# Appendix B — Operational Runbook

## B.1 Purpose of This Appendix

This appendix defines operational procedures for maintaining a Sentry integration
after it has been deployed according to the core implementation spec (Sections 1–6)
and Appendix A.

It covers day-to-day monitoring, incident triage, secret rotation, emergency
disable procedures, rate limit management, and trace interpretation.

---

## B.2 Day-to-Day Monitoring

### B.2.1 Issues Dashboard

- Navigate to your Sentry project → Issues.
- Filter by environment (`production`, `staging`) using the environment selector.
- Sort by First Seen to catch regressions early.
- Sort by Event Count to identify high-volume noise.

### B.2.2 Alert Rules

Recommended minimum alert configuration:

- New issue introduced in `production` → notify immediately.
- Issue regression (previously resolved, now re-occurring) → notify immediately.
- Error rate spike (>N events/hour) → notify on threshold.

Configure under: Project Settings → Alerts → Create Alert Rule.

### B.2.3 Performance Tab

- Visible only when `SENTRY_TRACES_SAMPLE_RATE` > 0.
- Use to identify slow transactions and p95/p99 latency outliers.
- Filter by transaction name to isolate specific handlers.

---

## B.3 Triaging Sentry Events

### B.3.1 Severity Assessment

Sentry does not assign severity automatically. Use these heuristics:

- **Critical**: unhandled exception in a customer-facing handler, production only.
- **High**: regression on a previously resolved issue.
- **Medium**: new issue in staging or low-traffic handler.
- **Low**: handled exception captured manually via `capture_exception()`.

### B.3.2 Triage Workflow

1. Open the issue.
2. Review the stack trace and breadcrumbs.
3. Check the Tags panel: confirm `environment`, `release`, and `server_name`.
4. Assign to the responsible team member.
5. Link to the relevant issue tracker ticket if applicable.
6. Mark as Resolved when a fix is deployed with a new release tag.

### B.3.3 Ignore vs. Resolve

- **Ignore**: use for known noise (e.g., third-party timeouts outside your control).
  Set an ignore duration or until-occurrence threshold, not indefinite.
- **Resolve**: use when a fix has been shipped. Always tie resolution to a release.
- Never bulk-resolve without reviewing; regressions will not re-alert if the
  original issue is still open.

---

## B.4 Release and Environment Management

### B.4.1 Tracking Releases

- Set `SENTRY_RELEASE` to a deterministic identifier on every deploy:

      SENTRY_RELEASE=my-service@1.4.2

- Sentry will associate all events with that release.
- View release health under: Releases tab → select release.

### B.4.2 Environment Filters

- Always set `SENTRY_ENVIRONMENT` per deployment target.
- Never share a DSN across environments without setting this variable.
- Use environment filters in the Issues dashboard to avoid cross-contamination
  between `staging` and `production` data.

### B.4.3 Release Health Indicators

Sentry tracks crash-free session rates per release. This requires the Sessions
API to be initialized, which is outside the scope of this spec but visible in the
Releases tab if session tracking is enabled.

---

## B.5 DSN and Secret Rotation

### B.5.1 When to Rotate

- DSN is exposed in logs, error reports, or version control.
- Team member with access departs.
- Routine security policy requires periodic rotation.

### B.5.2 Rotation Procedure (Zero Downtime)

1. In Sentry: Project Settings → Client Keys (DSN) → Add New Key.
2. Update `SENTRY_DSN` in your secrets manager or environment variable store
   with the new value.
3. Deploy or inject the new value without taking the service down.
4. Verify new events are arriving under the new key.
5. In Sentry: revoke the old key.

### B.5.3 Coordinating Across Services

- If multiple services share a Sentry project, rotate keys independently per
  service.
- Never share a single DSN across services if they have different secret rotation
  schedules.

---

## B.6 Emergency Disable Procedure

### B.6.1 When to Disable

- Sentry is generating excessive outbound traffic during an incident.
- A bug in the integration is causing handler failures.
- DSN has been compromised and a new one is not yet available.

### B.6.2 Disable Without Redeployment

If your platform supports live environment variable injection:

1. Set `SENTRY_DSN` to an empty string.
2. The `init_sentry()` function checks for a falsy DSN and returns early.
3. No events will be sent. No handler behavior is affected.

Effect is immediate on next cold start or worker recycle. Existing warm instances
continue until they are replaced.

### B.6.3 Disable With Redeployment

If environment variables require a redeploy:

1. Remove `SENTRY_DSN` from your deployment configuration.
2. Deploy.
3. Verify no events are being sent in the Sentry dashboard.

---

## B.7 Rate Limits and Quotas

### B.7.1 Sentry Project Quotas

- Each Sentry plan has a monthly error and transaction quota.
- Exceeding the quota causes Sentry to drop events silently.
- Monitor quota usage under: Organization Settings → Usage & Billing.

### B.7.2 Identifying Rate Limit Errors

- Sentry SDK will log rate limit responses to stderr when the quota is exceeded.
- Check your platform's log output for `429` responses from `sentry.io`.

### B.7.3 Sampling as Mitigation

- Reduce `SENTRY_TRACES_SAMPLE_RATE` to lower transaction volume.
- For error events, use Sentry's inbound data filters (Project Settings →
  Inbound Filters) to drop known noise before it counts against quota.
- Do not set `traces_sample_rate=1.0` in production unless quota is not a concern.

---

## B.8 Trace Interpretation

### B.8.1 Reading a Trace

- Navigate to Performance → select a transaction.
- The waterfall view shows spans in execution order.
- Each span has a duration, operation type, and optional description.

### B.8.2 Identifying Slow Spans

- Look for spans with disproportionate duration relative to the transaction total.
- Common culprits: database queries, external HTTP calls, cold start initialization.

### B.8.3 Correlating Errors with Traces

- When an error occurs within a traced transaction, Sentry links the error event
  to the trace automatically.
- Open the error issue → scroll to the Trace section → click to view the full
  transaction waterfall.
- Use this to determine whether the error occurred during a slow span or
  independently.

---

## Appendix B Summary

Appendix B provides operational procedures for a deployed Sentry integration.
It covers monitoring, triage, release management, secret rotation, emergency
disable, quota management, and trace interpretation. These procedures are
environment-agnostic and apply to all platforms documented in Appendix A.

---

---

# Appendix C — Testing & Validation Matrix

## C.1 Purpose of This Appendix

This appendix defines the expected test coverage for a Sentry integration and
provides a structured validation matrix for verifying correct behavior across
environments.

It is intended to be used at integration time, after each significant change to
the integration code, and as a pre-production checklist.

---

## C.2 Local Testing

### C.2.1 Using a Test DSN

- Create a separate Sentry project for local/test use, or use a dedicated
  test DSN within your existing project.
- Never use the production DSN in local or CI environments.
- Set in your local environment:

      SENTRY_DSN=https://<test-key>@sentry.io/<test-project-id>
      SENTRY_ENVIRONMENT=local

### C.2.2 Forcing a Test Exception

Add a temporary test handler:

    from observability.sentry_integration import sentry_serverless

    @sentry_serverless
    def test_handler(event, context):
        raise RuntimeError("Sentry local test — remove before deploy")

Invoke locally and confirm the event appears in your test Sentry project with:

- Correct `environment` tag (`local`)
- Correct `release` tag if `SENTRY_RELEASE` is set
- Full stack trace

### C.2.3 Verifying No-Op When DSN Is Absent

Unset `SENTRY_DSN` and invoke any handler.

Expected behavior:

- No exception raised.
- No outbound network calls to Sentry.
- Handler executes normally.

---

## C.3 Staging Verification

### C.3.1 Pre-Deploy Checklist

Before invoking in staging:

- [ ] `SENTRY_DSN` is set to the staging or test DSN (not production).
- [ ] `SENTRY_ENVIRONMENT=staging` is set.
- [ ] `SENTRY_RELEASE` reflects the current build identifier.
- [ ] All handlers are decorated with `@sentry_serverless`.

### C.3.2 Staged Invocation Procedure

1. Deploy to staging with a temporary `1 / 0` in one handler.
2. Invoke the handler once.
3. Open Sentry → Issues → filter by `environment:staging`.
4. Confirm the event appears with correct metadata.
5. Remove the test exception.
6. Redeploy.

### C.3.3 Tracing Verification (If Enabled)

1. Set `SENTRY_TRACES_SAMPLE_RATE=1.0` in staging.
2. Invoke a handler.
3. Open Sentry → Performance.
4. Confirm a transaction is recorded with correct handler name and duration.
5. Reset sampling rate to intended production value before promoting.

---

## C.4 Validation Matrix

Each row defines a scenario, how to trigger it, and the expected outcome.
All scenarios should be validated in staging before production rollout.

Scenario: Unhandled exception captured
- Trigger: raise RuntimeError() inside a decorated handler
- Expected: Event appears in Sentry Issues with full stack trace
- Tags to verify: environment, release, server_name

Scenario: No DSN configured
- Trigger: Unset SENTRY_DSN; invoke any handler
- Expected: No exception; no Sentry event; handler runs normally
- Tags to verify: N/A

Scenario: Correct environment tag
- Trigger: Set SENTRY_ENVIRONMENT=staging; invoke handler with test exception
- Expected: Event appears under environment:staging filter only
- Tags to verify: environment=staging

Scenario: Correct release tag
- Trigger: Set SENTRY_RELEASE=my-service@2.0.0; invoke handler with test exception
- Expected: Event associated with release my-service@2.0.0 in Releases tab
- Tags to verify: release=my-service@2.0.0

Scenario: Tracing enabled
- Trigger: Set SENTRY_TRACES_SAMPLE_RATE=1.0; invoke any decorated handler
- Expected: Transaction visible in Performance tab with correct name and duration
- Tags to verify: environment, release

Scenario: Tracing disabled
- Trigger: Set SENTRY_TRACES_SAMPLE_RATE=0.0 or omit; invoke handler
- Expected: No transaction recorded; error capture still works
- Tags to verify: N/A

Scenario: Manually captured exception
- Trigger: Call sentry_sdk.capture_exception(e) inside a try/except block
- Expected: Event appears in Issues; not re-raised by Sentry
- Tags to verify: environment, release

Scenario: PII not sent
- Trigger: Invoke any handler; inspect event payload in Sentry
- Expected: No request body, cookies, or user IP in event data
- Tags to verify: Confirm send_default_pii=False is in effect

Scenario: Handler timeout (Lambda)
- Trigger: Configure handler to sleep beyond the function timeout
- Expected: Event may not appear; Sentry may not flush before process termination
- Tags to verify: Note this as a known limitation; document in runbook

Scenario: Cold start trace (Lambda, tracing enabled)
- Trigger: Force a cold start; invoke handler with tracing enabled
- Expected: Cold start duration visible as a separate span in the trace waterfall
- Tags to verify: Span operation type and duration

---

## C.5 Integration Test Patterns

### C.5.1 Intercepting Events with before_send

Use Sentry's `before_send` hook to capture events in test code without sending
them to the Sentry API:

    captured_events = []

    def capture_event(event, hint):
        captured_events.append(event)
        return None  # returning None suppresses the send

    sentry_sdk.init(
        dsn="https://test@sentry.io/0",
        before_send=capture_event,
    )

After invoking the handler under test, assert against `captured_events`.

### C.5.2 Asserting Event Payload Structure

Minimum assertions for a captured error event:

    assert len(captured_events) == 1
    event = captured_events[0]
    assert event["level"] == "error"
    assert "exception" in event
    assert event["tags"]["environment"] == "test"

### C.5.3 Avoiding Production Noise

- Never run integration tests against the production DSN.
- Use a dedicated test project or a DSN that routes to a throwaway project.
- Alternatively, use `before_send` to suppress all sends during test runs.

### C.5.4 CI Pipeline Integration

- Set `SENTRY_DSN` to a test DSN in CI environment variables.
- Set `SENTRY_ENVIRONMENT=ci`.
- Run integration tests as part of the standard test suite.
- Assert against `captured_events` or verify the test Sentry project receives
  expected events.

---

## C.6 Production Smoke Test

### C.6.1 Procedure

A production smoke test should be performed after the first production deploy
and after any significant change to the integration.

1. Identify the lowest-traffic handler in the service.
2. Add a controlled exception behind a feature flag or a one-time invocation
   parameter:

       if event.get("sentry_smoke_test"):
           raise RuntimeError("Sentry production smoke test")

3. Invoke the handler once with the trigger parameter.
4. Confirm the event appears in Sentry under `environment:production` with
   correct release and metadata.
5. Resolve the issue in Sentry immediately.
6. Remove the test code and redeploy.

### C.6.2 What a Passing Smoke Test Confirms

- DSN is correctly configured in production.
- Environment and release tags are correct.
- The decorator is applied to the target handler.
- Events are reachable in the Sentry dashboard within expected latency.

---

## Appendix C Summary

Appendix C defines the testing and validation expectations for a Sentry integration
across local, staging, CI, and production environments. It provides a structured
validation matrix, integration test patterns using the before_send hook, and a
production smoke test procedure. Use this appendix alongside the production rollout
checklist in Section 6.2 of the core spec.