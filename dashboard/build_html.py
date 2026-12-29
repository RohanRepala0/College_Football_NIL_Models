"""Build a standalone HTML copy of the dashboard: the same page, its data embedded, and a small stand-in
for the dashboard host's `dash` API, styled in Board UI's look. Run after `nil dashboard-data`:

    python dashboard/build_html.py OUT.html                 # all sports
    python dashboard/build_html.py OUT.html football.html   # the football page
    python dashboard/build_html.py OUT.html football_review.html   # the football model review
    python dashboard/build_html.py --site DIR                # the GitHub Pages site: every page, linked
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data" / "dashboard"
# Named players (`nil portal` and `nil player-values` write them here; git ignores it). Only a claude.ai artifact,
# private to its owner, may carry them. The site never does, and markup marked private for a set is dropped with it.
PRIVATE_DATA = HERE.parent / "data" / "private"
PRIVATE_SETS = {"portal", "player_values", "player_deals", "player_check"}
# Markup two pages share is written once, in index.html, between block marks; the other page names it with a use mark.
BLOCKS = re.compile(r"[ \t]*<!-- block:([\w-]+) -->\n(.*?)[ \t]*<!-- /block -->\n", re.S)
USES = re.compile(r"[ \t]*<!-- use:([\w-]+) -->\n")
PRIVATE_MARKS = re.compile(r"[ \t]*<!-- private:(\w+) -->\n?(.*?)<!-- /private -->\n?", re.S)
DATASETS = ["cohorts", "curves", "releases", "validation", "rosters", "roster_groups", "totals", "season_games", "nil_flow",
            "football_validation", "portal", "portal_groups", "portal_programs", "portal_carry",
            "retention_programs", "retention_groups", "retention_summary", "ladder_steps", "ladder_programs", "ladder_summary",
            "risk_programs", "risk_summary", "forecast_programs", "forecast_tests", "forecast_summary",
            "moves_programs", "moves_groups", "moves_summary", "player_values", "player_deals", "player_check"]
DEFAULT_PARAMS = {"cohort": "A4", "cut": "A4", "gender": "men", "nil": 40000, "position": "Linebacker",
                  "report": "revenue_share", "rs": 150000, "sport": "Football"}

HEAD = """<title>{title}</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&display=swap">
<script src="https://cdnjs.cloudflare.com/ajax/libs/d3/7.9.0/d3.min.js" onerror="document.documentElement.classList.add('pb-offline')"></script>
<style>
/* Board UI: white ground, #f7f7f7 flat cards with white inner panels, neutral text, blue accent,
   its chart palette, Inter. Dark: #121212 ground, near-black cards, lighter series. */
