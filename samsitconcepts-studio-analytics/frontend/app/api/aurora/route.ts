import { appProfile, readInternal } from "../../../lib/runtime.mjs";
export const dynamic = "force-dynamic";
export async function GET(request: Request) {
  if (appProfile() !== "aws-secure") return Response.json({error:"Integration disabled"}, {status:404});
  const token = request.headers.get("x-amzn-oidc-data");
  if (!token) return Response.json({error:"Authentication required"}, {status:401,headers:{"Cache-Control":"no-store"}});
  const data = await readInternal("/integrations/aurora", token);
  return Response.json(data ?? {error:"Integration unavailable"}, {status:data ? 200 : 503,headers:{"Cache-Control":"no-store"}});
}
