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

#: Einmal gebaut, von beiden Testklassen gelesen. Der Treiber
#: braucht knapp eine Zehntelsekunde; zweimal wäre Verschwendung.
_ERGEBNIS: dict | None = None


def _ausfuehren() -> dict:
    """Lässt das Skript der gebauten Seite in node laufen."""
    global _ERGEBNIS
    if _ERGEBNIS is not None:
        return _ERGEBNIS

    with tempfile.TemporaryDirectory() as ordner:
        seite = Path(ordner) / "rahmen.html"
        seite.write_text(seiten.rechtliches(), encoding="utf-8")
        lauf = subprocess.run(
            [NODE, str(TREIBER), str(seite)],
            capture_output=True, text=True, timeout=60)

    if lauf.returncode != 0:
        raise AssertionError(f"Der Treiber scheiterte:\n{lauf.stderr}")
    _ERGEBNIS = json.loads(lauf.stdout)
    return _ERGEBNIS


@unittest.skipIf(NODE is None, "node fehlt – das Skript bleibt ungeprüft")
class SkriptVerhaltenTest(unittest.TestCase):
    """Was das Skript tut, wenn man es laufen lässt."""

    @classmethod
    def setUpClass(cls):
        cls.fall = _ausfuehren()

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


@unittest.skipIf(NODE is None, "node fehlt – das Skript bleibt ungeprüft")
class NurDieRechteSpalteTest(unittest.TestCase):
    """**Wie in MailStore: Links steht still, rechts wechselt der Inhalt.**

    Stephan am 2026-12-03, mit der Software als Maßstab, die seine
    Kollegen kennen::

        Da ist es so, dass die linke Seite an der Position stehen
        bleibt egal ob ich eine Mail von weiter oben oder unten
        nehme. Und das "Fenster" auf der rechten Seite ist fix.
        Deshalb bewegt sich da dann optisch nur im rechten Fenster
        etwas.

    Davor lud jeder Klick die ganze Seite neu: *»Das sieht dann
    jedes mal aus wie ein Sekundenbruchteil aus- und wieder
    angeschaltet und das ist nicht augenfreundlich und sieht nicht
    professionell aus.«*

    **Alle drei Befunde dieses Tages hatten dieselbe Wurzel** – die
    springende Liste, die unsichtbare Vorschau, die Mail, die in der
    Mitte begann. Die ersten drei ließen sich einzeln flicken; das
    Flackern nicht. Kein Kniff macht einen Seitenneuaufbau
    unsichtbar.
    """

    @classmethod
    def setUpClass(cls):
        cls.fall = _ausfuehren()

    def test_ein_klick_holt_nur_die_vorschau(self):
        self.assertIn("zeigen=abc123", self.fall["klick_holt_nur_die_vorschau"])

    def test_und_tauscht_sie_aus(self):
        self.assertEqual(self.fall["und_tauscht_sie_aus"], "frisch")

    def test_ohne_die_seite_zu_verlassen(self):
        """**Der Kern.** Wird hier navigiert, lädt die Seite neu und
        das Flackern ist wieder da."""
        self.assertIsNone(self.fall["ohne_die_seite_zu_verlassen"])

    def test_der_link_wird_dafuer_abgefangen(self):
        self.assertEqual(self.fall["der_link_wird_abgefangen"], 1)

    def test_die_markierung_wandert_mit(self):
        """Sonst stünden zwei Mails als »offen« da – oder keine."""
        self.assertEqual(self.fall["alte_markierung_weg"], "alt")
        self.assertEqual(self.fall["neue_markierung_da"], "neu")

    def test_die_adresse_kommt_in_den_verlauf(self):
        """**Sonst zeigt ein Neuladen etwas anderes als der
        Bildschirm.** Und wer eine Mail verlinken will, kopiert sonst
        die Adresse der vorigen."""
        self.assertIn("zeigen=abc123", self.fall["adresse_gemerkt"])

    def test_strg_klick_bleibt_ein_strg_klick(self):
        """**Wer einen neuen Tab will, bekommt die ganze Seite.** Ein
        abgefangener Strg-Klick wäre eine halbe – oder gar keine."""
        self.assertIsNone(self.fall["strg_klick_wird_nicht_abgefangen"])
        self.assertEqual(self.fall["und_nicht_verhindert"], 0)

    def test_die_mittlere_maustaste_auch(self):
        self.assertIsNone(self.fall["mittelklick_wird_nicht_abgefangen"])

    def test_scheitert_der_austausch_wird_navigiert(self):
        """**Lieber die ganze Seite als ein Klick, der nichts tut.**

        Das deckt zugleich den Fall ab, dass die Anmeldung abgelaufen
        ist: Dann kommt die Anmeldeseite zurück, in der es keine
        ``.vorschau`` gibt – und der Browser geht den gewöhnlichen
        Weg dorthin, statt stumm stehenzubleiben.
        """
        wohin = self.fall["ohne_vorschau_wird_navigiert"]

        self.assertIsNotNone(
            wohin, "Der Klick tat nichts – der Anwender steht vor einer "
                   "Oberfläche, die auf nichts reagiert")
        self.assertIn("zeigen=abc123", wohin)

    def test_und_bei_einer_fehlerantwort_ebenso(self):
        wohin = self.fall["bei_fehler_wird_navigiert"]

        self.assertIsNotNone(
            wohin, "Bei einer Fehlerantwort geschah gar nichts")
        self.assertIn("zeigen=abc123", wohin)

    def test_ohne_fetch_bleibt_der_link_ein_link(self):
        """**Die Grundlage, auf der alles andere nur eine
        Verbesserung ist.** Fehlt dem Browser eines der Werkzeuge,
        greift das Skript gar nicht erst ein."""
        self.assertEqual(self.fall["ohne_fetch_kein_eingriff"], 0)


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
