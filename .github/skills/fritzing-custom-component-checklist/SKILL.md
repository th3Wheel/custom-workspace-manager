# Fritzing Custom Component Checklist

Use this skill as a quality gate before publishing or integrating any custom Fritzing part.

## When to use

Use this skill when you need a repeatable pass/fail checklist for:

- New custom parts.
- Modified community parts.
- moduleId or connector remapping fixes.

## Checklist template

Copy this template into your issue, PR, or release note and mark each line.

### A) Source correctness

- [ ] Datasheet or manufacturer reference linked.
- [ ] Physical dimensions verified.
- [ ] Pin order verified against source.
- [ ] Electrical function of each pin documented.

### B) Part definition (.fzp)

- [ ] moduleId is stable and unique.
- [ ] Connector indices are contiguous (connector0..N).
- [ ] Connector labels/functions match documentation.
- [ ] Metadata (title/tags/version) updated.

### C) Breadboard SVG

- [ ] Breadboard wrapper group exists.
- [ ] Every connector has valid pin target.
- [ ] Terminal targets exist where required.
- [ ] Silkscreen/labels do not obscure pins.

### D) Schematic SVG

- [ ] Schematic wrapper group exists.
- [ ] Pin geometry is consistent and readable.
- [ ] Connector IDs map 1:1 to .fzp indices.
- [ ] Text labels are legible and not clipped.

### E) PCB SVG

- [ ] PCB wrapper group exists.
- [ ] Pad/hole geometry matches footprint intent.
- [ ] Connector pad IDs map 1:1 to .fzp indices.
- [ ] Orientation marker and board outline are sensible.

### F) Cross-view integrity

- [ ] Same connector numbering in all views.
- [ ] No orphan connector IDs.
- [ ] No duplicate connector IDs.
- [ ] Optional: run external checker and resolve warnings.

### G) Runtime smoke test

- [ ] Part imports without errors.
- [ ] Each connector accepts wiring in Breadboard.
- [ ] View switching preserves connectivity.
- [ ] Exported diagram includes the part correctly.

### H) Packaging and release

- [ ] Bundle includes .fzp + all required SVGs.
- [ ] Versioned archive created for rollback.
- [ ] Changelog entry includes what changed and why.
- [ ] Forum post includes references and test notes.

## Pass criteria

A part is release-ready when all checklist items are complete, or any exceptions are explicitly
documented with impact and mitigation.

## Suggested response format

When using this skill, output:

1. Completed checklist with pass/fail marks.
2. Blockers (if any) and exact fixes.
3. Final go/no-go decision.

## Acceptance criteria

- Every checklist section is reported with explicit pass/fail status.
- Blocking issues include exact target file and concrete fix guidance.
- Final decision is unambiguous (go/no-go).
- Any exceptions are documented with impact and mitigation.

## Invocation example

Prompt example:

- Validate this custom .fzp and its three SVGs and tell me if it is ready to publish.

Expected response shape:

1. Completed checklist with pass/fail marks.
2. Blocking issues with exact file-level fixes.
3. Final release decision (go or no-go).
