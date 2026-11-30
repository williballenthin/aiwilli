---
name: willi-html-theme
description: Willi's HTML theme. A black-and-white, orthogonal, hairline-bordered style for standalone HTML pages such as reports, viewers, or dashboards. Use when the user asks for "Willi's theme", "Willi's HTML theme", or when building any HTML page or HTML-emitting tool for Willi.
---

# Willi's HTML theme

Use this theme for every HTML page you produce under this skill. The page must look like it belongs to the same family as the others: monochrome and square, with dense data on a quiet page. Copy the CSS below verbatim, then add page-specific rules that use only its tokens.

## Rules

The palette is black text on white with four greys for hierarchy (`--c-black`, `--c-dark`, `--c-mid`, `--c-light`). Color appears only to show state: green for pass/success, red for fail/error, amber for warning/timeout/pending. Never use color for decoration, branding, or to tell categories apart.

All geometry is orthogonal. There is no `border-radius`, no `box-shadow`, no gradient, no transition, and no animation. Edges are 1px `--c-border` hairlines. To give an element emphasis, fill it solid black with white text (nav badge, panel label), or give it a 3px left rule (callout) or a 2px left rule (active TOC entry). Hover only darkens text or borders.

Body text is Inter or the system sans at 16px/24px. Anything that is data uses `--font-mono`: IDs, hashes, numbers, timestamps, durations, costs, file paths, and metadata lines. Small labels (sidebar headings, field keys, callout titles) are `.72rem` to `.75rem`, uppercase, `letter-spacing: .05em`, in `--c-light` or `--c-mid`. The `h1` is light (weight 400, 1.6rem). Each `h2` is semibold, sits under a full-width hairline, and has 48px of space above it.

The layout is a sticky 56px nav bar, an optional 280px left sidebar for navigation between items, a centered content column (max 900px), and an optional 240px right TOC with scroll-spy that shows at 1200px and wider. Below 768px the sidebar stacks above the content.

Output is one self-contained `.html` file. Put CSS in a `<style>` block and JS in a `<script>` block at the end of `<body>`. Do not load fonts, CDNs, frameworks, or icon sets. Use plain-text glyphs (`▸ ▾ · → ×`) where an icon would go. Keep JS small and vanilla, and make the page readable with JS turned off where possible.

Lowercase is the default voice for titles and all small UI text (`transcripts`, `filter runs...`, `tool output`).

When a Python tool emits the page, put the markup in a Jinja template next to the script, with `autoescape=select_autoescape(["html", "j2"])`, `trim_blocks=True`, and `lstrip_blocks=True`. Do the formatting (durations, counts, costs, markdown) in Python filters, and keep the template free of logic beyond loops and conditionals.

For charts, draw inline SVG with square marks and hairline axes. Use the grey ramp for series and the status colors only for state. If the `dataviz` skill is available, follow its method but keep this palette.

## CSS

