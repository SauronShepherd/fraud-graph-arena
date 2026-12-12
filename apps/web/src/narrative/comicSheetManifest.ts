import manifest from "./comic-sheet-manifest.json";

export interface ComicCropPoint {
  x: number;
  y: number;
}

export interface ComicCropRect {
  position: number;
  top_left: ComicCropPoint;
  bottom_right: ComicCropPoint;
}

export interface ComicSheetDefinition {
  path_id: string;
  case_id: string;
  kind: "OPENING" | "CLOSING";
  asset: string;
  source: string;
  embedded_dialogue: boolean;
  dialogue_mode?: "embedded" | "short-overlay";
  panels: ComicCropRect[];
}

export interface ComicSheetFrame {
  sheetId: string;
  asset: string;
  embeddedDialogue: boolean;
  dialogueMode: "embedded" | "short-overlay";
  frame: number;
  crop: ComicCropRect;
}

const sheets = manifest.sheets as Record<string, ComicSheetDefinition>;
const frameCount = Number(manifest.frame_count_per_sheet);

export const COMIC_ART_SHEET_IDS = Object.keys(sheets) as readonly string[];
export const COMIC_SHEET_FRAME_COUNT = frameCount;

function sheetNumber(sheetId: string): number {
  return Number(sheetId.match(/_(\d+)$/)?.[1] ?? 0);
}

export function resolveComicSheetFrame(pageId: string, kind: ComicSheetDefinition["kind"], pageIndex: number): ComicSheetFrame | null {
  const prefix = pageId.match(/^([APTS]\d+)/)?.[1];
  if (!prefix || !Number.isFinite(pageIndex) || pageIndex < 0) return null;
  const side = kind === "OPENING" ? "OPEN" : "CLOSE";
  const candidates = Object.keys(sheets)
    .filter((sheetId) => sheetId.startsWith(`${prefix}_${side}_`))
    .sort((left, right) => sheetNumber(left) - sheetNumber(right));
  const sheetIndex = Math.floor(pageIndex / frameCount);
  const sheetId = candidates[sheetIndex];
  if (!sheetId) return null;
  const definition = sheets[sheetId];
  const frame = pageIndex % frameCount;
  const crop = definition.panels[frame];
  if (!crop) return null;
  return {
    sheetId,
    asset: definition.asset,
    embeddedDialogue: definition.embedded_dialogue,
    dialogueMode: definition.dialogue_mode ?? (definition.embedded_dialogue ? "embedded" : "short-overlay"),
    frame,
    crop,
  };
}

export function comicSheetManifestForTest(): typeof manifest {
  return manifest;
}
