import { createContext, useContext, useEffect, useRef, useState, type FormEvent, type ReactNode } from "react";
import { runGenieQuery } from "../api/client";
import type { GenieExecutionTarget, GenieQueryResponse, Workspace } from "../api/contracts";
import { BOARD_ENGINE_MODES, boardEngineMode, type BoardEngineId } from "./engineModes";

export type ConsoleKind = "normal" | "graphframes" | "zingg" | "genie";
type ConsoleLine = { id: string; kind: ConsoleKind; command: string; output: string; status: string };
export type ConsoleLineInput = Omit<ConsoleLine, "id">;

export const QUERY_MODES = BOARD_ENGINE_MODES;

const MAX_CONSOLE_LINES = 200;
const CONSOLE_STORAGE_VERSION = 1;

const GenieConsoleContext = createContext<((line: ConsoleLineInput) => void) | null>(null);

export function useGenieConsole(): ((line: ConsoleLineInput) => void) | null {
  return useContext(GenieConsoleContext);
}

function consoleStorageKey(roundId: string): string {
  return `fga:genie-console:${roundId}`;
}

function readConsoleLines(roundId: string): ConsoleLine[] {
  try {
    const raw = globalThis.localStorage?.getItem(consoleStorageKey(roundId))
      ?? globalThis.sessionStorage?.getItem(consoleStorageKey(roundId));
    if (!raw) return [];
    const parsed: unknown = JSON.parse(raw);
    const storedLines = Array.isArray(parsed) ? parsed : (parsed && typeof parsed === "object" && "version" in parsed && (parsed as { version?: unknown }).version === CONSOLE_STORAGE_VERSION && Array.isArray((parsed as { lines?: unknown }).lines) ? (parsed as unknown as { lines: unknown[] }).lines : []);
    const validLines = storedLines.filter((line): line is ConsoleLine => Boolean(line) && typeof line === "object"
      && typeof (line as ConsoleLine).id === "string"
      && ["normal", "graphframes", "zingg", "genie"].includes((line as ConsoleLine).kind)
      && typeof (line as ConsoleLine).command === "string"
      && typeof (line as ConsoleLine).output === "string"
      && typeof (line as ConsoleLine).status === "string");
    return validLines.slice(-MAX_CONSOLE_LINES);
  } catch {
    return [];
  }
}

function compactOperation(response: GenieQueryResponse): string {
  if (!response.operations.length) return response.explanation || response.status;
  const summaries = response.operations.map((operation, index) => {
    const row = operation.rows[0];
    const rowSummary = row ? Object.entries(row).map(([key, value]) => `${key}=${String(value)}`).join(" · ") : "no rows";
    const provider = String(operation.provenance?.provider ?? operation.backend);
    const execution = operation.provenance?.actual_engine_run === false ? "fallback" : provider;
    const detail = operation.explanation && operation.rows.length === 0
      ? operation.explanation
      : operation.explanation
        ? `${operation.explanation} · ${rowSummary}`
        : `${operation.status} · ${operation.route} · ${rowSummary}`;
    return `${response.operations.length > 1 ? `#${index + 1} ` : ""}${detail} · ${execution}`;
  });
  return summaries.join(" | ");
}

const NOT_UNDERSTOOD_MESSAGES = [
  "No he podido entender esa orden. Prueba a formularla de forma más concreta.",
  "La consulta no ha quedado clara. Indica qué nodo, edge o relación quieres investigar.",
  "Genie necesita una instrucción más precisa para abrir ese expediente.",
  "No puedo procesar esa orden todavía. Describe la acción y el elemento que quieres consultar.",
  "La máquina ha recibido la consulta, pero no una intención investigable.",
  "Prueba con una pregunta más directa sobre un nodo, una relación o un recorrido.",
  "Esa formulación no ha producido una consulta válida. Especifica el objetivo.",
  "La orden queda provisionalmente sin interpretar. Reduce la ambigüedad.",
];

