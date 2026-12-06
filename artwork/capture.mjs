// Renders artwork/readme.html to assets/readme/*.png with headless Chrome (no dependencies).
// Needs the fonts built first: .build/signal/*.ttf (tools/build.py) and .build/jetbrains/*.ttf.
// usage: node artwork/capture.mjs
import { execFileSync } from "node:child_process";
import { mkdirSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const root = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const chrome = process.env.CHROME ?? "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome";
const out = join(root, "assets", "readme");
mkdirSync(out, { recursive: true });

for (const [view, name] of [["code", "Code"], ["compare", "Compare"]]) {
  for (const theme of ["dark", "light"]) {
    const file = join(out, name + (theme === "light" ? "-Light" : "") + ".png");
    const url = "file://" + join(root, "artwork", "readme.html") + "?view=" + view + "&theme=" + theme;
    execFileSync(chrome, ["--headless=new", "--disable-gpu", "--allow-file-access-from-files", "--hide-scrollbars",
      "--window-size=1280,720", "--screenshot=" + file, url], { stdio: "ignore" });
    console.log("wrote", file);
  }
}
