// Enlarged-text check for label and value lists (every dl, the first-screen one included). The QA runner's narrow-column
// rule flags a box under 4 times its font size, so a 136 px value column at 32 px text passed it while breaking
// "Relabeling" mid-word. Here a dt or dd that sits beside its label column and wraps must be at least 12 em wide and,
// with 6 or more words, hold 3 or more words per line; every dt and dd must fit its longest word.
// Run from the package folder: node website/tools/check_text_columns.mjs [report, default qa/text-columns.json] [build, default website/dist]
// An earlier report is moved to qa/history/ first. Needs Google Chrome; Playwright is loaded from website/node_modules
// or from the toolkit's QA runner beside the package (../../toolkit/qa).
import { createRequire } from "node:module";
import crypto from "node:crypto";
import fs from "node:fs";
import http from "node:http";
import path from "node:path";

const pkg = process.cwd();
const out = path.join(pkg, process.argv[2] || "qa/text-columns.json");
const dist = path.join(pkg, process.argv[3] || "website/dist");

function loadPlaywright() {
  for (const from of ["website/package.json", "../../toolkit/qa/package.json"]) {
    try { return createRequire(path.join(pkg, from))("playwright"); } catch {}
  }
  throw new Error("playwright not found in website/node_modules or ../../toolkit/qa/node_modules");
}
const { chromium } = loadPlaywright();

const CASES = [
  { name: "tablet 200% text", viewport: { width: 768, height: 1024 }, scale: 200 },
  { name: "phone 250% text", viewport: { width: 390, height: 844 }, scale: 250 },
  { name: "desktop 200% text", viewport: { width: 1440, height: 900 }, scale: 200 },
];

const walk = (dir) => fs.readdirSync(dir, { withFileTypes: true })
  .flatMap((e) => (e.isDirectory() ? walk(path.join(dir, e.name)) : [path.join(dir, e.name)]));
const distFiles = Object.fromEntries(walk(dist).sort().map((f) =>
  [path.relative(pkg, f).split(path.sep).join("/"), crypto.createHash("sha256").update(fs.readFileSync(f)).digest("hex")]));

const TYPES = { ".html": "text/html; charset=utf-8", ".js": "text/javascript", ".css": "text/css", ".json": "application/json" };
const server = http.createServer((req, res) => {
  const rel = decodeURIComponent(new URL(req.url, "http://x").pathname).slice(1) || "index.html";
  const file = path.join(dist, rel);
  if (!file.startsWith(dist + path.sep) || !fs.existsSync(file) || fs.statSync(file).isDirectory()) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { "content-type": TYPES[path.extname(file)] || "application/octet-stream", "cache-control": "no-store" });
  res.end(fs.readFileSync(file));
});
await new Promise((r) => server.listen(0, "127.0.0.1", r));
const url = `http://127.0.0.1:${server.address().port}/`;

