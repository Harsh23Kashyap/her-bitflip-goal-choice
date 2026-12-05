import "./base.css";
import "./style.css";
import { loadData, type Arm, type SeedRecord, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { Playback, reducedMotion } from "./playback";
import { downloadJson } from "./export";

const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const PREFS_KEY = "study-099-bench";

const esc = (s: string): string => s.replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]!);

function render(data: StudyData): void {
  const claim = (id: string) => {
    const c = data.claims.find((x) => x.id === id);
    if (!c) throw new Error(`claim ${id} missing`);
    return c;
  };
  const v = (id: string, i: number): string => esc(claim(id).display_values[i]);
  const text = (id: string): string => esc(claim(id).text);
  const seeds = data.seeds;
  const bySeed = (s: string): SeedRecord => seeds.find((x) => x.seed === s) ?? seeds[0];
  const saved = seeds[0];
  const n10 = v("C1", 2);

  const register = (arm: "final" | "future", a: Arm, active: number): string => {
    const cells = a.checkpoints.map((c, i) => `<span class="cell${i === active ? " is-active" : ""}" style="--fill:${c.fill}"></span>`).join("");
    const label = `${arm}: greedy success at ${n10} checkpoints, ${a.checkpoints.map((c) => c.success).join(", ")}; endpoint ${a.endpoint}`;
    return `<div class="register register-${arm}" role="img" aria-label="${esc(label)}">
      <span class="reg-name">${arm}</span><span class="reg-end num">${esc(a.endpoint)}</span>
      <span class="cells" aria-hidden="true">${cells}</span></div>`;
  };

  const chart = (): string => {
    const W = 640, left = 96, right = 88, top = 28, row = 34, H = top + seeds.length * row + 44;
    const max = 0.25;
    const x = (d: number) => left + (d / max) * (W - left - right);
    const s = data.summary;
    const rows = seeds.map((r, i) => {
      const y = top + i * row + row / 2;
      const d = Number(r.diff);
      return `<text class="ax" x="${left - 12}" y="${y + 4}" text-anchor="end">seed ${esc(r.seed)}</text>
        <line class="stem" x1="${x(0)}" x2="${x(d)}" y1="${y}" y2="${y}"></line>
        <circle class="dot" cx="${x(d)}" cy="${y}" r="6"></circle>
        <text class="val" x="${W - 8}" y="${y + 4}" text-anchor="end">${esc(r.diff)}</text>`;
    }).join("\n");
    const base = top + seeds.length * row;
    const ticks = [["0.00", 0], ["0.10", 0.1], ["0.20", 0.2]].map(([t, d]) => `<line class="grid" x1="${x(d as number)}" x2="${x(d as number)}" y1="${top - 8}" y2="${base}"></line><text class="ax" x="${x(d as number)}" y="${base + 20}" text-anchor="middle">${t}</text>`).join("\n");
    return `<figure class="chart panel">
      <figcaption id="chart-cap">Future minus final, per seed pair, at n = ${v("C1", 0)} and k = ${v("C1", 1)}. Dashed line: the ${v("C3", 4)} target. Band: the ${v("C3", 0)}% paired t-interval, ${v("C3", 1)} to ${v("C3", 2)}. Solid line: the mean, ${v("C1", 3)}.</figcaption>
      <div class="scroll-region" role="region" aria-label="Paired difference chart" tabindex="0">
      <svg viewBox="0 0 ${W} ${H}" role="img" aria-labelledby="chart-cap chart-desc">
        <desc id="chart-desc">${seeds.map((r) => `seed ${esc(r.seed)} ${esc(r.diff)}`).join(", ")}</desc>
        <rect class="band" x="${x(s.ci_low_fill)}" y="${top - 8}" width="${x(s.ci_high_fill) - x(s.ci_low_fill)}" height="${base - top + 8}"></rect>
        ${ticks}
        <line class="target" x1="${x(0.1)}" x2="${x(0.1)}" y1="${top - 8}" y2="${base}"></line>
        <line class="mean" x1="${x(s.mean_fill)}" x2="${x(s.mean_fill)}" y1="${top - 8}" y2="${base}"></line>
        <text class="ax" x="${x(s.mean_fill)}" y="${top - 12}" text-anchor="middle">mean ${esc(s.mean_diff)}</text>

        ${rows}
      </svg></div>
    </figure>`;
  };

  const seedButtons = seeds.map((r) => `<button type="button" class="seed" data-seed="${esc(r.seed)}" aria-pressed="false">${esc(r.seed)}</button>`).join("");
  const compareOptions = seeds.map((r) => `<option value="${esc(r.seed)}">seed ${esc(r.seed)}</option>`).join("");

  app.innerHTML = `
  <header class="hero">
    <div class="hero-copy">
      <p class="kicker">An independent study of Hindsight Experience Replay, the bit-flipping experiment</p>
      <h1>Does relabeling with a later state teach bit-flipping faster than relabeling with the last state?</h1>
      <dl class="pair-list lead">
        <dt>What the paper showed</dt>
        <dd>In Section ${v("C14", 12)} and Figure ${v("C14", 8)}, DQN without HER solves the task only for n ≤ ${v("C14", 11)}, while DQN with HER solves it for n up to ${v("C14", 7)}. The section describes relabeling with the episode's last state, the strategy called final.</dd>
        <dt>Our finding at n = ${v("C1", 0)}, k = ${v("C1", 1)}</dt>
        <dd>Relabeling with a later state (future) raised mean greedy success over ${n10} checkpoints by <strong class="num">${v("C1", 3)}</strong> against final, ${v("C2", 0)} of ${v("C1", 4)} seed pairs positive.</dd>
        <dt>Per-run endpoints at n = ${v("C1", 0)}, k = ${v("C5", 0)}</dt>
        <dd>Final, the control: <span class="num">${v("C5", 1)}</span> to <span class="num">${v("C5", 2)}</span>; future: <span class="num">${v("C5", 4)}</span> to <span class="num">${v("C5", 5)}</span>; ${v("C5", 3)} runs each.</dd>
      </dl>
      <p class="actions"><a class="action" href="#bench">Inspect a seed</a></p>
    </div>
    <figure class="hero-case panel">
      <figcaption>Saved seed ${esc(saved.seed)} at n = ${v("C1", 0)}, k = ${v("C1", 1)}: each cell is one checkpoint, filled to its greedy success</figcaption>
      ${register("final", saved.arms.final, -1)}
      ${register("future", saved.arms.future, -1)}
      <p class="case-diff">Difference for this seed, future minus final: <strong class="num">${esc(saved.diff)}</strong></p>
    </figure>
  </header>

  <section class="section" aria-labelledby="h-halves">
    <h2 id="h-halves">The paper and our reproduction</h2>
    <div class="halves">
      <article class="panel half">
        <h3>The paper: DQN with and without HER on bit-flipping, n up to ${v("C14", 7)}</h3>
        <p>The paper asks how an agent can learn when its reward only says whether it reached the goal, so almost every episode looks like a failure. In bit-flipping the state is a string of n bits, one action flips one bit, and the goal is a target string.</p>
        <p>The method in plain terms: after an episode, HER also stores each transition with the goal replaced by a state the agent did reach. A failed attempt at one target becomes a successful example of reaching another. For bit-flipping, Section ${v("C14", 12)} describes using the episode's last state, final; the paper does not state the strategy behind Figure ${v("C14", 8)}.</p>
        <p>Result (Section ${v("C14", 12)}, Figure ${v("C14", 8)}): DQN without HER solves the task only for n ≤ ${v("C14", 11)}, while DQN with HER solves it for n up to ${v("C14", 7)}.</p>
      </article>
      <article class="panel half">
        <h3>Our reproduction: n = ${v("C14", 3)}, ${v("C14", 4)} steps, development seeds ${v("C14", 1)} and ${v("C14", 2)}</h3>
        <p>We ran DQN from Stable-Baselines3 ${v("C11", 3)} with its HER replay buffer, final, k = ${v("C1", 1)}, on a goal-sampling version of its bit-flipping environment, plus DQN without HER, on development seeds kept out of the cohort.</p>
        <dl class="pair-list">
          <dt>DQN without HER</dt><dd><span class="num">${v("C14", 5)}</span> success at the end, ${v("C14", 6)} of ${v("C14", 7)} evaluation episodes at every checkpoint</dd>
          <dt>DQN with HER, final</dt><dd><span class="num">${v("C14", 9)}</span> and <span class="num">${v("C14", 10)}</span> success at the end</dd>
        </dl>
        <p>How close we came: the ordering matches the paper at n = ${v("C14", 3)}, past its n ≤ ${v("C14", 11)} limit for DQN alone. This is ${v("C14", 0)} HER seeds and ${v("C14", 8)} DQN seed, and the budget is about ${v("C11", 4)} of the paper's full DDPG schedule.</p>
      </article>
    </div>
  </section>

  <section class="section" aria-labelledby="h-parts">
    <h2 id="h-parts">What this study replicated, extended and built</h2>
    <dl class="pair-list statements">
      <dt>Replicated</dt><dd>The paper's bit-flipping ordering, DQN without HER against DQN with HER, at n = ${v("C14", 3)} on ${v("C14", 0)} development seeds.</dd>
      <dt>Extended and measured</dt><dd>Future against final relabeling at the same k = ${v("C1", 1)}, ${v("C1", 4)} sealed seed pairs, at n = ${v("C1", 0)}, which the paper does not test on bit-flipping.</dd>
      <dt>What the application does</dt><dd>It opens any cohort seed's stored checkpoints, compares it with another seed and exports that record with a checker. It runs no model.</dd>
    </dl>
  </section>

  <section class="section" aria-labelledby="h-ext">
    <h2 id="h-ext">Extension at n = ${v("C1", 0)}, k = ${v("C1", 1)}: future against final over ${v("C1", 4)} seed pairs</h2>
    <p class="measure">Both arms use the same seeds, settings, budget and evaluation episodes; only the relabeling strategy changes. The endpoint is each run's mean greedy success over ${n10} checkpoints. Verdict under the sealed protocol: ${esc(data.summary.verdict)}.</p>
    ${chart()}
    <ul class="facts measure">
      <li>${text("C1")}</li>
      <li>${text("C2")}</li>
      <li>${text("C3")}</li>
      <li>${text("C4")}</li>
      <li>${text("C6")}</li>
      <li>Limit on this result: ${text("C10")}</li>
    </ul>
  </section>

  <section class="section" id="bench" aria-labelledby="h-bench" tabindex="-1">
    <h2 id="h-bench">Seed bench: cohort seeds ${esc(seeds[0].seed)} to ${esc(seeds[seeds.length - 1].seed)} at n = ${v("C1", 0)}, k = ${v("C1", 1)}</h2>
    <p class="measure">Pick a seed to read both arms' ${n10} checkpoints, compare it with another seed and export the record. Every value is read from the stored run logs.</p>
    <div class="bench panel">
      <div class="seed-picker" role="group" aria-labelledby="seed-label"><span id="seed-label" class="label">Seed</span><div class="seed-row">${seedButtons}</div></div>
      <div id="bench-registers" class="bench-registers"></div>
      <p id="step-readout" class="readout" aria-live="polite"></p>
      <div class="playback" id="playback">
        <button type="button" id="play">Step through checkpoints</button>
        <button type="button" id="pause">Pause</button>
        <button type="button" id="reset">Reset</button>
        <span class="label">State: <span id="playstate">paused</span></span>
      </div>
      <p id="motion-note" class="muted" hidden>Reduced motion is on, so every checkpoint shows at once.</p>
      <div class="scroll-region" role="region" aria-label="Checkpoint evidence for the selected seed" tabindex="0">
        <table class="evidence"><caption id="evidence-cap"></caption>
          <thead><tr><th scope="col">Checkpoint, steps</th><th scope="col">final success</th><th scope="col">future success</th></tr></thead>
          <tbody id="evidence-body"></tbody></table>
      </div>
      <dl class="pair-list" id="seed-summary"></dl>
      <div class="compare">
        <label for="compare">Compare with</label>
        <select id="compare">${compareOptions}</select>
        <p id="compare-out" aria-live="polite"></p>
      </div>
      <p class="actions"><button type="button" id="export" class="action">Export seed record</button></p>
      <p id="export-status" class="muted" role="status"></p>
    </div>
  </section>

  <section class="section disclosures" aria-labelledby="h-more">
    <h2 id="h-more">Application notes, protocol, limits and sources</h2>
    <details><summary>Application: the seed bench for cohort seeds at n = ${v("C1", 0)}, k = ${v("C1", 1)}</summary>
      <p>The bench shows the stored greedy success at each checkpoint for one cohort seed under both strategies, that seed's endpoints, its paired difference and each arm's mean reward-0 share. Compare puts a second seed's values beside it. Export downloads a JSON record with the package version, the sha256 of the data file and the claim ids it rests on; <code>python3 website/tools/check_export.py &lt;file&gt;</code> recomputes every value from the run logs and accepts or rejects it. Nothing is trained or simulated in the browser.</p>
      <p>${text("C15")}</p>
      <p>${text("C16")}</p>
    </details>
    <details><summary>Extension at n = ${v("C1", 0)}, k = ${v("C1", 1)}: protocol, validation and rerun</summary>
      <p>The protocol, code and lock file were sealed before the cohort ran; no sealed file changed afterwards.</p>
      <ul><li>${text("C9")}</li><li>${text("C7")}</li><li>${text("C8")}</li></ul>
    </details>
    <details><summary>Reproduction at n = ${v("C14", 3)} on development seeds: settings that differ from the paper</summary>
      <p>The network, discount, batch size and learning rate follow the paper's appendix. The training budget and the gradient steps per environment step differ, the paper states no exploration schedule for DQN, and the code is Stable-Baselines3 DQN rather than the authors' code. BASELINE_FIDELITY.md in the source lists each setting.</p>
    </details>
    <details><summary>Methods and limits of the extension at n = ${v("C1", 0)}, k = ${v("C1", 1)}</summary>
      <ul>
        <li>${text("C11")}</li>
        <li>${text("C12")}</li>
        <li>Stable-Baselines3's future strategy can draw the transition's own next state as the goal, which gives that relabeled transition reward ${v("C6", 1)}, the success reward. An implementation that leaves the next state out may show a smaller gap; that is untested here.</li>
        <li>The paper compares final and future only on its manipulation tasks, where k changes along with the strategy. This result points the same way on bit-flipping at a fixed k; it is not a check of those tasks.</li>
        <li>${text("C13")}</li>
      </ul>
    </details>
    <details><summary>Evidence: data file and claims</summary>
      <p>Package version <code>${esc(data.package_version)}</code>. Data file sha256 <code class="hash">${esc(data.data_sha256)}</code>. Every measured figure on this page is a display value of a claim in claims.json, and each claim names its evidence files and its label. Axis ticks and version numbers are listed in website/claims-allow.txt.</p>
      <ul>${data.claims.map((c) => `<li><span class="num">${esc(c.id)}</span> (${esc(c.label)})</li>`).join("")}</ul>
    </details>
    <details><summary>Sources and licenses</summary>
      <ul>
        <li>Andrychowicz et al., Hindsight Experience Replay, NIPS 2017, <a href="https://arxiv.org/abs/1707.01495v3">arXiv abstract page</a>; arXiv non-exclusive distribution license.</li>
        <li><a href="https://github.com/DLR-RM/stable-baselines3">Stable-Baselines3</a>, MIT license; DQN, HerReplayBuffer and BitFlippingEnv.</li>
        <li><a href="https://github.com/Farama-Foundation/Gymnasium">Gymnasium</a>, MIT license.</li>
        <li>Design review method: Unslop by Damir Sokolovsky, CC BY 4.0.</li>
      </ul>
    </details>
  </section>`;

  const fallback = { seed: saved.seed, compare: seeds[1]?.seed ?? saved.seed };
  const stored = readPrefs(PREFS_KEY, fallback);
  const state = {
    seed: seeds.some((r) => r.seed === stored.seed) ? stored.seed : fallback.seed,
    compare: seeds.some((r) => r.seed === stored.compare) ? stored.compare : fallback.compare,
    step: -1,
  };

  const regBox = app.querySelector<HTMLElement>("#bench-registers")!;
  const body = app.querySelector<HTMLElement>("#evidence-body")!;
  const cap = app.querySelector<HTMLElement>("#evidence-cap")!;
  const summary = app.querySelector<HTMLElement>("#seed-summary")!;
  const compareSel = app.querySelector<HTMLSelectElement>("#compare")!;
  const compareOut = app.querySelector<HTMLElement>("#compare-out")!;
  const readout = app.querySelector<HTMLElement>("#step-readout")!;
  const playstate = app.querySelector<HTMLElement>("#playstate")!;

  const drawBench = (): void => {
    const r = bySeed(state.seed);
    regBox.innerHTML = register("final", r.arms.final, state.step) + register("future", r.arms.future, state.step);
    cap.textContent = `Seed ${r.seed}, greedy success at each checkpoint`;
    body.innerHTML = r.arms.final.checkpoints.map((c, i) => `<tr${i === state.step ? ' class="is-active"' : ""}><th scope="row" class="num">${esc(c.step)}</th> <td class="num">${esc(c.success)}</td> <td class="num">${esc(r.arms.future.checkpoints[i].success)}</td></tr>`).join("\n");
    summary.innerHTML = `<dt>Endpoint, final</dt><dd class="num">${esc(r.arms.final.endpoint)}</dd>
      <dt>Endpoint, future</dt><dd class="num">${esc(r.arms.future.endpoint)}</dd>
      <dt>Difference, future minus final</dt><dd class="num">${esc(r.diff)}</dd>
      <dt>Mean reward-0 share, final and future</dt><dd><span class="num">${esc(r.arms.final.reward0)}</span> and <span class="num">${esc(r.arms.future.reward0)}</span></dd>`;
    app.querySelectorAll<HTMLButtonElement>(".seed").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.seed === r.seed)));
    compareSel.value = state.compare;
    const o = bySeed(state.compare);
    compareOut.textContent = o.seed === r.seed
      ? `Seed ${r.seed} is the selected seed; pick another to compare.`
      : `Seed ${o.seed} beside seed ${r.seed}: final ${o.arms.final.endpoint} and ${r.arms.final.endpoint}, future ${o.arms.future.endpoint} and ${r.arms.future.endpoint}, difference ${o.diff} and ${r.diff}.`;
    if (state.step >= 0) {
      const c = r.arms.final.checkpoints[state.step];
      readout.textContent = `Checkpoint at ${c.step} steps: final ${c.success}, future ${r.arms.future.checkpoints[state.step].success}`;
    } else readout.textContent = "";
  };

  const playback = new Playback(10, 600, (i) => { state.step = i; drawBench(); }, (s) => { playstate.textContent = s; });
  const save = (): void => writePrefs(PREFS_KEY, { seed: state.seed, compare: state.compare });

  app.querySelectorAll<HTMLButtonElement>(".seed").forEach((b) => b.addEventListener("click", () => {
    playback.pause();
    state.seed = b.dataset.seed!;
    state.step = -1;
    save();
    drawBench();
  }));
  compareSel.addEventListener("change", () => { state.compare = compareSel.value; save(); drawBench(); });
  app.querySelector("#play")!.addEventListener("click", () => { if (state.step >= 9) playback.reset(); playback.play(); });
  app.querySelector("#pause")!.addEventListener("click", () => playback.pause());
  app.querySelector("#reset")!.addEventListener("click", () => { playback.reset(); state.step = -1; drawBench(); });
  app.querySelector("#export")!.addEventListener("click", () => {
    const r = bySeed(state.seed);
    const o = bySeed(state.compare);
    const file = `seed-${r.seed}-record.json`;
    downloadJson(file, { kind: "seed-record", seed: r.seed, record: r, compare_with: o.seed, compare_record: o }, data, ["C1", "C15", "C16"]);
    app.querySelector<HTMLElement>("#export-status")!.textContent = `Downloaded ${file}`;
  });

  const applyMotion = (): void => {
    const reduce = reducedMotion.matches;
    app.querySelector<HTMLElement>("#playback")!.hidden = reduce;
    app.querySelector<HTMLElement>("#motion-note")!.hidden = !reduce;
    if (reduce) { playback.pause(); state.step = -1; drawBench(); }
  };
  reducedMotion.addEventListener("change", applyMotion);
  drawBench();
  applyMotion();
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
    app.hidden = true;
    app.innerHTML = "";
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
