// Renders blocks of the site (site/index.html) to assets/readme/*.png (dark and -Light, 2x) with headless Chrome. No dependencies.
// usage: node artwork/capture.mjs [view ...]          (default: every view)
// The page is served from site/ over a local HTTP server, so it loads the same woff2 files as the published site.
// Each view is one block of the page (?shot=<view>); a first pass with --dump-dom measures its height and
// fails before any screenshot if a font face did not load, so no image falls back to a system font.
// Compresses with pngquant when it is on PATH; otherwise the PNGs are written as Chrome made them.
// The committed PNGs were quantised afterwards with Pillow: quantize(128 colours, median cut, no dither), optimize=True.
import { execFileSync, spawn } from "node:child_process";
import { mkdirSync, mkdtempSync, readFileSync } from "node:fs";
import { createServer } from "node:http";
import { tmpdir } from "node:os";
import { dirname, extname, join, normalize, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const root = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const site = join(root, "site");
const chrome = process.env.CHROME ?? "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome";
const out = join(root, "assets", "readme");
mkdirSync(out, { recursive: true });

// view (data-shot on the page) -> file name
const views = {
  hero: "Hero", editor: "Editor", terminal: "Terminal", diff: "Diff", logs: "Logs",
  ligatures: "Ligatures", ambiguous: "Ambiguous", weights: "Weights", widths: "Widths",
};
const wanted = process.argv.slice(2);
const unknown = wanted.filter((v) => !(v in views));
if (unknown.length) throw new Error("unknown view: " + unknown.join(", ") + " (known: " + Object.keys(views).join(", ") + ")");

const types = { ".html": "text/html", ".css": "text/css", ".js": "text/javascript", ".json": "application/json", ".woff2": "font/woff2", ".svg": "image/svg+xml", ".txt": "text/plain" };
const server = createServer((req, res) => {
  const path = normalize(decodeURIComponent(new URL(req.url, "http://x").pathname)).replace(/^([/\\])+/, "") || "index.html";
  try {
    const body = readFileSync(join(site, path));
    res.writeHead(200, { "content-type": types[extname(path)] ?? "application/octet-stream" }).end(body);
  } catch {
    res.writeHead(404).end();
  }
}).listen(0, "127.0.0.1");
await new Promise((ok) => server.once("listening", ok));
const base = "http://127.0.0.1:" + server.address().port + "/";

// a fresh profile per run: a shared one makes a second Chrome hand off to the first and exit
const args = (h) => ["--headless=new", "--user-data-dir=" + mkdtempSync(join(tmpdir(), "limen-capture-")), "--disable-gpu", "--hide-scrollbars", "--virtual-time-budget=6000", "--window-size=1280," + h];
const url = (view, theme) => base + "?" + new URLSearchParams({ shot: view, theme });

// Chrome sometimes hangs in teardown after finishing, so stop it once its output is complete.
function chromeRun(argv, done) {
  return new Promise((ok, fail) => {
    const p = spawn(chrome, argv);
    let text = "";
    const timer = setTimeout(() => { p.kill("SIGKILL"); fail(new Error("Chrome timed out: " + argv.at(-1).slice(0, 120))); }, 60000);
    const finish = () => { clearTimeout(timer); p.kill("SIGKILL"); ok(text); };
    for (const s of [p.stdout, p.stderr]) s.on("data", (d) => { text += d; if (done(text)) finish(); });
    p.on("exit", finish);
  });
}

const pngquant = (() => { try { execFileSync("pngquant", ["--version"], { stdio: "ignore" }); return true; } catch { return false; } })();
const jobs = Object.entries(views).filter(([view]) => !wanted.length || wanted.includes(view))
  .flatMap(([view, name]) => ["dark", "light"].map((theme) => [view, theme, join(out, name + (theme === "light" ? "-Light" : "") + ".png")]));
try {
  for (let i = 0; i < jobs.length; i += 4) {  // four Chromes at a time
    await Promise.all(jobs.slice(i, i + 4).map(async ([view, theme, file]) => {
      const dom = await chromeRun([...args(900), "--dump-dom", url(view, theme)], (t) => t.includes("</html>"));
      const m = dom.match(/<pre id="status"[^>]*>(.*?)<\/pre>/s);
      if (!m) throw new Error("no status from the page for " + view + " " + theme);
      const status = JSON.parse(m[1].replace(/&quot;/g, '"').replace(/&amp;/g, "&"));
      if (status.failed.length) throw new Error("fonts did not load for " + view + ": " + status.failed.join(", "));
      const h = status.heights[view];
      const log = await chromeRun([...args(h), "--force-device-scale-factor=2", "--screenshot=" + file, url(view, theme)], (t) => /bytes written to file/.test(t));
      if (!/bytes written to file/.test(log)) throw new Error("no screenshot for " + view + " " + theme + ":\n" + log.slice(-500));
      if (pngquant) execFileSync("pngquant", ["--force", "--skip-if-larger", "--quality=70-95", "--output", file, file]);
      console.log("wrote", file, "(" + status.faces + " faces loaded, " + h + "px)");
    }));
  }
} finally {
  server.close();
}
