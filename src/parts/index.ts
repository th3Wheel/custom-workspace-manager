import { AddPartChangeInput, AddPartInput, Part, PartChange } from "../types";
import { DEFAULT_DB_PATH, readDatabase, writeDatabase } from "../workspace";

const id = (prefix: string): string =>
  `${prefix}_${Date.now()}_${Math.random().toString(36).slice(2, 8)}`;

export class PartsManager {
  constructor(private readonly filePath = DEFAULT_DB_PATH) {}

  addPart(input: AddPartInput): Part {
    const database = readDatabase(this.filePath);
    const workspace = database.workspaces.find(
      (item) => item.name === input.workspaceName,
    );
    if (!workspace) {
      throw new Error(`Workspace '${input.workspaceName}' not found.`);
    }

    const existing = database.parts.find(
      (part) => part.workspaceId === workspace.id && part.name === input.name,
    );

    if (existing) {
      throw new Error(
        `Part '${input.name}' already exists in workspace '${input.workspaceName}'.`,
      );
    }

    const now = new Date().toISOString();
    const part: Part = {
      id: id("part"),
      workspaceId: workspace.id,
      name: input.name,
      description: input.description,
      fzpPath: input.fzpPath,
      breadboardSvgPath: input.breadboardSvgPath,
      schematicSvgPath: input.schematicSvgPath,
      pcbSvgPath: input.pcbSvgPath,
      createdAt: now,
      updatedAt: now,
      changes: [],
    };

    database.parts.push(part);
    writeDatabase(database, this.filePath);
    return part;
  }

  recordChange(input: AddPartChangeInput): PartChange {
    const database = readDatabase(this.filePath);
    const workspace = database.workspaces.find(
      (item) => item.name === input.workspaceName,
    );
    if (!workspace) {
      throw new Error(`Workspace '${input.workspaceName}' not found.`);
    }

    const part = database.parts.find(
      (item) =>
        item.workspaceId === workspace.id && item.name === input.partName,
    );

    if (!part) {
      throw new Error(
        `Part '${input.partName}' not found in workspace '${input.workspaceName}'.`,
      );
    }

    const change: PartChange = {
      id: id("chg"),
      kind: input.kind,
      summary: input.summary,
      files: input.files ?? [],
      links: input.links ?? [],
      createdAt: new Date().toISOString(),
    };

    part.changes.push(change);
    part.updatedAt = new Date().toISOString();
    writeDatabase(database, this.filePath);
    return change;
  }

  listParts(workspaceName?: string): Part[] {
    const database = readDatabase(this.filePath);
    if (!workspaceName) {
      return database.parts;
    }

    const workspace = database.workspaces.find(
      (item) => item.name === workspaceName,
    );
    if (!workspace) {
      return [];
    }

    return database.parts.filter((part) => part.workspaceId === workspace.id);
  }

  listPartChanges(workspaceName: string, partName: string): PartChange[] {
    const database = readDatabase(this.filePath);
    const workspace = database.workspaces.find(
      (item) => item.name === workspaceName,
    );
    if (!workspace) {
      return [];
    }

    const part = database.parts.find(
      (item) => item.workspaceId === workspace.id && item.name === partName,
    );
    return part?.changes ?? [];
  }
}

export default PartsManager;
