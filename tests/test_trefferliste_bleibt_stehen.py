"""Die Trefferliste springt nicht mehr an den Anfang.

**Gemeldet von Stephan am 2026-12-03** aus dem laufenden Firmenarchiv,
in zwei Anläufen – der zweite war der entscheidende::

    Im Browser ist doch auf der linken Seite sozusagen chronologisch
    die "Liste" mit den Mails und wenn ich etwas runter scrolle und
    dann auf eine Mail links klicke, dann sieht man das rechts und
    wenn ich dann auf die rechte Seite klicke, weil dort eine pdf
    drin ist, die öffnen möchte (Beispiel), dann scrollt die linke
    Leiste wieder ganz nach oben

Bei 595.000 Mails und fünfzig Treffern je Seite heißt das: Wer einen
Anhang ansieht, sucht seine Stelle danach von Hand wieder. Die
Weboberfläche kommt ohne JavaScript aus, und diese Korrektur tut es
auch – sie besteht aus einem Attribut und einer Sprungmarke.

**Zwei Wege führen in denselben Zustand**, und beide werden hier
geprüft:

1. *Der Anhang.* Sein Link trug kein ``download``. Der Browser hielt
   ihn für eine Navigation, verließ die Seite, bekam vom Server
   ``Content-Disposition: attachment`` und lud doch nur herunter –
   die Reise war umsonst, aber die Seite war durch sie hindurch.
2. *Der Treffer.* Ein Klick lädt die Seite mit ``?zeigen=…`` neu, und
   eine neue Seite beginnt oben.
"""

from __future__ import annotations

import re
import unittest
from typing import NamedTuple

from mailburg.server import seiten


class _Stueck(NamedTuple):
    """So viel von einem Anhang, wie die Liste braucht."""

    filename: str
    size: int


class _Treffer(NamedTuple):
    """So viel von einem Treffer, wie eine Zeile braucht."""

    hash: str
    subject: str
    from_addr: str = "post@example.org"
    from_name: str = "Absender"
    date: str = "2026-11-04T08:00:00+01:00"
    has_attachments: bool = False


class AnhangOhneUmwegTest(unittest.TestCase):
    """Ein Anhang wird heruntergeladen, nicht angesteuert."""

    def setUp(self):
        self.liste = seiten._anhangsliste(
            (_Stueck("Rechnung 2026-114.pdf", 184_320),
             _Stueck("Anlage.xlsx", 9_216)),
            "abc123",
        )

    def test_jeder_anhang_traegt_download(self):
        """**Der Kern der Korrektur.** Ohne das Attribut verlässt der
        Browser die Seite, bevor er merkt, dass gar keine kommt."""
        self.assertEqual(
            self.liste.count("download="), 2,
            "Ein Anhang ohne »download« schickt den Browser auf eine "
            "Navigation, die nie ankommt – und die Trefferliste "
            "beginnt danach wieder oben",
        )

    def test_der_dateiname_steht_darin(self):
        """Damit der Browser die Datei richtig benennt und nicht nach
        der Adresse – die endet auf ``/anhang/0``."""
        self.assertIn('download="Rechnung 2026-114.pdf"', self.liste)

    def test_ein_anhang_ohne_namen_bekommt_trotzdem_einen(self):
        """Sonst hieße die Datei im Download-Ordner ``0``."""
        liste = seiten._anhangsliste((_Stueck("", 512),), "abc123")

        self.assertIn('download="anhang-1"', liste)

    def test_die_adresse_bleibt_wie_sie_war(self):
        """**Die Korrektur ändert nichts am Weg**, nur daran, wie der
        Browser ihn geht. Eine neue Adresse wäre ein zweiter Fehler."""
        self.assertIn('href="/nachricht/abc123/anhang/0"', self.liste)
        self.assertIn('href="/nachricht/abc123/anhang/1"', self.liste)

    def test_damit_blitzt_auch_der_suchhinweis_nicht_mehr_auf(self):
        """**Ein zweiter Mangel, derselbe Grund.** Das Skript des
        Rahmens zeigt »MailBurg sucht …« bei jedem Klick auf einen
        eigenen Link – ausdrücklich außer bei einem mit ``download``.
        Für Anhänge ging er also an, obwohl nichts gesucht wurde.

        Dass die Ausnahme schon im Skript stand, ist der beste Beleg
        dafür, wie es gemeint war.
        """
        rahmen = seiten.rechtliches()

        self.assertIn('!a.hasAttribute("download")', rahmen)