function narrativeFailure(status?: string): string {
  if (status === "GENIE_UNAVAILABLE") return "El proveedor seleccionado no está disponible. No se ha revelado evidencia y no se ha cobrado la interacción.";
  if (status === "REFUSED_PROTECTED_DATA" || status === "REFUSED_UNSAFE_INPUT") return "La orden ha sido rechazada por la frontera de seguridad. No se ha revelado evidencia.";
  return NOT_UNDERSTOOD_MESSAGES[0];
}

interface GenieTypewriterProps {
  workspace: Workspace;
  children?: ReactNode;
  onNodeSelect?(id: string): boolean | void;
  onEdgeSelect?(id: string): boolean | void;
  onFraudSelect?(id: string): boolean | void;
  onClaimSelect?(id: string): boolean | void;
  onClearSelection?(): void;
  onRelationshipsReveal?(rows: Record<string, unknown>[]): void;
  onCommandCost?(kind: ConsoleKind, credits: number, minutes: number): void;
  onBalanceUpdate?(credits: number, timeRemainingSeconds: number): void;
  creditsRemaining?: number;
  timeRemainingSeconds?: number;
  queryTarget?: Exclude<GenieExecutionTarget, "AUTO" | "GENIE">;
}

function localCommand(command: string): { kind: ConsoleKind; output: string; status: string; action?: "node" | "edge" | "fraud" | "claim" | "clear"; id?: string } | null {
  const normalized = command.trim().replace(/\s+/g, " ");
  const match = normalized.match(/^(?:INSPECT|SELECT)\s+(NODE|EDGE)\s+([^\s]+)$/i);
  if (match) return { kind: "normal", output: `Selection request queued for ${match[1].toUpperCase()} ${match[2]}.`, status: "LOCAL_SELECTION", action: match[1].toLowerCase() as "node" | "edge", id: match[2] };
  const fraud = normalized.match(/^(?:MARK|SELECT)\s+FRAUD(?:\s+CANDIDATE)?\s+([^\s]+)$/i);
  if (fraud) return { kind: "normal", output: `Fraud candidate mark requested for ${fraud[1]}.`, status: "LOCAL_SELECTION", action: "fraud", id: fraud[1] };
  const claim = normalized.match(/^(?:USE|SELECT|MARK)\s+CLAIM\s+([^\s]+)$/i);
  if (claim) return { kind: "normal", output: `Evidence claim selection requested for ${claim[1]}.`, status: "LOCAL_SELECTION", action: "claim", id: claim[1] };
  if (/^(?:CLEAR|RESET)\s+(?:SELECTION|FOCUS)$/i.test(normalized)) return { kind: "normal", output: "The active graph selection was cleared.", status: "LOCAL_SELECTION", action: "clear" };
  return null;
}

