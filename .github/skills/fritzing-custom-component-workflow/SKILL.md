# Fritzing Custom Component Workflow

Use this skill to create or integrate a custom Fritzing part end-to-end with fewer connector and SVG
errors.

## When to use

Use this skill when you need to:

- Create a new custom part from datasheet information.
- Adapt an existing forum or GitHub part to a new variant.
- Integrate a part into local bins and prepare it for sharing.
- Troubleshoot connector mapping, SVG structure, or moduleId issues.

## Required inputs

Collect these before editing:

- Mechanical dimensions (body size, pin spacing, holes, keepouts).
- Pin map with exact order and names.
- Interface behavior (power, analog/digital, I2C/SPI/UART, active-low details).
- Source references (datasheet, product page, photos front/back).

## Workflow

1. Select a base part

- Prefer cloning the closest known-good part instead of starting from scratch.
- Keep connector numbering stable from the beginning.

2. Define the part in Part Creator

- Set title, label, tags, and author/version metadata.
- Create connector list once and treat numbering as canonical.

3. Build view SVGs

- Breadboard: include top-level breadboard group and connector pin/terminal IDs.
- Schematic: use consistent pin geometry and a top-level schematic group.
- PCB: include top-level pcb group and pads matching connector indices.

4. Enforce connector conventions

- Part connectors: connector0, connector1, connector2, ...
- SVG IDs: connector0pin, connector0terminal, connector0pad (as applicable).
- Do not switch to name-based connector IDs once numbering is established.

5. Validate

- Run static checks (group IDs, connector IDs, missing terminals, mapping drift).
- Perform a smoke test in Fritzing by wiring each connector in all views.
- Export once to verify rendering and connector survivability.

6. Package and integrate

- Bundle .fzp with all required SVG views.
- Import to local workspace bins (Contrib or Mine).
- Keep a versioned package copy for rollback.

7. Share for review

- Post bundle to Fritzing forum parts-help/parts-submit.
- Include references, dimensions, tested behavior, and known limitations.

## Common failure patterns

- Missing top-level SVG view groups.
- Missing connector terminal elements.
- Pin/pad IDs inconsistent across views.
- Schematic pin geometry not following normal conventions.
- Metadata and filename drift after moduleId changes.

## Repo sync rule

- Keep executable scripts, VS Code tasks, and documentation in sync.
- If you add a new script under `scripts/`, add or update the matching task in `.vscode/tasks.json`
  in the same change unless there is a documented reason not to.
- If you change a script interface, update the task arguments and any repo instructions that show
  the command.

## Recommended output format

When using this skill, return:

1. Short summary of intended part behavior.
2. Connector map table (index, label, function).
3. Validation findings (pass/fail with fixes).
4. Packaging and integration steps.
5. Forum-share checklist status.

## Acceptance criteria

- Connector indexing is consistent across .fzp, breadboard, schematic, and pcb views.
- Required wrapper groups exist in all SVG views.
- Validation findings are explicit (pass/fail) with concrete remediation for failures.
- Packaging plan includes .fzp and all required SVG assets.
- Share-readiness call is explicit (ready/not ready).

## Invocation example

Prompt example:

- Create a custom Fritzing part for a 3-pin water level sensor module and include connector mapping
  for breadboard, schematic, and pcb views.

Expected response shape:

1. Part behavior summary.
2. Connector map table.
3. SVG and .fzp mapping plan.
4. Validation checklist status.
5. Packaging and forum-share readiness.
