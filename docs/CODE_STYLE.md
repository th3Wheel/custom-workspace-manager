# Code Formatting and Style Guidelines

These standards are repo-wide and are intentionally short.

## Tooling Baseline

- EditorConfig defines whitespace, line endings, and indentation.
- Prettier formats TypeScript, JSON, Markdown, YAML, and other supported text files.
- Ruff formats and lints Python.

## Language Standards

- TypeScript/JSON/Markdown/YAML:
  - Use Prettier defaults defined in `.prettierrc.json`.
  - Keep code deterministic and avoid ad-hoc manual formatting.
- Python:
  - Use Ruff formatter and lint rules from `ruff.toml`.
  - Follow explicit imports and keep functions focused and testable.
- Fritzing assets (`.fzp`, `.svg`, backups):
  - Do not run generic auto-formatters on part assets unless specifically required.
  - Preserve structural IDs, connector mappings, and whitespace-sensitive content.

## Security-Oriented Coding Rules

- Never hardcode secrets, tokens, credentials, or private keys.
- Validate all file paths and user inputs before reading, writing, or deleting files.
- Prefer allowlists over broad wildcard acceptance for file operations.
- Keep backups before destructive edits to incoming/custom parts.
- Fail safely with clear errors; avoid silent exception swallowing.

## Commands

- Format all supported files:
  - `npm run format`
- Verify formatting without changing files:
  - `npm run format:check`
- Run lint checks:
  - `npm run lint`
