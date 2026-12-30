"""Die Halle: Lager mit vier Räumen (104 freie Felder) und vier Toren, fünf Befehle (vier Fahrbefehle und "stehen").

Ein Fahrbefehl führt mit Wahrscheinlichkeit 1 - p in die gewählte Richtung, sonst je p/3 in eine der drei anderen; "stehen" rutscht nicht.
Gegen eine Wand bleibt der Roboter stehen. Grundriss nach Sutton, Precup, Singh (1999)."""

from collections import deque

import numpy as np

LAYOUT = (
    "wwwwwwwwwwwww",
    "w     w     w",
    "w     w     w",
    "w           w",
    "w     w     w",
    "w     w     w",
    "ww wwww     w",
    "w     www www",
    "w     w     w",
    "w     w     w",
    "w           w",
    "w     w     w",
    "wwwwwwwwwwwww",
)
TORE = ((3, 6), (6, 2), (7, 9), (10, 6))
BEFEHLE = ((-1, 0), (0, 1), (1, 0), (0, -1), (0, 0))      # oben, rechts, unten, links, stehen
STEHEN = 4
KLASSEN = ("Tor", "frei", "Wand", "Ecke")


class Welt:
    """Zustände = freie Felder. `nach[s, r]` = Nachbarfeld in Richtung r, `P[a, s, s2]` = Übergang unter Befehl a."""

    def __init__(self, p=0.0, layout=LAYOUT, stehen=True):
        self.layout, self.p = layout, p
        self.zellen = [(r, c) for r, z in enumerate(layout) for c, x in enumerate(z) if x == " "]
        self.index = {z: i for i, z in enumerate(self.zellen)}
        self.S = len(self.zellen)
        self.A = len(BEFEHLE) if stehen else len(BEFEHLE) - 1
        self.nach = np.array([[self.index.get((r + dr, c + dc), i) for dr, dc in BEFEHLE] for i, (r, c) in enumerate(self.zellen)])
        self.P = np.stack([self._uebergang(richtungen(a, p)) for a in range(self.A)])

    def _uebergang(self, anteile):
        P = np.zeros((self.S, self.S))
        for d, anteil in enumerate(anteile):
            if anteil > 0:
                np.add.at(P, (np.arange(self.S), self.nach[:, d]), anteil)
        return P

    def abstaende(self, start):
        """Fahrschritte vom Feld `start` zu jedem Feld (Breitensuche)."""
        d = np.full(self.S, -1)
        d[start] = 0
        q = deque([start])
        while q:
            x = q.popleft()
            for y in self.nach[x, :STEHEN]:
                if d[y] < 0:
                    d[y] = d[x] + 1
                    q.append(int(y))
        return d

    def wandzahl(self):
        """Je Feld: auf wie vielen der vier Seiten eine Wand liegt."""
        return (self.nach[:, :STEHEN] == np.arange(self.S)[:, None]).sum(1)

    def klassen(self, tore=TORE):
        """Felder nach Lage: Tor, frei (keine Wand), an einer Wand, Ecke (zwei oder mehr Wände, ohne Tore)."""
        tor = np.isin(np.arange(self.S), [self.index[t] for t in tore if t in self.index])
        wand = self.wandzahl()
        return {"Tor": tor, "frei": (wand == 0) & ~tor, "Wand": (wand == 1) & ~tor, "Ecke": (wand >= 2) & ~tor}


def richtungen(a, p):
    """Wohin Befehl a führt: Anteil je Richtung (oben, rechts, unten, links, stehen)."""
    anteile = [0.0] * len(BEFEHLE)
    if a == STEHEN:
        anteile[STEHEN] = 1.0
    else:
        for d in range(STEHEN):
            anteile[d] = p / 3.0
        anteile[a] = 1.0 - p
    return anteile
