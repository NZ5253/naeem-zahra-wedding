// Still pictures taken from the live ruby: the two posters (shown until the ruby is ready, or instead of it)
// and the picture for link previews. Needs Node 22+ and Chrome. usage: node design/stills.mjs [output folder]
import { spawn } from "node:child_process"; import { createServer } from "node:http"; import { tmpdir } from "node:os"; import { join, normalize } from "node:path"; import { fileURLToPath } from "node:url";
import { existsSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
const ROOT = fileURLToPath(new URL("..", import.meta.url)), out = process.argv[2] || join(ROOT, "assets"), wait = ms => new Promise(r => setTimeout(r, ms));
const TYPE = { html: "text/html", js: "text/javascript", webp: "image/webp", jpg: "image/jpeg" };

const web = createServer((q, r) => { // the site, served locally
  const f = normalize(join(ROOT, decodeURIComponent(new URL(q.url, "http://x").pathname).replace(/\/$/, "/index.html")));
  if (!f.startsWith(ROOT) || !existsSync(f)) { r.writeHead(404); r.end(); return; }
  r.writeHead(200, { "Content-Type": TYPE[f.split(".").pop()] || "application/octet-stream" }); r.end(readFileSync(f));
});
await new Promise(r => web.listen(0, "127.0.0.1", r));
const dir = mkdtempSync(join(tmpdir(), "stills-")), port = 9300 + Math.floor(Math.random() * 600);
const chrome = spawn(process.env.CHROME || "google-chrome", ["--headless=new", "--remote-debugging-port=" + port, "--user-data-dir=" + dir, "--no-first-run", "--force-color-profile=srgb", "--use-angle=gl-egl", "--ignore-gpu-blocklist", "about:blank"], { stdio: "ignore" });
try {
  let tab; for (let i = 0; i < 100 && !tab; i++) { try { tab = (await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find(t => t.type === "page"); } catch (e) { await wait(100); } }
  const ws = new WebSocket(tab.webSocketDebuggerUrl), asked = new Map(); let id = 0; await new Promise(r => ws.onopen = r);
  ws.onmessage = m => { const d = JSON.parse(m.data); if (asked.has(d.id)) { asked.get(d.id)(d.result); asked.delete(d.id); } };
  const ask = (method, params) => new Promise(r => { asked.set(++id, r); ws.send(JSON.stringify({ id, method, params })); });
  await ask("Page.navigate", { url: `http://127.0.0.1:${web.address().port}/?noanim` }); 
  for (let i = 0; i < 150; i++) { await wait(100); if ((await ask("Runtime.evaluate", { expression: "!!window.Ruby && document.readyState === 'complete'" })).result.value) break; }
  for (const [name, kind, W, H, view, w, h, type, q] of [ // drawn at W x H, saved at w x h
    ["gate-tall.webp", "tall", 1000, 2110, null, 1000, 2110, "image/webp", .80],
    ["gate-wide.webp", "wide", 2048, 1280, null, 2048, 1280, "image/webp", .78],
    ["og.jpg", "wide", 2400, 1260, [1.2095, .635, 0, .092], 1200, 630, "image/jpeg", .86]]) {
    const r = await ask("Runtime.evaluate", { awaitPromise: true, returnByValue: true, expression: `(async () => {
      const load = x => new Promise((r, j) => { const i = new Image(); i.onload = () => r(i); i.onerror = j; i.src = x; }), c = document.createElement("canvas"), B = Ruby.KINDS.${kind}.box; c.width = ${W}; c.height = ${H};
      const S = Ruby.scene(c, { day: await load("assets/wall-${kind}.webp"), glow: await load("assets/glow-${kind}.webp") }, B, true);
      Object.assign(S.st, { view: ${JSON.stringify(view)} || [(B[1] - B[0]) / 2, (B[3] - B[2]) / 2, (B[0] + B[1]) / 2, (B[3] + B[2]) / 2], tx: .085, ty: -.05, spin: .16, t: 2.2, aa: 1, pulse: 1.03 }); S.draw();
      const o = document.createElement("canvas"), x = o.getContext("2d"); o.width = ${w}; o.height = ${h}; x.imageSmoothingQuality = "high"; x.drawImage(c, 0, 0, ${w}, ${h}); return o.toDataURL("${type}", ${q}); })()` });
    if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text);
    const d = Buffer.from(r.result.value.split(",")[1], "base64"); writeFileSync(join(out, name), d); console.log(name, Math.round(d.length / 1024) + " kB");
  }
} finally { chrome.kill(); web.close(); await wait(500); rmSync(dir, { recursive: true, force: true, maxRetries: 5 }); }
process.exit(0);
