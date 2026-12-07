// Limen Mono site: theme, copy buttons, scene and tester controls, generated sections. No dependencies.
const $ = (s, el = document) => el.querySelector(s);
const $$ = (s, el = document) => [...el.querySelectorAll(s)];
const esc = (s) => s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
const root = document.documentElement;
const q = new URLSearchParams(location.search);
const shot = q.get("shot");

// theme: dark first, light from the OS, the toggle wins and is remembered
const themeBtn = $("#theme");
const current = () => root.dataset.theme || (matchMedia("(prefers-color-scheme: light)").matches ? "light" : "dark");
const syncThemeLabel = () => themeBtn.setAttribute("aria-label", "Switch to " + (current() === "dark" ? "light" : "dark") + " theme");
themeBtn.addEventListener("click", () => {
  root.dataset.theme = current() === "dark" ? "light" : "dark";
  try { localStorage.setItem("theme", root.dataset.theme); } catch {}
  syncThemeLabel();
});
syncThemeLabel();

// copy buttons
for (const b of $$("[data-copy]")) {
  b.addEventListener("click", async () => {
    const label = $("span", b);
    try {
      await navigator.clipboard.writeText(document.getElementById(b.dataset.copy).textContent);
      label.textContent = "Copied";
      b.dataset.done = "";
    } catch {
      label.textContent = "Select and copy";
    }
    setTimeout(() => { label.textContent = "Copy"; delete b.dataset.done; }, 1600);
  });
}

// segmented controls: one pressed button per group
function segmented(group, onPick) {
  for (const b of $$("button", group)) {
    b.addEventListener("click", () => {
      for (const o of $$("button", group)) o.setAttribute("aria-pressed", String(o === b));
      onPick(b.dataset.v);
    });
  }
}
const scenes = $("#scene-root");
for (const g of $$("[data-scene]")) segmented(g, (v) => scenes.style.setProperty("--scene-" + g.dataset.scene, v));
$("#scene-lig").addEventListener("change", (e) => { scenes.style.fontFeatureSettings = e.target.checked ? "" : '"calt" 0'; });

// tiny highlighter for the editor scene: comments, strings, numbers, keywords, types, calls
const KW = "import|from|type|export|function|const|let|return|for|of|await|async|if|else|new";
function hl(src) {
  const re = new RegExp('(//.*|/\\*\\*.*\\*/)|("(?:[^"\\\\]|\\\\.)*")|\\b(\\d[\\d_]*)\\b|\\b(' + KW + ')\\b|\\b([A-Z]\\w*)\\b|\\b([A-Za-z_]\\w*)(?=\\()', "g");
  let out = "", last = 0, m;
  while ((m = re.exec(src))) {
    const cls = m[1] ? "c" : m[2] ? "s" : m[3] ? "n" : m[4] ? "k" : m[5] ? "t" : "f";
    out += esc(src.slice(last, m.index)) + '<span class="' + cls + '">' + esc(m[0]) + "</span>";
    last = re.lastIndex;
  }
  return out + esc(src.slice(last));
}
for (const p of $$("pre[data-lang]")) p.innerHTML = hl(p.textContent);

// weight ramp
const WEIGHTS = [["Thin", 100], ["ExtraLight", 200], ["Light", 300], ["Regular", 400], ["Medium", 500], ["SemiBold", 600], ["Bold", 700], ["ExtraBold", 800]];
const RAMP = "rows.map((r) => r.id) != 0";
const renderRamp = () => $("#ramp").innerHTML = WEIGHTS.map(([n, w]) =>
  '<div class="row" style="font-weight:' + w + '"><span class="lab"><b>' + n + "</b><span>" + w + (w === 400 ? " · drawn 450" : "") + "</span></span><span>" + esc(RAMP) + '</span><span class="i">' + esc(RAMP) + "</span></div>").join("");

let renderLigs = () => {};
// facts and ligatures from facts.json, written by site/subset.py from the real fonts
fetch("facts.json").then((r) => r.json()).then((f) => {
  const fill = { version: f.version, glyphs: f.glyphs.toLocaleString("en"), cell: f.cell, cellCond: f.cellCond, ligCount: f.ligatures.sequences.length, glyphCount: [...f.ligatures.glyphs].length };
  for (const el of $$("[data-fact]")) if (el.dataset.fact in fill) el.textContent = (el.dataset.fact === "version" && el.closest(".kh") ? "v" : "") + fill[el.dataset.fact];
  const card = (before, after, cap, wide) =>
    '<div class="lig' + (wide ? " wide" : "") + '"><div class="pair"><span class="before">' + esc(before) + '</span><span class="after">' + esc(after) + '</span></div><div class="cap">' + cap + "</div></div>";
  renderLigs = () => $("#ligs").innerHTML = f.ligatures.sequences.map((s) => card(s, s, "<span>plain " + esc(s) + "</span><span>ligature</span>")).join("") +
    card(f.ligatures.glyphs, f.ligatures.glyphs, "<span>Iosevka's drawings (Limen Mono NL)</span><span>JetBrains Mono's, in Limen Mono</span>", true);
  if (shot || q.get("probe")) renderLigs(); else io.observe($("#ligs"));
  document.dispatchEvent(new Event("facts"));
}).catch(() => { $("#ligs").textContent = "Could not load facts.json."; });

