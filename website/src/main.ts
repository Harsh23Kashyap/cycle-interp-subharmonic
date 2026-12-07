import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";

interface Signal {
  seed: number;
  sub_decay_factor: number;
  basic_dsub_db: number;
  ci_fibonacci_dsub_db: number;
  ci_fibonacci_parab_dsub_db: number;
  ci_fibonacci_keyalpha_dsub_db: number;
  basic_df0_db: number;
  ci_fibonacci_df0_db: number;
  ci_fibonacci_parab_df0_db: number;
  ci_fibonacci_keyalpha_df0_db: number;
  D_db: number;
  abs_ln_factor: number;
}

const PREFS_KEY = "cycle-interp-prefs";
const SVG_NS = "http://www.w3.org/2000/svg";
const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const $ = <T extends HTMLElement>(sel: string) => document.querySelector<T>(sel)!;

const fmt = (v: number, d = 2) => (Math.abs(v) < 0.5 * 10 ** -d ? "" : v > 0 ? "+" : "-") + Math.abs(v).toFixed(d);
const abs = (v: number, d = 2) => Math.abs(v).toFixed(d);

let playback: Playback | undefined;

function validSignals(data: StudyData): Signal[] {
  const s = data.signals;
  if (!Array.isArray(s) || s.length === 0) throw new Error("no signals");
  for (const r of s as Signal[]) if (typeof r.seed !== "number" || typeof r.D_db !== "number") throw new Error("bad signal row");
  return s as Signal[];
}

function entryHtml(s: Signal, rank: number, n: number): string {
  const ctl = Math.abs(s.ci_fibonacci_parab_dsub_db);
  const ext = Math.abs(s.ci_fibonacci_keyalpha_dsub_db);
  return `<h3>Signal, seed ${s.seed}</h3>
  <dl class="pair-list">
    <dt>Sub-harmonic decay factor</dt><dd class="fig">${s.sub_decay_factor.toFixed(3)}</dd>
    <dt>110 Hz error, fixed amplitude</dt><dd class="fig">${ctl.toFixed(2)} dB</dd>
    <dt>110 Hz error, key-interpolated</dt><dd class="fig accent">${ext.toFixed(2)} dB</dd>
    <dt>Paired difference D</dt><dd class="fig">${fmt(s.D_db)} dB, rank ${rank} of ${n}</dd>
  </dl>
  <h4 class="bands-h">Band change, model minus original</h4>
  <dl class="pair-list bands">
    <dt>Basic, every cycle</dt><dd class="fig">110 Hz ${fmt(s.basic_dsub_db)} dB, 220 Hz ${fmt(s.basic_df0_db)} dB</dd>
    <dt>Fibonacci, no term</dt><dd class="fig">110 Hz ${fmt(s.ci_fibonacci_dsub_db)} dB, 220 Hz ${fmt(s.ci_fibonacci_df0_db)} dB</dd>
    <dt>Fixed term (control)</dt><dd class="fig">110 Hz ${fmt(s.ci_fibonacci_parab_dsub_db)} dB, 220 Hz ${fmt(s.ci_fibonacci_parab_df0_db)} dB</dd>
    <dt>Key-interpolated (extension)</dt><dd class="fig">110 Hz ${fmt(s.ci_fibonacci_keyalpha_dsub_db)} dB, 220 Hz ${fmt(s.ci_fibonacci_keyalpha_df0_db)} dB</dd>
  </dl>`;
}

function verdictText(s: Signal): string {
  if (s.D_db > 0.25) return `On seed ${s.seed} the key-interpolated amplitude is closer to the original 110 Hz level by ${abs(s.D_db)} dB.`;
  if (s.D_db < -0.25) return `On seed ${s.seed} the fixed amplitude is closer to the original 110 Hz level by ${abs(s.D_db)} dB.`;
  return `On seed ${s.seed} the two amplitudes are within 0.25 dB of each other (D ${fmt(s.D_db)} dB).`;
}

function drawLadder(svg: SVGSVGElement, order: Signal[]): (seed: number | null, scanSeed?: number | null) => void {
  const rowH = 7, top = 44, left = 84, width = 640, right = 24;
  const maxErr = Math.max(...order.flatMap((s) => [Math.abs(s.ci_fibonacci_parab_dsub_db), Math.abs(s.ci_fibonacci_keyalpha_dsub_db)]));
  const xMax = Math.ceil(maxErr);
  const x = (v: number) => left + (v / xMax) * (width - left - right);
  const height = top + order.length * rowH + 16;
  svg.setAttribute("viewBox", `0 0 ${width} ${height}`);
  const el = (tag: string, attrs: Record<string, string | number>, text?: string) => {
    const n = document.createElementNS(SVG_NS, tag);
    for (const [k, v] of Object.entries(attrs)) n.setAttribute(k, String(v));
    if (text) n.textContent = text;
    svg.appendChild(n);
    return n;
  };
  for (let t = 0; t <= xMax; t++) {
    el("line", { x1: x(t), x2: x(t), y1: top - 6, y2: height - 12, class: "grid" });
    el("text", { x: x(t), y: top - 12, class: "axis", "text-anchor": "middle" }, `${t}`);
  }
  el("text", { x: left - 6, y: 12, class: "axis" }, "absolute 110 Hz error, dB from the original");
  const hiSel = el("rect", { x: left - 6, y: 0, width: width - left - right + 12, height: rowH, class: "sel", visibility: "hidden" });
  const hiScan = el("rect", { x: left - 6, y: 0, width: width - left - right + 12, height: rowH, class: "scan", visibility: "hidden" });
  const rowY = new Map<number, number>();
  order.forEach((s, i) => {
    const y = top + i * rowH + rowH / 2;
    rowY.set(s.seed, y);
    const c = Math.abs(s.ci_fibonacci_parab_dsub_db), e = Math.abs(s.ci_fibonacci_keyalpha_dsub_db);
    el("line", { x1: x(Math.min(c, e)), x2: x(Math.max(c, e)), y1: y, y2: y, class: "join" });
    el("line", { x1: x(c), x2: x(c), y1: y - 3, y2: y + 3, class: "ctl" });
    el("line", { x1: x(e), x2: x(e), y1: y - 3, y2: y + 3, class: "ext" });
  });
  el("text", { x: 4, y: top + 4, class: "axis" }, "D lowest");
  el("text", { x: 4, y: height - 16, class: "axis" }, "D highest");
  return (seed, scanSeed) => {
    for (const [rect, s] of [[hiSel, seed], [hiScan, scanSeed ?? null]] as const) {
      if (s === null || !rowY.has(s)) { rect.setAttribute("visibility", "hidden"); continue; }
      rect.setAttribute("y", String(rowY.get(s)! - rowH / 2));
      rect.setAttribute("visibility", "visible");
    }
  };
}