export function GenieTypewriter({ workspace, children, onNodeSelect, onEdgeSelect, onFraudSelect, onClaimSelect, onClearSelection, onRelationshipsReveal, onCommandCost, onBalanceUpdate, creditsRemaining, timeRemainingSeconds, queryTarget = "LOCAL" }: GenieTypewriterProps) {
  const [question, setQuestion] = useState("");
  const [busy, setBusy] = useState(false);
  const [lines, setLines] = useState<ConsoleLine[]>(() => readConsoleLines(workspace.round.id));
  const [fontSize, setFontSize] = useState<"small" | "medium" | "large">("medium");
  const [mode, setMode] = useState<BoardEngineId>("graphframes");
  const [printedLength, setPrintedLength] = useState<number | null>(null);
  const requestAbort = useRef<AbortController | null>(null);
  const availableCredits = creditsRemaining ?? workspace.round.money_remaining ?? workspace.round.credits_remaining;
  const availableSeconds = timeRemainingSeconds ?? workspace.round.time_remaining_seconds;
  const selectedMode = boardEngineMode(mode);
  const executionHint = mode === "genie"
    ? "REMOTE PROVIDER OPTIONAL"
    : queryTarget === "LAKEBASE" ? "LAKEBASE PUBLISHED DATA" : "LOCAL CASE RUNTIME";
  const insufficientCredits = availableCredits < selectedMode.cost;
  const insufficientTime = availableSeconds !== undefined && availableSeconds < selectedMode.minutes * 60;
  const paidQueryUnavailable = question.trim().length > 0
    && localCommand(question) === null
    && (insufficientCredits || insufficientTime);
  const appendLine = (line: ConsoleLineInput) => setLines((current) => [...current, {
    ...line,
    id: `${workspace.round.id}-${Date.now()}-${current.length}`,
  }].slice(-MAX_CONSOLE_LINES));

  useEffect(() => {
    const latest = lines[lines.length - 1];
    if (!latest) return setPrintedLength(null);
    setPrintedLength(0);
    let printed = 0;
    const timer = window.setInterval(() => {
      printed = Math.min(latest.output.length, printed + 3);
      setPrintedLength(printed);
      if (printed >= latest.output.length) window.clearInterval(timer);
    }, 18);
    return () => window.clearInterval(timer);
  }, [lines.length, lines[lines.length - 1]?.id]);

  useEffect(() => {
    try {
      globalThis.localStorage?.setItem(consoleStorageKey(workspace.round.id), JSON.stringify({ version: CONSOLE_STORAGE_VERSION, lines: lines.slice(-MAX_CONSOLE_LINES) }));
    } catch {
      // The console is still useful when storage is unavailable.
    }
  }, [lines, workspace.round.id]);

  useEffect(() => () => requestAbort.current?.abort(), []);

  const submit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    const command = question.trim();
    if (!command || busy) return;
    setBusy(true);
    try {
      const local = localCommand(command);
      if (local) {
        if (local.action === "clear") onClearSelection?.();
        const accepted = local.action === "node" ? onNodeSelect?.(local.id ?? "")
          : local.action === "edge" ? onEdgeSelect?.(local.id ?? "")
            : local.action === "fraud" ? onFraudSelect?.(local.id ?? "")
              : local.action === "claim" ? onClaimSelect?.(local.id ?? "") : true;
        if (local.action !== "clear" && accepted === false) throw new Error("Unknown graph target");
        appendLine({ kind: local.kind, command, output: local.action === "clear" ? local.output : `${local.output} The board selection is now authoritative.`, status: local.status });
        setQuestion("");
        return;
      }
      if (insufficientCredits || insufficientTime) {
        const reason = insufficientCredits ? "Not enough credits" : "Not enough time";
        appendLine({ kind: "normal", command, output: `${reason} for ${selectedMode.label}. Choose an affordable engine or use a local board command.`, status: availableCredits < selectedMode.cost ? "INSUFFICIENT_CREDITS" : "INSUFFICIENT_TIME" });
        setQuestion("");
        return;
      }
      const controller = new AbortController();
      requestAbort.current = controller;
      const response = await runGenieQuery(workspace.round.id, { question: command, target: mode === "genie" ? "GENIE" : queryTarget, mode: selectedMode.api }, controller.signal);
      const completedRelationships = response.operations
        .filter((operation) => operation.status.toUpperCase() === "COMPLETED" && operation.intent?.subject === "RELATIONSHIPS")
        .flatMap((operation) => operation.rows);
      if (completedRelationships.length) onRelationshipsReveal?.(completedRelationships);
      if (response.credits_remaining !== undefined && response.time_remaining_seconds !== undefined) onBalanceUpdate?.(response.credits_remaining, response.time_remaining_seconds);
      const kind = selectedMode.id;
      const completed = response.status.toUpperCase() === "COMPLETED";
      appendLine({
        kind,
        command,
        output: completed ? compactOperation(response) : narrativeFailure(response.status),
        status: completed ? response.status : response.status,
      });
      if (completed && response.credits_remaining === undefined) onCommandCost?.(kind, selectedMode.cost, selectedMode.minutes);
      setQuestion("");
    } catch (error) {
      if (error instanceof DOMException && error.name === "AbortError") return;
      appendLine({ kind: "normal", command, output: narrativeFailure(), status: "ERROR" });
      setQuestion("");
    } finally {
      requestAbort.current = null;
      setBusy(false);
    }
  };

  return (
    <section className="typewriter" aria-labelledby="typewriter-title">
      <div className={`typewriter-roll typewriter-roll--${fontSize}`}>
        <div className="typewriter-roll__header">
          <div><span className="typewriter-roll__brand">GENIE INTERPRETER</span><span className="typewriter-roll__hint">{executionHint}</span></div>
          <span className="typewriter-roll__status" role="status">{busy ? "PROCESSING" : "READY"}</span>
        </div>
        <div className="typewriter-feed" aria-busy={busy}>
          {lines.length ? lines.map((line) => <article className={`typewriter-line typewriter-line--${line.kind}`} key={line.id}>
            <div className="typewriter-line__command"><span aria-hidden="true">›</span><strong>{line.command}</strong><small>{line.status}</small></div>
            <p>{line === lines[lines.length - 1] && printedLength !== null ? line.output.slice(0, printedLength) : line.output}</p>
          </article>) : <p className="typewriter-feed__empty">Type a bounded question. The interpreter will print the receipt here.</p>}
        </div>
        <p className="sr-only" role="status" aria-live="polite" aria-atomic="true">{lines[lines.length - 1]?.output ?? ""}</p>
        <form className="typewriter-prompt" onSubmit={(event) => void submit(event)}>
          <label htmlFor="genie-command">Genie command</label>
          <span aria-hidden="true">›</span>
          <input id="genie-command" value={question} maxLength={4000} onChange={(event) => setQuestion(event.target.value)} placeholder="Ask about a published record or relationship…" autoComplete="off" />
          {busy ? <button type="button" aria-label="Cancel Genie command" onClick={() => requestAbort.current?.abort()}>Cancel</button> : <button type="submit" aria-label="Run Genie command" disabled={!question.trim() || paidQueryUnavailable} title={paidQueryUnavailable ? insufficientCredits ? "Insufficient credits for the selected engine" : "Insufficient time for the selected engine" : undefined}>Run</button>}
        </form>
        <div className="typewriter-size-controls" aria-label="Typewriter text size">
          <span>TEXT</span>
          {(["small", "medium", "large"] as const).map((size) => <button key={size} type="button" className={fontSize === size ? "is-active" : ""} aria-pressed={fontSize === size} onClick={() => setFontSize(size)}>{size === "small" ? "A" : size === "medium" ? "A+" : "A++"}</button>)}
          <button type="button" onClick={() => setLines([])} disabled={busy || lines.length === 0}>Clear</button>
        </div>
      </div>
      <div className="typewriter-engine-strip" id="typewriter-title" aria-label="Query engine">
        {QUERY_MODES.map((item) => { const itemInsufficientCredits = availableCredits < item.cost; const itemInsufficientTime = availableSeconds !== undefined && availableSeconds < item.minutes * 60; const unavailable = itemInsufficientCredits || itemInsufficientTime; return <button key={item.id} type="button" className={`typewriter-engine typewriter-engine--${item.id}${mode === item.id ? " is-active" : ""}`} aria-pressed={mode === item.id} aria-disabled={unavailable} aria-label={`${item.label}, ${item.cost} coin${item.cost === 1 ? "" : "s"}, ${item.minutes}m`} disabled={unavailable} title={`${item.label}: ${item.cost} coin${item.cost === 1 ? "" : "s"}, ${item.minutes} minute${item.minutes === 1 ? "" : "s"}. Includes ${item.includes}.${itemInsufficientCredits ? " Insufficient credits." : itemInsufficientTime ? " Insufficient time." : ""}`} onClick={() => setMode(item.id)}>
          <span className={`typewriter-engine__mark typewriter-engine__mark--${item.id}`} aria-hidden="true" data-brand-fallback="official-logo-missing">{item.id === "graphframes" ? "GF" : item.id === "zingg" ? "Z" : "G"}</span><span className="sr-only">{item.label}</span><strong>{item.label}</strong><small>{item.cost} coin{item.cost === 1 ? "" : "s"} · {item.minutes}m · {itemInsufficientCredits ? "unavailable" : itemInsufficientTime ? "unavailable" : "ready"}</small>
        </button>; })}
      </div>
      <GenieConsoleContext.Provider value={appendLine}>
        <div className="typewriter-actions">{children}</div>
      </GenieConsoleContext.Provider>
    </section>
  );
}
