export type ChangeKind =
  | "part-editor"
  | "graphics"
  | "specifications"
  | "connectors"
  | "quality-check"
  | "generic-part"
  | "converter"
  | "metadata";

export interface Workspace {
  id: string;
  name: string;
  description?: string;
  createdAt: string;
  updatedAt: string;
}

export interface PartChange {
  id: string;
  kind: ChangeKind;
  summary: string;
  files: string[];
  links: string[];
  createdAt: string;
}

export interface Part {
  id: string;
  workspaceId: string;
  name: string;
  description?: string;
  fzpPath?: string;
  breadboardSvgPath?: string;
  schematicSvgPath?: string;
  pcbSvgPath?: string;
  createdAt: string;
  updatedAt: string;
  changes: PartChange[];
}

export interface WorkspaceDatabase {
  version: number;
  workspaces: Workspace[];
  parts: Part[];
}

export interface AddPartInput {
  workspaceName: string;
  name: string;
  description?: string;
  fzpPath?: string;
  breadboardSvgPath?: string;
  schematicSvgPath?: string;
  pcbSvgPath?: string;
}

export interface AddPartChangeInput {
  workspaceName: string;
  partName: string;
  kind: ChangeKind;
  summary: string;
  files?: string[];
  links?: string[];
}
