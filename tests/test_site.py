import importlib.util
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _builder():
    spec = importlib.util.spec_from_file_location("build_html", ROOT / "dashboard" / "build_html.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_site_is_full_documents_linked_relatively(tmp_path):
    b = _builder()
    b.build_site(tmp_path)
    names = set(b.SITE.values())
    assert names <= {p.name for p in tmp_path.iterdir()} and (tmp_path / ".nojekyll").exists()
    for name in names:
        html = (tmp_path / name).read_text()
        assert html.startswith("<!doctype html>") and "<title>" in html.split("</head>")[0]
        assert "[hidden] { display: none !important; }" in html                  # tabs stay hidden outside an artifact
        assert "claude.ai/artifact" not in html                                   # links point at the site's own pages
        for link in re.findall(r'href="([a-z-]+\.html)"', html):
            assert link in names, (name, link)


def test_artifact_pages_are_full_documents_linking_to_each_other(tmp_path):
    b = _builder()
    for page in b.PAGES:
        b.build(tmp_path / page, page)
        html = (tmp_path / page).read_text()
        head = html.split("</head>")[0]
        assert html.startswith("<!DOCTYPE html>") and 'name="claude:search"' in head and len(b.SEARCH[page]) < 600
        assert "NaN" not in html.split('id="pb-data">')[1].split("</script>")[0]      # one NaN stops the whole page


def test_named_players_reach_the_private_artifact_and_never_the_site(tmp_path):
    b = _builder()
    b.PRIVATE_DATA = tmp_path / "private"
    b.PRIVATE_DATA.mkdir()
    (b.PRIVATE_DATA / "portal.json").write_text(json.dumps([{"id": "x", "name": "Zebulon Testcase", "group": "Quarterback"}]))
    b.build_site(tmp_path / "site")
    for p in (tmp_path / "site").glob("*.html"):
        html = p.read_text()
        assert "Zebulon" not in html and 'data-draw="pt-rows"' not in html and "private" not in re.findall(r"<!-- /?(\w+)", html)
    assert "What each program is losing" in (tmp_path / "site" / b.SITE["football.html"]).read_text()
    b.build(tmp_path / "football.html", "football.html")
    html = (tmp_path / "football.html").read_text()
    assert "Zebulon Testcase" in html and 'data-draw="pt-rows"' in html and "private" not in re.findall(r"<!-- /?(\w+)", html)
    (b.PRIVATE_DATA / "portal.json").unlink()                                     # a fresh clone has no list to show
    b.build(tmp_path / "football.html", "football.html")
    assert 'data-draw="pt-rows"' not in (tmp_path / "football.html").read_text()


def test_player_values_and_deals_never_reach_the_site(tmp_path):
    b = _builder()
    b.PRIVATE_DATA = tmp_path / "private"
    b.PRIVATE_DATA.mkdir()
    for name in b.PRIVATE_SETS - {"portal"}:
        (b.PRIVATE_DATA / f"{name}.json").write_text(json.dumps([{"id": "x", "name": "Zebulon Testcase", "mid": 1, "group": "Quarterback"}]))
    b.build_site(tmp_path / "site")
    for p in (tmp_path / "site").glob("*.html"):
        html = p.read_text()
        assert "Zebulon" not in html and 'data-tab="players"' not in html and 'id="players"' not in html
        assert not [k for k in b.PRIVATE_SETS if k in json.loads(html.split('id="pb-data">')[1].split("</script>")[0])]
    b.build(tmp_path / "football.html", "football.html")
    html = (tmp_path / "football.html").read_text()
    assert "Zebulon Testcase" in html and 'data-tab="players"' in html
    assert 'data-draw="pt-rows"' not in html                                      # each block needs its own data
    for page in set(b.PAGES) - {"football.html"}:
        b.build(tmp_path / page, page)
        assert "Zebulon" not in (tmp_path / page).read_text()


def test_the_player_list_is_not_in_the_repository():
    tracked = subprocess.run(["git", "ls-files", "data"], cwd=ROOT, capture_output=True, text=True).stdout.split()
    assert not [f for f in tracked if f.startswith("data/private/")
                or f.rsplit("/", 1)[-1] in {"portal.json", "player_values.json", "player_deals.json", "player_check.json", "deals.csv"}]


DRAWN = re.compile(r"(?:dash\.draw|fill|pickFrom)\('([\w-]+)'")
IN_LOOPS = ({f"{k}-{part}" for k in ("rs", "nil") for part in ("window", "state", "result", "chart")}          # drawings named in a loop
            | {f"{k}-select" for k in ("sport", "gender", "position", "cohort")} | {f"{k}-{part}" for k in ("pt", "pv") for part in ("count", "more")}
            | {"fv-tail-rs", "fv-tail-nil"})


def test_every_page_draws_what_it_shows_and_nothing_else():
    """Every place a page fills has a drawing for it, and every drawing has a place on some page."""
    b = _builder()
    pages = {p: b.source(p) for p in b.PAGES}
    shared = set(DRAWN.findall(pages["index.html"][2])) | IN_LOOPS
    places = {p: set(re.findall(r'data-draw="([\w-]+)"', m)) for p, (_, m, _) in pages.items()}
    for page, (_, markup, script) in pages.items():
        own = set(DRAWN.findall(script))
        assert places[page] <= own | shared, (page, places[page] - own - shared)
        if page != "index.html":
            assert own <= places[page], (page, own - places[page])
        ids = re.findall(r' id="([\w-]+)"', markup)
        opens = {f"view-{v}" for v in re.findall(r'data-(?:tab|go)="([\w-]+)"', markup)} | set(re.findall(r'data-open="([\w-]+)"', markup))
        assert len(ids) == len(set(ids)) and opens <= set(ids), page
        tabs = set(re.findall(r'data-tab="([\w-]+)"', markup))
        assert not tabs & set(ids), f"{page}: a link to #{tabs & set(ids)} would scroll past the header"
        assert not re.search(r"<!-- (?:block|use):|<!-- /block", markup), page
    assert set(DRAWN.findall(pages["index.html"][2])) <= set().union(*places.values())


def test_no_page_carries_data_it_never_shows():
    """A new data file goes to every page unless the skip lists name it."""
    b = _builder()
    for page in b.PAGES:
        _, markup, script = b.source(page)
        named = set(re.findall(r'data-source="(\w+)"', markup)) | set(re.findall(r"(?:rowsOf|pick|fill|rows)\('(\w+)'", script + (b.source("index.html")[2] if page != "home.html" else "")))
        sent = set() if page == "home.html" else set(b.DATASETS) - b.PAGE_SKIP.get(page, set())
        assert sent - named == set(), page
        if page != "football.html":
            assert not {d for d in sent if d.startswith(("moves_", "forecast_"))}, page


def test_a_page_whose_chart_library_fails_says_so(tmp_path):
    b = _builder()
    b.build_site(tmp_path)
    for page, name in b.SITE.items():
        html = (tmp_path / name).read_text()
        assert ("d3.min.js" in html) == ("couldn't load" in html) == (page != "home.html"), name


def test_the_two_reports_never_share_a_money_table_on_the_review_page():
    markup = _builder().source("football_review.html")[1]
    for table in re.findall(r"<article.*?</article>", markup, flags=re.S):
        assert not ("fv-tail-rs" in table and "fv-tail-nil" in table)


def test_the_football_page_keeps_its_caveats():
    page = _builder().source("football.html")[1]
    shown = re.sub(r"<details.*?</details>|<div class=\"pb-note\">.*?</div>", "", page, flags=re.S)        # what shows without a click
    for words in ("Estimates, not what schools pay", "Market estimates, not what schools actually pay", "not contracts", "Could still enter (estimate)",
                  "Likely range (80%)", "only program totals are shown"):
        assert words in shown, words
    for words in ("can't say which player will leave", "not yet signed as of December 22", "never combined", "model isn't tested for single players"):
        assert words in page, words


def test_the_other_pages_keep_their_caveats():
    b = _builder()
    sports, review, home = (b.source(p)[1] for p in ("index.html", "football_review.html", "home.html"))
    for words in ("never combined", "the curve is an estimate", "Associated column", "full contract value", "too few athletes"):
        assert words in sports, words
    for words in ("Compare programs, not players", "Quote a range above the 90th", "once the weekly refresh is switched on", "ruled out"):
        assert words in b.source("football_review.html")[2] + review, words
    assert "estimates at published market rates, not what any school pays" in home


def test_every_football_view_sits_in_one_section():
    """Each view opens from one place: its section's own tab, or one tab in that section's second row."""
    markup = _builder().source("football.html")[1]
    views = re.findall(r'<section class="pb-page" id="view-(\w+)"', markup)
    sections = re.findall(r'class="pb-tab" role="tab" data-tab="(\w+)"', markup)
    rows = [re.findall(r'data-tab="(\w+)"', row) for row in re.findall(r'<nav class="pb-views".*?</nav>', markup, flags=re.S)]
    grouped = [v for row in rows for v in row]
    assert sorted(grouped + [s for s in sections if s not in grouped]) == sorted(views)
    assert all(row[0] in sections and not set(row[1:]) & set(sections) for row in rows)
