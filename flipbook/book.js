// devkit-diary, the notebook. Lays out the book's pages and binds them, either into a flipbook
// (index.html, using StPageFlip) or into one run of pages for the PDF (print.html).
//
// Each chapter is one spread: its opener on the left and a one-page synopsis on the right. The
// full chapter is a link away on GitHub, so every page here is a fixed design that fits itself.

(() => {
  "use strict";
  const B = window.BOOK;
  const PRINT = !!window.PRINT;
  const $ = (id) => document.getElementById(id);
  const WORDS = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten",
    "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen"];
  const RADIO = { own: "the board's own WiFi", home: "your home WiFi", bt: "Bluetooth" };
  const STAMP = {
    hardware: "Tested on hardware", laptop: "Tested on a laptop",
    partly: "Partly on hardware", progress: "Work in progress",
  };
  const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
  const md = (s) => marked.parseInline(s || "");
  const pad2 = (n) => String(n).padStart(2, "0");
  function el(tag, cls, html) {
    const e = document.createElement(tag);
    if (cls) e.className = cls;
    if (html != null) e.innerHTML = html;
    return e;
  }

  // ---- size ---------------------------------------------------------------------------------

  function geometry() {
    if (PRINT) return { w: 559, h: 794, portrait: true, css: ["148mm", "210mm"] };
    const R = 1.414, vw = innerWidth, vh = innerHeight - 64;
    const portrait = vw < vh * 1.1;
    let w;
    if (portrait) w = Math.min(vw - 16, (vh - 16) / R, 640);
    else w = Math.min((vh - 24) / R, (vw - 64) / 2, 700);
    w = Math.floor(w);
    const h = Math.floor(w * R);
    return { w, h, portrait, css: [w + "px", h + "px"] };
  }

  // ---- a sheet of the notebook ---------------------------------------------------------------

  // head: {project, no, ch} gives the page the notebook's header row, footer and thumb tab.
  function sheet(kind, head, anchor) {
    const page = el("div", "page " + kind);
    const s = el("div", "sheet");
    page.appendChild(s);
    if (head) {
      s.appendChild(el("div", "hdr",
        `<span class="k">project</span><span class="v">${esc(head.project)}</span>` +
        `<span class="k">no.</span><span class="v n">${esc(head.no)}</span>` +
        `<span class="k">page</span><span class="v folio"></span>`));
    }
    const body = el("div", "body");
    s.appendChild(body);
    if (head) {
      s.appendChild(el("div", "ftr",
        `<span>recorded by <i>${esc(B.author)}</i></span><span>witnessed by <i>one ESP32</i></span>`));
    }
    if (head && head.ch) {
      const t = el("a", "thumb", String(head.ch));
      t.href = "#ch-" + head.ch;
      t.title = "Chapter " + head.ch;
      t.style.setProperty("--i", head.ch - 1);
      s.appendChild(t);
    }
    if (anchor) { page.dataset.anchor = anchor; page.id = anchor; }
    page.body = body;
    page.head = head;
    return page;
  }

  // ---- fitting -------------------------------------------------------------------------------

  // Every page is a fixed design. If a small screen makes one too full, its type shrinks a
  // little until it fits, rather than spilling onto another page.
  const measure = () => $("measure");
  const fits = (body) => body.scrollHeight <= body.clientHeight + 1;
  function shrink(page) {
    measure().appendChild(page);
    let s = 1;
    while (!fits(page.body) && s > 0.6) { s -= 0.03; page.body.style.fontSize = s + "em"; }
    measure().removeChild(page);
    return page;
  }

  // Show only the opener's picture: fit the drawing's viewBox to its <g class="picto">.
  function frame(p) {
    const svg = p.querySelector(".photo svg"), g = svg?.querySelector("g.picto");
    if (!g) return;
    measure().appendChild(p);
    const bb = g.getBBox(), pad = 14;
    measure().removeChild(p);
    svg.setAttribute("viewBox", `${bb.x - pad} ${bb.y - pad} ${bb.width + 2 * pad} ${bb.height + 2 * pad}`);
    svg.removeAttribute("width");
    svg.removeAttribute("height");
    svg.setAttribute("aria-hidden", "true");
  }

  // ---- a chapter: two facing pages -----------------------------------------------------------

  function opener(c) {
    const p = sheet("opener", null, "ch-" + c.n);
    const radios = c.radios.map((r) => `<span class="radio r-${r}">${RADIO[r] || r}</span>`).join("");
    const needs = (c.needs || "").split(/(?<=\.)\s+/).filter(Boolean)
      .map((s) => `<li>${md(s.replace(/\.$/, ""))}</li>`).join("");
    p.body.innerHTML =
      `<div class="chhead"><div class="chno">${c.n}</div><div><div class="chlabel">chapter ${WORDS[c.n]}</div>` +
      `<h1 class="chtitle">${esc(c.title)}</h1></div></div>` +
      `<figure class="taped photo" style="--r:${c.n % 2 ? 1.4 : -1.6}deg">${c.svg}` +
      `<figcaption>${esc(c.tagline)}</figcaption></figure>` +
      `<div class="needs"><h4>you'll need</h4><ul class="check">${needs}</ul></div>` +
      `<div class="foot"><div class="radios">${radios}</div>` +
      `<div class="stamp ${c.stamp}">${STAMP[c.stamp] || ""}</div></div>`;
    frame(p);
    return shrink(p);
  }

  function synopsis(c) {
    const p = sheet("text synopsis", { project: c.title, no: pad2(c.n), ch: c.n });
    const flash = c.flash ? `<a class="ribbon" target="_blank" rel="noopener" ` +
      `href="${B.flasher}?project=${encodeURIComponent(c.flash)}"><span>⚡ flash this chapter onto your board</span>` +
      `<small>straight from the browser — no IDE, no wires</small></a>` : "";
    p.body.innerHTML =
      `<h2 class="secttl">In short</h2>${marked.parse(c.story)}` +
      `<h3>How it works</h3><ol class="how">${c.how.map((h) => `<li>${md(h)}</li>`).join("")}</ol>` +
      (c.learn ? `<aside class="sticky learn"><b>what you'll learn</b> ${md(c.learn)}</aside>` : "") +
      (c.try ? `<p class="try"><b>try it</b> ${esc(c.try)}</p>` : "") +
      flash +
      `<a class="full" target="_blank" rel="noopener" href="${c.full}">the full chapter, every detail, on GitHub →</a>`;
    return shrink(p);
  }

  // ---- front and back ------------------------------------------------------------------------

  function cover() {
    const p = sheet("cover hard", null, "cover");
    p.body.innerHTML =
      `<div class="band"></div><div class="label"><div class="lno">notebook no. 1</div>` +
      `<div class="ltitle">${esc(B.title)}</div><div class="lsub">${esc(B.subtitle)}</div>` +
      `<div class="lmeta"><span>19 projects</span><span>one ESP32</span><span>nothing attached</span></div>` +
      `<div class="lby">${esc(B.author)}</div></div>` +
      `<div class="emboss">ESP32 · DEVKIT V1 · 2026</div>`;
    return p;
  }

  function endpaper(front) {
    const p = sheet("endpaper hard", null, front ? null : "back-endpaper");
    p.body.innerHTML = front
      ? `<div class="own"><div class="k">this notebook belongs to</div><div class="hand">${esc(B.author)}</div>` +
        `<div class="k">if found, please return to</div><div class="hand small">github.com/geekksv/devkit-diary</div>` +
        `<div class="k">rules of this notebook</div><ol class="rules">` +
        `<li>One board. Nothing attached to it.</li><li>Every chapter flashes from a browser.</li>` +
        `<li>What went wrong gets written down too.</li></ol></div>`
      : `<div class="own"><div class="k">flash any chapter</div><div class="hand small">geekksv.github.io/devkit-diary</div>` +
        `<div class="k">read it online</div><div class="hand small">geekksv.github.io/devkit-diary/book</div>` +
        `<div class="k">the source, every line</div><div class="hand small">github.com/geekksv/devkit-diary</div></div>`;
    return p;
  }

  function titlePage() {
    const p = sheet("titlepage", null, "title");
    p.body.innerHTML =
      `<div class="tp"><div class="tpt">${esc(B.title)}</div><div class="tps">${esc(B.subtitle)}</div>` +
      `<div class="tpline"></div><div class="tpa">${esc(B.author)}</div>` +
      `<div class="tpn">a lab notebook in nineteen experiments<br>2026</div></div>`;
    return p;
  }

  function contents(order) {
    const p = sheet("text toc", { project: "Contents", no: "—" }, "contents");
    const row = (o) => `<li class="${o.ch ? "ch" : "fm"}"><a href="#${o.anchor}">` +
      (o.ch ? `<span class="no">${o.ch}</span>` : "") +
      `<span class="t">${esc(o.title)}</span><span class="dots"></span><span class="pg" data-for="${o.anchor}"></span></a></li>`;
    p.body.innerHTML = `<h2 class="secttl">Contents</h2><ol class="toclist">${order.map(row).join("")}</ol>`;
    return shrink(p);
  }

  function platePage() {
    const p = sheet("text", { project: "The chapters at a glance", no: "—" }, "map");
    p.body.innerHTML =
      `<h2 class="secttl">The map</h2><figure class="plate"><img src="img/plate-map-light.svg" width="884" height="526" alt="">` +
      `<figcaption><b>Plate II</b> All nineteen chapters, and which radio each one uses.</figcaption></figure>` +
      `<p class="hand note">Start anywhere. Each chapter is one sketch, and the flasher puts it on the ` +
      `board from this browser in about a minute.</p>`;
    return shrink(p);
  }

  function foreword() {
    const p = sheet("text", { project: "Foreword", no: "—" }, "foreword");
    p.body.innerHTML = `<h2 class="secttl">Foreword</h2>${marked.parse(B.front.foreword)}` +
      `<figure class="plate"><img src="img/plate-one-board-light.svg" width="900" height="430" alt="">` +
      `<figcaption><b>Plate I</b> The whole bill of materials.</figcaption></figure>`;
    return shrink(p);
  }

  function howto() {
    const p = sheet("text", { project: "How to use this notebook", no: "—" }, "howto");
    p.body.innerHTML = `<h2 class="secttl">How to use this notebook</h2><ul class="check big">` +
      B.front.howto.map((h) => `<li>${md(h)}</li>`).join("") + `</ul>` +
      `<div class="legend"><span class="stamp hardware">Tested on hardware</span>` +
      `<span class="stamp laptop">Tested on a laptop</span></div>`;
    return shrink(p);
  }

  function colophon() {
    const p = sheet("text", { project: "Colophon", no: "—" }, "colophon");
    p.body.innerHTML = `<h2 class="secttl">Colophon</h2><table class="colo"><tbody>` +
      B.front.colophon.map(([k, v]) => `<tr><th>${esc(k)}</th><td>${md(v)}</td></tr>`).join("") +
      `</tbody></table><p class="hand note">Recorded on one board, witnessed by nineteen sketches.</p>`;
    return shrink(p);
  }

  function notes() {
    const p = sheet("text notes", { project: "Notes", no: "—" });
    p.body.innerHTML = `<div class="hand faint">notes</div>`;
    return p;
  }

  function backCover() {
    const p = sheet("cover back hard", null, "back");
    p.body.innerHTML =
      `<div class="label blurb"><p>Every ESP32 guide starts with a shopping list. This one never does.</p>` +
      `<p>Nineteen projects for a single ESP32 DevKit V1 with <b>nothing attached to it</b>: a chat room ` +
      `in thin air, a laptop remote, party games for a room full of phones, an ad blocker, a game ` +
      `controller you draw yourself. Every one flashes from a browser tab.</p>` +
      `<p class="url">geekksv.github.io/devkit-diary</p></div>` +
      `<div class="emboss">devkit-diary</div>`;
    return p;
  }

  // ---- the whole book ------------------------------------------------------------------------

  function assemble() {
    const order = [
      { title: "Foreword", anchor: "foreword" }, { title: "How to use this notebook", anchor: "howto" },
      ...B.chapters.map((c) => ({ title: c.title, anchor: "ch-" + c.n, ch: c.n })),
      { title: "Colophon", anchor: "colophon" },
    ];
    const P = [cover(), endpaper(true), titlePage(), contents(order), platePage(), foreword(), howto()];
    for (const c of B.chapters) {
      if (P.length % 2 === 0) P.push(notes());   // the opener on the left, its synopsis facing it
      P.push(opener(c), synopsis(c));
    }
    P.push(colophon());
    if (P.length % 2) P.push(notes());           // the back cover closes the book on the left
    P.push(endpaper(false), backCover());

    const at = {};
    P.forEach((p, i) => {
      const f = p.querySelector(".folio");
      if (f) f.textContent = i;
      if (p.dataset.anchor && !(p.dataset.anchor in at)) at[p.dataset.anchor] = i;
    });
    P.forEach((p) => p.querySelectorAll(".pg[data-for]").forEach((s) => { s.textContent = at[s.dataset.for] ?? ""; }));
    return { pages: P, at, order };
  }

  // ---- binding -------------------------------------------------------------------------------

  let flip = null, built = null, geo = null;

  function sides(pages, portrait) {
    pages.forEach((p, i) => {
      p.classList.remove("left", "right");
      p.classList.add(portrait || i === 0 ? "right" : i % 2 ? "left" : "right");
      p.dataset.density = p.classList.contains("hard") ? "hard" : "soft";
    });
  }

  function setSize(g) {
    const r = document.documentElement.style;
    r.setProperty("--pw", g.css[0]);
    r.setProperty("--ph", g.css[1]);
    r.setProperty("--fs", PRINT ? "calc(148mm / 36)" : (g.w / 36).toFixed(2) + "px");
  }

  async function fonts() {
    try {
      await Promise.all(["700 20px Caveat", "500 20px Caveat", "400 16px 'Courier Prime'",
        "700 16px 'Courier Prime'", "italic 400 16px 'Courier Prime'"].map((f) => document.fonts.load(f)));
    } catch (e) { /* offline: the fallback fonts cut the pages instead */ }
    await document.fonts.ready;
  }

  function build(startAnchor) {
    geo = geometry();
    setSize(geo);
    built = assemble();
    const { pages } = built;
    sides(pages, geo.portrait);
    const stage = $("stage");
    if (PRINT) {
      pages.forEach((p) => stage.appendChild(p));
      document.body.dataset.ready = String(pages.length);
      return;
    }
    if (flip) { try { flip.destroy(); } catch (e) { /* already gone */ } }
    stage.innerHTML = "";
    const book = el("div");
    book.id = "book";
    book.style.width = (geo.portrait ? geo.w : geo.w * 2) + "px";
    book.style.height = geo.h + "px";
    stage.appendChild(book);
    pages.forEach((p) => book.appendChild(p));
    const start = target(startAnchor) ?? 0;
    flip = new St.PageFlip(book, {
      width: geo.w, height: geo.h, size: "fixed", showCover: true, usePortrait: geo.portrait,
      maxShadowOpacity: 0.45, flippingTime: 750, mobileScrollSupport: false, startPage: start,
      autoSize: false, clickEventForward: true, useMouseEvents: true, showPageCorners: true,
    });
    flip.loadFromHTML(pages);
    flip.on("flip", (e) => where(e.data));
    flip.on("changeState", (e) => { if (e.data === "flipping") swish(); });
    where(start);
    fillJump();
  }

  function target(hash) {
    if (!hash || !built) return null;
    const h = hash.replace(/^#/, "");
    const m = /^p-(\d+)$/.exec(h);
    if (m) return Math.min(+m[1], built.pages.length - 1);
    return built.at[h] ?? null;
  }

  function go(hash) {
    const i = target(hash);
    if (i == null) return;
    if (PRINT || !flip) return;
    const cur = flip.getCurrentPageIndex();
    if (Math.abs(i - cur) <= 2) flip.flip(i); else { swish(); flip.turnToPage(i); where(i); }
  }

  function chapterAt(i) {
    let name = "";
    for (const o of built.order) if (built.at[o.anchor] <= i) name = o.ch ? `${o.ch} · ${o.title}` : o.title;
    return i < (built.at.foreword ?? 5) ? "" : name;
  }

  function where(i) {
    const n = built.pages.length;
    $("where").textContent = `page ${i} of ${n - 1}` + (chapterAt(i) ? ` · ${chapterAt(i)}` : "");
    history.replaceState(null, "", "#p-" + i);
    const sel = $("jump");
    let best = "";
    for (const o of sel.options) if (o.value && built.at[o.value] <= i) best = o.value;
    sel.value = best;
  }

  function fillJump() {
    const sel = $("jump");
    sel.innerHTML = `<option value="">Go to…</option>` + built.order.map((o) =>
      `<option value="${o.anchor}">${o.ch ? o.ch + " · " : ""}${esc(o.title)}</option>`).join("");
  }

  // ---- sound ---------------------------------------------------------------------------------

  let audio = null, sound = false;
  try { sound = localStorage.getItem("dkd-sound") === "1"; } catch (e) { /* private mode */ }

  function swish() {
    if (!sound) return;
    audio = audio || new (window.AudioContext || window.webkitAudioContext)();
    const t = audio.currentTime, len = 0.42, sr = audio.sampleRate;
    const buf = audio.createBuffer(1, Math.floor(sr * len), sr);
    const d = buf.getChannelData(0);
    for (let i = 0; i < d.length; i++) {
      const x = i / d.length;
      d[i] = (Math.random() * 2 - 1) * (x < 0.1 ? x / 0.1 : Math.pow(1 - (x - 0.1) / 0.9, 2.2));
    }
    const src = audio.createBufferSource();
    src.buffer = buf;
    const bp = audio.createBiquadFilter();
    bp.type = "bandpass";
    bp.Q.value = 0.7;
    bp.frequency.setValueAtTime(700, t);
    bp.frequency.exponentialRampToValueAtTime(3200, t + 0.28);
    const g = audio.createGain();
    g.gain.value = 0.32;
    src.connect(bp).connect(g).connect(audio.destination);
    src.start(t);
  }

  function showSound() {
    $("sound").textContent = sound ? "🔊" : "🔇";
    $("sound").setAttribute("aria-pressed", String(sound));
  }

  // ---- start ---------------------------------------------------------------------------------

  async function start() {
    await fonts();
    build(location.hash);
    $("loading")?.remove();
    if (PRINT) return;
    $("prev").onclick = () => flip.flipPrev();
    $("next").onclick = () => flip.flipNext();
    $("toc").onclick = () => go("#contents");
    $("jump").onchange = (e) => e.target.value && go("#" + e.target.value);
    $("flasher").href = B.flasher;
    showSound();
    $("sound").onclick = () => {
      sound = !sound;
      try { localStorage.setItem("dkd-sound", sound ? "1" : "0"); } catch (e) { /* ignore */ }
      showSound();
      swish();
    };
    document.addEventListener("keydown", (e) => {
      if (e.target.closest("select, input")) return;
      if (e.key === "ArrowRight" || e.key === "PageDown") flip.flipNext();
      if (e.key === "ArrowLeft" || e.key === "PageUp") flip.flipPrev();
      if (e.key === "Home") go("#p-0");
    });
    document.addEventListener("click", (e) => {
      const a = e.target.closest("a[href^='#']");
      if (!a) return;
      e.preventDefault();
      go(a.getAttribute("href"));
    }, true);
    let t = null;
    addEventListener("resize", () => {
      clearTimeout(t);
      t = setTimeout(() => {
        const g = geometry();
        if (g.portrait === geo.portrait && Math.abs(g.w - geo.w) / geo.w < 0.06) return;
        const i = flip.getCurrentPageIndex();
        let anchor = "#p-0";
        for (const [k, v] of Object.entries(built.at)) if (v <= i && v > (target(anchor) ?? -1)) anchor = "#" + k;
        build(anchor);
      }, 350);
    });
  }

  start();
})();
