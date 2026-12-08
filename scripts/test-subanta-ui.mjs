import fs from "node:fs";
import assert from "node:assert/strict";

const html = fs.readFileSync(new URL("../frontend/public/index.html", import.meta.url), "utf8");

assert.ok(html.includes("/api/v3/morphology/subanta/paradigm"), "renderSubanta must call /api/v3/morphology/subanta/paradigm");
assert.ok(html.includes("TABLE_VERIFIED"), "Missing TABLE_VERIFIED status state");
assert.ok(html.includes("GENERATED"), "Missing GENERATED status state");
assert.ok(html.includes("UNRESOLVED"), "Missing UNRESOLVED status state");
assert.ok(!html.includes("const SUB_PARADIGMS"), "Hardcoded SUB_PARADIGMS dictionary should be removed");

console.log("test-subanta-ui.mjs passed");
