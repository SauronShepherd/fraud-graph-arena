import { createContext, useContext, useEffect, useState, type FormEvent, type ReactNode } from "react";
import { runGenieQuery } from "../api/client";
import type { GenieQueryMode, GenieQueryResponse, Workspace } from "../api/contracts";

export type ConsoleKind = "normal" | "graphframes" | "zingg" | "genie";
type ConsoleLine = { id: string; kind: ConsoleKind; command: string; output: string; status: string };
export type ConsoleLineInput = Omit<ConsoleLine, "id">;

const QUERY_MODES: readonly { id: ConsoleKind; api: GenieQueryMode; label: string; cost: number; minutes: number; includes: string }[] = [
  { id: "normal", api: "NORMAL", label: "Normal", cost: 1, minutes: 1, includes: "local emulator" },
  { id: "graphframes", api: "GRAPHFRAMES", label: "GraphFrames", cost: 2, minutes: 2, includes: "normal + graph traversal" },
  { id: "zingg", api: "ZINGG", label: "Zingg", cost: 3, minutes: 3, includes: "GraphFrames + identity matching" },
  { id: "genie", api: "GENIE", label: "Genie", cost: 4, minutes: 4, includes: "Zingg + Databricks remote" },
];

const GenieConsoleContext = createContext<((line: ConsoleLineInput) => void) | null>(null);

export function useGenieConsole(): ((line: ConsoleLineInput) => void) | null {
  return useContext(GenieConsoleContext);
}

function consoleStorageKey(roundId: string): string {
  return `fga:genie-console:${roundId}`;
}

function readConsoleLines(roundId: string): ConsoleLine[] {
  try {
    const raw = globalThis.sessionStorage?.getItem(consoleStorageKey(roundId));
    if (!raw) return [];
    const parsed: unknown = JSON.parse(raw);
    if (!Array.isArray(parsed)) return [];
    return parsed.filter((line): line is ConsoleLine => Boolean(line) && typeof line === "object"
      && typeof (line as ConsoleLine).id === "string"
      && ["normal", "graphframes", "zingg", "genie"].includes((line as ConsoleLine).kind)
      && typeof (line as ConsoleLine).command === "string"
      && typeof (line as ConsoleLine).output === "string"
      && typeof (line as ConsoleLine).status === "string");
  } catch {
    return [];
  }
}

