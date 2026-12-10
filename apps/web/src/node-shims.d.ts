declare const process: { env: Record<string, string | undefined> };

declare module "node:fs" {
  export function cpSync(source: URL, destination: URL, options?: { recursive?: boolean; force?: boolean }): void;
  export function mkdirSync(path: URL, options?: { recursive?: boolean }): void;
}
