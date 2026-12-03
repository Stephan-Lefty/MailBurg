"""Die Stelle in der Trefferliste überlebt den Klick – genau.

**Stephans Begründung, und sie hat die Lösung geändert.** Erst gab es
nur eine Sprungmarke an jeder Zeile; die rückt den angeklickten
Treffer an den oberen Rand. Auf die Frage, ob das genügt, kam am
2026-12-03::

    Ich suche von einen Kunden eine Mail, finde aber bei der Suche
    40 Mails, dann möchte ich auf der linken Seite immer sehen in
    welcher Mail ich mich befinde um dann die nächste zu nehmen und
    so chronologisch vorzugehen!

Damit war klar, dass die Marke zu wenig ist: Wer die Liste durchgeht,
braucht die Nachbarn in **beide** Richtungen, nicht nur die
nachfolgenden. Und er braucht die Markierung im Blick – sonst ist die
Frage »wo bin ich« offen, auch wenn die Liste stillsteht.

**Zwei Teile also**, und der zweite kam erst aus dieser Begründung:

1. Die genaue Stelle wiederherstellen.
2. Und falls der gewählte Treffer dabei am Rand abgeschnitten wäre,
   ihn hineinrücken – aber nur so weit wie nötig (``nearest``).

**Geprüft wird durch Ausführen, nicht durch Lesen.** Ob
``sessionStorage.setItem`` im Quelltext steht, sagt nichts darüber,
ob es beim richtigen Klick aufgerufen wird. ``skript_ausfuehren.js``
holt das Skript aus der **gebauten** Seite – eine Kopie wäre beim
nächsten Eingriff still veraltet – und lässt es in einem winzigen,
von Hand gebauten DOM laufen.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from mailburg.server import seiten

#: Node liegt auf allen drei CI-Läufern vor; fehlt es, ist der Test
#: übersprungen und **das steht dann auch da**. Eine stille Lücke
#: wäre hier besonders teuer, weil nur dieser Test das Verhalten
#: prüft – alles andere sieht bloß Text an.
NODE = shutil.which("node")

TREIBER = Path(__file__).parent / "skript_ausfuehren.js"


@unittest.skipIf(NODE is None, "node fehlt – das Skript bleibt ungeprüft")
class SkriptVerhaltenTest(unittest.TestCase):
    """Was das Skript tut, wenn man es laufen lässt."""

    @classmethod
    def setUpClass(cls):
        ordner = tempfile.TemporaryDirectory()
        cls.addClassCleanup(ordner.cleanup)
        seite = Path(ordner.name) / "rahmen.html"
        seite.write_text(seiten.rechtliches(), encoding="utf-8")

        lauf = subprocess.run(
            [NODE, str(TREIBER), str(seite)],
            capture_output=True, text=True, timeout=60)
        if lauf.returncode != 0:
            raise AssertionError(
                f"Der Treiber scheiterte:\n{lauf.stderr}")
        cls.fall = json.loads(lauf.stdout)

    def test_ein_klick_auf_einen_treffer_merkt_sich_die_stelle(self):
        self.assertEqual(self.fall["klick_merkt_stelle"], "1840")

    def test_ein_anderer_link_merkt_sich_nichts(self):
        """**Eine neue Suche und das Blättern fangen oben an.** Dort
        ist die alte Stelle bedeutungslos – die Liste enthält ja
        andere Mails."""
        self.assertIsNone(self.fall["anderer_link_merkt_nichts"])

    def test_beim_laden_wird_sie_wiederhergestellt(self):
        self.assertEqual(self.fall["laden_stellt_wieder_her"], [1840])

    def test_aber_nur_mit_treffermarke_in_der_adresse(self):
        """Sonst versetzte eine liegengebliebene Stelle eine Seite,
        zu der sie nicht gehört."""
        self.assertEqual(self.fall["ohne_marke_kein_sprung"], [])

    def test_und_genau_einmal(self):
        """Gelesen und sofort gelöscht. Zweimal dasselbe Ereignis
        darf nicht zweimal springen."""
        self.assertEqual(self.fall["gilt_genau_einmal"], [1840])

    def test_der_gewaehlte_treffer_kommt_ins_bild(self):
        """**Das ist der Teil, der aus Stephans Begründung kam.**
        Wer den untersten sichtbaren Treffer anklickt, bekommt ihn
        sonst zwar an dieselbe Stelle zurück – aber halb
        abgeschnitten, und die Markierung sieht man nicht."""
        self.assertEqual(self.fall["gewaehlter_kommt_ins_bild"], 1)

    def test_aber_nur_so_weit_wie_noetig(self):
        """``nearest`` rückt gar nicht, wenn der Treffer schon im
        Bild steht. Genau das unterscheidet es von der Sprungmarke,
        die ihn immer nach oben zieht."""
        self.assertEqual(self.fall["und_zwar_knapp"], "nearest")

    def test_eine_neu_geoeffnete_mail_faengt_oben_an(self):
        """**Der Befund, der erst durch die Korrektur sichtbar
        wurde.** Stephan am 2026-12-03: *»Man muss bei jeder Mail
        mit der Maus auf der rechten Seite nach oben gehen!«* Oben
        fehlten Betreff und Absender; die Anzeige begann mitten in
        den Kopfzeilen.

        Der Browser überträgt die Rollposition der rechten Spalte
        von der vorigen Mail auf die neue – die Seite sieht für ihn
        gleich aus, nur mit anderem Inhalt. Vorher fiel das nicht
        auf, weil ohnehin alles von vorn begann.
        """
        self.assertEqual(self.fall["vorschau_faengt_oben_an"], 0)

    def test_und_zwar_auch_ohne_gemerkte_stelle(self):
        """**Das Zurücksetzen darf nicht an den ``return``s
        hängen.** Nach einer neuen Suche gibt es keine gemerkte
        Stelle – die Mail soll trotzdem oben anfangen. Deshalb steht
        es vor allem anderen im Handler."""
        self.assertEqual(self.fall["auch_ohne_gemerkte_stelle"], 0)

    def test_ein_gesperrter_speicher_zerbricht_die_seite_nicht(self):
        """**In privaten Fenstern wirft schon das Lesen.** Eine
        Stelle in einer Liste ist es nicht wert, dass daran eine
        Seite zerbricht."""
        self.assertTrue(self.fall["gesperrter_speicher_ueberlebt"])


class OhneJavaScriptBleibtEsBenutzbarTest(unittest.TestCase):
    """**Die Regel der Oberfläche gilt weiter.**

    Im Kopf steht seit dem 2026-10-06: *»ohne JavaScript funktioniert
    alles wie zuvor«*. Dieses Skript ist das zweite Stück überhaupt,
    und es darf die Regel nicht aufweichen – deshalb bleibt die
    Sprungmarke an jeder Zeile die Grundlage. Ein Browser ohne
    Skripte verliert die Genauigkeit, nicht die Funktion.
    """

    def test_die_sprungmarke_bleibt_die_grundlage(self):
        from typing import NamedTuple

        class _T(NamedTuple):
            hash: str
            subject: str
            from_addr: str = "post@example.org"
            from_name: str = ""
            date: str = "2026-11-04T08:00:00+01:00"
            has_attachments: bool = False

        zeile = seiten._zeile(_T("aabb1122ccdd3344eeff", "Probe"), "", 1)

        self.assertIn('<li id="t-', zeile)
        self.assertIn("#t-", zeile)

    def test_das_skript_bleibt_eingebettet(self):
        """Nichts wird nachgeladen – ein Archiv soll auch ohne
        Internetverbindung vollständig funktionieren."""
        seite = seiten.rechtliches()

        self.assertNotIn("<script src=", seite)

    def test_und_es_bleibt_bei_einem(self):
        """**Zwei Skriptblöcke wären zwei Orte, an denen man suchen
        muss.** Die Warteanzeige und die Stelle in der Liste stehen
        in demselben."""
        seite = seiten.rechtliches()

        self.assertEqual(seite.count("<script>"), 1)


if __name__ == "__main__":
    unittest.main()