function compactOperation(response: GenieQueryResponse): string {
  const operation = response.operations[response.operations.length - 1];
  if (!operation) return response.explanation || response.status;
  const row = operation.rows[0];
  const rowSummary = row ? Object.entries(row).slice(0, 3).map(([key, value]) => `${key}=${String(value)}`).join(" · ") : "no rows";
  if (operation.explanation && operation.rows.length === 0) return operation.explanation;
  return operation.explanation
    ? `${operation.explanation} · ${rowSummary}`
    : `${operation.status} · ${operation.route} · ${rowSummary}`;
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

function narrativeFailure(): string {
  return `${NOT_UNDERSTOOD_MESSAGES[0]} ${NOT_UNDERSTOOD_MESSAGES.slice(1, 6).join(" ")}`;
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

export function GenieTypewriter({ workspace, children, onNodeSelect, onEdgeSelect, onFraudSelect, onClaimSelect, onClearSelection, onRelationshipsReveal, onCommandCost }: GenieTypewriterProps) {
  const [question, setQuestion] = useState("");
  const [busy, setBusy] = useState(false);
  const [feedback, setFeedback] = useState("");
  const [lines, setLines] = useState<ConsoleLine[]>(() => readConsoleLines(workspace.round.id));
  const [fontSize, setFontSize] = useState<"small" | "medium" | "large">("medium");
  const [mode, setMode] = useState<ConsoleKind>("normal");
  const [printedLength, setPrintedLength] = useState<number | null>(null);
  const appendLine = (line: ConsoleLineInput) => setLines((current) => [...current, {
    ...line,
    id: `${workspace.round.id}-${Date.now()}-${current.length}`,
  }]);

  useEffect(() => {
    const latest = lines[lines.length - 1];
    if (!latest) return setPrintedLength(null);
    setPrintedLength(0);
    const timer = window.setInterval(() => setPrintedLength((value) => {
      if (value === null || value >= latest.output.length) {
        window.clearInterval(timer);
        return latest.output.length;
      }
      return Math.min(latest.output.length, value + 3);
    }), 18);
    return () => window.clearInterval(timer);
  }, [lines.length]);

  useEffect(() => {
    try {
      globalThis.sessionStorage?.setItem(consoleStorageKey(workspace.round.id), JSON.stringify(lines));
    } catch {
      // The console is still useful when storage is unavailable.
    }
  }, [lines, workspace.round.id]);

  const submit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    const command = question.trim();
    if (!command || busy) return;
    setBusy(true);
    setFeedback("");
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
      const selectedMode = QUERY_MODES.find((item) => item.id === mode) ?? QUERY_MODES[0];
      const response = await runGenieQuery(workspace.round.id, { question: command, target: mode === "genie" ? "GENIE" : "LOCAL", mode: selectedMode.api });
      onRelationshipsReveal?.(response.operations.flatMap((operation) => operation.rows));
      const kind = selectedMode.id;
      const completed = response.status.toUpperCase() === "COMPLETED";
      appendLine({
        kind,
        command,
        output: completed ? compactOperation(response) : narrativeFailure(),
        status: completed ? response.status : "NOT_UNDERSTOOD",
      });
      if (completed) onCommandCost?.(kind, selectedMode.cost, selectedMode.minutes);
      setQuestion("");
    } catch {
      appendLine({ kind: "normal", command, output: narrativeFailure(), status: "NOT_UNDERSTOOD" });
      setQuestion("");
    } finally {
      setBusy(false);
    }
  };

  return (
    <section className="typewriter" aria-labelledby="typewriter-title">
      <div className={`typewriter-roll typewriter-roll--${fontSize}`}>
        <div className="typewriter-roll__header">
          <div><span className="typewriter-roll__brand">GENIE INTERPRETER</span><span className="typewriter-roll__hint">LOCAL CASE RUNTIME</span></div>
          <span className="typewriter-roll__status" role="status">{busy ? "PROCESSING" : feedback || "READY"}</span>
        </div>
        <div className="typewriter-feed" aria-live="polite">
          {lines.length ? lines.map((line) => <article className={`typewriter-line typewriter-line--${line.kind}`} key={line.id}>
            <div className="typewriter-line__command"><span aria-hidden="true">›</span><strong>{line.command}</strong><small>{line.status}</small></div>
            <p>{line === lines[lines.length - 1] && printedLength !== null ? line.output.slice(0, printedLength) : line.output}</p>
          </article>) : <p className="typewriter-feed__empty">Type a bounded question. The interpreter will print the receipt here.</p>}
        </div>
        <form className="typewriter-prompt" onSubmit={(event) => void submit(event)}>
          <label htmlFor="genie-command">Genie command</label>
          <span aria-hidden="true">›</span>
          <input id="genie-command" value={question} onChange={(event) => setQuestion(event.target.value)} placeholder="Ask about a published record or relationship…" autoComplete="off" />
          <button type="submit" aria-label="Run Genie command" disabled={busy || !question.trim()}>{busy ? "Typing…" : "Run"}</button>
        </form>
        <div className="typewriter-size-controls" aria-label="Typewriter text size">
          <span>TEXT</span>
          {(["small", "medium", "large"] as const).map((size) => <button key={size} type="button" className={fontSize === size ? "is-active" : ""} aria-pressed={fontSize === size} onClick={() => setFontSize(size)}>{size === "small" ? "A" : size === "medium" ? "A+" : "A++"}</button>)}
        </div>
      </div>
      <div className="typewriter-engine-strip" id="typewriter-title" aria-label="Query engine">
        {QUERY_MODES.map((item) => <button key={item.id} type="button" className={`typewriter-engine typewriter-engine--${item.id}${mode === item.id ? " is-active" : ""}`} aria-pressed={mode === item.id} title={`${item.label}: ${item.cost} coin${item.cost === 1 ? "" : "s"}, ${item.minutes} minute${item.minutes === 1 ? "" : "s"}. Includes ${item.includes}.`} onClick={() => setMode(item.id)}>
          <i aria-hidden="true" /><span>{item.label}</span><small>{item.cost} coin{item.cost === 1 ? "" : "s"} · {item.minutes}m</small>
        </button>)}
      </div>
      <GenieConsoleContext.Provider value={appendLine}>
        <div className="typewriter-actions">{children}</div>
      </GenieConsoleContext.Provider>
    </section>
  );
}