:root {
  --color-bg: #ffffff; --color-fg: #0a0a0a; --color-fg-muted: #6b6b6b; --cds-text-secondary: #6b6b6b;
  --color-panel: #f7f7f7; --pb-inner: #ffffff; --color-border-line: #ebebeb;
  --cds-surface-popover: #ffffff; --cds-border: #ebebeb;
  --cds-chart-grid: #ebebeb; --cds-chart-axis: #d4d4d4; --cds-chart-reference: #a1a1a1; --cds-chart-muted: #8a8a8a;
  --cds-chart-categorical-1: #155dfc; --cds-chart-categorical-2: #f6339a; --cds-chart-categorical-3: #00bba7; --cds-chart-categorical-4: #ad46ff;
  --cds-chart-categorical-5: #f0b100; --cds-chart-categorical-6: #00a6f4; --cds-chart-categorical-7: #7ccf00; --cds-chart-categorical-8: #615fff;
  --pb-shadow-xs: 0 1px 2px 0 rgb(0 0 0 / 0.05);
  --cds-shadow-popover: 0 1px 1px 0 rgb(0 0 0 / 0.04), 0 4px 12px 0 rgb(0 0 0 / 0.08);
  --font-anthropic-sans: "Inter", ui-sans-serif, system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
  --font-anthropic-serif: "Inter", ui-sans-serif, system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
  --cds-font-size-caption: 12px; --cds-font-size-body: 14px; --cds-font-size-heading: 16px; --cds-font-size-title: 24px;
  --cds-gap-md: 16px; --cds-gap-lg: 24px; --cds-radius: 12px; --cds-dur-slow: 300ms;
}
@media (prefers-color-scheme: dark) {
  :root:not([data-theme="light"]) {
    --color-bg: #121212; --color-fg: #fafafa; --color-fg-muted: #a1a1a1; --cds-text-secondary: #a1a1a1;
    --color-panel: #1a1a1a; --pb-inner: #242424; --color-border-line: #2e2e2e;
    --cds-surface-popover: #262626; --cds-border: #404040;
    --cds-chart-grid: #2a2a2a; --cds-chart-axis: #404040; --cds-chart-reference: #737373; --cds-chart-muted: #7a7a7a;
    --cds-chart-categorical-1: #3392ff; --cds-chart-categorical-2: #fb64b6; --cds-chart-categorical-3: #00d5be; --cds-chart-categorical-4: #c27aff;
    --cds-chart-categorical-5: #fdc700; --cds-chart-categorical-6: #00bcff; --cds-chart-categorical-7: #9ae600; --cds-chart-categorical-8: #7c86ff;
    --pb-shadow-xs: 0 1px 2px 0 rgb(0 0 0 / 0.3); --cds-shadow-popover: 0 4px 16px 0 rgb(0 0 0 / 0.5);
    color-scheme: dark;
  }
}
:root[data-theme="dark"] {
  --color-bg: #121212; --color-fg: #fafafa; --color-fg-muted: #a1a1a1; --cds-text-secondary: #a1a1a1;
  --color-panel: #1a1a1a; --pb-inner: #242424; --color-border-line: #2e2e2e;
  --cds-surface-popover: #262626; --cds-border: #404040;
  --cds-chart-grid: #2a2a2a; --cds-chart-axis: #404040; --cds-chart-reference: #737373; --cds-chart-muted: #7a7a7a;
  --cds-chart-categorical-1: #3392ff; --cds-chart-categorical-2: #fb64b6; --cds-chart-categorical-3: #00d5be; --cds-chart-categorical-4: #c27aff;
  --cds-chart-categorical-5: #fdc700; --cds-chart-categorical-6: #00bcff; --cds-chart-categorical-7: #9ae600; --cds-chart-categorical-8: #7c86ff;
  --pb-shadow-xs: 0 1px 2px 0 rgb(0 0 0 / 0.3); --cds-shadow-popover: 0 4px 16px 0 rgb(0 0 0 / 0.5);
  color-scheme: dark;
}
body {
  background: var(--color-bg); color: var(--color-fg); font-family: var(--font-anthropic-sans);
  padding-left: max(16px, env(safe-area-inset-left, 0px)); padding-right: max(16px, env(safe-area-inset-right, 0px));
  padding-block: 28px 48px; -webkit-text-size-adjust: 100%;
}
.pb-wrap { max-width: 1200px; margin-inline: auto; }
.pb {
  --pb-accent: var(--cds-chart-categorical-1);
  --pb-row-on: color-mix(in srgb, var(--color-fg) 3%, var(--pb-inner));
  --pb-line-hover: color-mix(in srgb, var(--color-fg) 22%, var(--pb-inner));
  display: grid; gap: var(--cds-gap-lg); font-family: var(--font-anthropic-sans); font-size: var(--cds-font-size-body); color: var(--color-fg);
}
.pb-fail { display: none; }
.pb-offline .pb-fail { display: block; margin: 0 0 24px; padding: 12px 16px; border-radius: 12px; background: var(--color-panel); }
.pb-source { overflow-wrap: anywhere; color: var(--color-fg-muted); font-size: var(--cds-font-size-caption); border-top: 1px solid var(--color-border-line); padding-top: 12px; }
"""

SHIM = """
(function () {
  const RAW = JSON.parse(document.getElementById('pb-data').textContent);
  const DEFAULTS = JSON.parse(document.getElementById('pb-params').textContent);
  let params = { ...DEFAULTS };
  const sets = {};
  for (const [id, rows] of Object.entries(RAW)) {
    sets[id] = { status: 'ok', data: rows, columns: Array.isArray(rows) ? Object.keys(rows[0] || {}) : [], refreshing: false, message: '', meta: [] };
  }
  const calcs = [], draws = new Map(), watchers = [];
  const runCalcs = () => {
    for (const c of calcs) {
      if (c.inputs.some((i) => !sets[i] || sets[i].status !== 'ok')) {      // an input this page doesn't carry
        sets[c.id] = { status: 'missing', data: [], columns: [], refreshing: false, message: '', meta: [] };
        continue;
      }
      try { sets[c.id] = { status: 'ok', data: c.fn(...c.inputs.map((i) => sets[i].data)), columns: [], refreshing: false, message: '', meta: [] }; }
      catch (e) { console.error('calc ' + c.id, e); sets[c.id] = { status: 'error', data: [], columns: [], refreshing: false, message: String(e), meta: [] }; }
    }
  };
  const shown = (el) => !el.closest('[hidden]');
  const render = () => {
    for (const fn of watchers) { try { fn(); } catch (e) { console.error(e); } }
    for (const [name, fn] of draws) {
      document.querySelectorAll('[data-draw="' + name + '"]').forEach((el) => {
        if (!shown(el)) return;
        try { fn(el); } catch (e) { console.error('draw ' + name, e); }
      });
    }
  };
  let queued = false;
  const schedule = () => { if (queued) return; queued = true; requestAnimationFrame(() => { queued = false; render(); }); };
  window.dash = {
    data: (id) => sets[id] || { status: 'missing', data: [], columns: [], refreshing: false, message: '', meta: [] },
    draw: (name, fn) => {
      if (fn === undefined) { schedule(); return; }
      if (typeof fn !== 'function') {
        const made = new WeakMap();
        const spec = fn;
        fn = (el) => { if (!made.has(el)) { el.replaceChildren(); made.set(el, spec.mount ? spec.mount(el) : undefined); } if (spec.update) spec.update(el, made.get(el)); };
      }
      draws.set(name, fn); schedule();
    },
    onData: (fn) => { watchers.push(fn); try { fn(); } catch (e) { console.error(e); } schedule(); },
    calc: (id, spec) => { calcs.push({ id, inputs: spec.inputs, fn: spec.fn }); runCalcs(); schedule(); },
    loader: () => {},
    params: () => ({ ...params }),
    param: (k) => params[k],
    setParams: (p) => { for (const [k, v] of Object.entries(p || {})) { if (v === null || v === undefined) delete params[k]; else params[k] = v; } schedule(); },
    resetParams: () => { params = { ...DEFAULTS }; schedule(); },
    colors: [1, 2, 3, 4, 5, 6, 7, 8].map((i) => 'var(--cds-chart-categorical-' + i + ')'),
    setLink: (name) => { try { history.replaceState(null, '', '#' + name); } catch (e) { /* the frame may refuse it */ } },
    refresh: () => {},
  };
  const root = document.querySelector('.pb');
  let lastW = 0;
  if (root && window.ResizeObserver) new ResizeObserver(() => { const w = root.clientWidth; if (Math.abs(w - lastW) > 1) { lastW = w; schedule(); } }).observe(root);
  const pages = new MutationObserver(schedule);
  document.querySelectorAll('.pb-page').forEach((s) => pages.observe(s, { attributes: true, attributeFilter: ['hidden'] }));
  // on claude.ai, a new version reloads open pages: hand the reader's choices over to it
  const hot = window.claude && window.claude.hot;
  if (hot && hot.snapshot) hot.snapshot(() => ({ ...params }));
  if (hot && hot.ready) hot.ready((kept) => { if (kept) window.dash.setParams(kept); });
})();
"""


PAGES = {"index.html": "College Athlete Pay Benchmarks", "football.html": "Football Roster Market",
         "football_review.html": "Football Model Review", "home.html": "College Football NIL Models"}
# The GitHub Pages site: each page's file name, and the claude.ai links between pages rewritten to them.
SITE = {"home.html": "index.html", "football.html": "football-roster-market.html",
        "football_review.html": "football-model-review.html", "index.html": "college-athlete-pay-benchmarks.html"}
ARTIFACT_LINKS = {"https://claude.ai/artifact/9v4QgdKc6xqCNpqV6FuWuB": "football-roster-market.html",
                  "https://claude.ai/artifact/Qw7RPvegvpVaXS3P9shGEq": "football-model-review.html",
                  "https://claude.ai/artifact/HddyzuWahnocHREU1FsbXD": "college-athlete-pay-benchmarks.html"}
SITE_HEAD = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="description" content="Public-data analytics on college football pay and roster value.">
"""
# A claude.ai artifact is a full document too, with a description the artifact search reads.
ARTIFACT_HEAD = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
"""
SEARCH = {
    "index.html": "College athlete pay benchmarks for every sport, from published percentiles. Check an offer against the "
                  "market, compare positions and conferences, and browse every published group. Charts, filters and a table.",
    "football.html": "College football roster market: pay by position, what each roster costs against what it returns on the "
                     "field, a one-program view, a transfer portal player list with filters, what each program would pay to keep its returning players, an offer check and results against "
                     "projections. A dashboard with tabs, charts and sortable tables.",
    "football_review.html": "Model review for the football roster market: which figures are ready to use, which need caution, "
                            "the stress tests behind each verdict, and how the data refreshes.",
    "home.html": "Home page linking the college football pay and roster value pages."}
# Data each page leaves out (the review page carries only what it shows).
PORTAL = {"portal", "portal_groups", "portal_programs", "portal_carry", "retention_programs", "retention_groups", "retention_summary",
          "ladder_steps", "ladder_programs", "ladder_summary", "risk_programs", "risk_summary", "player_values", "player_deals", "player_check",
          "forecast_programs", "forecast_tests", "forecast_summary", "moves_programs", "moves_groups", "moves_summary"}
PAGE_SKIP = {"index.html": {"season_games", "football_validation", "roster_groups"} | PORTAL,
             "football.html": {"football_validation", "nil_flow"},
             "football_review.html": {"cohorts", "curves", "releases", "validation", "rosters", "roster_groups", "season_games",
                                      "nil_flow"} | PORTAL,
             "home.html": set()}            # replaced by every dataset in build()


def _parts(page: str) -> tuple[str, str, str]:
    """(css, markup, script) of one page source."""
    css = page[page.index("<style>") + len("<style>"):page.index("</style>")]
    markup = page[page.index("</style>") + len("</style>"):page.index("<script>")].strip()
    script = page[page.index("<script>") + len("<script>"):page.rindex("</script>")]
    return css, markup, script


def source(page: str) -> tuple[str, str, str]:
    """(css, markup, script) of a page, with the shared markup it names put in place."""
    css, markup, script = _parts((HERE / page).read_text())
    blocks = {k: v for k, v in BLOCKS.findall((HERE / "index.html").read_text())}
    markup = BLOCKS.sub(lambda m: m[2], USES.sub(lambda m: blocks[m[1]], markup))
    return css, markup, script


def build(out: Path, page: str = "index.html", site: bool = False) -> None:
    """index.html is the all-sports page. Any other page uses index.html's styles and script (its shared
    helpers and drawings) and adds its own. `site` writes a full HTML document for GitHub Pages, with the links
    between pages made relative; otherwise the page is a full document for a claude.ai artifact, linking to the others there."""
    base_css, base_markup, base_script = source("index.html")
    base_css = base_css[base_css.index(".pb-head {"):]       # component rules; tokens come from HEAD
    if page == "index.html":
        css, markup, scripts = base_css, base_markup, [SHIM, base_script]
    else:
        own_css, markup, own_script = source(page)
        css, scripts = base_css + own_css, [SHIM, base_script, own_script] if own_script.strip() else []      # the home page draws nothing
    skip = set(DATASETS) if page == "home.html" else PAGE_SKIP.get(page, set())
    if site:
        skip = skip | PRIVATE_SETS
    data = {k: json.loads(p.read_text()) for k in DATASETS
            if k not in skip and (p := (PRIVATE_DATA if k in PRIVATE_SETS else DATA) / f"{k}.json").exists()}
    markup = PRIVATE_MARKS.sub(lambda m: m[2] if m[1] in data else "", markup)
    data = {k: (v if isinstance(v, list) else v.get("rows", v)) for k, v in data.items()}
    as_json = lambda o: json.dumps(o, separators=(",", ":")).replace("</", "<\\/")
    foot = ('<p class="pb-source">Data: College Sports Commission, NIL Go Transparency Report and School Revenue-Share '
            'Compensation Report; CollegeFootballData.com for rosters, production, scores, SP+, ESPN FPI, SRS and Elo. '
            'Code and files: <a class="pb-link" href="https://github.com/RohanRepala0/College_Football_NIL_Models">github.com/RohanRepala0/College_Football_NIL_Models</a>.</p>')
    markup = markup[:markup.rindex("</div>")] + foot + "\n</div>"
    if site:
        for url, name in ARTIFACT_LINKS.items():
            markup = markup.replace(f'href="{url}" target="_blank" rel="noopener"', f'href="{name}"').replace(url, name)
        markup = markup.replace("</header>", '<p class="pb-site-nav"><a class="pb-link" href="index.html">All pages</a></p>\n  </header>', 1) \
            if page != "home.html" else markup
    css += "\nbody { margin: 0; }\n[hidden] { display: none !important; }\n"
    offline = "" if not scripts else '<p class="pb-fail" role="alert">The numbers couldn\'t load. Check your connection, then refresh the page.</p>\n'
    body = ("<main class=\"pb-wrap\">\n" + offline + markup + "\n</main>\n"
            f'<script type="application/json" id="pb-data">{as_json(data)}</script>\n'
            f'<script type="application/json" id="pb-params">{as_json(DEFAULT_PARAMS)}</script>\n'
            + "".join(f"<script>{s}</script>\n" for s in scripts))
    head = HEAD.replace("{title}", PAGES[page]) + css + "</style>\n"
    if not scripts:
        head = re.sub(r"<script src=.*?</script>\n", "", head)
    if not site:
        head = head.replace("</title>", f'</title>\n<meta name="claude:search" content="{SEARCH[page]}">', 1)
    html = (SITE_HEAD if site else ARTIFACT_HEAD) + head + "</head>\n<body>\n" + body + "</body>\n</html>\n"
    out.write_text(html)
    print(f"wrote {out} ({len(html.encode()) / 1e3:.0f} KB)")


def build_site(out_dir: Path) -> None:
    """Every page as a full document in `out_dir`, with index.html the home page: the GitHub Pages site."""
    out_dir.mkdir(parents=True, exist_ok=True)
    for page, name in SITE.items():
        build(out_dir / name, page, site=True)
    (out_dir / ".nojekyll").write_text("")


if __name__ == "__main__":
    # python dashboard/build_html.py [OUT.html] [index.html|football.html|football_review.html]
    # python dashboard/build_html.py --site DIR
    if len(sys.argv) > 2 and sys.argv[1] == "--site":
        build_site(Path(sys.argv[2]))
    else:
        page = sys.argv[2] if len(sys.argv) > 2 else "index.html"
        build(Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / page.replace(".html", "_standalone.html"), page)
