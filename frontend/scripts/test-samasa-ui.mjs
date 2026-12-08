// Run with: node frontend/scripts/test-samasa-ui.mjs
// Guardrail: fails if the Samasa tab or three-state API path is removed.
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

if (!html.includes("/api/v3/samasa/analyze")) {
  failures.push("'/api/v3/samasa/analyze' URL not referenced");
}
if (!/async\s+function\s+analyzeSamasa\b/.test(html)) {
  failures.push("async analyzeSamasa not found");
}
for (const token of ["TREE_BUILT", "NO_COMPOUND", "UNRESOLVED"]) {
  if (!html.includes(token)) {
    failures.push(`status token '${token}' missing`);
  }
}
if (!/id="samasa-input"/.test(html)) {
  failures.push("id='samasa-input' not found");
}
if (!/id="samasa-analyze"/.test(html)) {
  failures.push("id='samasa-analyze' not found");
}
if (!/id="panel-samasa"/.test(html)) {
  failures.push("id='panel-samasa' not found");
}

if (failures.length) {
  for (const f of failures) console.error(`FAIL: ${f}`);
  process.exit(1);
}
console.log("PASS: dist/index.html Samasa tab calls /api/v3/samasa/analyze with three-state classification.");