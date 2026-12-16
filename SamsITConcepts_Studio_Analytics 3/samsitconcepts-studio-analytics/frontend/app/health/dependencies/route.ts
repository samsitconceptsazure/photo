import { readInternal } from "../../../lib/runtime.mjs";
export const dynamic = "force-dynamic";
export async function GET() {
  const api = await readInternal<{ status: string }>("/health/ready");
  const ready = api?.status === "ready";
  return Response.json({ status: ready ? "ready" : "degraded", api: ready ? "ready" : "unavailable" }, {status: ready ? 200 : 503});
}
