import { appProfile, readInternal } from "../../../lib/runtime.mjs";
export const dynamic = "force-dynamic";
export async function GET(request: Request) {
  const secure = appProfile() === "aws-secure";
  const token = secure ? request.headers.get("x-amzn-oidc-data") : null;
  if (secure && !token) return Response.json({error:"Authentication required"}, {status:401,headers:{"Cache-Control":"no-store"}});
  const data = await readInternal("/dashboard", token);
  return Response.json(data ?? {error:"Dashboard unavailable"}, {status: data ? 200 : secure ? 403 : 503,headers:{"Cache-Control":"no-store"}});
}
