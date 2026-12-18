import { telemetryEnabled, newTrace, emitForward } from "./telemetry.mjs";
// Server-only runtime helpers. Never import into a client component.
export function apiOrigin() {
  const url = new URL(process.env.INTERNAL_API_URL || "http://127.0.0.1:8000");
  if (!["http:", "https:"].includes(url.protocol) || url.username || url.password ||
      url.pathname !== "/" || url.search || url.hash) {
    throw new Error("INTERNAL_API_URL must be an HTTP(S) origin without credentials or path");
  }
  return url.origin;
}
export function appProfile() {
  const profile = process.env.APP_PROFILE || "local-demo";
  if (!["local-demo", "aws-secure"].includes(profile)) throw new Error("Unsupported profile");
  return profile;
}
export async function readInternal(path, signedToken) {
  // Explicit allowlist: no user-controlled target or generic proxy.
  if (!["/dashboard", "/version", "/health/ready", "/integrations/aurora"].includes(path)) return null;
  const secured = appProfile() === "aws-secure" && ["/dashboard", "/integrations/aurora"].includes(path);
  if (secured && (typeof signedToken !== "string" || !signedToken || signedToken.length > 16384 || signedToken.includes(","))) return null;
  const trace = telemetryEnabled() ? newTrace() : "";
  const started = performance.now();
  let outcome = "error";
  try {
    const result = await fetch(apiOrigin() + path, {
      headers: {...(secured ? {"x-amzn-oidc-data": signedToken} : {}), ...(trace ? {traceparent:trace} : {})}, cache: "no-store", redirect: "error", signal: AbortSignal.timeout(3000),
    });
    if (!result.ok) return null;
    const data = await result.json();
    outcome = "ok";
    return data;
  } catch { return null; } finally { emitForward(path,outcome,performance.now()-started,trace); }
}
export function releaseInfo() {
  return {
    version: process.env.APP_VERSION || "0.1.0",
    git_commit: process.env.GIT_COMMIT || "local-untracked",
    build_number: process.env.BUILD_NUMBER || "local",
    profile: appProfile(),
  };
}
