// Run with: node frontend/scripts/test-tinanta-ui.mjs
// Guardrail: fails if the Tiṅanta tab regresses to a hardcoded stub.
import { readFileSync, existsSync } from "node:fs";
import { fileURLToPath } from "node:url";
import path from "node:path";

const here = path.dirname(fileURLToPath(import.meta.url));
const target = path.resolve(here, "../dist/index.html");

if (!existsSync(target)) {
  console.log("SKIP: frontend/dist/index.html not found (run `npm --prefix frontend run build` first).");
  process.exit(0);
}

const html = readFileSync(target, "utf8");
const failures = [];

if (!html.includes("/api/v3/morphology/tinanta/paradigm")) {
  failures.push("'/api/v3/morphology/tinanta/paradigm' URL not referenced");
}
if (!html.includes("/api/v3/morphology/tinanta/dhatus")) {
  failures.push("'/api/v3/morphology/tinanta/dhatus' URL not referenced");
}
if (!/async\s+function\s+renderTinanta\b/.test(html)) {
  failures.push("async renderTinanta not found");
}
for (const token of ["TABLE_VERIFIED", "GENERATED", "UNRESOLVED"]) {
  if (!html.includes(token)) {
    failures.push(`status token '${token}' missing`);
  }
}
for (const id of ["tinanta-dhatu", "tinanta-lakara", "tinanta-pada", "tinanta-generate"]) {
  if (!html.includes(`id="${id}"`)) {
    failures.push(`id='${id}' not found`);
  }
}
if (/const\s+TIN_VERIFIED\s*=/.test(html)) {
  failures.push("legacy 'TIN_VERIFIED' stub still present");
}

if (failures.length) {
  for (const f of failures) console.error(`FAIL: ${f}`);
  process.exit(1);
}
console.log("PASS: dist/index.html Tiṅanta tab calls /api/v3/morphology/tinanta/paradigm with three-state classification.");