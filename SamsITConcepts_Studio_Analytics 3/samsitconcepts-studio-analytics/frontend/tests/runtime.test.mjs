import { test } from "node:test";
import assert from "node:assert/strict";
import { createServer } from "node:http";
import { apiOrigin, readInternal, releaseInfo } from "../lib/runtime.mjs";
test("runtime origin, safe fallback and invalid config", () => {
  const old=process.env.INTERNAL_API_URL;
  try {
    delete process.env.INTERNAL_API_URL;
    assert.equal(apiOrigin(),"http://127.0.0.1:8000");
    process.env.INTERNAL_API_URL="http://api:8000"; assert.equal(apiOrigin(),"http://api:8000");
    for (const unsafe of ["file:///etc/passwd","http://x:80/private","http://user:pass@localhost","https://host?x=1","https://host/#x"]) {
      process.env.INTERNAL_API_URL=unsafe; assert.throws(apiOrigin);
    }
  } finally { if(old===undefined) delete process.env.INTERNAL_API_URL; else process.env.INTERNAL_API_URL=old; }
});
test("server-side request, invalid path, unavailable dependency and redirect", async () => {
  const server=createServer((req,res)=>{
    if(req.url==="/dashboard") {res.writeHead(200,{"content-type":"application/json"});res.end('{"order_count":5}');}
    else if(req.url==="/version") {res.writeHead(302,{location:"/dashboard"});res.end();}
    else {res.writeHead(503);res.end();}
  });
  await new Promise(resolve=>server.listen(0,"127.0.0.1",resolve));
  const old=process.env.INTERNAL_API_URL;
  try {
    process.env.INTERNAL_API_URL="http://127.0.0.1:"+server.address().port;
    assert.deepEqual(await readInternal("/dashboard"),{order_count:5});
    assert.equal(await readInternal("/secret"),null);
    assert.equal(await readInternal("/health/ready"),null);
    assert.equal(await readInternal("/version"),null);
  } finally {
    await new Promise(resolve=>server.close(resolve));
    if(old===undefined) delete process.env.INTERNAL_API_URL; else process.env.INTERNAL_API_URL=old;
  }
});
test("release runtime metadata reflects non-secret build variables", () => {
  const old=process.env.APP_VERSION;
  try { process.env.APP_VERSION="1.2.3";assert.equal(releaseInfo().version,"1.2.3"); }
  finally {if(old===undefined) delete process.env.APP_VERSION;else process.env.APP_VERSION=old;}
});
