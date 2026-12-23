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
        assert "Zebulon" not in html and 'data-draw="pt-rows"' not in html and "private -->" not in html
    assert "What each program is losing" in (tmp_path / "site" / b.SITE["football.html"]).read_text()
    b.build(tmp_path / "football.html", "football.html")
    html = (tmp_path / "football.html").read_text()
    assert "Zebulon Testcase" in html and 'data-draw="pt-rows"' in html and "private -->" not in html
    (b.PRIVATE_DATA / "portal.json").unlink()                                     # a fresh clone has no list to show
    b.build(tmp_path / "football.html", "football.html")
    assert 'data-draw="pt-rows"' not in (tmp_path / "football.html").read_text()


def test_the_player_list_is_not_in_the_repository():
    tracked = subprocess.run(["git", "ls-files", "data"], cwd=ROOT, capture_output=True, text=True).stdout.split()
    assert not [f for f in tracked if f.endswith("/portal.json") or f.startswith("data/private/")]
