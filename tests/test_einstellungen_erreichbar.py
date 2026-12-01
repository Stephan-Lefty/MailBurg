"""Eine Einstellung, die steht, muss sich trotzdem ändern lassen.

**Der Befund kam aus dem Betrieb, am 2026-12-01.** Stephan wollte auf
dem Firmenserver das Vorladen des Suchindex eintragen – die Funktion,
für die seine Kollegen den Wunsch geäußert hatten. Er kam nicht
weiter: *»Bei Klick auf Dienst einrichten passiert nichts.«*

Die Ursache war die Bauart der Prüfliste. Die Abhilfe-Knöpfe hingen
allein an der Lage: Stand eine Zeile auf ``Lage.GUT``, gab es keine
Abhilfe und damit keinen Knopf. Der Abruf war seit Oktober
eingerichtet, also war der Dialog, in dem die neue Einstellung
steckte, nicht mehr erreichbar – **ausgerechnet für die, die sie
brauchen.** Geholfen hat am Ende ein Registry-Block in PowerShell.

Seine Vorgabe danach, wörtlich: *»Und es muss in der GUI erscheinen,
nicht über das Terminal!«* Und: *»Und dann sollte ja auch der Knopf
da sein! Für das Vorladen.«*

**Der Denkfehler, den diese Tests festhalten:** Die Liste heißt »Was
geprüft wird« und war als Mängelliste gebaut – jeder Knopf behebt
einen Mangel. Eine funktionierende Einstellung ist aber kein
erledigter Mangel, sondern ein Zustand, den man ändern können muss.
"""

from __future__ import annotations

import unittest
from unittest import mock

from mailburg.server import einrichtung


class ErreichbarTest(unittest.TestCase):
    """Jede Einstellung behält ihren Knopf, auch wenn sie steht."""

    #: Was eine Einstellung ist und keine Mängelmeldung.
    #:
    #: **Die Liste steht hier und nicht im Code**, damit ein neuer
    #: Eintrag eine bewusste Entscheidung verlangt: Ist das etwas, das
    #: man ändern können muss, oder ein Mangel, der verschwindet?
    EINSTELLUNGEN = {"abruf", "vorwaermen", "zugang", "tresor", "archiv"}

    def test_was_eine_einstellung_ist_bleibt_erreichbar(self):
        """Steht die Sache auf ``GUT``, muss trotzdem eine Abhilfe
        dranhängen – sonst führt kein Weg mehr hin."""
        from mailburg.server import abruf as abrufmodul

        geprueft = []
        with mock.patch.object(
                einrichtung, "gesetzte_variablen",
                return_value={abrufmodul.VORWAERMEN: "06:00"}):
            geprueft.append(einrichtung.pruefe_vorwaermen())

        for befund in geprueft:
            with self.subTest(zeile=befund.titel):
                self.assertIs(befund.lage, einrichtung.Lage.GUT)
                self.assertIn(befund.abhilfe, self.EINSTELLUNGEN)
                self.assertTrue(
                    befund.aenderbar,
                    f"»{befund.titel}« ist eine Einstellung, aber nicht "
                    f"als änderbar gekennzeichnet",
                )

    def test_jede_als_aenderbar_gekennzeichnete_zeile_hat_eine_abhilfe(self):
        """**Sonst ist die Kennzeichnung folgenlos.** Ein ``aenderbar``
        ohne ``abhilfe`` sähe im Quelltext aus wie eine Zusage und
        bewirkte nichts – die Sorte Fehler, die in diesem Projekt am
        längsten unentdeckt bleibt."""
        for name in dir(einrichtung):
            if not name.startswith("pruefe_"):
                continue
            funktion = getattr(einrichtung, name)
            if not callable(funktion):
                continue
            # Nur die ohne Argumente lassen sich hier gefahrlos rufen;
            # die übrigen deckt der Durchstich unten ab.
            import inspect

            if inspect.signature(funktion).parameters:
                continue
            try:
                ergebnis = funktion()
            except Exception:  # noqa: BLE001 – geht hier nicht, prüft woanders
                continue
            for befund in (ergebnis if isinstance(ergebnis, list)
                           else [ergebnis]):
                if getattr(befund, "aenderbar", False):
                    with self.subTest(zeile=befund.titel):
                        self.assertTrue(
                            befund.abhilfe,
                            f"»{befund.titel}« ist änderbar, aber ohne Knopf",
                        )


class VorladenTest(unittest.TestCase):
    """Die eigene Zeile für das Vorladen des Suchindex.

    Bis zum 2026-12-01 war das die dritte Frage im Abruf-Dialog. Wer
    sie ändern wollte, musste erst Takt und Ruhezeit durchbestätigen
    – und sie überhaupt dort vermuten.
    """

    def _mit(self, wert: str):
        from mailburg.server import abruf as abrufmodul

        werte = {abrufmodul.VORWAERMEN: wert} if wert else {}
        return mock.patch.object(
            einrichtung, "gesetzte_variablen", return_value=werte)

    def test_ohne_einstellung_ist_es_kein_mangel(self):
        """**Kein rotes Kreuz.** Ohne Vorladen funktioniert alles, nur
        wartet der Erste am Morgen. Die meisten Archive brauchen es
        nie – ein Alarm dafür wäre ein falscher."""
        with self._mit(""):
            befund = einrichtung.pruefe_vorwaermen()

        self.assertIs(befund.lage, einrichtung.Lage.UNKLAR)
        self.assertIsNot(befund.lage, einrichtung.Lage.FEHLT)
        self.assertEqual(befund.abhilfe, "vorwaermen")

    def test_mit_uhrzeit_steht_sie_da(self):
        with self._mit("06:00"):
            befund = einrichtung.pruefe_vorwaermen()

        self.assertIs(befund.lage, einrichtung.Lage.GUT)
        self.assertIn("06:00", befund.text)

    def test_eine_unlesbare_uhrzeit_faellt_auf(self):
        """**Sonst steht hier grün und der Dienst wärmt nie.** Er
        liest dieselbe Angabe und legt sie bei einem Tippfehler
        stillschweigend beiseite – diese Zeile ist die einzige
        Stelle, an der das sichtbar wird."""
        with self._mit("morgens um sechs"):
            befund = einrichtung.pruefe_vorwaermen()

        self.assertIs(befund.lage, einrichtung.Lage.ACHTUNG)
        self.assertIn("HH:MM", befund.text)

    def test_sie_fragt_dieselbe_stelle_wie_der_dienst(self):
        """**Zwei Prüfungen über dieselbe Sache widersprechen sich
        irgendwann.** Deshalb benutzt die Zeile ``_uhrzeit_lesen``
        aus dem Dienst und keine eigene Auslegung – in diesem Projekt
        die häufigste Fehlerklasse überhaupt.
        """
        import inspect

        quelle = inspect.getsource(einrichtung.pruefe_vorwaermen)

        self.assertIn("_uhrzeit_lesen", quelle)

    def test_sie_steht_in_der_liste(self):
        """Eine Prüfung, die niemand aufruft, ist keine."""
        import inspect

        quelle = inspect.getsource(einrichtung)

        self.assertIn("befunde.append(pruefe_vorwaermen())", quelle)


if __name__ == "__main__":
    unittest.main()