```css
:root {
  --c-black: #111; --c-dark: #333; --c-mid: #555; --c-light: #888;
  --c-border: #e2e2e3; --c-bg: #fff; --c-bg-soft: #f9f9f9;
  --c-success: #2c7a3f; --c-danger: #b3261e; --c-warn: #8a6d00;
  --font-base: "Inter", ui-sans-serif, system-ui, sans-serif;
  --font-mono: ui-monospace, "Menlo", "Monaco", "Consolas", "Liberation Mono", "Courier New", monospace;
}
* { margin: 0; padding: 0; box-sizing: border-box; }
html { overscroll-behavior-y: none; }
body {
  font-family: var(--font-base); font-size: 16px; line-height: 24px; color: var(--c-black);
  background: var(--c-bg); text-rendering: optimizeLegibility; -webkit-font-smoothing: antialiased;
}
a { color: inherit; text-decoration: underline; }
a:hover { color: var(--c-dark); }
code { font-family: var(--font-mono); font-size: .85rem; background: var(--c-bg-soft); border: 1px solid var(--c-border); padding: 2px 6px; }
pre { font-family: var(--font-mono); font-size: .8rem; line-height: 1.6; white-space: pre-wrap; word-break: break-word; }
pre code { background: none; border: none; padding: 0; font-size: inherit; }
.mono { font-family: var(--font-mono); }

.nav {
  display: flex; align-items: center; justify-content: space-between; padding: 0 24px; height: 56px;
  border-bottom: 1px solid var(--c-border); background: var(--c-bg); position: sticky; top: 0; z-index: 100;
}
.nav-mark, .nav-cta { display: flex; align-items: center; gap: 12px; }
.nav-brand { font-size: .95rem; font-weight: 600; text-decoration: none; color: var(--c-black); }
.nav-badge, .nav-search-input, .nav-toggle, .button { padding: 3px 8px; font-size: .8rem; line-height: 20px; border: 1px solid transparent; }
.nav-badge { background: var(--c-black); color: var(--c-bg); font-weight: 500; text-decoration: none; }
.nav-search-input { width: 220px; border-color: var(--c-border); background: var(--c-bg); font-family: inherit; outline: none; }
.nav-search-input:focus { border-color: var(--c-dark); }
.nav-toggle, .button { border-color: var(--c-border); background: var(--c-bg); color: var(--c-mid); font-family: inherit; cursor: pointer; user-select: none; display: inline-flex; gap: 6px; align-items: center; text-decoration: none; }
.nav-toggle:hover, .button:hover { border-color: var(--c-dark); color: var(--c-black); }
.nav-toggle input { accent-color: var(--c-black); }
.button.primary { background: var(--c-black); border-color: var(--c-black); color: var(--c-bg); }

.layout { display: flex; align-items: flex-start; min-height: calc(100vh - 56px); }
.sidebar {
  width: 280px; flex-shrink: 0; border-right: 1px solid var(--c-border); padding: 28px 24px 28px 32px;
  position: sticky; top: 56px; height: calc(100vh - 56px); overflow-y: auto; overscroll-behavior: contain;
}
.sidebar-section { margin-bottom: 20px; }
.sidebar-heading { font-size: .75rem; text-transform: uppercase; letter-spacing: .05em; color: var(--c-light); display: block; margin-bottom: 6px; }
.sidebar ul { list-style: none; }
.sidebar li { margin: 2px 0; }
.sidebar a { display: block; font-size: .88rem; line-height: 1.35; color: var(--c-mid); text-decoration: none; padding: 4px 0; }
.sidebar a:hover, .sidebar a.current { color: var(--c-black); }
.sidebar a.current .item-label { font-weight: 500; }
.item-label { display: block; }
.item-sub { display: block; font-size: .72rem; color: var(--c-light); font-family: var(--font-mono); }

.status { font-family: var(--font-mono); font-size: .72rem; }
.status-pass { color: var(--c-success); }
.status-fail, .status-error { color: var(--c-danger); }
.status-warn, .status-timeout { color: var(--c-warn); }

.content { flex: 1; min-width: 0; padding: 32px 48px; line-height: 1.8; }
.page { max-width: 900px; margin: 0 auto; }
.view { display: none; }
.view.active { display: block; }
.page h1 { font-size: 1.6rem; font-weight: 400; margin-bottom: 8px; }
.page h2 {
  font-size: 1.25rem; font-weight: 600; margin: 48px 0 16px; border-top: 1px solid var(--c-border);
  padding-top: 24px; letter-spacing: -.02em; line-height: 32px;
}
.page h3 { font-size: 1rem; font-weight: 600; margin: 24px 0 8px; }
.page p { margin: 12px 0; }
.muted { color: var(--c-light); font-size: .75rem; font-family: var(--font-mono); }

.badges { display: flex; gap: 6px; flex-wrap: wrap; margin: 8px 0 20px; }
.badge { display: inline-block; font-size: .75rem; line-height: 20px; padding: 1px 8px; border: 1px solid var(--c-border); color: var(--c-mid); font-family: var(--font-mono); }
.badge.status-pass { border-color: var(--c-success); color: var(--c-success); }
.badge.status-fail, .badge.status-error { border-color: var(--c-danger); color: var(--c-danger); }
.badge.status-warn, .badge.status-timeout { border-color: var(--c-warn); color: var(--c-warn); }

table { width: 100%; border-collapse: collapse; margin: 16px 0; font-size: .85rem; line-height: 1.5; }
th, td { border: 1px solid var(--c-border); padding: 6px 12px; text-align: left; vertical-align: top; }
th { background: var(--c-bg-soft); font-weight: 400; color: var(--c-mid); }
table.kv th { width: 180px; }
td.mono { font-size: .8rem; word-break: break-all; }
td.num, th.num { text-align: right; font-family: var(--font-mono); font-variant-numeric: tabular-nums; }

.md > :first-child { margin-top: 0; }
.md > :last-child { margin-bottom: 0; }
.md p { margin: 8px 0; }
.md ul, .md ol { padding-left: 24px; margin: 8px 0; }
.md pre { background: var(--c-bg-soft); border: 1px solid var(--c-border); padding: 12px 16px; margin: 12px 0; overflow-x: auto; }
.md h1, .md h2, .md h3, .md h4 { font-size: 1rem; font-weight: 600; margin: 16px 0 4px; border: none; padding: 0; }
.md table { font-size: .82rem; }
.md blockquote { border-left: 3px solid var(--c-border); padding-left: 12px; color: var(--c-mid); }

.section { margin: 28px 0; scroll-margin-top: 72px; }
.section-head { display: flex; align-items: baseline; gap: 12px; margin-bottom: 8px; }
.section-label { font-size: .75rem; text-transform: uppercase; letter-spacing: .05em; color: var(--c-black); font-weight: 600; }
.section-meta { font-size: .75rem; color: var(--c-light); font-family: var(--font-mono); }
.section > .block { margin: 10px 0; }
.box { border: 1px solid var(--c-border); background: var(--c-bg-soft); padding: 16px; }
.divider { display: flex; align-items: center; gap: 12px; margin-bottom: 28px; font-size: .75rem; color: var(--c-light); font-family: var(--font-mono); }
.divider::before, .divider::after { content: ""; flex: 1; border-top: 1px solid var(--c-border); }
.strip { display: flex; align-items: center; justify-content: flex-end; min-height: 34px; margin: 10px 0; padding: 5px 12px; border: 1px solid var(--c-border); background: var(--c-bg); font-family: var(--font-mono); font-size: .75rem; color: var(--c-light); }
.panel + .strip, .box + .strip, .panel + .panel { margin-top: -11px; }

.callout { border: 1px solid var(--c-border); border-left: 3px solid var(--c-black); padding: 12px 16px; background: var(--c-bg-soft); font-size: .9rem; line-height: 1.65; }
.callout-title { font-weight: 600; font-size: .75rem; text-transform: uppercase; letter-spacing: .05em; margin-bottom: 4px; color: var(--c-mid); }
.callout.quiet { border-left-color: var(--c-light); color: var(--c-dark); }
.callout.warn { border-left-color: var(--c-warn); }
.callout.warn pre { color: var(--c-warn); }
.callout.danger { border-left-color: var(--c-danger); }
.callout.danger pre { color: var(--c-danger); }

.panel { border: 1px solid var(--c-border); overflow: hidden; }
.panel.error { border-color: var(--c-danger); }
.panel-head { display: flex; align-items: stretch; min-height: 34px; border-bottom: 1px solid var(--c-border); font-size: .82rem; }
.panel-head:last-child { border-bottom: none; }
.panel-label { background: var(--c-black); color: #fff; padding: 5px 14px; font-family: var(--font-mono); white-space: nowrap; }
.panel.error .panel-label { background: var(--c-danger); }
.panel-meta { margin-left: auto; padding: 5px 12px; color: var(--c-light); font-family: var(--font-mono); font-size: .75rem; white-space: nowrap; }
.panel-fields { display: flex; flex-wrap: wrap; gap: 8px 32px; padding: 10px 16px; border-bottom: 1px solid var(--c-border); }
.panel-fields:last-child { border-bottom: none; }
.panel-field.wide { flex-basis: 100%; }
.panel-field-key { font-size: .72rem; text-transform: uppercase; letter-spacing: .05em; color: var(--c-light); }
.panel-body-head { padding: 4px 16px; font-size: .72rem; text-transform: uppercase; letter-spacing: .05em; color: var(--c-light); background: var(--c-bg-soft); border-bottom: 1px solid var(--c-border); cursor: pointer; list-style: none; }
.panel-body-head::-webkit-details-marker { display: none; }
.panel-body-head::before { content: "▸ "; }
details[open] > .panel-body-head::before { content: "▾ "; }
details:not([open]) > .panel-body-head { border-bottom: none; }
.panel-body { padding: 10px 16px; max-height: 480px; overflow: auto; background: var(--c-bg-soft); }
.panel.error .panel-body { color: var(--c-danger); }
.panel-note { padding: 6px 16px; font-size: .8rem; color: var(--c-warn); background: var(--c-bg-soft); }

.toc {
  width: 240px; flex-shrink: 0; padding: 32px 24px 32px 0; margin-right: 24px;
  position: sticky; top: 56px; max-height: calc(100vh - 56px); overflow-y: auto;
}
.toc-view { display: none; }
.toc-view.active { display: block; }
.toc-heading { font-size: .75rem; text-transform: uppercase; letter-spacing: .05em; color: var(--c-light); display: block; margin-bottom: 10px; }
.toc ul { list-style: none; }
.toc a { display: flex; justify-content: space-between; gap: 8px; font-size: .8rem; line-height: 1.4; color: var(--c-mid); text-decoration: none; padding: 3px 0 3px 10px; border-left: 2px solid transparent; }
.toc a:hover { color: var(--c-black); }
.toc a.active { color: var(--c-black); border-left-color: var(--c-black); }
.toc a .toc-meta { color: var(--c-light); font-family: var(--font-mono); font-size: .7rem; }
.toc a.has-error .toc-label { color: var(--c-danger); }

@media (max-width: 1199px) { .toc { display: none; } }
@media (max-width: 768px) {
  .layout { flex-direction: column; align-items: stretch; }
  .sidebar { position: static; width: 100%; height: auto; max-height: 40vh; border-right: none; border-bottom: 1px solid var(--c-border); }
  .content { padding: 24px 20px; }
  .nav-search-input { width: 140px; }
}
```

