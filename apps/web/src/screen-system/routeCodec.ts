import type { ScreenContext, ScreenId } from "./contracts";
import type { ScreenDefinition } from "./contracts";

function escapeRegExp(value: string): string {
  return value.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
}

function routePattern(pattern: string): { regex: RegExp; names: string[] } {
  const names: string[] = [];
  const token = /:([A-Za-z0-9_]+)/g;
  let cursor = 0;
  let source = "^";
  for (const match of pattern.matchAll(token)) {
    source += escapeRegExp(pattern.slice(cursor, match.index));
    source += "([^/]+)";
    names.push(match[1]);
    cursor = (match.index ?? 0) + match[0].length;
  }
  source += escapeRegExp(pattern.slice(cursor)) + "$";
  return { regex: new RegExp(source), names };
}

export function parseLocation(pathname: string, search: string, definitions: ReadonlyMap<ScreenId, ScreenDefinition>): { screen: ScreenId; context: ScreenContext; replace: boolean } {
  for (const definition of definitions.values()) {
    const pattern = definition.route.pattern;
    if (!pattern) continue;
    const { regex, names } = routePattern(pattern);
    const match = pathname.match(regex);
    if (!match) continue;
    const context: Record<string, string | number> = {};
    try {
      names.forEach((name, index) => { context[name] = decodeURIComponent(match[index + 1]); });
    } catch {
      return { screen: "LAUNCH", context: {}, replace: pathname !== "/" };
    }
    const page = new URLSearchParams(search).get("page");
    if (definition.id === "CASE_INTRODUCTION" && page) {
      const parsed = Number(page);
      context.page = /^\d+$/.test(page) && Number.isSafeInteger(parsed) && parsed >= 1 ? parsed : 1;
    }
    return { screen: definition.id, context, replace: false };
  }
  return { screen: "LAUNCH", context: {}, replace: pathname !== "/" };
}
export function locationFor(definition: ScreenDefinition, context: ScreenContext): string {
  if (!definition.route.pattern) return "/";
  let path = definition.route.pattern.replace(/:([A-Za-z0-9_]+)/g, (_, key: string) => encodeURIComponent(String(context[key] ?? "")));
  if (definition.id === "CASE_INTRODUCTION" && context.page !== undefined) path += `?page=${encodeURIComponent(String(context.page))}`;
  return path;
}