class NurEchteDownloadsTest(unittest.TestCase):
    """**Das Attribut gehört nicht an jeden Link, der eine Datei holt.**

    Die drei Knöpfe unter einer Mail sehen verwandt aus und sind es
    nicht – entscheidend ist, was ``lesen.py`` dazu sendet:

    ======================== ============ ==============
    Knopf                    Server       ``download``?
    ======================== ============ ==============
    Als Datei speichern      attachment   ja
    Im Mailprogramm öffnen   inline       **nein**
    Ganze Seite              HTML         nein
    ======================== ============ ==============

    »Im Mailprogramm öffnen« liefert absichtlich ``inline`` aus,
    damit der Browser die Nachricht dem Betriebssystem überlässt –
    und das ist das eingerichtete Mailprogramm. Ein ``download``
    dort nähme dem Knopf genau seinen Zweck und legte die Datei
    stattdessen in den Download-Ordner.

    *Eine pauschale Korrektur hätte das kaputtgemacht.* Deshalb
    steht hier ein Test und nicht nur ein Kommentar.
    """

    def setUp(self):
        self.vorschau = seiten._vorschauspalte(
            seiten.Nachrichtenteile(
                kennung="abc123",
                kopf={"Betreff": "Probe", "Von": "post@example.org"},
                text="Text", anhaenge=(), verlauf=()))

    def test_als_datei_speichern_ist_ein_download(self):
        self.assertRegex(
            self.vorschau, r'/nachricht/abc123/datei"\s+download[ >]')

    def test_im_mailprogramm_oeffnen_ist_keiner(self):
        """**Sonst landet die Mail im Download-Ordner**, statt sich in
        Outlook oder Thunderbird zu öffnen."""
        self.assertNotRegex(
            self.vorschau, r'/nachricht/abc123/oeffnen"\s+download',
            "»Im Mailprogramm öffnen« würde damit nur noch speichern")

    def test_ganze_seite_auch_nicht(self):
        """Dahinter steht eine Seite, keine Datei – hier ist die
        Navigation genau das, was gewollt ist."""
        self.assertNotRegex(
            self.vorschau, r'/nachricht/abc123"\s+download')

    def test_auch_in_der_werkzeugleiste(self):
        """**Derselbe Link steht zweimal** – oben in der Leiste und
        unten unter der Mail. Genau dieses Muster ist in diesem
        Projekt schon mehrfach auseinandergelaufen: das Wappen, der
        doppelt geöffnete Anhang, die AppStream-Datei, PySide6 in
        den Abhängigkeiten."""
        leiste = seiten.werkzeugleiste(
            "/nachricht/abc123",
            zusatz=(
                ("/nachricht/abc123/oeffnen", "brief", "Im Mailprogramm",
                 "An Outlook übergeben"),
                ("/nachricht/abc123/datei", "ablegen", "Als Datei",
                 "Als .eml speichern", True),
            ))

        self.assertRegex(leiste, r'/nachricht/abc123/datei"[^>]*\sdownload[ >]')
        self.assertNotRegex(leiste, r'/nachricht/abc123/oeffnen"[^>]*\sdownload')

    def test_ein_eintrag_ohne_fuenftes_feld_bleibt_gueltig(self):
        """Die Leiste wird von fünf Seiten aufgerufen; das neue Feld
        darf keinen der bestehenden Aufrufe brechen."""
        leiste = seiten.werkzeugleiste("/")

        self.assertIn("Erweiterte Suche", leiste)
        self.assertNotIn("download", leiste)


