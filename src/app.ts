import { PartsManager } from "./parts";
import { ChangeKind } from "./types";
import { WorkspaceManager } from "./workspace";

const workspaceManager = new WorkspaceManager();
const partsManager = new PartsManager();

const HELP = `
Custom Workspace Manager (Fritzing parts)

Commands:
  workspace:create <name> [description]
  workspace:list
  workspace:delete <name>

  part:add <workspace> <partName> [fzpPath]
  part:list [workspace]

  change:add <workspace> <partName> <kind> <summary>
  change:list <workspace> <partName>

Valid change kinds:
  part-editor | graphics | specifications | connectors | quality-check | generic-part | converter | metadata

Examples:
  npm start -- workspace:create MyParts "My Fritzing custom parts workspace"
  npm start -- part:add MyParts MCP23017 ./parts/MCP23017/MCP23017.fzp
  npm start -- change:add MyParts MCP23017 graphics "Updated breadboard SVG pin labels"
  npm start -- change:list MyParts MCP23017
`;

const asChangeKind = (value: string): ChangeKind => {
  const kinds = [
    "part-editor",
    "graphics",
    "specifications",
    "connectors",
    "quality-check",
    "generic-part",
    "converter",
    "metadata",
  ] as const;

  if (!kinds.includes(value as ChangeKind)) {
    throw new Error(`Invalid kind '${value}'.`);
  }

  return value as ChangeKind;
};

const print = (value: unknown): void => {
  if (typeof value === "string") {
    console.log(value);
    return;
  }
  console.log(JSON.stringify(value, null, 2));
};

const run = (): void => {
  const [, , command, ...args] = process.argv;

  if (
    !command ||
    command === "help" ||
    command === "--help" ||
    command === "-h"
  ) {
    print(HELP.trim());
    return;
  }

  switch (command) {
    case "workspace:create": {
      const [name, ...descriptionParts] = args;
      if (!name) {
        throw new Error("Missing workspace name.");
      }
      const workspace = workspaceManager.createWorkspace(
        name,
        descriptionParts.join(" ") || undefined,
      );
      print({ message: "Workspace ready.", workspace });
      return;
    }

    case "workspace:list": {
      print(workspaceManager.listWorkspaces());
      return;
    }

    case "workspace:delete": {
      const [name] = args;
      if (!name) {
        throw new Error("Missing workspace name.");
      }
      const deleted = workspaceManager.deleteWorkspace(name);
      print({
        message: deleted ? "Workspace deleted." : "Workspace not found.",
        deleted,
      });
      return;
    }

    case "part:add": {
      const [workspaceName, partName, fzpPath] = args;
      if (!workspaceName || !partName) {
        throw new Error("Usage: part:add <workspace> <partName> [fzpPath]");
      }
      const part = partsManager.addPart({
        workspaceName,
        name: partName,
        fzpPath,
      });
      print({ message: "Part added.", part });
      return;
    }

    case "part:list": {
      const [workspaceName] = args;
      print(partsManager.listParts(workspaceName));
      return;
    }

    case "change:add": {
      const [workspaceName, partName, kindRaw, ...summaryParts] = args;
      if (
        !workspaceName ||
        !partName ||
        !kindRaw ||
        summaryParts.length === 0
      ) {
        throw new Error(
          "Usage: change:add <workspace> <partName> <kind> <summary>",
        );
      }

      const change = partsManager.recordChange({
        workspaceName,
        partName,
        kind: asChangeKind(kindRaw),
        summary: summaryParts.join(" "),
      });

      print({ message: "Change recorded.", change });
      return;
    }

    case "change:list": {
      const [workspaceName, partName] = args;
      if (!workspaceName || !partName) {
        throw new Error("Usage: change:list <workspace> <partName>");
      }
      print(partsManager.listPartChanges(workspaceName, partName));
      return;
    }

    default:
      print(HELP.trim());
  }
};

try {
  run();
} catch (error) {
  const message = error instanceof Error ? error.message : "Unknown error";
  console.error(`Error: ${message}`);
  process.exitCode = 1;
}

export { partsManager, workspaceManager };
