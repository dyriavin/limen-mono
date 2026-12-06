// Renders artwork/readme.html to assets/readme/*.png with headless Chrome (no dependencies).
// Needs the fonts built first: .build/signal/*.ttf (tools/build.py) and .build/jetbrains/*.ttf.
// Missing font files fall back to monospace, so check the PNGs after a partial build.
// usage: node artwork/capture.mjs [view ...]     (default: every view)
import { execFileSync } from "node:child_process";
import { mkdirSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const root = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const chrome = process.env.CHROME ?? "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome";
const out = join(root, "assets", "readme");
mkdirSync(out, { recursive: true });

const views = { code: "Code", compare: "Compare", glyphs: "Glyphs", weights: "Weights", widths: "Widths", terminal: "Terminal" };
const wanted = process.argv.slice(2);
const unknown = wanted.filter((v) => !(v in views));
if (unknown.length) throw new Error("unknown view: " + unknown.join(", ") + " (known: " + Object.keys(views).join(", ") + ")");

for (const [view, name] of Object.entries(views)) {
  if (wanted.length && !wanted.includes(view)) continue;
  for (const theme of ["dark", "light"]) {
    const file = join(out, name + (theme === "light" ? "-Light" : "") + ".png");
    // FONTS_DIR overrides where the page looks for SignalMonoTerm-*.ttf (default ../.build/signal).
    const fonts = process.env.FONTS_DIR ? "&fonts=" + encodeURIComponent("file://" + resolve(process.env.FONTS_DIR)) : "";
    const url = "file://" + join(root, "artwork", "readme.html") + "?view=" + view + "&theme=" + theme + fonts;
    execFileSync(chrome, ["--headless=new", "--disable-gpu", "--allow-file-access-from-files", "--hide-scrollbars",
      "--virtual-time-budget=3000", "--window-size=1280,720", "--screenshot=" + file, url], { stdio: "ignore" });
    console.log("wrote", file);
  }
}
