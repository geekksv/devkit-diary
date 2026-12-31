// devkit-diary, the notebook. Cuts the book into pages and binds them, either into a flipbook
// (index.html, using StPageFlip) or into one long run of pages for the PDF (print.html).
//
// Pages are cut in the browser, at the size they will be shown, by moving the chapter's blocks
// onto a page one at a time until one overflows. That block is then split — a paragraph by
// words, code by lines, a list by items, a table by rows — and the rest starts the next page.
// Figures are never split. A heading left at the bottom of a page moves on with what follows.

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

  // ---- cutting pages -------------------------------------------------------------------------

  const SPLIT = new Set(["P", "UL", "OL", "LI", "BLOCKQUOTE", "PRE", "CODE", "TABLE", "TBODY", "DIV",
    "SECTION", "EM", "STRONG", "A", "SPAN", "DL", "DD", "ASIDE", "B", "I", "DEL", "DETAILS"]);
  const measure = () => $("measure");
  const fits = (body) => body.scrollHeight <= body.clientHeight + 1;
  const meaningful = (n) => n.textContent.trim().length > 0 || !!n.querySelector?.("img");

  // The longest head of a text node that still fits; returns what is left (or the node itself).
  function splitText(target, node, body, pre) {
    const parts = pre ? node.data.split(/(?<=\n)/) : node.data.split(/(?<=\s)/);
    const t = document.createTextNode("");
    target.appendChild(t);
    let lo = 0, hi = parts.length;
    while (lo < hi) {
      const mid = (lo + hi + 1) >> 1;
      t.data = parts.slice(0, mid).join("");
      if (fits(body)) lo = mid; else hi = mid - 1;
    }
    if (!lo) { target.removeChild(t); return node; }
    t.data = parts.slice(0, lo).join("");
    const rest = parts.slice(lo).join("");
    return rest.trim() ? document.createTextNode(pre ? rest : rest.replace(/^\s+/, "")) : null;
  }

  // What a split element's remainder needs to read on: a table its header, a list its numbering.
  function carryOn(shell, rest) {
    rest.classList.add("cont");
    if (shell.tagName === "TABLE" && !rest.querySelector("thead")) {
      const th = shell.querySelector("thead");
      if (th) rest.insertBefore(th.cloneNode(true), rest.firstChild);
    }
    if (shell.tagName === "OL") {
      const done = [...shell.children].filter((c) => c.tagName === "LI").length;
      const splitItem = rest.firstElementChild?.classList.contains("cont") ? 1 : 0;
      rest.start = (shell.start || 1) + done - splitItem;
    }
  }

  // Move src's children into target while they fit. Returns null if all went in, else src,
  // now holding only what is left.
  function splitInto(target, src, body) {
    while (src.firstChild) {
      const c = src.firstChild;
      target.appendChild(c);
      if (fits(body)) continue;
      target.removeChild(c);
      if (c.nodeType === 3) {
        const rest = splitText(target, c, body, !!target.closest("pre"));
        if (rest) src.insertBefore(rest, src.firstChild);
        else if (rest === null) continue;
      } else if (c.nodeType === 1 && SPLIT.has(c.tagName) && !c.classList.contains("whole")) {
        const shell = c.cloneNode(false);
        target.appendChild(shell);
        const rest = splitInto(shell, c, body);
        if (!rest) continue;
        if (meaningful(shell)) carryOn(shell, c);
        else { while (shell.lastChild) c.insertBefore(shell.lastChild, c.firstChild); target.removeChild(shell); }
        src.insertBefore(c, src.firstChild);
      } else {
        src.insertBefore(c, src.firstChild);
      }
      return src;
    }
    return null;
  }

  // Flow blocks across as many pages as they need; make() supplies each fresh page.
  function flow(blocks, make, out) {
    let page = make();
    measure().appendChild(page);
    const q = blocks.slice();
    while (q.length) {
      const b = q.shift();
      const body = page.body;
      body.appendChild(b);
      if (fits(body)) continue;
      body.removeChild(b);
      const empty = !body.firstChild;
      if (b.nodeType === 1 && SPLIT.has(b.tagName) && !b.classList.contains("whole")) {
        const shell = b.cloneNode(false);
        body.appendChild(shell);
        const rest = splitInto(shell, b, body);
        if (!rest) continue;
        if (meaningful(shell)) carryOn(shell, b);
        else {
          while (shell.lastChild) b.insertBefore(shell.lastChild, b.firstChild);
          body.removeChild(shell);
          if (empty) { body.appendChild(b); continue; }
        }
        q.unshift(b);
      } else {
        if (empty) { body.appendChild(b); continue; }   // taller than any page: let it be
        q.unshift(b);
      }
      const old = page;
      measure().removeChild(old);
      out.push(old);
      page = make();
      measure().appendChild(page);
      const last = old.body.lastElementChild;
      if (last && /^H[1-6]$/.test(last.tagName) && old.body.children.length > 1) page.body.appendChild(last);
    }
    measure().removeChild(page);
    out.push(page);
  }

  // Fixed pages (openers, contents) shrink their type until they fit, rather than spill.
  function shrink(page) {
    measure().appendChild(page);
    let s = 1;
    while (!fits(page.body) && s > 0.6) { s -= 0.03; page.body.style.fontSize = s + "em"; }
    measure().removeChild(page);
    return page;
  }

  // ---- what goes on the pages ----------------------------------------------------------------

  function blocks(src) {
    const d = el("div", null, marked.parse(src));
    d.querySelectorAll("figure.taped").forEach((f, i) => f.style.setProperty("--r", (i % 2 ? 0.7 : -0.6) + "deg"));
    d.querySelectorAll("h2, h3, h4").forEach((h) => {
      if (/found|fixed|went wrong|not yet|still to|verified/i.test(h.textContent)) h.classList.add("redpen");
    });
    d.querySelectorAll("blockquote").forEach((q) => {
      q.classList.add("sticky");
      if (/^\s*What you learn/i.test(q.textContent)) q.classList.add("learn");
    });
    d.querySelectorAll("a[href^='http']").forEach((a) => { a.target = "_blank"; a.rel = "noopener"; });
    d.querySelectorAll("table").forEach((t) => {
      if (!t.querySelector("thead") && t.rows.length) {   // keep a header row with the table
        const th = el("thead"); th.appendChild(t.rows[0]); t.insertBefore(th, t.firstChild);
      }
    });
    return [...d.childNodes].filter((n) => n.nodeType === 1 || n.data.trim()).map((n) => {
      if (n.nodeType === 3) { const p = el("p"); p.textContent = n.data; return p; }
      return n;
    });
  }

  function opener(c) {
    const p = sheet("opener", null, "ch-" + c.n);
    p.dataset.ch = c.n;
    const radios = c.radios.map((r) => `<span class="radio r-${r}">${RADIO[r] || r}</span>`).join("");
    const needs = (c.needs || "").split(/(?<=\.)\s+/).filter(Boolean)
      .map((s) => `<li>${md(s.replace(/\.$/, ""))}</li>`).join("");
    p.body.innerHTML =
      `<div class="chhead"><div class="chno">${c.n}</div><div><div class="chlabel">chapter ${WORDS[c.n]}</div>` +
      `<h1 class="chtitle">${esc(c.title)}</h1></div></div>` +
      (c.svg ? `<figure class="taped photo" style="--r:${c.n % 2 ? 1.4 : -1.6}deg">${c.svg}` +
        `<figcaption>${esc(c.tagline)}</figcaption></figure>` : "") +
      `<div class="needs"><h4>you'll need</h4><ul class="check">${needs}</ul></div>` +
      (c.learn ? `<aside class="sticky learn"><b>what you'll learn</b> ${md(c.learn)}</aside>` : "") +
      `<div class="foot"><div class="radios">${radios}</div>` +
      `<div class="stamp ${c.stamp}">${STAMP[c.stamp] || ""}</div></div>`;
    frame(p);
    return shrink(p);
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

  function chapterPages(c, out) {
    out.push(opener(c));
    const head = { project: c.title, no: pad2(c.n), ch: c.n };
    const bs = [el("aside", "sticky status whole", `<b>where it stands</b> ${md(c.status)}`), ...blocks(c.md)];
    if (c.flash) {
      const r = el("a", "ribbon whole",
        `<span>⚡ flash this chapter onto your board</span><small>${esc(c.title)} — straight from the browser, ` +
        `no IDE, no wires</small>`);
      r.href = B.flasher + "?project=" + encodeURIComponent(c.flash);
      r.target = "_blank"; r.rel = "noopener";
      bs.push(r);
    }
    flow(bs, () => sheet("text", head), out);
  }

  function section(title, anchor, src, out, extra) {
    const head = { project: title, no: "—" };
    let first = true;
    const bs = [el("h2", "secttl", esc(title)), ...(src ? blocks(src) : []), ...(extra || [])];
    flow(bs, () => { const p = sheet("text", head, first ? anchor : null); first = false; return p; }, out);
  }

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
    return p;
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
      `<p>Nineteen projects for a single ESP32 DevKit V1 with <b>nothing attached to it</b> — a chat room ` +
      `in thin air, a laptop remote, party games for a room full of phones, an ad blocker, a game ` +
      `controller you draw yourself — and every one flashes from a browser tab.</p>` +
      `<p class="url">geekksv.github.io/devkit-diary</p></div>` +
      `<div class="emboss">devkit-diary</div>`;
    return p;
  }

  function glossaryBlocks() {
    const refs = (chs) => chs.map((n) => `<a href="#ch-${n}">${n}</a>`).join(", ");
    return B.glossary.map((g) => el("p", "gl",
      `<b>${esc(g.term)}</b> ${esc(g.def)}${g.chapters.length ? ` <span class="refs">ch. ${refs(g.chapters)}</span>` : ""}`));
  }

  function endpointBlocks() {
    const intro = el("p", null, "Every address a chapter's board answers, and the chapters that serve it. " +
      "<code>/</code> is the page itself.");
    return [intro, ...B.endpoints.map((e) => el("div", "ep",
      `<code>${esc(e.path)}</code> <span class="refs">${e.chapters.map((n) => `<a href="#ch-${n}">${n}</a>`).join(" ")}</span>`))];
  }

  // ---- the whole book ------------------------------------------------------------------------

  function assemble() {
    const P = [];
    const order = [
      ...B.front.filter((f) => f.title !== "Colophon").map((f) => ({ title: f.title, anchor: "s-" + slug(f.title) })),
      ...B.chapters.map((c) => ({ title: c.title, anchor: "ch-" + c.n, ch: c.n })),
      { title: "Glossary", anchor: "glossary" }, { title: "Endpoint index", anchor: "endpoints" },
      { title: "Colophon", anchor: "s-colophon" },
    ];
    P.push(cover(), endpaper(true), titlePage(), contents(order), platePage());
    for (const f of B.front) if (f.title !== "Colophon") section(f.title, "s-" + slug(f.title), f.md, P);
    for (const c of B.chapters) {
      if (P.length % 2 === 0) P.push(notes());    // an opener sits on a left page, its text on the right
      chapterPages(c, P);
    }
    section("Glossary", "glossary", "", P, glossaryBlocks());
    section("Endpoint index", "endpoints", "", P, endpointBlocks());
    const col = B.front.find((f) => f.title === "Colophon");
    if (col) section("Colophon", "s-colophon", col.md, P);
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

  const slug = (s) => s.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "");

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
    return i < (built.at["s-foreword"] ?? 5) ? "" : name;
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
