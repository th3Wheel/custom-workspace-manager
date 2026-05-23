# Fritzing Custom Part Creation Workflow (Canonical Template)

## 1. Collect Authoritative Reference Material

- Manufacturer datasheet (dimensions, pinout, tolerances)
- Mechanical drawings (DXF, SVG, PDF)
- High-resolution board photos (top + bottom)
- Electrical characteristics (digital/analog, I2C/SPI/UART)
- Confirm connector count and naming

## 2. Select a Base Template

Choose one:

- Modify an existing similar part (recommended)
- Start from a generic IC / header
- Begin from the Mystery Part (connector-only)

Document:

- Base part used
- Deviations from original

## 3. Define Part Metadata

- Title
- Description
- Author
- Tags
- Family
- Variant
- Datasheet URL

## 4. Create SVG Graphics

Each view requires its own SVG:

- breadboard.svg
- schematic.svg
- pcb.svg

### Breadboard View Requirements

- Wrapper group: id="breadboard"
- Each connector:
  - connectorXpin
  - connectorXterminal (optional but recommended)
- Accurate physical layout and silkscreen

### Schematic View Requirements

- Wrapper group: id="schematic"
- Pins exactly 0.1 inch long
- Unitless font sizes (for example, font-size="12")
- Connector IDs match .fzp

### PCB View Requirements

- Wrapper group: id="pcb"
- Pads sized per datasheet
- Hole size + copper ring defined
- Connector IDs match .fzp

## 5. Create the .fzp Definition

- Connector list with:
  - id="connectorX"
  - name="PinName"
  - type="male" | "female" | "pad"
- Map each connector to:
  - breadboardView
  - schematicView
  - pcbView

## 6. Validate the Part

Run:

- FritzingCheckPart (if available)
- Manual inspection:
  - Connector alignment
  - Pin numbering
  - SVG wrapper IDs
  - Terminal presence
  - PCB pad spacing

## 7. Package the Part

Bundle into .fzpz:

- part.fzp
- breadboard.svg
- schematic.svg
- pcb.svg

## 8. Integration and Testing

- Import into Fritzing
- Place on breadboard
- Route wires
- Export SVG/PNG to confirm rendering
- Test PCB export (Gerber)

## 9. Documentation

Include:

- Changelog
- Known limitations
- Datasheet link
- Verification notes

## 10. Submission (Optional)

- Post to Fritzing Forum -> parts-submit
- Include:
  - Images
  - Datasheet
  - Dimensions
  - Test results

## Repo Sync Rule

- Keep `scripts/`, `.vscode/tasks.json`, and the repo instructions in sync.
- When a new executable script is added, add or update the matching VS Code task in the same change
  unless there is a documented reason not to.
- When a script CLI changes, update the matching task and any usage examples in this document and
  the README at the same time.