function render(data: StudyData): void {
  const signals = validSignals(data);
  const n = signals.length;
  const order = [...signals].sort((a, b) => a.D_db - b.D_db);
  const rankOf = new Map(order.map((s, i) => [s.seed, i + 1]));
  const bySeed = new Map(signals.map((s) => [s.seed, s]));
  const prefs = readPrefs(PREFS_KEY, { seed: signals[0].seed, compare: -1 });
  if (!bySeed.has(prefs.seed)) prefs.seed = signals[0].seed;
  if (prefs.compare !== -1 && !bySeed.has(prefs.compare)) prefs.compare = -1;

  const sel = $<HTMLSelectElement>("#signal"), cmp = $<HTMLSelectElement>("#compare");
  sel.replaceChildren(...signals.map((s) => new Option(`Seed ${s.seed}, D ${fmt(s.D_db)} dB`, String(s.seed))));
  cmp.replaceChildren(new Option("No second signal", "-1"), ...signals.map((s) => new Option(`Seed ${s.seed}, D ${fmt(s.D_db)} dB`, String(s.seed))));
  const ladder = $<HTMLElement>("#ladder") as unknown as SVGSVGElement;
  ladder.replaceChildren();
  const highlight = drawLadder(ladder, order);

  const update = () => {
    const s = bySeed.get(prefs.seed)!;
    sel.value = String(prefs.seed);
    cmp.value = String(prefs.compare);
    $("#entry").innerHTML = entryHtml(s, rankOf.get(s.seed)!, n);
    const ce = $("#compare-entry");
    const c = prefs.compare === -1 ? undefined : bySeed.get(prefs.compare);
    ce.hidden = !c;
    ce.innerHTML = c ? entryHtml(c, rankOf.get(c.seed)!, n) : "";
    $("#verdict").textContent = verdictText(s) + (c ? ` ${verdictText(c)}` : "");
    highlight(s.seed);
    writePrefs(PREFS_KEY, prefs);
  };
  sel.onchange = () => { prefs.seed = Number(sel.value); update(); };
  cmp.onchange = () => { prefs.compare = Number(cmp.value); update(); };
  update();

  $("#export").onclick = () => {
    const seeds = [prefs.seed, ...(prefs.compare === -1 || prefs.compare === prefs.seed ? [] : [prefs.compare])];
    const cases = seeds.map((seed) => {
      const s = bySeed.get(seed)!;
      return { seed, rank_by_D: rankOf.get(seed), sub_decay_factor: s.sub_decay_factor, basic_dsub_db: s.basic_dsub_db,
        ci_fibonacci_dsub_db: s.ci_fibonacci_dsub_db, ci_fibonacci_parab_dsub_db: s.ci_fibonacci_parab_dsub_db,
        ci_fibonacci_keyalpha_dsub_db: s.ci_fibonacci_keyalpha_dsub_db, basic_df0_db: s.basic_df0_db, ci_fibonacci_df0_db: s.ci_fibonacci_df0_db,
        ci_fibonacci_parab_df0_db: s.ci_fibonacci_parab_df0_db, ci_fibonacci_keyalpha_df0_db: s.ci_fibonacci_keyalpha_df0_db, D_db: s.D_db };
    });
    downloadJson(`cycle-interp-case-${seeds.join("-")}.json`, { kind: "case-card", units: "dB, model minus original", cases }, data, ["C1", "C2", "C13"]);
  };

  const playBtn = $<HTMLButtonElement>("#play"), pauseBtn = $<HTMLButtonElement>("#pause"), state = $("#playstate"), scan = $("#scan");
  const showScan = (i: number) => {
    const s = order[i];
    highlight(prefs.seed, s.seed);
    scan.textContent = `Row ${i + 1} of ${n}: seed ${s.seed}, D ${fmt(s.D_db)} dB`;
  };
  playback?.pause();
  playback = new Playback(n, 120, showScan, (st) => { state.textContent = st; pauseBtn.disabled = st !== "playing"; });
  pauseBtn.disabled = true;
  const applyMotion = () => {
    const reduce = reducedMotion.matches;
    playBtn.hidden = reduce;
    pauseBtn.hidden = reduce;
    state.hidden = reduce;
    $("#static-note").hidden = !reduce;
  };
  applyMotion();
  reducedMotion.onchange = applyMotion;
  playBtn.onclick = () => { if (state.textContent === "done") playback!.reset(); playback!.play(); };
  pauseBtn.onclick = () => playback!.pause();

  $("#provenance").textContent = `Site data: package ${data.package_version}, sha256 ${data.data_sha256}.`;
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  status.hidden = false;
  errorBox.hidden = true;
  try {
    const data = await loadData();
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
    status.hidden = true;
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
