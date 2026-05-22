import * as fs from "fs";
import * as path from "path";
import { Workspace, WorkspaceDatabase } from "../types";

export const DEFAULT_DB_PATH = path.resolve(
  process.cwd(),
  "fritzing-custom-parts.json",
);

export const createEmptyDatabase = (): WorkspaceDatabase => ({
  version: 1,
  workspaces: [],
  parts: [],
});

export const readDatabase = (filePath = DEFAULT_DB_PATH): WorkspaceDatabase => {
  if (!fs.existsSync(filePath)) {
    return createEmptyDatabase();
  }

  const raw = fs.readFileSync(filePath, "utf8").trim();
  if (!raw) {
    return createEmptyDatabase();
  }

  const parsed = JSON.parse(raw) as Partial<WorkspaceDatabase>;
  return {
    version: parsed.version ?? 1,
    workspaces: parsed.workspaces ?? [],
    parts: parsed.parts ?? [],
  };
};

export const writeDatabase = (
  database: WorkspaceDatabase,
  filePath = DEFAULT_DB_PATH,
): void => {
  fs.writeFileSync(filePath, JSON.stringify(database, null, 2));
};

export class WorkspaceManager {
  constructor(private readonly filePath = DEFAULT_DB_PATH) {}

  createWorkspace(name: string, description?: string): Workspace {
    const database = readDatabase(this.filePath);
    const existing = database.workspaces.find(
      (workspace) => workspace.name === name,
    );
    if (existing) {
      return existing;
    }

    const now = new Date().toISOString();
    const workspace: Workspace = {
      id: `ws_${Date.now()}_${Math.random().toString(36).slice(2, 8)}`,
      name,
      description,
      createdAt: now,
      updatedAt: now,
    };

    database.workspaces.push(workspace);
    writeDatabase(database, this.filePath);
    return workspace;
  }

  deleteWorkspace(name: string): boolean {
    const database = readDatabase(this.filePath);
    const workspace = database.workspaces.find((item) => item.name === name);
    if (!workspace) {
      return false;
    }

    database.workspaces = database.workspaces.filter(
      (item) => item.id !== workspace.id,
    );
    database.parts = database.parts.filter(
      (part) => part.workspaceId !== workspace.id,
    );
    writeDatabase(database, this.filePath);
    return true;
  }

  listWorkspaces(): Workspace[] {
    return readDatabase(this.filePath).workspaces;
  }

  findWorkspaceByName(name: string): Workspace | undefined {
    return readDatabase(this.filePath).workspaces.find(
      (workspace) => workspace.name === name,
    );
  }
}

export default WorkspaceManager;
