import json

import numpy as np
import pandas as pd
import pytest

from nilmodel import players as pl
from nilmodel import playervalue as pv


def _deal(i, player, school, report, amount, years="1", source_type="reporter", season="2026"):
    return {"claim_id": f"d{i}", "player": player, "school": school, "sport": "Football", "gender": "men", "position": "Quarterback",
            "cohort": "A4", "report": report, "amount": str(amount), "years": years, "source_type": source_type,
            "source": "Paper", "url": "https://example.com", "date": "2026-01-01", "season": season, "note": ""}


DEALS = pd.DataFrame([
    _deal(1, "Alder Testcase", "LSU", "revenue_share", 3_000_000, years="2"),
    _deal(2, "Alder Testcase", "LSU", "revenue_share", 9_000_000, source_type="agent"),
    _deal(3, "Alder Testcase", "LSU", "package", 8_000_000),
    _deal(4, "Birch Testcase", "Texas", "package", 900_000),
    _deal(5, "Cedar Testcase", "Texas", "revenue_share", 200_000),
    _deal(6, "Nobody Here", "Texas", "package", 500_000),
    _deal(7, "Alder Testcase", "LSU", "revenue_share", 1, season="2025")])


def _values():
    names = ["Alder", "Birch", "Cedar", "Dogwood"]
    return pd.DataFrame({
        "name_key": [pv.pt.name_key(n, "Testcase") for n in names], "team": ["LSU", "Texas", "Texas", "LSU"], "school": "clash",
        "group": "Quarterback", "score": [3.0, 2.0, 1.0, 0.0], "program_score": [3.0, 1.0, 2.0, 0.0],
        "low": [1e6, 1e5, 3e5, 0], "mid": [2e6, 2e5, 4e5, 0], "high": [3e6, 3e5, 5e5, 1e4], "rank": [1, 2, 3, 4], "of": 4})


def test_one_row_per_player_preferring_reporters_and_revenue_share():
    d = pv.reported(DEALS).set_index("player")
    assert len(d) == 4 and d.loc["Alder Testcase", "reported"] == 1_500_000        # a year of a two-year deal, no agent, no package
    assert d.loc["Alder Testcase", "report"] == "revenue_share" and d.loc["Birch Testcase", "report"] == "package"


def test_dollars_are_checked_on_revenue_share_only():
    m, c = pv.check(_values(), DEALS)
    assert (c["deals"], c["found"], c["revenue_share"]) == (4, 3, 2)
    assert (c["inside"], c["above"], c["below"]) == (1, 0, 1)                       # Birch's package is above our range and isn't counted
    assert c["mixed"] == 1 and c["mixed_above_range"] == 1
    assert c["median_miss"] == pytest.approx(np.median([1 / 3, 1.0]))
    assert not m.set_index("player").loc["Nobody Here", "found"]


def test_learned_weight_and_discount():
    rng = np.random.default_rng(1)
    n = 600
    p = pd.DataFrame({"group": rng.choice(["Quarterback", "Linebacker"], n), "production_z": rng.normal(size=n),
                      "recruit_z": rng.normal(size=n), "below_a4": rng.integers(0, 2, n).astype(float), "enrolled": 2023,
                      "has_production": True, "recruit_rating": 0.9})
    p["portal_rating"] = 0.88 + 0.01 * (3 * (p.production_z - 1.5 * p.below_a4) + p.recruit_z + rng.normal(size=n) * 0.3)
    got = pv.learn(p, 2026)
    assert got["weight"] == pytest.approx(0.75, abs=0.03) and got["discount"] == pytest.approx(1.5, abs=0.1)
    assert got["rank_corr"] > got["rank_corr_program"]


def test_score_treats_first_years_and_lower_levels_as_described():
    p = pd.DataFrame({"production_z": [-0.6, -0.6, 2.0, 2.0, 0.0], "latest_z": [2.0, 2.0, 0.0, 0.0, 1.0], "below_a4": [0.0, 0, 0, 1, 0],
                      "enrolled": [2026, 2024, 2023, 2023, 2023], "recruit_rating": 0.9, "has_production": [True] * 4 + [False]})
    s = pv.score(p, 2026, {"weight": 0.6, "discount": 1.5})
    assert s.tolist() == pytest.approx([0.8, 0.44, 1.2, 0.3, 1.0])


def test_everything_is_written_to_the_private_folder(tmp_path, monkeypatch):
    monkeypatch.setattr(pv, "tables", lambda con, deals, season: {"player_values": [{"name": "Zebulon Testcase"}],
                                                                  "player_check": [{"inside": np.int64(1), "deals": len(deals)}]})
    monkeypatch.setattr(pv.config, "DATA_DIR", tmp_path)
    (tmp_path / "private").mkdir()
    DEALS.to_csv(tmp_path / "private" / "deals.csv", index=False)
    paths, check = pv.export(None)
    assert {p.parent for p in paths} == {tmp_path / "private"} and check["deals"] == len(DEALS)
    assert {p.name for p in tmp_path.rglob("*") if p.is_file()} == {"deals.csv", "player_values.json", "player_check.json"}
    assert json.loads(paths[1].read_text())[0]["inside"] == 1


def test_rounding_claims_no_more_than_two_figures():
    assert [pv._round(x) for x in (0, 1_234_567, 88_599, 5_012)] == [0, 1_200_000, 89_000, 5_000]
    assert pl.MIN_PLAYERS == 3                    # public dollar figures still cover at least three players