## Components

The nav holds the brand (`.nav-brand`, a plain semibold link) and a solid black `.nav-badge` that names the page kind on the left. Controls go on the right: `.nav-toggle` checkboxes, `.button`, and the `.nav-search-input` filter.

The sidebar lists items, grouped under `.sidebar-heading` labels. Each link has an `.item-label` line and an `.item-sub` mono line that starts with a `.status` word. The current item is `.current`.

The header of a page is an `h1`, then a `.badges` row (status badge first, with counts like `pass 4/5`), then a `table.kv` of facts with mono values.

Sections (`.section`) are the repeated units of a long page, such as turns, events, or findings. Each starts with either a `.section-head` (uppercase `.section-label` plus a mono `.section-meta`) or a `.divider`, which is a centered mono caption between two hairlines. Give each section an `id` so the TOC can link to it.

A panel (`.panel`) is the main boxed unit for a structured record, such as a tool call, a request, or a function. Its head is a solid black `.panel-label` tab on the left with a mono `.panel-meta` on the right. Under the head are optional `.panel-fields` (key/value pairs, with `.wide` for long values) and a collapsible `<details>` body with a `.panel-body-head` summary like `output · 12 lines · 1,204 chars`. Adjacent panels and `.strip` rows share borders.

A callout (`.callout`) is an aside with a 3px left rule and an uppercase `.callout-title`. The default rule is black. Use `.quiet` (grey) for secondary text such as reasoning, `.warn` for notices, and `.danger` for errors.

