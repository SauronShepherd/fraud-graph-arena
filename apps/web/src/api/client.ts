import type {
  CatalogueSection,
  CatalogueSections,
  AcademyCurriculum,
  Opening,
  ProblemDetails,
  RoundSummary,
  Workspace,
  Graph,
  InvestigationCommand,
  EntityResolutionAnalysis,
  EntityResolutionReview,
  GraphAnalysis,
  GraphAnalysisRequest,
  Submission,
  ResolutionContext,
  GenieExecutionTarget,
  GenieQueryMode,
  GenieQueryResponse,
} from "./contracts";
import { browserTraceId, recordFrontendError } from "../observability";

const API_BASE = (import.meta.env.VITE_FGA_API_BASE_URL as string | undefined) ?? "/api/v1";

export class ApiProblem extends Error {
  readonly problem: ProblemDetails;

  constructor(problem: ProblemDetails) {
    super(problem.detail);
    this.name = "ApiProblem";
    this.problem = problem;
  }
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  let response: Response;
  const headers = new Headers(init?.headers);
  headers.set("Accept", "application/json, application/problem+json");
  headers.set("X-Trace-ID", browserTraceId());
  if (init?.body !== undefined) headers.set("Content-Type", "application/json");
  try {
    response = await fetch(`${API_BASE}${path}`, {
      ...init,
      headers
    });
  } catch (cause) {
    if (init?.signal?.aborted || (cause instanceof DOMException && cause.name === "AbortError")) {
      throw cause;
    }
    recordFrontendError({ kind: "api", path, status: 503, code: "BACKEND_UNAVAILABLE", error_type: cause instanceof Error ? cause.name : "NetworkError" });
    throw new ApiProblem({
      type: "https://fraud-graph-arena.invalid/problems/backend-unavailable",
      title: "The office is not answering",
      status: 503,
      detail: "The game service could not be reached.",
      instance: path,
      code: "BACKEND_UNAVAILABLE",
      correlation_id: "client-side",
      recovery: "Check that the backend is running, then try again."
    });
  }

  if (!response.ok) {
    const contentType = response.headers.get("content-type") ?? "";
    if (contentType.includes("application/problem+json")) {
      const problem = (await response.json()) as ProblemDetails;
      recordFrontendError({ kind: "api", path, status: problem.status, code: problem.code, correlation_id: problem.correlation_id });
      throw new ApiProblem(problem);
    }
    recordFrontendError({ kind: "api", path, status: response.status, code: "UNEXPECTED_RESPONSE", correlation_id: response.headers.get("x-correlation-id") ?? "unknown" });
    throw new ApiProblem({
      type: "https://fraud-graph-arena.invalid/problems/unexpected-response",
      title: "Unexpected response",
      status: response.status,
      detail: "The service returned a response outside the agreed contract.",
      instance: path,
      code: "UNEXPECTED_RESPONSE",
      correlation_id: response.headers.get("x-correlation-id") ?? "unknown"
    });
  }

  return (await response.json()) as T;
}

export function listSections(signal?: AbortSignal): Promise<CatalogueSections> {
  return request<CatalogueSections>("/catalogue/sections", { signal });
}

export function getSection(pathId: string, signal?: AbortSignal): Promise<CatalogueSection> {
  return request<CatalogueSection>(`/catalogue/${encodeURIComponent(pathId)}`, { signal });
}

export function getAcademyCurriculum(signal?: AbortSignal): Promise<AcademyCurriculum> {
  return request<AcademyCurriculum>("/academy/curriculum", { signal });
}

export async function createAndStartRound(pathId: string, caseId: string, idempotencyKey: string = crypto.randomUUID()): Promise<RoundSummary> {
  const created = await request<RoundSummary>("/rounds", {
    method: "POST",
    headers: { "Idempotency-Key": idempotencyKey },
    body: JSON.stringify({
      player_id: "demo-hercule",
      path_id: pathId,
      case_id: caseId
    })
  });
  return request<RoundSummary>(`/rounds/${encodeURIComponent(created.id)}/start`, {
    method: "POST"
  });
}

export function getOpening(roundId: string, signal?: AbortSignal): Promise<Opening> {
  return request<Opening>(`/rounds/${encodeURIComponent(roundId)}/opening`, { signal });
}

export function completeOpening(roundId: string, completion: "FINISHED" | "SKIPPED" = "FINISHED"): Promise<RoundSummary> {
  return request<RoundSummary>(`/rounds/${encodeURIComponent(roundId)}/opening/complete`, {
    method: "POST",
    body: JSON.stringify({ completion })
  });
}

export function getWorkspace(roundId: string, signal?: AbortSignal): Promise<Workspace> {
  return request<Workspace>(`/rounds/${encodeURIComponent(roundId)}/workspace`, { signal });
}

