"""Welcher Ordner aus der Wahl des Anwenders wirklich wird.

**Gemeldet von joka63 am 2026-12-02**, aus einer frischen Installation
auf NixOS mit bereits vorhandenem Archiv:

    Jetzt ist es unmöglich (geworden?), einen Ordner mit einem anderen
    Namen als »Mailarchiv« auszuwählen. Aus z.B. $HOME/Archiv/E-Mails
    macht MailBurg immer $HOME/Archiv/E-Mails/Mailarchiv.

Die Regel dahinter war für sich richtig: Ein nicht leerer Ordner
bekommt einen Unterordner, damit niemand aus Versehen sein ganzes
Benutzerverzeichnis zum Archiv macht. **Nur ist ein vorhandenes
Archiv eben auch nicht leer.**

**Der schwerere Teil des Befundes steht nicht in der Meldung.** Durch
das Umbiegen wurde die Weiterverwenden-Frage unerreichbar: Sie prüft
in ``validatePage()``, ob im Ziel ein ``archive.json`` liegt – und
das Ziel zeigte da längst auf den neuen Unterordner. Der Assistent
sagt auf seiner ersten Seite ausdrücklich zu, ein vorhandenes Archiv
zu erkennen und weiterzuverwenden. Über den Knopf ging genau das
nicht; nur wer den Pfad eintippte, kam durch.

*Eine Zusage, die der Code nicht hält, ist schlimmer als eine
fehlende Funktion.*
"""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from mailburg.core import orte
from mailburg.ui.assistent import ist_archiv, zielordner


def _archiv_anlegen(wo: Path) -> Path:
    """Ein Ordner, der aussieht wie ein Archiv – ohne eines zu bauen.

    Hier zählt allein, woran MailBurg ein Archiv erkennt. Ein echtes
    anzulegen hieße, den halben Kern zu starten, nur um eine
    Pfadentscheidung zu prüfen.
    """
    wo.mkdir(parents=True, exist_ok=True)
    (wo / "archive.json").write_text(
        json.dumps({"name": wo.name, "uuid": "x"}), encoding="utf-8")
    (wo / "mail").mkdir(exist_ok=True)
    (wo / "meta").mkdir(exist_ok=True)
    return wo


class ZielordnerTest(unittest.TestCase):
    def setUp(self):
        self.ordner = tempfile.TemporaryDirectory()
        self.addCleanup(self.ordner.cleanup)
        self.wo = Path(self.ordner.name)

    def test_joka63(self):
        """**Der gemeldete Fall, mit seinen Pfaden.** Ein vorhandenes
        Archiv unter einem selbst gewählten Namen bleibt, wie es
        ist."""
        archiv = _archiv_anlegen(self.wo / "Archiv" / "E-Mails")

        self.assertEqual(zielordner(archiv), archiv)
        self.assertNotEqual(zielordner(archiv).name, orte.VORGABENAME)

    def test_ein_leerer_ordner_bleibt_auch(self):
        """Wer einen leeren Ordner wählt, meint ihn selbst."""
        leer = self.wo / "Neu"
        leer.mkdir()

        self.assertEqual(zielordner(leer), leer)

    def test_ein_ordner_mit_fremdem_inhalt_bekommt_einen_unterordner(self):
        """**Die ursprüngliche Regel, und sie bleibt.** Wer seinen
        Dokumentenordner wählt, will nicht, dass MailBurg dort
        ``mail/`` und ``meta/`` dazwischenlegt."""
        belegt = self.wo / "Dokumente"
        belegt.mkdir()
        (belegt / "Steuer.pdf").write_bytes(b"%PDF-1.4\n")

        self.assertEqual(zielordner(belegt), belegt / orte.VORGABENAME)

    def test_das_benutzerverzeichnis_niemals(self):
        """Auch wenn es leer wäre – dort kommt ein Unterordner hin."""
        self.assertEqual(
            zielordner(Path.home()), Path.home() / orte.VORGABENAME)

    def test_ein_archiv_wird_am_archive_json_erkannt(self):
        """Nicht an ``mail/`` oder ``meta/``: Die liegen auch in einem
        halb entpackten Ordner, und dann hielte MailBurg eine Baustelle
        für ein Archiv."""
        halb = self.wo / "Halb"
        (halb / "mail").mkdir(parents=True)

        self.assertFalse(ist_archiv(halb))
        self.assertTrue(ist_archiv(_archiv_anlegen(self.wo / "Echt")))


class WeiterverwendenErreichbarTest(unittest.TestCase):
    """**Der eigentliche Schaden: eine unerreichbare Funktion.**

    Die Frage »Möchten Sie dieses weiterverwenden?« steht in
    ``validatePage()`` und hängt daran, dass im gewählten Ziel ein
    ``archive.json`` liegt. Solange der Knopf den Pfad umbog, war sie
    über die Oberfläche nicht zu erreichen – nur durch Eintippen.
    """

    def test_nach_der_wahl_zeigt_der_pfad_noch_auf_das_archiv(self):
        with tempfile.TemporaryDirectory() as ordner:
            archiv = _archiv_anlegen(Path(ordner) / "E-Mails")
            ziel = zielordner(archiv)

            # **Innerhalb des with-Blocks geprüft.** Draußen ist der
            # Ordner längst weggeräumt, und die Prüfung wäre immer rot
            # – aus einem Grund, der nichts mit MailBurg zu tun hat.
            self.assertTrue(
                (ziel / "archive.json").is_file(),
                "Nach der Ordnerwahl zeigt der Pfad nicht mehr auf das "
                "Archiv – damit kommt die Weiterverwenden-Frage nie",
            )


if __name__ == "__main__":
    unittest.main()
