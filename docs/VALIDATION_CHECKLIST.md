# Fritzing Part Validation Checklist

## 1. Connector Numbering

- All connectors use numeric IDs: connector0, connector1, ...
- No named connectors (for example, connectorGND) unless mapped correctly
- Count matches datasheet

## 2. SVG Wrapper Groups

- breadboard.svg -> <g id="breadboard">
- schematic.svg -> <g id="schematic">
- pcb.svg -> <g id="pcb">

## 3. SVG Connector IDs

For each connector X:

- breadboard: connectorXpin, connectorXterminal
- schematic: connectorXpin
- pcb: connectorXpad

## 4. Schematic Rules

- Pins exactly 0.1 inch long
- Unitless font sizes
- Clean stroke widths (1 px recommended)

## 5. PCB Rules

- Pad size matches datasheet
- Hole size correct
- Copper ring present
- Spacing meets manufacturer tolerances

## 6. .fzp Integrity

- moduleId unique
- Title, label, tags present
- Views mapped correctly
- Each connector has breadboard/schematic/pcb mapping

## 7. Functional Testing

- Import into Fritzing
- Place on breadboard
- Route wires
- Export SVG/PNG
- Export Gerbers
- Confirm no missing connectors or misaligned pads

## 8. Packaging

- .fzpz contains:
  - part.fzp
  - breadboard.svg
  - schematic.svg
  - pcb.svg
