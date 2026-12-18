import {randomBytes} from "node:crypto";
export function telemetryEnabled(env=process.env) {
  return env.M10_TELEMETRY === "true" && ["dev","qa","prod","local"].includes(env.M10_ENV);
}
export function newTrace() {
  return "00-"+randomBytes(16).toString("hex")+"-"+randomBytes(8).toString("hex")+"-00";
}
export function emitForward(path, outcome, elapsed, trace, env=process.env) {
  if (!telemetryEnabled(env)) return;
  try {
    const valid = ["/dashboard","/version","/health/ready","/integrations/aurora"];
    const fields = {Environment:env.M10_ENV,Service:"frontend",event:"forward",
      operation:valid.includes(path)?path:"other",outcome:["ok","error"].includes(outcome)?outcome:"unknown",
      RequestCount:1,RequestErrors:outcome==="error"?1:0,RequestLatencyMs:Math.max(0,Math.min(300000,elapsed))};
    fields._aws={Timestamp:Date.now(),CloudWatchMetrics:[{Namespace:"StudioAnalytics",
      Dimensions:[["Environment","Service"]],Metrics:[{Name:"RequestCount",Unit:"Count"},
      {Name:"RequestErrors",Unit:"Count"},{Name:"RequestLatencyMs",Unit:"Milliseconds"}]}]};
    for (const [key,re] of Object.entries({GIT_COMMIT:/^[a-f0-9]{40}$/,BUILD_NUMBER:/^\d{1,12}$/,APP_VERSION:/^v?\d+\.\d+\.\d+$/,M10_IMAGE_DIGEST:/^sha256:[a-f0-9]{64}$/})) {
      if (re.test(env[key]||"")) fields[key]=env[key];
    }
    if (/^00-[a-f0-9]{32}-[a-f0-9]{16}-0[01]$/.test(trace)) fields.trace_id=trace.slice(3,35);
    console.log(JSON.stringify(fields));
  } catch {}
}
