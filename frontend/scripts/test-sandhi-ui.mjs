// Run with: node frontend/scripts/test-sandhi-ui.mjs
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

if (/6\.1\.101\s*\/\s*direct/.test(html)) {
  failures.push("stale '6.1.101 / direct' fallback present");
}
if (/Direct\s*\/\s*Unmerged/.test(html)) {
  failures.push("stale 'Direct / Unmerged' label present");
}
if (!/async\s+function\s+combineSandhi\b/.test(html)) {
  failures.push("async combineSandhi not found");
}
if (!html.includes("/api/v3/sandhi/combine")) {
  failures.push("'/api/v3/sandhi/combine' URL not referenced");
}
for (const token of ["RULE_APPLIED", "UNCHANGED", "UNRESOLVED"]) {
  if (!html.includes(token)) {
    failures.push(`status token '${token}' missing`);
  }
}

if (failures.length) {
  for (const f of failures) console.error(`FAIL: ${f}`);
  process.exit(1);
}

console.log("PASS: dist/index.html Combine path calls /api/v3/sandhi/combine with three-state classification.");