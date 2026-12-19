// Minimal Chrome DevTools Protocol driver (headless, throwaway profile).
// Resource rules (the owner's PC was overloaded by leaked browsers, 2026-12-17):
//  - one Chrome per process, capped at 2 renderers, no extensions, no background networking;
//  - the whole Chrome process tree is killed on EVERY exit path (close(), error, SIGINT/SIGTERM, process exit);
//  - a hard lifetime cap (default 4 minutes) kills Chrome even if the caller hangs;
//  - (2026-12-18) at most MAX_SLOTS automated browsers machine-wide: launch() waits for a free slot (a lock file holding
//    the owner's PID under <tmp>/places-cdp/slots/; a slot whose PID is gone is reclaimed); the slot is freed on every exit path.
//  - (2026-12-19) profiles, slot locks and screenshots live under the system temp folder (<tmp>/places-cdp), never in the
//    repo; reap.ps1 finds automated Chrome by "places-cdp" in its command line.
import { spawn, execSync } from "node:child_process";
import { writeFileSync, mkdirSync, rmSync, openSync, closeSync, readFileSync, unlinkSync, readdirSync, statSync } from "node:fs";
import { tmpdir } from "node:os";

const CHROME = "C:/Program Files/Google/Chrome/Application/chrome.exe";
const DIR = (tmpdir() + "/places-cdp").replace(/\\/g, "/");
const PORT = 9300 + Math.floor(Math.random() * 400);
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
let live = null;
const MAX_SLOTS = 3;
const SLOTS = DIR + "/slots/";
let slot = null;

function alive(pid) {
  try { process.kill(pid, 0); return true; } catch (e) { return e.code === "EPERM"; }
}
async function acquireSlot(maxWaitMs = 20 * 60 * 1000) {
  mkdirSync(SLOTS, { recursive: true });
  const t0 = Date.now();
  for (;;) {
    for (let i = 0; i < MAX_SLOTS; i++) {
      const f = `${SLOTS}slot${i}.lock`;
      try {
        const fd = openSync(f, "wx");
        writeFileSync(fd, String(process.pid));
        closeSync(fd);
        slot = f;
        return;
      } catch (e) {
        try { const owner = +readFileSync(f, "utf8"); if (!owner || !alive(owner)) unlinkSync(f); } catch (e2) {}
      }
    }
    if (Date.now() - t0 > maxWaitMs) throw new Error(`no free browser slot after ${maxWaitMs / 60000} min (max ${MAX_SLOTS} machine-wide)`);
    await sleep(3000 + Math.random() * 2000);
  }
}
function releaseSlot() { if (slot) { try { unlinkSync(slot); } catch (e) {} slot = null; } }

function killTree(pid) {
  if (!pid) return;
  try { execSync(`taskkill /PID ${pid} /T /F`, { stdio: "ignore" }); } catch (e) { /* already gone */ }
}
// Windows keeps the profile's files locked for a moment after the kill, so the delete retries (rmSync works in the
// synchronous exit handler); sweepProfiles() removes anything older that still survived (a crash, a hard kill).
const RM = { recursive: true, force: true, maxRetries: 15, retryDelay: 200 };
function cleanup() { if (live) { killTree(live.pid); try { rmSync(live.prof, RM); } catch (e) {} live = null; } releaseSlot(); }
function sweepProfiles(maxAgeMs = 30 * 60 * 1000) {
  try {
    for (const d of readdirSync(DIR)) {
      if (!d.startsWith("prof-")) continue;
      const p = `${DIR}/${d}`;
      if (Date.now() - statSync(p).mtimeMs > maxAgeMs) try { rmSync(p, RM); } catch (e) {}
    }
  } catch (e) {}
}
process.on("exit", cleanup);
for (const sig of ["SIGINT", "SIGTERM", "SIGHUP", "SIGBREAK"]) process.on(sig, () => { cleanup(); process.exit(130); });
process.on("uncaughtException", (e) => { console.error(e); cleanup(); process.exit(1); });
process.on("unhandledRejection", (e) => { console.error(e); cleanup(); process.exit(1); });

