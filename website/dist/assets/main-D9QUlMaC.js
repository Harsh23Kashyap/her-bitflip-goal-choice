(function(){const a=document.createElement("link").relList;if(a&&a.supports&&a.supports("modulepreload"))return;for(const s of document.querySelectorAll('link[rel="modulepreload"]'))n(s);new MutationObserver(s=>{for(const l of s)if(l.type==="childList")for(const h of l.addedNodes)h.tagName==="LINK"&&h.rel==="modulepreload"&&n(h)}).observe(document,{childList:!0,subtree:!0});function e(s){const l={};return s.integrity&&(l.integrity=s.integrity),s.referrerPolicy&&(l.referrerPolicy=s.referrerPolicy),s.crossOrigin==="use-credentials"?l.credentials="include":s.crossOrigin==="anonymous"?l.credentials="omit":l.credentials="same-origin",l}function n(s){if(s.ep)return;s.ep=!0;const l=e(s);fetch(s.href,l)}})();async function K(){const r=await fetch(new URL("data.json",document.baseURI),{cache:"no-store"});if(!r.ok)throw new Error(`HTTP ${r.status}`);const a=await r.json();if(a.schema!==1||!Array.isArray(a.claims)||!Array.isArray(a.seeds)||a.seeds.length===0||!a.summary)throw new Error("unexpected data shape");for(const e of a.seeds)if(e.arms?.final?.checkpoints?.length!==10||e.arms?.future?.checkpoints?.length!==10)throw new Error("unexpected data shape");return a}function X(r,a){try{const e=localStorage.getItem(r);if(!e)return a;const n=JSON.parse(e);return typeof n=="object"&&n!==null?{...a,...n}:a}catch{return a}}function V(r,a){try{localStorage.setItem(r,JSON.stringify(a))}catch{}}const N=window.matchMedia("(prefers-reduced-motion: reduce)");class Z{constructor(a,e,n,s){this.steps=a,this.intervalMs=e,this.onStep=n,this.onState=s,document.addEventListener("visibilitychange",()=>{document.hidden&&this.pause()})}steps;intervalMs;onStep;onState;timer;step=0;play(){if(N.matches){this.jump(this.steps-1);return}this.timer===void 0&&(this.onState("playing"),this.timer=window.setInterval(()=>{if(this.step>=this.steps-1){this.stop("done");return}this.jump(this.step+1)},this.intervalMs))}pause(){this.timer!==void 0&&this.stop("paused")}reset(){this.stop("paused"),this.jump(0)}jump(a){this.step=Math.max(0,Math.min(a,this.steps-1)),this.onStep(this.step)}stop(a){window.clearInterval(this.timer),this.timer=void 0,this.onState(a)}}function ee(r,a,e,n){const s={schema:1,package_version:e.package_version,data_sha256:e.data_sha256,claim_ids:n,exported_at:new Date().toISOString(),...a},l=new Blob([JSON.stringify(s,null,1)],{type:"application/json"}),h=document.createElement("a");h.href=URL.createObjectURL(l),h.download=r,h.click(),URL.revokeObjectURL(h.href)}const f=document.querySelector("#status"),A=document.querySelector("#error"),o=document.querySelector("#app"),M="study-099-bench",i=r=>r.replace(/[&<>"']/g,a=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"})[a]);function te(r){const a=t=>{const d=r.claims.find(p=>p.id===t);if(!d)throw new Error(`claim ${t} missing`);return d},e=(t,d)=>i(a(t).display_values[d]),n=t=>i(a(t).text),s=r.seeds,l=t=>s.find(d=>d.seed===t)??s[0],h=s[0],k=e("C1",2),S=(t,d,p)=>{const b=d.checkpoints.map((v,L)=>`<span class="cell${L===p?" is-active":""}" style="--fill:${v.fill}"></span>`).join(""),q=`${t}: greedy success at ${k} checkpoints, ${d.checkpoints.map(v=>v.success).join(", ")}; endpoint ${d.endpoint}`;return`<div class="register register-${t}" role="img" aria-label="${i(q)}">
      <span class="reg-name">${t}</span><span class="reg-end num">${i(d.endpoint)}</span>
      <span class="cells" aria-hidden="true">${b}</span></div>`},O=()=>{const v=28+s.length*34+44,L=.25,u=m=>96+m/L*456,$=r.summary,Y=s.map((m,w)=>{const x=28+w*34+17,j=Number(m.diff);return`<text class="ax" x="84" y="${x+4}" text-anchor="end">seed ${i(m.seed)}</text>
        <line class="stem" x1="${u(0)}" x2="${u(j)}" y1="${x}" y2="${x}"></line>
        <circle class="dot" cx="${u(j)}" cy="${x}" r="6"></circle>
        <text class="val" x="632" y="${x+4}" text-anchor="end">${i(m.diff)}</text>`}).join(`
`),C=28+s.length*34,z=[["0.00",0],["0.10",.1],["0.20",.2]].map(([m,w])=>`<line class="grid" x1="${u(w)}" x2="${u(w)}" y1="20" y2="${C}"></line><text class="ax" x="${u(w)}" y="${C+20}" text-anchor="middle">${m}</text>`).join(`
`);return`<figure class="chart panel">
      <figcaption id="chart-cap">Future minus final, per seed pair, at n = ${e("C1",0)} and k = ${e("C1",1)}. Dashed line: the ${e("C3",4)} target. Band: the ${e("C3",0)}% paired t-interval, ${e("C3",1)} to ${e("C3",2)}. Solid line: the mean, ${e("C1",3)}.</figcaption>
      <div class="scroll-region" role="region" aria-label="Paired difference chart" tabindex="0">
      <svg viewBox="0 0 640 ${v}" role="img" aria-labelledby="chart-cap chart-desc">
        <desc id="chart-desc">${s.map(m=>`seed ${i(m.seed)} ${i(m.diff)}`).join(", ")}</desc>
        <rect class="band" x="${u($.ci_low_fill)}" y="20" width="${u($.ci_high_fill)-u($.ci_low_fill)}" height="${C-28+8}"></rect>
        ${z}
        <line class="target" x1="${u(.1)}" x2="${u(.1)}" y1="20" y2="${C}"></line>
        <line class="mean" x1="${u($.mean_fill)}" x2="${u($.mean_fill)}" y1="20" y2="${C}"></line>
        <text class="ax" x="${u($.mean_fill)}" y="16" text-anchor="middle">mean ${i($.mean_diff)}</text>

        ${Y}
      </svg></div>
    </figure>`},B=s.map(t=>`<button type="button" class="seed" data-seed="${i(t.seed)}" aria-pressed="false">${i(t.seed)}</button>`).join(""),P=s.map(t=>`<option value="${i(t.seed)}">seed ${i(t.seed)}</option>`).join("");o.innerHTML=`
  <header class="hero">
    <div class="hero-copy">
      <p class="kicker">An independent study of Hindsight Experience Replay, the bit-flipping experiment</p>
      <h1>Does relabeling with a later state teach bit-flipping faster than relabeling with the last state?</h1>
      <dl class="pair-list lead">
        <dt>What the paper showed</dt>
        <dd>In Section ${e("C14",12)} and Figure ${e("C14",8)}, DQN without HER solves the task only for n ≤ ${e("C14",11)}, while DQN with HER solves it for n up to ${e("C14",7)}. The section describes relabeling with the episode's last state, the strategy called final.</dd>
        <dt>Our finding at n = ${e("C1",0)}, k = ${e("C1",1)}</dt>
        <dd>Relabeling with a later state (future) raised mean greedy success over ${k} checkpoints by <strong class="num">${e("C1",3)}</strong> against final, ${e("C2",0)} of ${e("C1",4)} seed pairs positive.</dd>
        <dt>Per-run endpoints at n = ${e("C1",0)}, k = ${e("C5",0)}</dt>
        <dd>Final, the control: <span class="num">${e("C5",1)}</span> to <span class="num">${e("C5",2)}</span>; future: <span class="num">${e("C5",4)}</span> to <span class="num">${e("C5",5)}</span>; ${e("C5",3)} runs each.</dd>
      </dl>
      <p class="actions"><a class="action" href="#bench">Inspect a seed</a></p>
    </div>
    <figure class="hero-case panel">
      <figcaption>Saved seed ${i(h.seed)} at n = ${e("C1",0)}, k = ${e("C1",1)}: each cell is one checkpoint, filled to its greedy success</figcaption>
      ${S("final",h.arms.final,-1)}
      ${S("future",h.arms.future,-1)}
      <p class="case-diff">Difference for this seed, future minus final: <strong class="num">${i(h.diff)}</strong></p>
    </figure>
  </header>

  <section class="section" aria-labelledby="h-halves">
    <h2 id="h-halves">The paper and our reproduction</h2>
    <div class="halves">
      <article class="panel half">
        <h3>The paper: DQN with and without HER on bit-flipping, n up to ${e("C14",7)}</h3>
        <p>The paper asks how an agent can learn when its reward only says whether it reached the goal, so almost every episode looks like a failure. In bit-flipping the state is a string of n bits, one action flips one bit, and the goal is a target string.</p>
        <p>The method in plain terms: after an episode, HER also stores each transition with the goal replaced by a state the agent did reach. A failed attempt at one target becomes a successful example of reaching another. For bit-flipping, Section ${e("C14",12)} describes using the episode's last state, final; the paper does not state the strategy behind Figure ${e("C14",8)}.</p>
        <p>Result (Section ${e("C14",12)}, Figure ${e("C14",8)}): DQN without HER solves the task only for n ≤ ${e("C14",11)}, while DQN with HER solves it for n up to ${e("C14",7)}.</p>
      </article>
      <article class="panel half">
        <h3>Our reproduction: n = ${e("C14",3)}, ${e("C14",4)} steps, development seeds ${e("C14",1)} and ${e("C14",2)}</h3>
        <p>We ran DQN from Stable-Baselines3 ${e("C11",3)} with its HER replay buffer, final, k = ${e("C1",1)}, on a goal-sampling version of its bit-flipping environment, plus DQN without HER, on development seeds kept out of the cohort.</p>
        <dl class="pair-list">
          <dt>DQN without HER</dt><dd><span class="num">${e("C14",5)}</span> success at the end, ${e("C14",6)} of ${e("C14",7)} evaluation episodes at every checkpoint</dd>
          <dt>DQN with HER, final</dt><dd><span class="num">${e("C14",9)}</span> and <span class="num">${e("C14",10)}</span> success at the end</dd>
        </dl>
        <p>How close we came: the ordering matches the paper at n = ${e("C14",3)}, past its n ≤ ${e("C14",11)} limit for DQN alone. This is ${e("C14",0)} HER seeds and ${e("C14",8)} DQN seed, and the budget is about ${e("C11",4)} of the paper's full DDPG schedule.</p>
      </article>
    </div>
  </section>

  <section class="section" aria-labelledby="h-parts">
    <h2 id="h-parts">What this study replicated, extended and built</h2>
    <dl class="pair-list statements">
      <dt>Replicated</dt><dd>The paper's bit-flipping ordering, DQN without HER against DQN with HER, at n = ${e("C14",3)} on ${e("C14",0)} development seeds.</dd>
      <dt>Extended and measured</dt><dd>Future against final relabeling at the same k = ${e("C1",1)}, ${e("C1",4)} sealed seed pairs, at n = ${e("C1",0)}, which the paper does not test on bit-flipping.</dd>
      <dt>What the application does</dt><dd>It opens any cohort seed's stored checkpoints, compares it with another seed and exports that record with a checker. It runs no model.</dd>
    </dl>
  </section>

  <section class="section" aria-labelledby="h-ext">
    <h2 id="h-ext">Extension at n = ${e("C1",0)}, k = ${e("C1",1)}: future against final over ${e("C1",4)} seed pairs</h2>
    <p class="measure">Both arms use the same seeds, settings, budget and evaluation episodes; only the relabeling strategy changes. The endpoint is each run's mean greedy success over ${k} checkpoints. Verdict under the sealed protocol: ${i(r.summary.verdict)}.</p>
    ${O()}
    <ul class="facts measure">
      <li>${n("C1")}</li>
      <li>${n("C2")}</li>
      <li>${n("C3")}</li>
      <li>${n("C4")}</li>
      <li>${n("C6")}</li>
      <li>Limit on this result: ${n("C10")}</li>
    </ul>
  </section>

  <section class="section" id="bench" aria-labelledby="h-bench" tabindex="-1">
    <h2 id="h-bench">Seed bench: cohort seeds ${i(s[0].seed)} to ${i(s[s.length-1].seed)} at n = ${e("C1",0)}, k = ${e("C1",1)}</h2>
    <p class="measure">Pick a seed to read both arms' ${k} checkpoints, compare it with another seed and export the record. Every value is read from the stored run logs.</p>
    <div class="bench panel">
      <div class="seed-picker" role="group" aria-labelledby="seed-label"><span id="seed-label" class="label">Seed</span><div class="seed-row">${B}</div></div>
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
        <select id="compare">${P}</select>
        <p id="compare-out" aria-live="polite"></p>
      </div>
      <p class="actions"><button type="button" id="export" class="action">Export seed record</button></p>
      <p id="export-status" class="muted" role="status"></p>
    </div>
  </section>

  <section class="section disclosures" aria-labelledby="h-more">
    <h2 id="h-more">Application notes, protocol, limits and sources</h2>
    <details><summary>Application: the seed bench for cohort seeds at n = ${e("C1",0)}, k = ${e("C1",1)}</summary>
      <p>The bench shows the stored greedy success at each checkpoint for one cohort seed under both strategies, that seed's endpoints, its paired difference and each arm's mean reward-0 share. Compare puts a second seed's values beside it. Export downloads a JSON record with the package version, the sha256 of the data file and the claim ids it rests on; <code>python3 website/tools/check_export.py &lt;file&gt;</code> recomputes every value from the run logs and accepts or rejects it. Nothing is trained or simulated in the browser.</p>
      <p>${n("C15")}</p>
      <p>${n("C16")}</p>
    </details>
    <details><summary>Extension at n = ${e("C1",0)}, k = ${e("C1",1)}: protocol, validation and rerun</summary>
      <p>The protocol, code and lock file were sealed before the cohort ran; no sealed file changed afterwards.</p>
      <ul><li>${n("C9")}</li><li>${n("C7")}</li><li>${n("C8")}</li></ul>
    </details>
    <details><summary>Reproduction at n = ${e("C14",3)} on development seeds: settings that differ from the paper</summary>
      <p>The network, discount, batch size and learning rate follow the paper's appendix. The training budget and the gradient steps per environment step differ, the paper states no exploration schedule for DQN, and the code is Stable-Baselines3 DQN rather than the authors' code. BASELINE_FIDELITY.md in the source lists each setting.</p>
    </details>
    <details><summary>Methods and limits of the extension at n = ${e("C1",0)}, k = ${e("C1",1)}</summary>
      <ul>
        <li>${n("C11")}</li>
        <li>${n("C12")}</li>
        <li>Stable-Baselines3's future strategy can draw the transition's own next state as the goal, which gives that relabeled transition reward ${e("C6",1)}, the success reward. An implementation that leaves the next state out may show a smaller gap; that is untested here.</li>
        <li>The paper compares final and future only on its manipulation tasks, where k changes along with the strategy. This result points the same way on bit-flipping at a fixed k; it is not a check of those tasks.</li>
        <li>${n("C13")}</li>
      </ul>
    </details>
    <details><summary>Evidence: data file and claims</summary>
      <p>Package version <code>${i(r.package_version)}</code>. Data file sha256 <code class="hash">${i(r.data_sha256)}</code>. Every measured figure on this page is a display value of a claim in claims.json, and each claim names its evidence files and its label. Axis ticks and version numbers are listed in website/claims-allow.txt.</p>
      <ul>${r.claims.map(t=>`<li><span class="num">${i(t.id)}</span> (${i(t.label)})</li>`).join("")}</ul>
    </details>
    <details><summary>Sources and licenses</summary>
      <ul>
        <li>Andrychowicz et al., Hindsight Experience Replay, NIPS 2017, <a href="https://arxiv.org/abs/1707.01495v3">arXiv abstract page</a>; arXiv non-exclusive distribution license.</li>
        <li><a href="https://github.com/DLR-RM/stable-baselines3">Stable-Baselines3</a>, MIT license; DQN, HerReplayBuffer and BitFlippingEnv.</li>
        <li><a href="https://github.com/Farama-Foundation/Gymnasium">Gymnasium</a>, MIT license.</li>
        <li>Design review method: Unslop by Damir Sokolovsky, CC BY 4.0.</li>
      </ul>
    </details>
  </section>`;const R={seed:h.seed,compare:s[1]?.seed??h.seed},E=X(M,R),c={seed:s.some(t=>t.seed===E.seed)?E.seed:R.seed,compare:s.some(t=>t.seed===E.compare)?E.compare:R.compare,step:-1},Q=o.querySelector("#bench-registers"),F=o.querySelector("#evidence-body"),W=o.querySelector("#evidence-cap"),U=o.querySelector("#seed-summary"),D=o.querySelector("#compare"),J=o.querySelector("#compare-out"),H=o.querySelector("#step-readout"),G=o.querySelector("#playstate"),y=()=>{const t=l(c.seed);Q.innerHTML=S("final",t.arms.final,c.step)+S("future",t.arms.future,c.step),W.textContent=`Seed ${t.seed}, greedy success at each checkpoint`,F.innerHTML=t.arms.final.checkpoints.map((p,b)=>`<tr${b===c.step?' class="is-active"':""}><th scope="row" class="num">${i(p.step)}</th> <td class="num">${i(p.success)}</td> <td class="num">${i(t.arms.future.checkpoints[b].success)}</td></tr>`).join(`
`),U.innerHTML=`<dt>Endpoint, final</dt><dd class="num">${i(t.arms.final.endpoint)}</dd>
      <dt>Endpoint, future</dt><dd class="num">${i(t.arms.future.endpoint)}</dd>
      <dt>Difference, future minus final</dt><dd class="num">${i(t.diff)}</dd>
      <dt>Mean reward-0 share, final and future</dt><dd><span class="num">${i(t.arms.final.reward0)}</span> and <span class="num">${i(t.arms.future.reward0)}</span></dd>`,o.querySelectorAll(".seed").forEach(p=>p.setAttribute("aria-pressed",String(p.dataset.seed===t.seed))),D.value=c.compare;const d=l(c.compare);if(J.textContent=d.seed===t.seed?`Seed ${t.seed} is the selected seed; pick another to compare.`:`Seed ${d.seed} beside seed ${t.seed}: final ${d.arms.final.endpoint} and ${t.arms.final.endpoint}, future ${d.arms.future.endpoint} and ${t.arms.future.endpoint}, difference ${d.diff} and ${t.diff}.`,c.step>=0){const p=t.arms.final.checkpoints[c.step];H.textContent=`Checkpoint at ${p.step} steps: final ${p.success}, future ${t.arms.future.checkpoints[c.step].success}`}else H.textContent=""},g=new Z(10,600,t=>{c.step=t,y()},t=>{G.textContent=t}),T=()=>V(M,{seed:c.seed,compare:c.compare});o.querySelectorAll(".seed").forEach(t=>t.addEventListener("click",()=>{g.pause(),c.seed=t.dataset.seed,c.step=-1,T(),y()})),D.addEventListener("change",()=>{c.compare=D.value,T(),y()}),o.querySelector("#play").addEventListener("click",()=>{c.step>=9&&g.reset(),g.play()}),o.querySelector("#pause").addEventListener("click",()=>g.pause()),o.querySelector("#reset").addEventListener("click",()=>{g.reset(),c.step=-1,y()}),o.querySelector("#export").addEventListener("click",()=>{const t=l(c.seed),d=l(c.compare),p=`seed-${t.seed}-record.json`;ee(p,{kind:"seed-record",seed:t.seed,record:t,compare_with:d.seed,compare_record:d},r,["C1","C15","C16"]),o.querySelector("#export-status").textContent=`Downloaded ${p}`});const _=()=>{const t=N.matches;o.querySelector("#playback").hidden=t,o.querySelector("#motion-note").hidden=!t,t&&(g.pause(),c.step=-1,y())};N.addEventListener("change",_),y(),_()}async function I(){f.setAttribute("aria-busy","true"),f.textContent="Loading saved results",f.hidden=!1,A.hidden=!0;try{const r=await K();te(r),o.hidden=!1,o.setAttribute("data-ready",""),f.setAttribute("aria-busy","false"),f.textContent="Saved results loaded",f.hidden=!0}catch{o.hidden=!0,o.innerHTML="",f.setAttribute("aria-busy","false"),f.textContent="",A.hidden=!1}}document.querySelector("#retry").addEventListener("click",()=>{I()});I();
