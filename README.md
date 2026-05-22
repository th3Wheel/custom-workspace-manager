# MyParts

Toolkit for scaffolding, validating, and repairing custom Fritzing parts.

## Project layout

- scripts/
  - scaffold_fritzing_part.py
  - validate_fzp.py
  - fix_and_validate_fritzing.py
  - fix_fritzing_moduleid.ps1
- docs/
  - WORKFLOW.md
  - VALIDATION_CHECKLIST.md
  - MODULEID_FIX_COMMANDS.txt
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

Drop zone for new components:
Put each new part in its own folder under incoming/components/<part_name>/.
Each folder should contain exactly one .fzp file at folder root and its referenced SVG assets.

Verify all dropped components:
python scripts/verify_and_bundle_components.py --incoming-dir incoming/components

Bundle verified components (dry-run):
python scripts/verify_and_bundle_components.py --incoming-dir incoming/components --output-dir dist/bundles --bundle --dry-run

Bundle verified components (apply):
python scripts/verify_and_bundle_components.py --incoming-dir incoming/components --output-dir dist/bundles --bundle

Scaffold dry-run:
python scripts/scaffold_fritzing_part.py --template-dir templates/my_new_part --output-dir parts/new_part --module-id my-new-part-v1 --title "My New Part" --label MyNewPart --author "Your Name" --dry-run

Scaffold apply:
python scripts/scaffold_fritzing_part.py --template-dir templates/my_new_part --output-dir parts/new_part --module-id my-new-part-v1 --title "My New Part" --label MyNewPart --author "Your Name"

Validate one part:
python scripts/validate_fzp.py "C:/path/to/part.fzp"

moduleId fix dry-run:
python scripts/fix_and_validate_fritzing.py --parts-root "C:/Users/tnwhe/OneDrive/Documents/Fritzing/parts" --target "M5StackIR_abae6d382bd447bc2d240960f13802e3_3.fzp" --dry-run

moduleId fix apply:
python scripts/fix_and_validate_fritzing.py --parts-root "C:/Users/tnwhe/OneDrive/Documents/Fritzing/parts" --target "M5StackIR_abae6d382bd447bc2d240960f13802e3_3.fzp"

PowerShell helper:
.\scripts\fix_fritzing_moduleid.ps1 -PartsRoot "C:\Users\tnwhe\OneDrive\Documents\Fritzing\parts" -TargetFileName "M5StackIR_abae6d382bd447bc2d240960f13802e3_3.fzp"

## VS Code tasks

Tasks in .vscode/tasks.json already point to the reorganized paths:

- Fritzing: Scaffold New Part (dry-run)
- Fritzing: Scaffold New Part (apply)
- Fritzing: Validate Single FZP
- Fritzing: moduleId Fix (dry-run)
- Fritzing: moduleId Fix (apply)
- Fritzing: moduleId Post-Scan
- Fritzing: Verify Incoming Components
- Fritzing: Bundle Incoming Components (dry-run)
- Fritzing: Bundle Incoming Components (apply)

## Notes

- Run dry-run before apply for any modifying operation.
- Scripts create .bak backups before editing target files.
- Prefer parts/user scope unless you intentionally need to modify core parts.