Use `.box` for verbatim input such as prompts, and `.strip` for a right-aligned mono annotation row between blocks. Rendered markdown goes inside `.md`. Status is a lowercase mono word (`pass`, `fail`, `error`, `timeout`, `warn`) with the matching `status-*` class. It is never an icon or a colored dot.

## Skeleton

Remove the parts the page does not need. A single-document page drops the sidebar, the TOC, and the `.view` class. A multi-item viewer keeps all three and uses the script below.

```html
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>page · project</title>
<style>/* CSS from above, then page-specific rules */</style>
</head>
<body>
<nav class="nav">
  <div class="nav-mark">
    <a href="#" class="nav-brand">project</a>
    <span class="nav-badge">page kind</span>
  </div>
  <div class="nav-cta">
    <label class="nav-toggle"><input type="checkbox" id="toggle-details" checked> details</label>
    <input class="nav-search-input" id="search" type="text" placeholder="filter items...">
  </div>
</nav>
<div class="layout">
<aside class="sidebar">
  <div class="sidebar-section">
    <span class="sidebar-heading">group</span>
    <ul>
      <li data-search="alpha pass 1a2b3c4d">
        <a href="#item-1a2b3c4d" data-view="1a2b3c4d">
          <span class="item-label">alpha</span>
          <span class="item-sub"><span class="status status-pass">pass</span> v1 · 1a2b3c4d</span>
        </a>
      </li>
    </ul>
  </div>
</aside>

<main class="content">
<article class="page view" id="item-1a2b3c4d" data-view="1a2b3c4d">
  <h1>alpha</h1>
  <div class="badges">
    <span class="badge status-pass">pass 4/5</span>
    <span class="badge">model-name</span>
    <span class="badge">v1</span>
  </div>
  <table class="kv">
    <tr><th>id</th><td class="mono">1a2b3c4d</td></tr>
    <tr><th>duration</th><td class="mono">03:12</td></tr>
  </table>

  <h2>details</h2>
  <section class="section" id="1a2b3c4d-s1">
    <div class="section-head"><span class="section-label">input</span><span class="section-meta">+00:00</span></div>
    <pre class="block box">verbatim input text</pre>
  </section>
  <section class="section" id="1a2b3c4d-s2">
    <div class="divider">took 12s · 1.2k tokens</div>
    <div class="block callout quiet"><div class="callout-title">note</div><div class="md"><p>secondary text</p></div></div>
    <div class="block panel">
      <div class="panel-head"><span class="panel-label">record_name</span><span class="panel-meta">+00:12</span></div>
      <div class="panel-fields">
        <div class="panel-field"><div class="panel-field-key">key</div><pre>value</pre></div>
        <div class="panel-field wide"><div class="panel-field-key">long key</div><pre>a long or multi-line value</pre></div>
      </div>
      <details class="panel-details" open>
        <summary class="panel-body-head">output · 3 lines · 42 chars</summary>
        <pre class="panel-body">line one
line two
line three</pre>
      </details>
    </div>
    <div class="strip">in 340 new tokens · $0.0012</div>
  </section>
</article>
</main>

<aside class="toc">
  <div class="toc-view" data-view="1a2b3c4d">
    <span class="toc-heading">sections</span>
    <ul>
      <li><a href="#1a2b3c4d-s1"><span class="toc-label">1 · input</span><span class="toc-meta">+00:00</span></a></li>
      <li><a href="#1a2b3c4d-s2" class="has-error"><span class="toc-label">2 · record_name</span><span class="toc-meta">+00:12</span></a></li>
    </ul>
  </div>
</aside>
</div>
<script>/* script below */</script>
</body>
</html>
```

