"""Gemeinsame Fixtures: die Mini-Halle, an der der Kern von Hand geprüft wird."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from emw_welt import Welt  # noqa: E402

GANG = ("wwww", "w  w", "wwww")      # zwei Felder nebeneinander, ringsum Wand


@pytest.fixture
def gang():
    """Welt-Fabrik für den Gang aus zwei Feldern; Feld 0 links, Feld 1 rechts."""
    return lambda p: Welt(p, layout=GANG)
