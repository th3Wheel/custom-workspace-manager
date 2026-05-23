# Fritzing Custom Part Creation Workflow

This document merges two tracks:

- A canonical, step-by-step part creation process.
- An AI-assisted operating protocol for generating or patching assets safely.

All requirements in this document are mandatory unless explicitly marked optional.

## AI-Assisted Operating Protocol

Use this protocol when an assistant is helping produce or edit part assets.

### Required behavior

- The assistant MUST provide 3 to 6 implementation options when proposing a new design or fix.
- At least 1 option MUST be unconventional.
- The assistant MUST verify dimensions, pin maps, holes, and tolerances directly against source
  references.
- If any information is ambiguous, blocked, missing, or contradictory, the assistant MUST stop and
  request clarification.
- The assistant MUST provide a step-by-step plan before writing XML or SVG.
- The assistant MUST wait for explicit user approval before generating full asset content.

### Safety and quality controls

- Pre-output check is REQUIRED: moduleId MUST match [part_type]\_[GUID].
- Pre-output check is REQUIRED: required files MUST be named correctly and mapped correctly.
- Reported issues MUST be fixed via iterative patching; only failing XML/SVG nodes may be modified
  unless a full rebuild is approved.
- If a troubleshooting sequence repeats 3 times, the 4th attempt MUST be blocked and replaced with a
  new strategy.
- For high pin-count or large graphics, output MUST be generated in sequential chunks to prevent
  truncation.

### Standard file set and naming

- part.fzp
- breadboard/breadboard.svg
- schematic/schematic.svg
- pcb/pcb.svg

These paths are required for the standard workflow.

### Preferred output packaging format (assistant responses)

- Emit exactly one plain text code block.
- Prefix each file with its relative path header in this order:

```plaintext
  - # incoming/components/[partname]/part.fzp

  - # incoming/components/[partname]/breadboard/breadboard.svg

  - # incoming/components/[partname]/schematic/schematic.svg

  - # incoming/components/[partname]/pcb/pcb.svg
```

No alternate output format is allowed for full-file generation.

## Canonical Template

## 1. Collect Authoritative Reference Material

- Manufacturer datasheet (dimensions, pinout, tolerances)
- Mechanical drawings (DXF, SVG, PDF)
- High-resolution board photos (top and bottom)
- Electrical characteristics (digital/analog, I2C/SPI/UART)
- Confirm connector count and naming

Gate 1 (required): Do not proceed to Step 2 until all reference items are available and internally
consistent.

## 2. Select a Base Template

Choose one:

- Modify an existing similar part (recommended)
- Start from a generic IC or header
- Begin from the Mystery Part (connector-only)

Document:

- Base part used
- Deviations from original

Gate 2 (required): Base part selection and deviations MUST be documented before any asset edits.

## 3. Define Part Metadata

- Title
- Description
- Author
- Tags
- Family
- Variant
- Datasheet URL

Gate 3 (required): Metadata fields MUST be complete before creating or editing SVG files.

## 4. Create SVG Graphics

Each view requires its own SVG:

- breadboard/breadboard.svg
- schematic/schematic.svg
- pcb/pcb.svg

### Breadboard View Requirements

- Wrapper group: id="breadboard"
- Each connector:
  - connectorXpin
  - connectorXterminal (optional but recommended)
- Accurate physical layout and silkscreen

Mandatory mapping rule: Every connector defined in part.fzp MUST map to a valid breadboard connector
ID.

### Schematic View Requirements

- Wrapper group: id="schematic"
- Pins exactly 0.1 inch long
- Unitless font sizes (for example font-size="12")
- Connector IDs match .fzp

Mandatory mapping rule: Every connector defined in part.fzp MUST map to a valid schematic connector
ID.

### PCB View Requirements

- Wrapper group: id="pcb"
- Pads sized per datasheet
- Hole size and copper ring defined
- Connector IDs match .fzp

Mandatory mapping rule: Every connector defined in part.fzp MUST map to a valid pcb connector ID.

For through-hole pads, use nested copper groups:

```xml
<g id="copper1">
  <g id="copper0">
    <!-- pads -->
  </g>
</g>
```

Gate 4 (required): Do not proceed to Step 5 until all three views satisfy wrapper and connector
mapping rules.

## 5. Create the .fzp Definition

- Connector list with:
  - id="connectorX"
  - name="PinName"
  - type="male" | "female" | "pad"
- Map each connector to:
  - breadboardView
  - schematicView
  - pcbView

Gate 5 (required): Connector IDs MUST be contiguous and consistent across .fzp and all SVG views.

## 6. Validate the Part

Run:

- FritzingCheckPart (if available)
- Repo validator:

```powershell
python scripts/validate_fzp.py "path/to/part.fzp"
```

Manual inspection:

- Connector alignment
- Pin numbering
- SVG wrapper IDs
- Terminal presence
- PCB pad spacing

Gate 6 (required): Validation is pass/fail. Any failure blocks packaging and must be fixed first.

## 7. Package the Part

Bundle into .fzpz:

- part.fzp
- breadboard/breadboard.svg
- schematic/schematic.svg
- pcb/pcb.svg

If you are processing incoming parts in this repo, verify and bundle with:

```powershell
python scripts/verify_and_bundle_components.py --incoming-dir incoming/components --output-dir <bundle_output_dir> --bundle
```

Gate 7 (required): Packaging is allowed only after Gate 6 passes.

## 8. Integration and Testing

- Import into Fritzing
- Place on breadboard
- Route wires
- Export SVG/PNG to confirm rendering
- Test PCB export (Gerber)

Gate 8 (required): Integration is complete only if all tests pass in all required views.

## 9. Documentation

Include:

- Changelog
- Known limitations
- Datasheet link
- Verification notes

Gate 9 (required): Documentation must include exact test outcomes and known limitations.

## 10. Submission (Optional)

- Post to Fritzing Forum in parts-submit
- Include:
  - Images
  - Datasheet
  - Dimensions
  - Test results

Optional step rule: If submission is performed, all materials above are mandatory.

## Final Acceptance Criteria

- All required gates (1 through 9) pass.
- No connector mapping mismatches exist across .fzp and SVG views.
- The part imports and wires correctly in Fritzing.
- Export checks (SVG/PNG and Gerber where applicable) pass.
- Documentation is complete and traceable to source references.

## References

- <https://fritzing.org/learning/tutorials/creating-custom-parts>
- <https://fritzing.org/fritzings-graphic-standards#download>
- <https://fritzing.org/learning/tutorials/creating-custom-parts/defining-part-specifications>
- <https://blog.fritzing.org/2012/10/09/new-parts-editor-released>
- <https://learn.sparkfun.com/tutorials/make-your-own-fritzing-parts>
- <https://github.com/RAPTOR7762/fritzing-parts-templates>
