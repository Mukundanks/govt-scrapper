"""The saved sample pages must stay byte for byte as saved (spec C-05)."""

import hashlib
from pathlib import Path

import pytest

FIXTURES_DIR = Path(__file__).resolve().parent / "fixtures" / "lsgkerala_websites"

# SHA-256 values recorded when the pages were saved. If a test fails here, a
# tool (Git line-ending conversion, an editor, a hook) changed the file.
EXPECTED_SHA256 = {
    "page_000.html": "dd1c966f236e9a0916a9ff744596b87b48227d9392303abfb5d5a2c5437832ea",
    "page_059.html": "a35f80111245cf4310160e0ce99e69ef1db5c88ab64b89d4f17f2a69f157c728",
}


@pytest.mark.parametrize("file_name", sorted(EXPECTED_SHA256))
def test_fixture_exists(file_name: str) -> None:
    assert (FIXTURES_DIR / file_name).is_file(), f"missing fixture {file_name}"


@pytest.mark.parametrize("file_name", sorted(EXPECTED_SHA256))
def test_fixture_sha256(file_name: str) -> None:
    digest = hashlib.sha256((FIXTURES_DIR / file_name).read_bytes()).hexdigest()
    assert digest == EXPECTED_SHA256[file_name], f"{file_name} bytes have changed"
