// Server-only runtime helpers. Never import into a client component.
export function apiOrigin() {
  const url = new URL(process.env.INTERNAL_API_URL || "http://127.0.0.1:8000");
  if (!["http:", "https:"].includes(url.protocol) || url.username || url.password ||
      url.pathname !== "/" || url.search || url.hash) {
    throw new Error("INTERNAL_API_URL must be an HTTP(S) origin without credentials or path");
  }
  return url.origin;
}
export async function readInternal(path) {
  // Explicit allowlist: no user-controlled target or generic proxy.
  if (!["/dashboard", "/version", "/health/ready"].includes(path)) return null;
  try {
    const result = await fetch(apiOrigin() + path, {
      cache: "no-store", redirect: "error", signal: AbortSignal.timeout(3000),
    });
    if (!result.ok) return null;
    return await result.json();
  } catch { return null; }
}
export function releaseInfo() {
  return {
    version: process.env.APP_VERSION || "0.1.0",
    git_commit: process.env.GIT_COMMIT || "local-untracked",
    build_number: process.env.BUILD_NUMBER || "local",
    profile: "local-demo",
  };
}