function measure() {
  const ctx = document.createElement("canvas").getContext("2d");
  const textWidth = (word, el) => {
    const s = getComputedStyle(el);
    ctx.font = `${s.fontStyle} ${s.fontWeight} ${s.fontSize} ${s.fontFamily}`;
    return ctx.measureText(word).width;
  };
  return [...document.querySelectorAll("dl > dt, dl > dd")].flatMap((el) => {
    // Skip only boxes that are not rendered: a value column squeezed to 0 px is the worst case, not an absent one.
    if (el.getClientRects().length === 0) return [];
    const box = el.getBoundingClientRect();
    const s = getComputedStyle(el);
    const fontSize = parseFloat(s.fontSize);
    const lineHeight = parseFloat(s.lineHeight) || fontSize * 1.2;
    const list = el.parentElement;
    const ls = getComputedStyle(list);
    const listWidth = list.clientWidth - parseFloat(ls.paddingLeft) - parseFloat(ls.paddingRight);
    const contentWidth = el.clientWidth - parseFloat(s.paddingLeft) - parseFloat(s.paddingRight);
    let longest = { word: "", width: 0 };
    const texts = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
    for (let n = texts.nextNode(); n; n = texts.nextNode()) {
      for (const word of n.textContent.split(/\s+/).filter(Boolean)) {
        const w = textWidth(word, n.parentElement);
        if (w > longest.width) longest = { word, width: w };
      }
    }
    const words = el.textContent.trim().split(/\s+/).filter(Boolean).length;
    // Lines from the text's own rects: a grid item stretches to its row, so the box height overstates a short label.
    const range = document.createRange();
    range.selectNodeContents(el);
    const tops = [...range.getClientRects()].filter((r) => r.width > 0).map((r) => r.top).sort((a, b) => a - b);
    let lines = 0;
    for (let i = 0, last = -Infinity; i < tops.length; i++) if (tops[i] - last > lineHeight / 2) { lines++; last = tops[i]; }
    lines = Math.max(1, lines);
    const reasons = [];
    if (box.width < listWidth - 1 && lines >= 2) {
      if (box.width < 12 * fontSize) reasons.push(`wraps at ${box.width.toFixed(0)} px beside its label, under 12 em (${(12 * fontSize).toFixed(0)} px)`);
      if (words >= 6 && words / lines < 3) reasons.push(`${words} words on ${lines} lines beside its label`);
    }
    if (longest.width > contentWidth + 0.5) reasons.push(`"${longest.word}" needs ${longest.width.toFixed(0)} px, the column has ${contentWidth.toFixed(0)} px`);
    let layout = null;
    if (el.tagName === "DD" && el.previousElementSibling?.tagName === "DT") {
      const label = el.previousElementSibling.getBoundingClientRect();
      layout = Math.abs(box.left - label.left) < 1 && box.top >= label.bottom - 1 ? "stacked" : "beside its label";
    }
    return [{
      in_first_screen: !!el.closest(".hero"), tag: el.tagName.toLowerCase(), text: el.textContent.trim().replace(/\s+/g, " ").slice(0, 48),
      width: Math.round(box.width), list_width: Math.round(listWidth), font_size: fontSize,
      longest_word: longest.word, longest_word_width: Math.round(longest.width), words, lines, layout, ok: reasons.length === 0, reasons,
    }];
  });
}

const browser = await chromium.launch({ channel: "chrome", headless: true });
const cases = [];
try {
  for (const c of CASES) {
    const context = await browser.newContext({ viewport: c.viewport });
    const page = await context.newPage();
    await page.goto(url, { waitUntil: "domcontentloaded" });
    await page.waitForSelector("#app[data-ready]", { state: "attached", timeout: 15000 });
    await page.evaluate((s) => { document.documentElement.style.fontSize = s + "%"; }, c.scale);
    await page.waitForTimeout(300);
    const elements = await page.evaluate(measure);
    const failures = elements.filter((e) => !e.ok).map((e) => `${e.in_first_screen ? "first screen " : ""}${e.tag} "${e.text.slice(0, 28)}": ${e.reasons.join("; ")}`);
    cases.push({ name: c.name, viewport: c.viewport, text_scale_percent: c.scale, elements, failures });
    console.log(`${failures.length ? "FAIL" : "ok  "} ${c.name}: ${elements.length - failures.length} of ${elements.length} label and value boxes pass`);
    failures.slice(0, 8).forEach((f) => console.log("     " + f));
    await context.close();
  }
} finally {
  await browser.close();
  server.close();
}

const boxes = cases.flatMap((c) => c.elements);
const report = {
  generated_at: new Date().toISOString(),
  checker: "website/tools/check_text_columns.mjs",
  rule: "a dt or dd beside its label column that wraps: at least 12 em wide, and 3 or more words per line when it has 6 or more words; every dt and dd: its longest word fits",
  dist_files: distFiles,
  cases,
  boxes_passed: `${boxes.filter((e) => e.ok).length} of ${boxes.length}`,
  passed: boxes.every((e) => e.ok),
};
if (fs.existsSync(out)) {
  fs.mkdirSync(path.join(pkg, "qa", "history"), { recursive: true });
  fs.renameSync(out, path.join(pkg, "qa", "history", `${path.basename(out, ".json")}-${new Date().toISOString().replace(/[:.]/g, "-")}.json`));
}
fs.mkdirSync(path.dirname(out), { recursive: true });
fs.writeFileSync(out, JSON.stringify(report, null, 1) + "\n");
console.log(`${report.passed ? "PASS" : "FAIL"} text columns: ${report.boxes_passed} label and value boxes pass`);
process.exit(report.passed ? 0 : 1);
