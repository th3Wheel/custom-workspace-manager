# Fritzing moduleId Fix Playbook

Use this skill to safely repair invalid or problematic Fritzing moduleId values and validate that
the part remains usable after renaming.

## When to use

Use this skill when:

- Fritzing reports a part loading/import error tied to moduleId.
- A .fzp file name and moduleId are inconsistent.
- You need deterministic moduleId normalization for a user part.
- You need to verify old moduleId references are removed.

## Inputs required

- Parts root path (for example, C:\Users\<user>\OneDrive\Documents\Fritzing\parts)
- Target .fzp path under parts\user
- Existing moduleId string to replace

## Safety rules

- Start with discovery and dry-run commands before making edits.
- Operate on parts\user only unless explicitly requested otherwise.
- Always create a backup before editing or renaming.
- Validate the final .fzp after the fix.

## Canonical workflow

1. Prerequisite checks

- Confirm parts root exists.
- Confirm target file exists.
- Confirm Python is available.

2. Locate old moduleId occurrences

- Search recursively for old moduleId string hits in the parts tree.
- Record all matched file paths.

3. Deterministic local fix (single target)

- Compute md5 of old moduleId bytes.
- Use first 8 hex chars as deterministic suffix.
- Build new ID in the form: m5stack*ir*<hash8>\_v1 (or equivalent part-specific prefix).
- Create .bak backup.
- Replace moduleId in XML.
- Rename .fzp file to match new moduleId.

4. Validate updated part

- Run scripts/validate_fzp.py against renamed file.

5. Post-fix scan (optional but recommended)

- Re-scan for old moduleId string and old moduleId matches.
- Confirm zero remaining matches in expected scope.

## Preferred command path

1. Dry-run first (preferred)

- python scripts/fix_and_validate_fritzing.py --parts-root "<parts_root>" --target
  "<target_file_name>.fzp" --dry-run

2. Apply changes

- python scripts/fix_and_validate_fritzing.py --parts-root "<parts_root>" --target
  "<target_file_name>.fzp"

3. Verify one file explicitly

- python scripts/validate_fzp.py "<absolute_path_to_new_file>.fzp"

## PowerShell deterministic fix reference

Use docs/MODULE_ID_FIX_COMMANDS.txt as the canonical PowerShell reference for:

- Prereq checks
- Targeted replacement and rename
- Optional repository-wide post-fix scan

## Output format for this skill

When using this skill, return:

1. Inputs used (parts root, target file, old moduleId).
2. Proposed new moduleId and rename path.
3. Safety actions performed (backup, dry-run result).
4. Validation summary.
5. Remaining old-reference hits (if any) and next remediation step.

## Acceptance criteria

- Dry-run is executed or explicitly waived.
- Backup action is confirmed before write operations.
- moduleId replacement and rename path are deterministic and documented.
- Post-change validation result is included.
- Remaining old-reference occurrences are reported (target is zero in scoped paths).

## Invocation example

Prompt example:

- Fix the moduleId mismatch for this user part, keep the fix deterministic, and verify there are no
  stale references.

Expected response shape:

1. Inputs and discovery results.
2. Proposed deterministic new moduleId.
3. Dry-run and backup confirmation.
4. Validation outcome.
5. Remaining hits and cleanup actions.
