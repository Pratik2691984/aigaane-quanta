import { readFileSync, existsSync } from "node:fs";
import { fileURLToPath } from "node:url";
import path from "node:path";

const here = path.dirname(fileURLToPath(import.meta.url));
const srcPath = path.resolve(here, "../public/canon.html");
const distPath = path.resolve(here, "../dist/canon.html");

if (!existsSync(srcPath)) {
  console.error("FAIL: frontend/public/canon.html not found");
  process.exit(1);
}

const failures = [];
const srcHtml = readFileSync(srcPath, "utf8");
for (const token of ["canon-search-input", "/api/v3/corpus/browse", "/api/v3/corpus/search", "matched_themes", "browse-prev-btn", "browse-next-btn", "browse-page-info", "theme-pill", "svara_only", "searchDebounceTimer", "AbortController", "browse-svara-only", "browse-copy-link", "browse-export-json", "updateBrowseUrl", "replaceState"]) {
  if (!srcHtml.includes(token)) {
    failures.push(`public/canon.html missing '${token}'`);
  }
}
if (srcHtml.includes("aigaane-engine-977695793163")) {
  failures.push("public/canon.html contains stale 'aigaane-engine-977695793163'");
}
if (!srcHtml.includes("aigaane-api-868318261534") && !srcHtml.includes("window.API_BASE")) {
  failures.push("public/canon.html missing aigaane-api-868318261534 / window.API_BASE");
}

if (existsSync(distPath)) {
  const distHtml = readFileSync(distPath, "utf8");
  if (distHtml.includes("aigaane-engine-977695793163")) {
    failures.push("dist/canon.html contains stale 'aigaane-engine-977695793163'");
  }
}

if (failures.length) {
  for (const f of failures) console.error(`FAIL: ${f}`);
  process.exit(1);
}

console.log("PASS: test-canon-ui.mjs");
