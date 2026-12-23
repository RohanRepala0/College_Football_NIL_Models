import shutil

import pytest

from nilmodel import csc, db

LIVE_ARCHIVE = csc.ARCHIVE_DIR


@pytest.fixture
def con():
    c = db.connect(":memory:")
    db.init_db(c)
    yield c
    c.close()


@pytest.fixture(scope="session")
def fall_2026_archive(tmp_path_factory):
    """The releases of October and November 2026, the ones the real-data tests quote counts and prices from."""
    d = tmp_path_factory.mktemp("releases")
    for p in LIVE_ARCHIVE.glob("*.json.gz"):
        if "_2026-10-30_" in p.name or "_2026-11-09_" in p.name:
            shutil.copy(p, d)
    return d


@pytest.fixture(autouse=True)
def pinned_archive(monkeypatch, fall_2026_archive):
    """A new release must not break tests about old ones: tests that read csc.ARCHIVE_DIR see only those."""
    monkeypatch.setattr(csc, "ARCHIVE_DIR", fall_2026_archive)
