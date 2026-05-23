# Error Code Catalog

Stable error codes for v1.

## Ingestion and Readiness

- `INGEST_NOT_STABLE`
- `INGEST_UNREADABLE_FOLDER`
- `INGEST_MISSING_FZP`
- `INGEST_MULTIPLE_FZP`
- `INGEST_ALREADY_CLAIMED`

## Normalization and Validation

- `MODULE_ID_CONFLICT`
- `MODULE_ID_REWRITE_FAILED`
- `FZP_PARSE_ERROR`
- `FILENAME_MODULE_ID_MISMATCH`
- `MISSING_SVG_REFERENCE`

## Packaging and Publish

- `BUNDLE_CREATION_FAILED`
- `OUTPUT_MOVE_FAILED`
- `REJECT_MOVE_FAILED`
- `STATUS_WRITE_FAILED`

## Runtime and Recovery

- `DB_WRITE_FAILED`
- `DB_READ_FAILED`
- `WORKER_CRASH_RECOVERED`
- `UNEXPECTED_EXCEPTION`

## Error Payload Shape

Each recorded error should include:
- `code` (required)
- `message` (required)
- `file` (optional)
- `stage` (optional)
- `details` (optional object)
