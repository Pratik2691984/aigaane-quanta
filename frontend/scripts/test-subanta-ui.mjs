// Run with: node scripts/test-subanta-ui.mjs (from frontend/)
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

if (!html.includes("/api/v3/morphology/subanta/paradigm")) {
  failures.push("'/api/v3/morphology/subanta/paradigm' not referenced");
}
if (!/async\s+function\s+renderSubanta\b/.test(html)) {
  failures.push("async renderSubanta not found");
}
for (const token of ["TABLE_VERIFIED", "GENERATED", "UNRESOLVED"]) {
  if (!html.includes(token)) {
    failures.push("status token '" + token + "' missing");
  }
}
if (/const\s+SUB_PARADIGMS\s*=/.test(html)) {
  failures.push("legacy 'SUB_PARADIGMS' stub still present");
}

if (failures.length) {
  for (const f of failures) console.error("FAIL: " + f);
  process.exit(1);
}
console.log("PASS: dist/index.html Subanta tab calls /api/v3/morphology/subanta/paradigm with three-state classification.");