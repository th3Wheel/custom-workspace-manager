# MyParts

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/th3Wheel/custom-workspace-manager)

Toolkit for scaffolding, validating, and repairing custom Fritzing parts.

## Local setup

- Install `uv` and Node.js.
- Create the project environment and install Python dev tools: `uv sync --extra dev`
- Install Node dependencies: `npm install`
- Python commands in this repo should be run through `uv`, so manual activation is optional.
- If you do want an activated PowerShell shell, use `\.venv\Scripts\Activate.ps1` after `uv sync --extra dev`.

## Dev container

- This repo includes a VS Code dev container under `.devcontainer/`.
- Open the workspace in the container to get an isolated Python 3.14 + Node + `uv` environment.
- The container runs `uv sync --extra dev` and `npm install` after creation.

## GitHub Codespaces

- This repo is Codespaces-ready because GitHub Codespaces uses the same `.devcontainer/` config.
- In GitHub, create a Codespace for this repository and it will provision Python, Node.js, and `uv` from the checked-in container definition.
- The Codespace opens `README.md` and `docs/WORKFLOW.md` by default and keeps the project virtual environment inside the workspace at `.venv`.
- Day-to-day Python commands remain the same in Codespaces: use `uv run ...` or run `uv sync --extra dev` once if you want the managed environment materialized immediately.

## Formatting and style

- Repo standards: see `docs/CODE_STYLE.md`.
- Apply formatting: `npm run format`
- Check formatting only: `npm run format:check`
- Run lint checks: `npm run lint`

## Project layout

- scripts/
  - scaffold_fritzing_part.py
  - validate_fzp.py
  - fix_and_validate_fritzing.py
  - fix_fritzing_module_id.ps1
- docs/
  - WORKFLOW.md
  - VALIDATION_CHECKLIST.md
  - MODULE_ID_FIX_COMMANDS.txt
  - CHANGELOG.txt
- templates/
  - my_new_part/
- examples/
  - parts/m5stack_tail_rs485_t002/
- incoming/
  - components/
- .github/skills/
  - fritzing-custom-component-workflow/SKILL.md
  - fritzing-custom-component-checklist/SKILL.md
  - fritzing-direct-part-implementation/SKILL.md
  - fritzing-moduleid-fix-playbook/SKILL.md

## Quick commands

Drop zone for new components: Put each new part in its own folder under
incoming/components/<part_name>/. Each folder should contain exactly one .fzp file at folder root
and its referenced SVG assets.

Verify all dropped components: uv run python scripts/verify_and_bundle_components.py --incoming-dir
incoming/components

Bundle verified components (dry-run): uv run python scripts/verify_and_bundle_components.py --incoming-dir
incoming/components --output-dir dist/bundles --bundle --dry-run

Bundle verified components (apply): uv run python scripts/verify_and_bundle_components.py --incoming-dir
incoming/components --output-dir dist/bundles --bundle

Scaffold dry-run: uv run python scripts/scaffold_fritzing_part.py --template-dir templates/my_new_part
--output-dir parts/new_part --module-id my-new-part-v1 --title "My New Part" --label MyNewPart
--author "Your Name" --dry-run

Scaffold apply: uv run python scripts/scaffold_fritzing_part.py --template-dir templates/my_new_part
--output-dir parts/new_part --module-id my-new-part-v1 --title "My New Part" --label MyNewPart
--author "Your Name"

Validate one part: uv run python scripts/validate_fzp.py "C:/path/to/part.fzp"

Module ID fix dry-run: uv run python scripts/fix_and_validate_fritzing.py --parts-root
"C:/Users/tnwhe/OneDrive/Documents/Fritzing/parts" --target
"M5StackIR_abae6d382bd447bc2d240960f13802e3_3.fzp" --dry-run

Module ID fix apply: uv run python scripts/fix_and_validate_fritzing.py --parts-root
"C:/Users/tnwhe/OneDrive/Documents/Fritzing/parts" --target
"M5StackIR_abae6d382bd447bc2d240960f13802e3_3.fzp"

PowerShell helper: .\scripts\fix_fritzing_module_id.ps1 -PartsRoot
"C:\Users\tnwhe\OneDrive\Documents\Fritzing\parts" -TargetFileName
"M5StackIR_abae6d382bd447bc2d240960f13802e3_3.fzp"

Run tests for automate-incoming behavior: uv run --extra dev python -m pytest tests/test_automate_incoming_parts.py -q

## VS Code tasks

Tasks in .vscode/tasks.json already point to the reorganized paths:

- Python-backed tasks now run through `uv`, so they do not require a manually activated shell.

- Fritzing: Scaffold New Part (dry-run)
- Fritzing: Scaffold New Part (apply)
- Fritzing: Validate Single FZP
- Fritzing: Module ID Fix (dry-run)
- Fritzing: Module ID Fix (apply)
- Fritzing: Module ID Post-Scan
- Fritzing: Verify Incoming Components
- Fritzing: Bundle Incoming Components (dry-run)
- Fritzing: Bundle Incoming Components (apply)
- Fritzing: Test Automate Incoming Parts

Keep scripts and tasks in sync:

- If you add a new executable script under scripts/, add a matching VS Code task in the same change
  unless there is a documented reason not to.
- If you change a script command line, update the matching task at the same time.
- If you add a new task, verify the underlying script is documented here as well.

## Notes

- Run dry-run before apply for any modifying operation.
- Scripts create .bak backups before editing target files.
- Prefer parts/user scope unless you intentionally need to modify core parts.
