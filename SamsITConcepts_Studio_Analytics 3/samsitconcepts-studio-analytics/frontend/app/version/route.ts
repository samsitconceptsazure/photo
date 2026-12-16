import { releaseInfo } from "../../lib/runtime.mjs";
export const dynamic = "force-dynamic";
export function GET() { return Response.json(releaseInfo()); }
