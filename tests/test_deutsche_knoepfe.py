"""»Yes« und »No« in einem Programm, das sonst durchweg deutsch ist.

**Gemeldet von Stephan am 2026-12-01**, aus dem Updatedialog des
Server-Einrichtungsfensters auf dem Firmenserver: *»Schau mal auf
deine Buttons, die bitte in deutsch für die nächste Version!«*

Die Standardknöpfe von Qt – *Yes*, *No*, *Cancel*, *Open* – kommen
aus Qt selbst, nicht aus MailBurg. Deutsch werden sie nur, wenn
``qtbase_de.qm`` geladen ist. Das tut ``ui/app.py`` seit dem
2026-08-30 … **und nur ``ui/app.py``.**

Das Einrichtungsfenster des Servers hat einen eigenen Einstieg und
baute sich dort seine eigene ``QApplication``. Dieselbe Klasse wie
das Wappen (02.10.), der doppelt geöffnete Anhang (07.09.) und die
AppStream-Datei (24.11.): **Zwei Wege, einer nachgezogen, der andere
nicht.**

Betroffen waren auch die Werkzeuge – und dort ist es schlimmer als
kosmetisch: ``lesbarkeit.py`` misst, ob Beschriftungen abgeschnitten
werden. Mit englischen Knöpfen misst es »Cancel« statt »Abbrechen«,
also kürzere Texte, als der Anwender vor sich hat. Ein Prüfwerkzeug,
das etwas anderes misst als die Wirklichkeit, meldet grün und meint
nichts.
"""

from __future__ import annotations

import ast
import os
import unittest
from pathlib import Path

WURZEL = Path(__file__).resolve().parent.parent

# Ohne Bildschirm – läuft auch in der CI und öffnet nie ein Fenster.
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

# **Der erste CI-Job installiert bewusst nichts außer dem Kern.**
# Dort gibt es kein PySide6, und ein Test, der das nicht abfängt,
# macht den Lauf rot, ohne dass etwas kaputt ist. Dasselbe Muster wie
# in ``tests/test_ui.py`` – ich hatte es beim Anlegen dieser Datei
# nicht übernommen, und genau daran ist der Lauf zur 1.9.1
# gescheitert.
try:
    from PySide6.QtWidgets import QApplication
except ImportError:  # pragma: no cover
    QApplication = None

#: Wo eine ``QApplication`` entstehen darf, ohne durch
#: ``anwendung_holen`` zu gehen – nämlich genau dort, wo die Funktion
#: selbst steht.
ERLAUBT = {"mailburg/ui/app.py"}


def _dateien():
    for ordner in ("mailburg", "werkzeuge"):
        yield from sorted((WURZEL / ordner).rglob("*.py"))


class KeinEigenerEinstiegTest(unittest.TestCase):
    """Niemand baut sich seine eigene Anwendung."""

    def test_qapplication_entsteht_nur_an_einer_stelle(self):
        """**Sonst fehlt dort die deutsche Übersetzung.**

        Geprüft wird der Syntaxbaum, nicht der Text: Ein
        ``QApplication(...)`` in einem Kommentar oder Docstring soll
        den Test nicht rot machen, ein echter Aufruf schon.
        """
        gefunden = []
        for datei in _dateien():
            kurz = datei.relative_to(WURZEL).as_posix()
            if kurz in ERLAUBT:
                continue
            baum = ast.parse(datei.read_text(encoding="utf-8"), str(datei))
            for knoten in ast.walk(baum):
                if (isinstance(knoten, ast.Call)
                        and isinstance(knoten.func, ast.Name)
                        and knoten.func.id == "QApplication"):
                    gefunden.append(f"{kurz}:{knoten.lineno}")

        self.assertEqual(
            gefunden, [],
            "Diese Stellen bauen ihre eigene QApplication und bekommen "
            "damit keine deutschen Qt-Knöpfe. Statt dessen "
            "mailburg.ui.app.anwendung_holen() benutzen:\n  "
            + "\n  ".join(gefunden),
        )

    def test_die_werkzeuge_gehen_denselben_weg(self):
        """**Besonders ``lesbarkeit.py``.** Es misst, ob
        Beschriftungen abgeschnitten werden – mit englischen Knöpfen
        misst es zu kurze Texte und übersieht, was dem Anwender
        abgeschnitten wird."""
        for name in ("lesbarkeit.py", "screenshots.py",
                     "screenshots_einrichtung.py", "screenshots_server.py"):
            with self.subTest(werkzeug=name):
                quelle = (WURZEL / "werkzeuge" / name).read_text(
                    encoding="utf-8")
                self.assertIn("anwendung_holen", quelle)


@unittest.skipIf(QApplication is None, "PySide6 ist nicht installiert")
class UebersetzungTest(unittest.TestCase):
    """Dass die Übersetzung auch wirklich ankommt.

    **Nur mit Qt.** Die beiden Tests darüber prüfen den Quelltext und
    laufen überall – gerade sie sind der Wächter. Hier wird wirklich
    eine Anwendung gebaut, und das geht ohne PySide6 nicht.
    """

    def test_die_anwendung_traegt_ihren_uebersetzer(self):
        """**Am Objekt festgehalten, nicht nur installiert.** Ein
        Übersetzer, auf den niemand mehr zeigt, wird von Python
        weggeräumt – und die Knöpfe stehen wieder auf Englisch. Der
        Fehler wäre nicht zu sehen, bis jemand einen Dialog öffnet.
        """
        from mailburg.ui.app import anwendung_holen

        anwendung = anwendung_holen([])

        self.assertTrue(hasattr(anwendung, "_uebersetzer"))

    def test_ein_standardknopf_ist_deutsch(self):
        """Der Durchstich: Was steht wirklich auf dem Knopf?

        Übersprungen, wo ``qtbase_de.qm`` fehlt – auf einem
        Bauserver ohne Qt-Übersetzungen ist das kein Befund über
        MailBurg. Dann greift der Test oben, der den Weg prüft.
        """
        from PySide6.QtWidgets import QDialogButtonBox

        from mailburg.ui.app import anwendung_holen

        anwendung = anwendung_holen([])
        if getattr(anwendung, "_uebersetzer", None) is None:
            self.skipTest("qtbase_de.qm ist hier nicht installiert")

        kasten = QDialogButtonBox(
            QDialogButtonBox.Yes | QDialogButtonBox.No)
        ja = kasten.button(QDialogButtonBox.Yes).text().replace("&", "")

        self.assertEqual(ja, "Ja", f"Der Knopf heißt »{ja}«")


if __name__ == "__main__":
    unittest.main()
