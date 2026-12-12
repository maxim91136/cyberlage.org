import { test } from "node:test";
import assert from "node:assert/strict";
import worker, { PFADE } from "./eingang.mjs";

const env = { ASSETS: { fetch: async () => new Response("start", { headers: { "Content-Security-Policy": "default-src 'self'" } }) } };
const browser = (sprache) => new Request("https://cyberlage.org/", { headers: { "Sec-Fetch-Mode": "navigate", "Sec-Fetch-Dest": "document", "Sec-Fetch-Site": "none", "Accept-Language": sprache } });

test("Cyberlage: Deutsch unter /, Englisch unter /en/", () => assert.deepEqual(PFADE, { de: "/", en: "/en/" }));
test("Cyberlage: englischer Browser kommt nach /en/", async () => {
  const r = await worker.fetch(browser("en-US,en;q=0.9"), env);
  assert.equal(r.status, 302); assert.equal(r.headers.get("Location"), "/en/");
});
test("Cyberlage: deutscher Browser bleibt, Kopfzeilen bleiben", async () => {
  const r = await worker.fetch(browser("de-DE,de;q=0.9,en;q=0.8"), env);
  assert.equal(r.status, 200); assert.equal(r.headers.get("Content-Security-Policy"), "default-src 'self'");
});
