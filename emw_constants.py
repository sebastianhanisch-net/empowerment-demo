"""Regler-Werte, Namen, Farben und Presets."""

N_WAHL = (1, 2, 3, 4, 5)                                  # Karten; größter Kanal 1 365 verschiedene Zeilen
RUTSCHEN = {"0": 0.0, "10": 0.1, "33": 1.0 / 3.0, "60": 0.6}
RUTSCHEN_NAMEN = {"0": "nie", "10": "1 von 10", "33": "1 von 3", "60": "6 von 10"}
STANDORTE = {"tor": (3, 6), "mitte": (3, 3), "wand": (1, 3), "ecke": (1, 1)}
STANDORT_NAMEN = {"tor": "in einem Tor", "mitte": "mitten im Raum", "wand": "an einer Wand", "ecke": "in einer Ecke"}
KLASSEN_NAMEN = {"Tor": "Tore", "frei": "Freie Felder", "Wand": "An einer Wand", "Ecke": "Ecken"}

DEFAULT_N, DEFAULT_RUTSCHEN, DEFAULT_STANDORT = 4, "0", "tor"
GLEICHAUF = 0.02                                          # Bit: kleinerer Abstand zählt als gleichauf

FARBE_KARTE = "rgba(47,107,101,0.95)"
FARBEN_P = {"0": "#2F6B65", "10": "#4c78a8", "33": "#b4541d", "60": "#8c2d19"}

PRESETS = {
    "Ohne Rutschen": {"n": 4, "rutschen": "0", "standort": "tor"},
    "Jeder dritte Befehl rutscht": {"n": 4, "rutschen": "33", "standort": "tor"},
    "Zu kurz geschaut": {"n": 2, "rutschen": "0", "standort": "tor"},
}
PRESET_HELP = {
    "Ohne Rutschen": "4 Befehle Vorausschau, jeder Befehl gelingt: Die Tore liegen knapp vor den freien Feldern.",
    "Jeder dritte Befehl rutscht": "Gleiche Vorausschau, aber jeder dritte Fahrbefehl rutscht: Die Tore liegen zurück.",
    "Zu kurz geschaut": "Nur 2 Befehle Vorausschau: Die Tore liegen zurück, obwohl nichts rutscht.",
}