export function runGenieQuery(
  roundId: string,
  input: { question: string; target?: GenieExecutionTarget; mode?: GenieQueryMode; max_operations?: number },
  signal?: AbortSignal,
): Promise<GenieQueryResponse> {
  const idempotencyKey = crypto.randomUUID();
  return request<GenieQueryResponse>(`/rounds/${encodeURIComponent(roundId)}/investigations/genie`, {
    method: "POST",
    signal,
    headers: { "Idempotency-Key": idempotencyKey },
    body: JSON.stringify({ target: "AUTO", mode: "NORMAL", max_operations: 8, idempotency_key: idempotencyKey, ...input }),
  });
}

export function submitManualHypothesis(
  roundId: string,
  input: {
    idempotency_key: string;
    source_record_id: string;
    target_record_id: string;
    relationship_type: string;
  },
): Promise<InvestigationCommand> {
  return request<InvestigationCommand>(`/rounds/${encodeURIComponent(roundId)}/investigations/hypotheses`, {
    method: "POST",
    body: JSON.stringify(input),
  });
}

export function getInvestigationHistory(
  roundId: string,
  signal?: AbortSignal,
): Promise<{ commands: InvestigationCommand[] }> {
  return request<{ commands: InvestigationCommand[] }>(`/rounds/${encodeURIComponent(roundId)}/investigations/history`, { signal });
}

export function runEntityResolution(
  roundId: string,
  input: { idempotency_key: string; focus_record_id?: string | null },
): Promise<EntityResolutionAnalysis> {
  return request<EntityResolutionAnalysis>(`/rounds/${encodeURIComponent(roundId)}/investigations/entity-resolution`, {
    method: "POST",
    body: JSON.stringify(input),
  });
}

export function reviewEntityResolutionCandidate(
  roundId: string,
  candidateId: string,
  input: { idempotency_key: string; outcome: "ACCEPTED" | "REJECTED" | "UNRESOLVED" },
): Promise<EntityResolutionReview> {
  return request<EntityResolutionReview>(`/rounds/${encodeURIComponent(roundId)}/investigations/entity-resolution/${encodeURIComponent(candidateId)}/review`, {
    method: "POST",
    body: JSON.stringify(input),
  });
}

export function getEntityResolutionHistory(
  roundId: string,
  signal?: AbortSignal,
): Promise<{ analyses: EntityResolutionAnalysis[]; reviews: EntityResolutionReview[] }> {
  return request<{ analyses: EntityResolutionAnalysis[]; reviews: EntityResolutionReview[] }>(`/rounds/${encodeURIComponent(roundId)}/investigations/entity-resolution/history`, { signal });
}

export function runGraphAnalysis(roundId: string, input: GraphAnalysisRequest): Promise<GraphAnalysis> {
  return request<GraphAnalysis>(`/rounds/${encodeURIComponent(roundId)}/investigations/graph-analytics`, {
    method: "POST",
    body: JSON.stringify(input),
  });
}

export function getGraphAnalysisHistory(
  roundId: string,
  signal?: AbortSignal,
): Promise<{ analyses: GraphAnalysis[] }> {
  return request<{ analyses: GraphAnalysis[] }>(`/rounds/${encodeURIComponent(roundId)}/investigations/graph-analytics/history`, { signal });
}

export function submitCase(roundId: string, input: { idempotency_key: string; suspect_record_ids: string[]; evidence_claim_ids: string[]; expected_round_version?: number }): Promise<Submission> {
  return request<Submission>(`/rounds/${encodeURIComponent(roundId)}/submission`, { method: "POST", body: JSON.stringify(input) });
}

export function getCaseSubmission(roundId: string, signal?: AbortSignal): Promise<Submission> {
  return request<Submission>(`/rounds/${encodeURIComponent(roundId)}/submission`, { signal });
}

export function getClosing(roundId: string, signal?: AbortSignal): Promise<Opening> {
  return request<Opening>(`/rounds/${encodeURIComponent(roundId)}/closing`, { signal });
}

export function getEconomyLedger(roundId: string, signal?: AbortSignal): Promise<{ entries: import("./contracts").LedgerEntry[] }> {
  return request<{ entries: import("./contracts").LedgerEntry[] }>(`/rounds/${encodeURIComponent(roundId)}/economy/ledger`, { signal });
}

export async function getResolutionContext(roundId: string, signal?: AbortSignal): Promise<ResolutionContext> {
  const [submission, ledger, closing] = await Promise.all([getCaseSubmission(roundId, signal), getEconomyLedger(roundId, signal), getClosing(roundId, signal)]);
  return { available: true, submission, ledger, closing };
}

export function expandGraph(roundId: string, visible: Graph, nodeId: string, signal?: AbortSignal): Promise<Graph> {
  return request<Graph>(`/rounds/${encodeURIComponent(roundId)}/graph/expand`, { method: "POST", signal, body: JSON.stringify({ visible, node_id: nodeId, depth: 1, limit: 300, edge_limit: 700 }) });
}
