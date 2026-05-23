# Fritzing Direct Part Implementation Workflow

Use this skill to implement a new custom Fritzing part without running the scaffold step.

## When to use

Use this skill when you need to:

- Create a new part by cloning the closest known-good part.
- Adapt an existing in-repo or local part to a new variant.
- Keep full control over filenames, folder layout, and connector edits.
- Avoid introducing an intermediate scaffold folder you will immediately replace.

## Required inputs

Collect these before editing:

- Source references: datasheet, product page, front/back photos.
- Mechanical dimensions: body size, pin pitch, hole spacing, keepouts.
- Exact connector map: index, label, electrical function.
- Chosen base part path to clone.
- Intended output folder name and final moduleId.

## Safety rules

- Clone the closest known-good part instead of editing the source part in place.
- Pick the final moduleId before touching SVG connector mappings.
- Keep connector numbering canonical: connector0, connector1, connector2, ...
- Validate the new .fzp before manual Fritzing smoke testing.

## Canonical workflow

1. Select a base part

- Choose the nearest existing part by footprint, connector count, and view style.
- Prefer a part that already wires correctly in all three views.

2. Duplicate the part folder manually

- Copy the full part folder to a new destination.
- Rename the main .fzp file to the intended final part filename.
- Keep the copied SVG view files together so path references remain easy to update.

3. Set final metadata first

- Update moduleId, title, label, author, tags, and version metadata in the .fzp.
- Confirm the .fzp filename and moduleId describe the same final part.

4. Freeze connector numbering

- Decide connector indices once and treat them as canonical.
- Update connector labels and functions in the .fzp without switching to name-based IDs.
- Ensure every connector remains mapped to breadboard, schematic, and pcb views.

5. Adapt the SVG views

- Breadboard: verify wrapper group and connectorXpin or connectorXterminal IDs.
- Schematic: keep readable geometry and connectorXpin IDs aligned to the .fzp.
- PCB: keep wrapper group and connectorXpad IDs aligned to the .fzp.
- Rename only the asset filenames that need to change after the XML references are updated.

6. Validate locally

- Run scripts/validate_fzp.py against the new .fzp.
- Resolve missing wrappers, duplicate connector IDs, or mapping drift before opening Fritzing.

7. Smoke test in Fritzing

- Import the new part.
- Wire every connector in Breadboard.
- Switch views and verify connectivity survives.
- Export once to confirm rendering survives.

8. Package and document

- Keep the .fzp and required SVG assets together.
- Record source references, deviations from the base part, and known limitations.
- Update docs/CHANGELOG.txt if the part is intended to be shared or versioned in this repo.

## Recommended command path

1. Duplicate the closest part folder manually in the workspace.
2. Edit the copied .fzp and SVG assets.
3. Validate one file explicitly:

- python scripts/validate_fzp.py "<absolute_path_to_new_part>.fzp"

## Output format for this skill

When using this skill, return:

1. Base part selected and why it was chosen.
2. Final moduleId, folder, and output file names.
3. Connector map table (index, label, function).
4. Validation findings.
5. Go or no-go decision for Fritzing smoke test or sharing.

## Acceptance criteria

- The workflow starts from a copied known-good part rather than the scaffold template.
- moduleId, .fzp filename, and asset references are aligned before validation.
- Connector numbering is stable and consistent across all views.
- Validation output is explicit before runtime smoke testing.
- Packaging notes identify the source part and the edits made.

## Invocation example

Prompt example:

- Create a new RS485 tail variant by cloning the closest existing part and implement it without
  using the scaffold step.

Expected response shape:

1. Base part and target folder.
2. Metadata and connector plan.
3. SVG adaptation plan.
4. Validation status.
5. Packaging and share-readiness decision.