export async function launch({ width = 1400, height = 1000, lifetimeMs = 240000 } = {}) {
  if (live) throw new Error("one browser per process: close the previous one first");
  await acquireSlot();
  mkdirSync(DIR, { recursive: true });
  sweepProfiles();
  const prof = DIR + "/prof-" + PORT;
  rmSync(prof, { recursive: true, force: true });
  const proc = spawn(CHROME, ["--headless=new", "--disable-gpu", "--hide-scrollbars", `--remote-debugging-port=${PORT}`, `--user-data-dir=${prof}`,
    "--allow-file-access-from-files", `--window-size=${width},${height}`, "--renderer-process-limit=2", "--disable-extensions",
    "--disable-background-networking", "--disable-component-update", "--no-first-run", "--mute-audio", "about:blank"], { stdio: "ignore" });
  live = { pid: proc.pid, prof };
  const watchdog = setTimeout(() => { console.error(`browser lifetime ${lifetimeMs} ms reached: killed`); cleanup(); process.exit(2); }, lifetimeMs);
  watchdog.unref();
  let info;
  for (let i = 0; i < 60; i++) { try { info = await (await fetch(`http://127.0.0.1:${PORT}/json/list`)).json(); if (info.length) break; } catch (e) {} await sleep(250); }
  if (!info) { cleanup(); throw new Error("Chrome did not start"); }
  const page = info.find((t) => t.type === "page");
  const ws = new WebSocket(page.webSocketDebuggerUrl);
  await new Promise((r) => (ws.onopen = r));
  let id = 0; const pending = new Map(); const errors = [];
  ws.onmessage = (ev) => {
    const msg = JSON.parse(ev.data);
    if (msg.id && pending.has(msg.id)) { pending.get(msg.id)(msg); pending.delete(msg.id); }
    if (msg.method === "Runtime.exceptionThrown") errors.push(msg.params.exceptionDetails.exception?.description || msg.params.exceptionDetails.text);
    if (msg.method === "Runtime.consoleAPICalled" && msg.params.type === "error") errors.push(msg.params.args.map((a) => a.value || a.description).join(" "));
  };
  const send = (method, params = {}) => new Promise((r) => { const i = ++id; pending.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); });
  await send("Runtime.enable"); await send("Page.enable");
  await send("Emulation.setDeviceMetricsOverride", { width, height, deviceScaleFactor: 1, mobile: false });
  const api = {
    errors,
    async goto(url, wait = 2500) { await send("Page.navigate", { url }); await sleep(wait); },
    async eval(expr) {
      const r = await send("Runtime.evaluate", { expression: expr, awaitPromise: true, returnByValue: true });
      if (r.result.exceptionDetails) throw new Error(r.result.exceptionDetails.exception?.description || "eval failed");
      return r.result.result.value;
    },
    async shot(name) {
      mkdirSync(DIR + "/shots", { recursive: true });
      const r = await send("Page.captureScreenshot", { format: "png" });
      writeFileSync(`${DIR}/shots/${name}.png`, Buffer.from(r.result.data, "base64"));
      return `${DIR}/shots/${name}.png`;
    },
    async click(sel) { return api.eval(`(()=>{const e=document.querySelector(${JSON.stringify(sel)}); if(!e) return 'missing'; e.dispatchEvent(new MouseEvent('click',{bubbles:true})); return 'ok';})()`); },
    async mouse(type, x, y) { await send("Input.dispatchMouseEvent", { type, x, y, button: "left", clickCount: type === "mouseMoved" ? 0 : 1 }); },
    async key(key) { await send("Input.dispatchKeyEvent", { type: "keyDown", key, text: key.length === 1 ? key : undefined }); await send("Input.dispatchKeyEvent", { type: "keyUp", key }); },
    async type(text) { await send("Input.insertText", { text }); },
    sleep,
    async close() { try { await send("Browser.close"); } catch (e) {} try { ws.close(); } catch (e) {} clearTimeout(watchdog); await sleep(300); cleanup(); },
  };
  return api;
}
