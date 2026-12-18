import {test} from "node:test";
import assert from "node:assert/strict";
import {emitForward,newTrace} from "../lib/telemetry.mjs";
test("bounded frontend logs, correlation, disabled default",()=>{
 let lines=[]; const logger=console.log; console.log=x=>lines.push(x);
 try {emitForward("/secret","error",1,newTrace(),{});assert.equal(lines.length,0);
 const trace=newTrace(); emitForward("/secret","error",1,trace,{M10_TELEMETRY:"true",M10_ENV:"local",GIT_COMMIT:"secret"});
 const item=JSON.parse(lines[0]); assert.equal(item.operation,"other");assert.equal(item.trace_id,trace.slice(3,35));assert.equal(item.RequestErrors,1);assert.ok(!lines[0].includes("secret"));
 } finally {console.log=logger;}
});