class VorschauLaeuftMitTest(unittest.TestCase):
    """**Die Mail rechts muss im Blick bleiben, wenn die Liste steht.**

    Stephan am 2026-12-03, nach dem Einspielen der 1.9.4 auf dem
    Firmenserver: *»Also die linke Leiste funktioniert jetzt, aber
    die Mail wird rechts nicht angezeigt!«* Auf dem Bildschirmfoto
    saß die rote Markierung richtig – der Server hatte die Mail also
    gerendert. Sie stand nur weit oben, außerhalb des Bildes.

    **Der Vorschau fehlte das ``sticky``**, seit es sie gibt. Nur
    fiel es nicht auf: Die Seite sprang bei jedem Klick an den
    Anfang, und damit war die Vorschau immer im Blick. Erst als die
    Trefferliste ihre Stelle hielt, wurde der Mangel sichtbar.

    *Die Postfachspalte daneben hat ihr ``sticky`` von Anfang an.*
    Schon wieder zwei Stellen, eine nachgezogen, die andere nicht.
    """

    def setUp(self):
        self.rahmen = seiten.rechtliches()

    def test_die_vorschau_laeuft_mit(self):
        regel = re.search(r"\.vorschau \{[^}]*\}", self.rahmen, re.S)

        self.assertIsNotNone(regel, "keine .vorschau-Regel gefunden")
        self.assertIn("position: sticky", regel.group(0))

    def test_so_wie_die_postfachspalte_daneben(self):
        """**Der Vergleich ist der Test.** Dass die eine Spalte
        mitläuft und die andere nicht, war der ganze Fehler."""
        aside = re.search(r"\.zweispaltig aside \{([^}]*)\}", self.rahmen)
        vorschau = re.search(r"\.vorschau \{([^}]*)\}", self.rahmen, re.S)

        for was in ("position: sticky", "top: 1rem"):
            self.assertIn(was, aside.group(1), f"aside ohne {was}")
            self.assertIn(was, vorschau.group(1), f"Vorschau ohne {was}")

    def test_hoehe_und_abstand_passen_zusammen(self):
        """Was oben 1 rem Abstand hält, darf höchstens
        ``100vh - 2rem`` hoch sein – sonst liegt das untere Ende
        außerhalb des Fensters und der letzte Absatz einer langen
        Mail ist nicht erreichbar."""
        regel = re.search(r"\.vorschau \{[^}]*\}", self.rahmen, re.S).group(0)

        self.assertIn("max-height: calc(100vh - 2rem)", regel)

    def test_auf_einem_schmalen_bildschirm_nicht(self):
        """Dort steht die Vorschau unter der Liste; mitlaufen wäre
        sinnlos und klebte nur im Weg."""
        schmal = re.search(
            r"@media \(max-width: 55rem\) \{\{?\s*\.vorschau \{([^}]*)\}",
            self.rahmen, re.S)

        self.assertIsNotNone(schmal, "keine schmale Regel für .vorschau")
        self.assertIn("position: static", schmal.group(1))


class TrefferBleibtImBlickTest(unittest.TestCase):
    """Nach dem Klick steht der Treffer da, wo man ihn angeklickt hat."""

    def setUp(self):
        self.zeile = seiten._zeile(
            _Treffer("f3a9c1d5e7b20486aa11", "Rückfrage zur Aufstellung"),
            "rechnung", 1)

    def test_die_zeile_traegt_eine_sprungmarke(self):
        treffer = re.search(r'<li id="(t-[0-9a-f]+)"', self.zeile)

        self.assertIsNotNone(
            treffer, f"Keine Sprungmarke an der Zeile: {self.zeile}")

    def test_und_der_link_zeigt_auf_sie(self):
        """**Beides muss zusammenpassen.** Eine Marke, auf die niemand
        zeigt, bewirkt nichts – und ein Ziel ohne Marke lädt die Seite
        und beginnt oben."""
        marke = re.search(r'<li id="(t-[0-9a-f]+)"', self.zeile).group(1)

        self.assertIn(f'#{marke}"', self.zeile)

    def test_zwei_treffer_bekommen_zwei_marken(self):
        """Eine doppelte Kennung im Dokument wäre ungültiges HTML, und
        der Browser spränge zur erstbesten."""
        eins = seiten._zeile(_Treffer("aaaa1111bbbb2222cccc", "Erste"), "", 1)
        zwei = seiten._zeile(_Treffer("dddd3333eeee4444ffff", "Zweite"), "", 1)

        marke_eins = re.search(r'id="(t-[0-9a-f]+)"', eins).group(1)
        marke_zwei = re.search(r'id="(t-[0-9a-f]+)"', zwei).group(1)

        self.assertNotEqual(marke_eins, marke_zwei)

    def test_die_sprungmarke_bekommt_luft_nach_oben(self):
        """Sonst klebt der Treffer nach dem Laden am Fensterrand, und
        man sieht nicht mehr, dass darüber noch Liste ist."""
        rahmen = seiten.rechtliches()

        self.assertIn("scroll-margin-top", rahmen)

    def test_aber_ohne_weiches_rollen(self):
        """**Eine Animation bei jedem Klick wäre ein Zappeln.** Und
        bei fünfzig Treffern je Seite rollte sie manchmal über die
        halbe Liste."""
        rahmen = seiten.rechtliches()

        self.assertNotIn("scroll-behavior: smooth", rahmen)

    def test_der_gewaehlte_treffer_bleibt_erkennbar(self):
        """Die Marke darf die Hervorhebung nicht verdrängen – sonst
        weiß niemand, wozu die Mail rechts gehört."""
        zeile = seiten._zeile(
            _Treffer("f3a9c1d5e7b20486aa11", "Rückfrage"), "", 1,
            offen="f3a9c1d5e7b20486aa11")

        self.assertIn('class="offen"', zeile)


if __name__ == "__main__":
    unittest.main()