## Script

The script does hash routing between `.view` articles, TOC scroll-spy, sidebar filtering, and the details toggle. The first view opens by default. A link to a section `id` opens the view that holds it and scrolls to the section.

```js
(() => {
  const views = [...document.querySelectorAll("article.view")];
  const links = [...document.querySelectorAll(".sidebar a[data-view]")];
  const tocs = [...document.querySelectorAll(".toc-view")];
  let observer = null;

  function activate(viewId, anchor) {
    for (const el of views) el.classList.toggle("active", el.dataset.view === viewId);
    for (const el of links) el.classList.toggle("current", el.dataset.view === viewId);
    for (const el of tocs) el.classList.toggle("active", el.dataset.view === viewId);
    const article = views.find((el) => el.dataset.view === viewId);
    if (!article) return;
    document.title = article.querySelector("h1").textContent + " · " + viewId.slice(0, 8);
    watch(article, tocs.find((el) => el.dataset.view === viewId));
    if (anchor) anchor.scrollIntoView();
    else window.scrollTo(0, 0);
  }

  function watch(article, toc) {
    if (observer) observer.disconnect();
    if (!toc) return;
    const items = new Map([...toc.querySelectorAll("a")].map((a) => [a.getAttribute("href").slice(1), a]));
    observer = new IntersectionObserver((entries) => {
      for (const entry of entries) {
        if (!entry.isIntersecting) continue;
        for (const a of items.values()) a.classList.remove("active");
        const a = items.get(entry.target.id);
        if (a) {
          a.classList.add("active");
          a.scrollIntoView({ block: "nearest" });
        }
      }
    }, { rootMargin: "-60px 0px -70% 0px" });
    for (const section of article.querySelectorAll("section.section")) observer.observe(section);
  }

  function route() {
    const id = decodeURIComponent(location.hash.slice(1));
    const target = id && document.getElementById(id);
    if (target) {
      const article = target.closest("article.view");
      if (article) return activate(article.dataset.view, target === article ? null : target);
    }
    if (views.length) activate(views[0].dataset.view, null);
  }

  window.addEventListener("hashchange", route);
  route();

  document.getElementById("search")?.addEventListener("input", (event) => {
    const terms = event.target.value.toLowerCase().split(/\s+/).filter(Boolean);
    for (const li of document.querySelectorAll(".sidebar li[data-search]")) {
      const text = li.dataset.search.toLowerCase();
      li.hidden = !terms.every((term) => text.includes(term));
    }
    for (const section of document.querySelectorAll(".sidebar-section")) {
      section.hidden = !section.querySelector("li:not([hidden])");
    }
  });

  document.getElementById("toggle-details")?.addEventListener("change", (event) => {
    for (const details of document.querySelectorAll("details.panel-details")) details.open = event.target.checked;
  });
})();
```

To hide a class of blocks from a nav toggle (for example, reasoning callouts), add a body class rule such as `body.hide-quiet .callout.quiet { display: none; }` and toggle `hide-quiet` on `<body>` from a `.nav-toggle` checkbox.
