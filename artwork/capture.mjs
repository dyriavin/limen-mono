// Renders artwork/readme.html to assets/readme/*.png (dark and -Light, 2x) with headless Chrome. No dependencies.
// usage: node artwork/capture.mjs [view ...]          (default: every view)
// FONTS_DIR: colon-separated folders holding the built .ttf files
//   (default: .build/fonts, where tools/build.py writes all three families)
// DIST_DIR: the folder with the release zips, listed in the terminal view (default .build/dist)
// Fails before rendering if a font is missing or does not load, so no view falls back to a system font.
// Compresses with pngquant when it is on PATH; otherwise the PNGs are written as Chrome made them.
// The committed PNGs were quantised afterwards with Pillow: quantize(128 colours, median cut, no dither), optimize=True.
// shortcut: ligatures.toml is read with single-line regexes; a multi-line sequences array throws, parse TOML if that changes.
import { execFileSync, spawn } from "node:child_process";
import { existsSync, mkdirSync, mkdtempSync, readdirSync, readFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const root = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const chrome = process.env.CHROME ?? "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome";
const out = join(root, "assets", "readme");
mkdirSync(out, { recursive: true });

// view -> [file name, page height in CSS px]
const views = {
  hero: ["Hero", 470], specimen: ["Specimen", 600], ambiguous: ["Ambiguous", 290], ligatures: ["Ligatures", 470],
  weights: ["Weights", 590], widths: ["Widths", 530], italic: ["Italic", 460], code: ["Code", 830], terminal: ["Terminal", 600],
};
const wanted = process.argv.slice(2);
const unknown = wanted.filter((v) => !(v in views));
if (unknown.length) throw new Error("unknown view: " + unknown.join(", ") + " (known: " + Object.keys(views).join(", ") + ")");

// Every face comes from a file: LimenMono[Term|NL][Condensed]-<Weight>[Italic].ttf
const dirs = (process.env.FONTS_DIR ?? ".build/fonts").split(":").map((d) => resolve(root, d));
const label = { LimenMono: "x-sm", LimenMonoTerm: "x-smt", LimenMonoNL: "x-nl" };
const weights = { Thin: 100, ExtraLight: 200, Light: 300, Regular: 400, Medium: 500, SemiBold: 600, Bold: 700, ExtraBold: 800 };
const faces = [];
for (const dir of dirs.filter(existsSync)) {
  for (const f of readdirSync(dir)) {
    const m = f.match(/^(LimenMono(?:Term|NL)?)(Condensed)?-(\w+)\.ttf$/);
    if (!m) continue;
    const italic = m[3].endsWith("Italic");
    const weight = weights[m[3].replace(/Italic$/, "") || "Regular"];
    if (!weight) throw new Error("unknown style in " + f);
    faces.push(["file://" + join(dir, f), label[m[1]], weight, m[2] ? "90%" : "100%", italic]);
  }
}
for (const fam of Object.values(label)) {
  const n = faces.filter((f) => f[1] === fam).length;
  if (n !== 32) throw new Error(fam + ": found " + n + " font files, expected 32 (8 weights x 2 widths x upright/italic) in " + dirs.join(", "));
}

// ligatures.toml, read here: the page is a file:// URL and cannot fetch it
const toml = readFileSync(join(root, "ligatures.toml"), "utf8");
const lig = { glyphs: JSON.parse(toml.match(/^glyphs\s*=\s*(".*")\s*$/m)[1]), sequences: JSON.parse(toml.match(/^sequences\s*=\s*(\[.*\])\s*$/m)[1]) };
const distDir = resolve(root, process.env.DIST_DIR ?? ".build/dist");
const zips = existsSync(distDir) ? readdirSync(distDir).filter((f) => /\.(zip|rb)$/.test(f)).sort() : [];

const page = "file://" + join(root, "artwork", "readme.html");
// a fresh profile per run: a shared one makes a second Chrome hand off to the first and exit
const args = (view, h) => ["--headless=new", "--user-data-dir=" + mkdtempSync(join(tmpdir(), "limen-capture-")), "--disable-gpu", "--allow-file-access-from-files", "--hide-scrollbars", "--virtual-time-budget=4000", "--window-size=1280," + h];
const query = (view, theme, h) => "?" + new URLSearchParams({ view, theme, h, faces: JSON.stringify(faces), lig: JSON.stringify(lig), zips: JSON.stringify(zips) });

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

// Load every face once and stop if any fails.
const dom = await chromeRun([...args("hero", 720), "--dump-dom", page + query("hero", "dark", 720)], (t) => t.includes("</html>"));
const status = JSON.parse(dom.match(/<pre id="status"[^>]*>(.*?)<\/pre>/s)[1].replace(/&quot;/g, '"'));
if (status.failed.length || status.loaded !== faces.length) throw new Error("fonts did not load: " + JSON.stringify(status));
console.log("fonts", status.loaded, "loaded; cell widths in units", status.units);

const pngquant = (() => { try { execFileSync("pngquant", ["--version"], { stdio: "ignore" }); return true; } catch { return false; } })();
const jobs = Object.entries(views).filter(([view]) => !wanted.length || wanted.includes(view))
  .flatMap(([view, [name, h]]) => ["dark", "light"].map((theme) => [view, theme, h, join(out, name + (theme === "light" ? "-Light" : "") + ".png")]));
for (let i = 0; i < jobs.length; i += 4) {  // four Chromes at a time
  await Promise.all(jobs.slice(i, i + 4).map(async ([view, theme, h, file]) => {
    const log = await chromeRun([...args(view, h), "--force-device-scale-factor=2", "--screenshot=" + file, page + query(view, theme, h)], (t) => /bytes written to file/.test(t));
    if (!/bytes written to file/.test(log)) throw new Error("no screenshot for " + view + " " + theme + ":\n" + log.slice(-500));
    if (pngquant) execFileSync("pngquant", ["--force", "--skip-if-larger", "--quality=70-95", "--output", file, file]);
    console.log("wrote", file);
  }));
}
