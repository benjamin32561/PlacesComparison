// Read a page in a real (headless) Chrome and print its visible text, or save HTML.
// usage: node read_page.mjs <url> [waitMs=6000] [--html out.html] [--width 1400]
// Gets past most JS-only pages and many soft bot checks that block curl. Own profile, closed after.
import { launch } from "./cdp.mjs";
import { writeFileSync } from "node:fs";
const a = process.argv.slice(2);
const url = a[0], wait = +(a[1] || 6000);
const hi = a.indexOf("--html");
const b = await launch({ width: 1400, height: 1000 });
try {
  await b.goto(url, wait);
  if (hi >= 0) writeFileSync(a[hi + 1], await b.eval("document.documentElement.outerHTML"));
  const t = await b.eval("[document.title, document.body ? document.body.innerText : ''].join(String.fromCharCode(10))");
  console.log(t);
} catch (e) { console.error("read failed:", e.message); }
await b.close();
