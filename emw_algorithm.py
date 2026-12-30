"""Empowerment exakt: Kanalkapazität von n Befehlen (ohne Rückmeldung) bis zum Endfeld, in Bit (Salge, Glackin, Polani, Abschnitt 4.4).

Kein Lernen, keine Stichprobe: aus den Übergangswahrscheinlichkeiten wird je Befehlsfolge die Verteilung des Endfelds gerechnet und die Kapazität dieses
Kanals mit dem Verfahren von Blahut und Arimoto bestimmt. Ohne Rutschen ist sie log2 der Zahl erreichbarer Felder.
`mit_rueckmeldung` (Befehle dürfen auf das Rutschen reagieren) ist eine erreichbare untere Schranke, nur als Gegenprobe."""

import numpy as np

TOL, MAX_IT = 1e-4, 4000


def zeilen_zusammenfassen(M):
    """Gleiche Verteilungen nur einmal (ändert die Kapazität nicht), Reihenfolge des ersten Auftretens."""
    _, idx = np.unique(np.round(M, 12), axis=0, return_index=True)
    return M[np.sort(idx)]


def kanal(w, s, n):
    """Zeilen = Verteilung des Endfelds je Befehlsfolge der Länge n ab Feld s."""
    M = np.zeros((1, w.S))
    M[0, s] = 1.0
    for _ in range(n):
        M = zeilen_zusammenfassen(np.concatenate([M @ w.P[a] for a in range(w.A)]))
    return M


def kapazitaet(M, tol=TOL, max_it=MAX_IT):
    """Blahut-Arimoto. Gibt (untere Schranke, obere Schranke, Verteilung über die Zeilen), in Bit."""
    N = M[:, M.sum(0) > 0]
    eigen = -(N * np.log2(np.where(N > 0, N, 1.0))).sum(1)      # Entropie je Zeile
    q = np.full(len(N), 1.0 / len(N))
    for _ in range(max_it):
        r = q @ N
        D = -(N @ np.log2(np.where(r > 0, r, 1.0))) - eigen      # Abstand jeder Zeile zum Gemisch
        unten, oben = float(q @ D), float(D.max())
        if oben - unten < tol:
            break
        q = q * np.exp2(D - oben)
        q /= q.sum()
    return unten, oben, q


def empowerment(w, s, n, tol=TOL, max_it=MAX_IT):
    """(Bit, Restlücke, Verteilung des Endfelds unter der besten Befehlsverteilung) für Feld s."""
    M = kanal(w, s, n)
    if w.p == 0:
        erreichbar = M.max(0) > 0.5
        return float(np.log2(erreichbar.sum())), 0.0, erreichbar / erreichbar.sum()
    unten, oben, q = kapazitaet(M, tol, max_it)
    return unten, oben - unten, q @ M


def karte(w, n):
    """Empowerment je Feld und die größte Restlücke."""
    werte, luecke = np.zeros(w.S), 0.0
    for s in range(w.S):
        werte[s], l, _ = empowerment(w, s, n)
        luecke = max(luecke, l)
    return werte, luecke


def _rueckwaerts(w, V, n):
    """V: (K, S) Endwerte. Beste Befehle je Schritt, in Vorwärtsreihenfolge."""
    politik = []
    for _ in range(n):
        Q = np.stack([V @ w.P[a].T for a in range(w.A)])
        politik.append(Q.argmax(0))
        V = Q.max(0)
    return politik[::-1]


def _vorwaerts(w, s, politik):
    d = np.zeros((len(politik[0]), w.S))
    d[:, s] = 1.0
    for befehle in politik:
        neu = np.zeros_like(d)
        for a in range(w.A):
            neu += (d * (befehle == a)) @ w.P[a]
        d = neu
    return d


def _gewichte(P, q, max_it=600, tol=1e-5):
    """Blahut-Arimoto über die Zeilen von P ab den Gewichten q: (neue Gewichte, erreichte wechselseitige Information in Bit)."""
    H = -(P * np.log2(np.maximum(P, 1e-300))).sum(1)
    for _ in range(max_it):
        D = -(P @ np.log2(np.maximum(q @ P, 1e-300))) - H
        if D.max() - q @ D < tol:
            break
        q = q * np.exp2(D - D.max())
        q = q / q.sum()
    D = -(P @ np.log2(np.maximum(q @ P, 1e-300))) - H
    return q, float(q @ D)


def mit_rueckmeldung(w, s, n, starts=300, runden=60, tol=2e-4, seed=7):
    """Untere Schranke für Empowerment mit Rückmeldung (jeder Zwischenwert ist erreichbar, das Maximum ist nicht bewiesen).

    Spaltenerzeugung: je Spalte eine Befehlsregel, die auf den Standort reagiert. Neue Spalten entstehen aus vielen Zufallsstarts und den bisherigen
    Spalten; aufgenommen werden die, deren Endverteilung sich am stärksten von der Mischung abhebt."""
    zufall = np.random.RandomState([seed, int(s), int(n)])
    P = _vorwaerts(w, s, _rueckwaerts(w, np.eye(w.S), n))
    P = np.unique(np.round(P, 12), axis=0)
    P = P / P.sum(1, keepdims=True)
    erreichbar = np.flatnonzero(kanal(w, s, n).max(0) > 0)
    q, wert = _gewichte(P, np.full(len(P), 1.0 / len(P)))
    stillstand = 0
    for _ in range(runden):
        log_r = np.log2(np.maximum(q @ P, 1e-12))
        V = np.full((starts, w.S), -30.0)
        V[:, erreichbar] = zufall.gumbel(size=(starts, len(erreichbar))) * zufall.choice([0.3, 1.0, 3.0], size=(starts, 1))
        V0 = np.log2(np.maximum(P[q > 1e-6], 1e-9)) - log_r
        V = np.concatenate([V, V0, V0 + zufall.gumbel(size=V0.shape)])
        for _ in range(6):
            neu = _vorwaerts(w, s, _rueckwaerts(w, V, n))
            V = np.log2(np.maximum(neu, 1e-9)) - log_r
        D = (neu * (np.log2(np.maximum(neu, 1e-300)) - log_r)).sum(1)
        beste = np.argsort(-D, kind="stable")[:30]
        if D[beste[0]] < wert + tol:
            break
        P = np.concatenate([P[q > 1e-9], neu[beste]])
        q = np.concatenate([q[q > 1e-9], np.full(len(beste), 1e-2)])
        q, neuer_wert = _gewichte(P, q / q.sum())
        stillstand += neuer_wert < wert + 1e-5
        wert = max(wert, neuer_wert)
        if stillstand > 4:
            break
    return wert