// widths: columns measured from the loaded faces, not assumed
const WIDTH_TEXT = [
  'const rows = await fetchAll(urls.map((u) => u.href), { retries: 3 }); // every row, in order',
  "if (rows.length !== 0 && rows[0].id != null) return rows.map((r) => r.id).filter(Boolean);",
  "for (const [key, value] of Object.entries(config)) env[key.toUpperCase()] = String(value);",
];
const RULER = Array.from({ length: 16 }, (_, i) => String(((i + 1) * 10) % 100 || "00").padStart(10, ".")).join("");
function cellWidth(stretch, size) {
  const s = document.createElement("span");
  s.style.cssText = "position:absolute;visibility:hidden;white-space:pre;font:400 " + size + "px " + getComputedStyle(root).getPropertyValue("--mono") + ";font-stretch:" + stretch;
  s.textContent = "0".repeat(100);
  document.body.append(s);
  const w = s.getBoundingClientRect().width / 100;
  s.remove();
  return w;
}
function widths() {
  for (const [id, stretch] of [["#w-normal", "100%"], ["#w-cond", "90%"]]) {
    const p = $(id), pre = $("pre", p);
    pre.innerHTML = '<span class="ruler">' + RULER + "</span>\n" + WIDTH_TEXT.map(esc).join("\n");
    const box = pre.clientWidth - parseFloat(getComputedStyle(pre).paddingLeft) * 2;
    $(".cols", p).textContent = Math.floor(box / cellWidth(stretch, 18)) + " columns";
  }
}
addEventListener("resize", () => $("#w-normal .cols").textContent && requestAnimationFrame(widths));

// lazy: the ramp needs 16 faces and the widths panel the Cond face, so build them only when they come near
const lazy = [["#ramp", renderRamp], ["#w-normal", () => { widths(); document.fonts.ready.then(widths); }]];
const io = new IntersectionObserver((entries) => {
  for (const e of entries) if (e.isIntersecting) { io.unobserve(e.target); (lazy.find(([s]) => $(s) === e.target)?.[1] ?? renderLigs)(); }
}, { rootMargin: "800px 0px" });
for (const [s] of lazy) io.observe($(s));

// tester
const sample = $("#sample");
const setT = (k, v) => sample.style.setProperty("--t-" + k, v);
$("#t-size").addEventListener("input", (e) => { setT("size", e.target.value + "px"); $("#t-size-out").textContent = e.target.value + "px"; });
$("#t-wght").addEventListener("change", (e) => setT("wght", e.target.value));
$("#t-ital").addEventListener("change", (e) => setT("style", e.target.checked ? "italic" : "normal"));
$("#t-lig").addEventListener("change", (e) => setT("feat", e.target.checked ? "normal" : '"calt" 0'));
segmented($("#t-wdth"), (v) => setT("wdth", v));

// capture mode for artwork/capture.mjs: ?shot=<name> shows one block; ?probe=1 reports fonts and heights
if (shot) {
  root.classList.add("shot");
  $('[data-shot="' + shot + '"]')?.classList.add("shown");
}
if (q.get("probe") || shot) {
  renderRamp();
  const faces = [...document.fonts];
  Promise.all([new Promise((ok) => document.addEventListener("facts", ok, { once: true })), ...faces.map((f) => f.load().catch(() => null))]).then(async () => {
    await document.fonts.ready;
    widths();
    const failed = faces.filter((f) => f.status !== "loaded").map((f) => f.family + " " + f.weight + " " + f.style + " " + f.stretch);
    const heights = {};
    if (shot) heights[shot] = Math.ceil(document.body.getBoundingClientRect().height);
    const out = document.createElement("pre");
    out.id = "status";
    out.hidden = true;
    out.textContent = JSON.stringify({ faces: faces.length, failed, heights });
    document.body.append(out);
    document.title = "ready";
  });
}
