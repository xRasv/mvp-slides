#!/usr/bin/env node
// Export an HTML slide deck to PDF using Playwright.
//
// Usage:
//   node <skill-dir>/scripts/export-pdf.mjs deck.html [out.pdf] [--compact]

import { createServer } from "node:http";
import { mkdir, readFile, rm } from "node:fs/promises";
import { existsSync } from "node:fs";
import { extname, basename, dirname, join, resolve } from "node:path";
import { tmpdir } from "node:os";

const args = process.argv.slice(2);
const compactIndex = args.indexOf("--compact");
const compact = compactIndex >= 0;
if (compact) args.splice(compactIndex, 1);

if (args.length < 1) {
  console.error("Usage: node <skill-dir>/scripts/export-pdf.mjs deck.html [out.pdf] [--compact]");
  process.exit(1);
}

let playwright;
try {
  playwright = await import("playwright");
} catch {
  console.error("Missing dependency: npm install playwright");
  process.exit(1);
}

const inputHtml = resolve(args[0]);
if (!existsSync(inputHtml)) {
  console.error(`File not found: ${inputHtml}`);
  process.exit(1);
}

const outputPdf = resolve(args[1] || join(dirname(inputHtml), `${basename(inputHtml, ".html")}.pdf`));
const viewport = compact ? { width: 1280, height: 720 } : { width: 1920, height: 1080 };
const serveDir = dirname(inputHtml);
const htmlFile = basename(inputHtml);

const mime = {
  ".html": "text/html",
  ".css": "text/css",
  ".js": "application/javascript",
  ".json": "application/json",
  ".png": "image/png",
  ".jpg": "image/jpeg",
  ".jpeg": "image/jpeg",
  ".gif": "image/gif",
  ".svg": "image/svg+xml",
  ".webp": "image/webp",
  ".woff": "font/woff",
  ".woff2": "font/woff2",
  ".ttf": "font/ttf",
};

const server = createServer(async (req, res) => {
  const decoded = decodeURIComponent(req.url || "/");
  const filePath = join(serveDir, decoded === "/" ? htmlFile : decoded);
  try {
    const data = await readFile(filePath);
    res.writeHead(200, { "Content-Type": mime[extname(filePath).toLowerCase()] || "application/octet-stream" });
    res.end(data);
  } catch {
    res.writeHead(404);
    res.end("Not found");
  }
});

const port = await new Promise((resolvePort) => {
  server.listen(0, () => resolvePort(server.address().port));
});

const browser = await playwright.chromium.launch();
const page = await browser.newPage({ viewport });
await page.goto(`http://localhost:${port}/`, { waitUntil: "networkidle" });
await page.evaluate(() => document.fonts?.ready);

const slideCount = await page.evaluate(() => document.querySelectorAll(".slide").length);
if (!slideCount) {
  await browser.close();
  server.close();
  console.error("No .slide elements found.");
  process.exit(1);
}

const tmpDir = join(tmpdir(), `mvp-slides-export-${Date.now()}`);
await mkdir(tmpDir, { recursive: true });
const shots = [];

for (let i = 0; i < slideCount; i += 1) {
  await page.evaluate((index) => {
    const slides = Array.from(document.querySelectorAll(".slide"));
    slides.forEach((slide, idx) => {
      const active = idx === index;
      slide.classList.toggle("is-active", active);
      slide.classList.toggle("active", active);
      slide.classList.toggle("visible", active);
      slide.style.display = active ? "" : "none";
      if (active) {
        slide.style.opacity = "1";
        slide.style.visibility = "visible";
        slide.style.transform = "none";
        slide.querySelectorAll(".reveal, [data-anim]").forEach((el) => {
          el.style.opacity = "1";
          el.style.visibility = "visible";
          el.style.transform = "none";
          el.style.filter = "none";
        });
      }
    });
  }, i);
  await page.waitForTimeout(250);
  const shot = join(tmpDir, `slide-${String(i + 1).padStart(3, "0")}.png`);
  shots.push(shot);
  await page.screenshot({ path: shot, fullPage: false });
  console.log(`Captured slide ${i + 1}/${slideCount}`);
}

const images = [];
for (const shot of shots) {
  const data = await readFile(shot);
  images.push(`<div class="page"><img src="data:image/png;base64,${data.toString("base64")}"></div>`);
}

const pdfHtml = `<!doctype html>
<html><head><style>
*{box-sizing:border-box}body{margin:0}
@page{size:${viewport.width}px ${viewport.height}px;margin:0}
.page{width:${viewport.width}px;height:${viewport.height}px;page-break-after:always;overflow:hidden}
.page:last-child{page-break-after:auto}
img{display:block;width:${viewport.width}px;height:${viewport.height}px;object-fit:contain}
</style></head><body>${images.join("")}</body></html>`;

await page.setContent(pdfHtml, { waitUntil: "load" });
await page.pdf({
  path: outputPdf,
  width: `${viewport.width}px`,
  height: `${viewport.height}px`,
  printBackground: true,
  margin: { top: 0, right: 0, bottom: 0, left: 0 },
});

await browser.close();
server.close();
await rm(tmpDir, { recursive: true, force: true });
console.log(`PDF saved to ${outputPdf}`);
