import { createContext, useContext, useEffect, useState, type FormEvent, type ReactNode } from "react";
import { runGenieQuery } from "../api/client";
import type { GenieQueryResponse, Workspace } from "../api/contracts";

export type ConsoleKind = "normal" | "graphframes" | "zingg";
type ConsoleLine = { id: string; kind: ConsoleKind; command: string; output: string; status: string };
export type ConsoleLineInput = Omit<ConsoleLine, "id">;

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
      && ["normal", "graphframes", "zingg"].includes((line as ConsoleLine).kind)
      && typeof (line as ConsoleLine).command === "string"
      && typeof (line as ConsoleLine).output === "string"
      && typeof (line as ConsoleLine).status === "string").slice(-6);
  } catch {
    return [];
  }
}

function compactOperation(response: GenieQueryResponse): string {
  const operation = response.operations[response.operations.length - 1];
  if (!operation) return response.explanation || response.status;
  const row = operation.rows[0];
  const rowSummary = row ? Object.entries(row).slice(0, 3).map(([key, value]) => `${key}=${String(value)}`).join(" · ") : "no rows";
  return operation.explanation || `${operation.status} · ${operation.route} · ${rowSummary}`;
}

export function GenieTypewriter({ workspace, children }: { workspace: Workspace; children: ReactNode }) {
  const [question, setQuestion] = useState("");
  const [busy, setBusy] = useState(false);
  const [feedback, setFeedback] = useState("");
  const [lines, setLines] = useState<ConsoleLine[]>(() => readConsoleLines(workspace.round.id));
  const appendLine = (line: ConsoleLineInput) => setLines((current) => [...current, {
    ...line,
    id: `${workspace.round.id}-${Date.now()}-${current.length}`,
  }].slice(-6));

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
      const response = await runGenieQuery(workspace.round.id, { question: command, target: "LOCAL" });
      appendLine({
        kind: "normal" as const,
        command,
        output: compactOperation(response),
        status: response.status,
      });
      setQuestion("");
    } catch {
      setFeedback("The Genie interpreter could not complete that command. Nothing was changed.");
    } finally {
      setBusy(false);
    }
  };

  return (
    <section className="typewriter" aria-labelledby="typewriter-title">
      <div className="typewriter-roll">
        <div className="typewriter-roll__header">
          <div><span className="typewriter-roll__brand">GENIE INTERPRETER</span><span className="typewriter-roll__hint">LOCAL CASE RUNTIME</span></div>
          <span className="typewriter-roll__status" role="status">{busy ? "PROCESSING" : feedback || "READY"}</span>
        </div>
        <div className="typewriter-feed" aria-live="polite">
          {lines.length ? lines.map((line) => <article className={`typewriter-line typewriter-line--${line.kind}`} key={line.id}>
            <div className="typewriter-line__command"><span aria-hidden="true">›</span><strong>{line.command}</strong><small>{line.status}</small></div>
            <p>{line.output}</p>
          </article>) : <p className="typewriter-feed__empty">Type a bounded question. The interpreter will print the receipt here.</p>}
        </div>
        <form className="typewriter-prompt" onSubmit={(event) => void submit(event)}>
          <label htmlFor="genie-command">Genie command</label>
          <span aria-hidden="true">›</span>
          <input id="genie-command" value={question} onChange={(event) => setQuestion(event.target.value)} placeholder="Ask about a published record or relationship…" autoComplete="off" />
          <button type="submit" aria-label="Run Genie command" disabled={busy || !question.trim()}>{busy ? "Typing…" : "Run"}</button>
        </form>
      </div>
      <div className="typewriter-engine-strip" id="typewriter-title" aria-label="Interpreter command colours">
        <span className="typewriter-engine typewriter-engine--normal"><i aria-hidden="true" /> Normal Genie</span>
        <span className="typewriter-engine typewriter-engine--graphframes"><i aria-hidden="true" /> GraphFrames</span>
        <span className="typewriter-engine typewriter-engine--zingg"><i aria-hidden="true" /> Zingg</span>
      </div>
      <GenieConsoleContext.Provider value={appendLine}>
        <div className="typewriter-actions">{children}</div>
      </GenieConsoleContext.Provider>
    </section>
  );
}
