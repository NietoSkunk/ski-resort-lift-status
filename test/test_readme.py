import importlib
import re
import socket
from pathlib import Path

import pytest

README = Path(__file__).parent.parent / "README.md"
ROWS = re.findall(
    r"\|\s*\[([^\]]+)\]\([^)]*\)\s*\|\s*`(liftstatus\.mountains\.[\w.]+)\(\)`",
    README.read_text(),
)
# README labels that legitimately differ from the mountain's internal name
ALIASES = {
    "Loveland": "Loveland Basin/Valley",
    "Mt. Bachelor": "Mount Bachelor",
}


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    """Constructors must not touch the network; fail loudly if one starts to."""

    def blocked(*args, **kwargs):
        raise AssertionError("network access in README table test")

    monkeypatch.setattr(socket.socket, "connect", blocked)
    monkeypatch.setattr(socket, "create_connection", blocked)


def test_readme_table_was_parsed():
    # Guard against the regex silently matching nothing if the README
    # table format changes, which would make the parametrized test vanish.
    assert len(ROWS) >= 70


@pytest.mark.parametrize("label,path", ROWS)
def test_readme_class_matches_mountain(label, path):
    module, cls = path.rsplit(".", 1)
    mountain = getattr(importlib.import_module(module), cls)()
    expected = ALIASES.get(label, label)
    assert str(mountain) == f"Mountain<name='{expected}'>"
