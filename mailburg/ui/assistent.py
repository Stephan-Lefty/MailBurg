"""Die Ersteinrichtung: Archiv anlegen, Postfächer eintragen.

Wer MailBurg zum ersten Mal startet, hat weder Archiv noch Konten. Genau
das ist der Teil, den bisher nur die Kommandozeile konnte – und niemand
tippt freiwillig ``konten hinzufuegen --server … --port 143 --starttls``.

Drei Schritte, mehr nicht: Wohin kommt das Archiv, welche Postfächer, und
dann läuft es. Was Thunderbird oder Evolution schon wissen, wird übernommen;
die Passwörter gibt der Anwender einmal ein, sie wandern in den
Schlüsselbund.
"""

from __future__ import annotations

import json
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QCheckBox,
    QDialog,
    QDialogButtonBox,
    QComboBox,
    QFileDialog,
    QFormLayout,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QStyle,
    QRadioButton,
    QScrollArea,
    QSpinBox,
    QVBoxLayout,
    QWidget,
    QWizard,
    QWizardPage,
)

from mailburg import APP_NAME, QUELLTEXT_URL
from mailburg.core import accounts, orte, sprache
from mailburg.core.accounts import Konto, Kontenliste
from mailburg.core.archive import Archive, ArchiveError, Mode
from mailburg.core.krypto import KryptoFehler
from mailburg.core.retention import QUELLEN, Jurisdiction
from mailburg.ui import bilder, farben
from mailburg.ui.arbeit import Anmeldeprobe, Läufer, alle_abbrechen
from mailburg.ui.zeitplan import Zeitplanwahl


def _schluesselbund_satz() -> str:
    """Benennt den Schlüsselbund beim Namen, statt ihn zu umschreiben.

    Wer wissen will, wo sein Passwort gelandet ist, sucht nach einem
    Programm in seinem Menü – nicht nach »dem Schlüsselbund des Systems«.
    """
    name = accounts.schluesselbund_name()
    if not name:
        # Den Grund nennen, nicht bloß die Folge: Fehlt das Paket
        # keyring, ist »auf diesem Rechner nicht erreichbar« schlicht
        # falsch - der Rechner hat einen, MailBurg wurde nur ohne den
        # passenden Zusatz installiert.
        return f"<b>nirgends</b>: {accounts.schluesselbund_lage()[1]}"
    return f"in die <b>{name}</b>"


def sichtbarkeit_anbieten(feld: QLineEdit) -> None:
    """Rüstet ein Passwortfeld mit einer Umschaltung auf Klartext aus.

    App-Passwörter sind lange Zeichenfolgen ohne Sinn, die man aus einer
    Weboberfläche abschreibt. Sie blind einzutippen und danach nur zu
    erfahren, dass die Anmeldung nicht klappte, ist eine Zumutung –
    besonders, weil man den Fehler nicht findet.

    Die Umschaltung sitzt im Feld selbst und nicht daneben: So bleibt sie
    dem Auge nahe an der Stelle, um die es geht, und braucht keinen Platz
    in einer ohnehin engen Zeile.
    """
    from PySide6.QtGui import QIcon

    zeigen = QIcon.fromTheme("view-visible")
    verbergen = QIcon.fromTheme("view-hidden")

    if zeigen.isNull() or verbergen.isNull():
        # Ohne Symbolthema – etwa unter Windows – tut es ein Wort. Besser
        # als eine Schaltfläche, die man nicht sieht.
        zeigen = QIcon()
        verbergen = QIcon()

    aktion = feld.addAction(zeigen, QLineEdit.TrailingPosition)
    aktion.setToolTip("Passwort anzeigen")
    if zeigen.isNull():
        aktion.setText("Zeigen")

    def umschalten() -> None:
        versteckt = feld.echoMode() == QLineEdit.Password
        feld.setEchoMode(QLineEdit.Normal if versteckt else QLineEdit.Password)
        aktion.setIcon(verbergen if versteckt else zeigen)
        aktion.setToolTip("Passwort verbergen" if versteckt else "Passwort anzeigen")
        if zeigen.isNull():
            aktion.setText("Verbergen" if versteckt else "Zeigen")

    aktion.triggered.connect(umschalten)


class PasswortNachfrage(QDialog):
    """Fragt nach einem Passwort, wenn die Anmeldung nicht geklappt hat.

    Eine Warnung, die man nur wegklicken kann, lässt den Anwender ratlos
    zurück: Er weiß, dass es nicht ging, aber der Weg zurück ins Feld ist
    seine Sache. Hier kann er es gleich richtigstellen – oder das Postfach
    für diesmal auslassen und später nachholen.
    """

    def __init__(self, konto: Konto, grund: str, eltern=None) -> None:
        super().__init__(eltern)
        self.setWindowTitle("Anmeldung nicht möglich")
        self.setMinimumWidth(560)

        kopf = QLabel(
            f"<b>{konto.name}</b> lässt sich nicht abrufen."
        )
        kopf.setTextFormat(Qt.RichText)

        erklaerung = QLabel(grund)
        erklaerung.setWordWrap(True)
        erklaerung.setEnabled(False)

        rat = QLabel(self._rat(konto, grund))
        rat.setWordWrap(True)
        rat.setTextFormat(Qt.RichText)
        rat.setOpenExternalLinks(True)

        self.passwort = QLineEdit()
        self.passwort.setEchoMode(QLineEdit.Password)
        self.passwort.setPlaceholderText("Passwort erneut eingeben")
        self.passwort.setAccessibleName(f"Passwort für {konto.name}")
        sichtbarkeit_anbieten(self.passwort)
        self.passwort.returnPressed.connect(self.accept)

        knoepfe = QDialogButtonBox()
        self.erneut = knoepfe.addButton(
            "Erneut versuchen", QDialogButtonBox.AcceptRole
        )
        self.ueberspringen = knoepfe.addButton(
            "Dieses Postfach auslassen", QDialogButtonBox.RejectRole
        )
        knoepfe.accepted.connect(self.accept)
        knoepfe.rejected.connect(self.reject)

        aufbau = QVBoxLayout(self)
        aufbau.addWidget(kopf)
        aufbau.addWidget(erklaerung)
        aufbau.addSpacing(8)
        aufbau.addWidget(rat)
        aufbau.addSpacing(8)
        aufbau.addWidget(self.passwort)
        aufbau.addWidget(knoepfe)

    @staticmethod
    def _rat(konto: Konto, grund: str) -> str:
        """Ein Hinweis, der zum Fehler passt – keine allgemeine Belehrung."""
        if not grund:
            return ""

        if "abgelehnt" in grund or "AUTHENTICATIONFAILED" in grund.upper():
            anbieter = konto.server.lower()

            # **Microsoft steht für sich.** Bis zum 21.09.2026 bekam es
            # denselben Rat wie Gmail: »Sie brauchen ein App-Passwort.«
            # Bei Microsoft gibt es die aber nicht mehr – die Anmeldung
            # mit Passwort ist für IMAP abgeschaltet. Wer dem Rat folgte,
            # suchte in den Sicherheitseinstellungen nach etwas, das dort
            # nicht mehr existiert, und hatte keinen Hinweis auf den
            # einzigen Weg, der bleibt.
            # Die Erkennung liegt bei der IMAP-Quelle – eine zweite
            # Liste hier würde irgendwann von jener abweichen.
            from mailburg.sources.imap import _ist_microsoft

            if _ist_microsoft(konto.server):
                return (
                    "Microsoft nimmt für den Abruf von außen <b>kein "
                    "Passwort</b> mehr an – auch kein App-Passwort, die gibt "
                    "es dort nicht mehr. Der einzige Weg ist die Anmeldung "
                    "per OAuth2: im Fenster <i>Postfächer</i> der Knopf "
                    "<i>Anmelden …</i>. Was dafür einmalig beim Anbieter zu "
                    "registrieren ist, steht in <tt>docs/oauth2.md</tt>."
                )

            # **Zwei Wege, nicht einer.** Der Rat nannte lange nur das
            # App-Passwort und verschwieg, dass MailBurg sich bei Google
            # auch per OAuth2 anmelden kann. Das App-Passwort bleibt der
            # kürzere Weg und steht deshalb zuerst.
            if "gmail" in anbieter or "google" in anbieter:
                return (
                    "Google lässt das Kennwort der Weboberfläche für den "
                    "Zugriff von außen nicht zu. Sie brauchen ein eigens "
                    "erzeugtes <b>App-Passwort</b> aus den Sicherheits"
                    "einstellungen Ihres Kontos – das ist der kürzere Weg. "
                    "Alternativ meldet MailBurg sich per OAuth2 an: im "
                    "Fenster <i>Postfächer</i> der Knopf <i>Anmelden …</i>, "
                    "siehe <tt>docs/oauth2.md</tt>."
                )

            if any(name in anbieter for name in ("gmx", "web.de")):
                return (
                    "Dieser Anbieter lässt das Kennwort der Weboberfläche für "
                    "den Zugriff von außen nicht zu. Sie brauchen ein eigens "
                    "erzeugtes <b>App-Passwort</b> aus den Sicherheits"
                    "einstellungen Ihres Kontos."
                )
            if konto.ist_lokale_bruecke:
                return (
                    "Bei einem Brückenprogramm wie der Proton Mail Bridge gilt "
                    "<b>nicht</b> das Passwort Ihres Kontos beim Anbieter, "
                    "sondern das, welches die Brücke selbst anzeigt."
                )
            return (
                "Der Server hat Benutzernamen oder Passwort abgelehnt. Prüfen "
                "Sie beides – mit dem Auge rechts im Feld können Sie das "
                "Passwort im Klartext sehen."
            )

        if "Keine Verbindung" in grund:
            return (
                "Der Server war nicht erreichbar. Das kann an der "
                "Internetverbindung liegen, an einem Tippfehler im Servernamen "
                "– oder daran, dass ein Brückenprogramm gerade nicht läuft."
            )

        if "Zertifikat" in grund:
            return (
                "Das ist kein Passwortproblem. Sie können hier abbrechen und "
                "das Postfach von Hand mit dem vorgeschlagenen Servernamen "
                "eintragen."
            )
        return ""


class WillkommenSeite(QWizardPage):
    def __init__(self) -> None:
        super().__init__()
        self.setTitle("Willkommen")
        self.setSubTitle(
            f"{APP_NAME} archiviert Ihre E-Mail an einem Ort, den Sie "
            f"bestimmen, und macht sie durchsuchbar."
        )

        # Das Banner gehört hierher, nicht in eine Ecke: Wer ein Programm
        # zum ersten Mal startet, soll sehen, dass er beim richtigen ist.
        self.banner = QLabel()
        self.banner.setAlignment(Qt.AlignCenter)
        bild = bilder.banner(520)
        if bild is not None:
            self.banner.setPixmap(bild)
        else:
            self.banner.hide()

        text = QLabel(
            "<p>In zwei Schritten ist alles eingerichtet: <b>wohin</b> Ihr "
            "Archiv kommt und <b>welche Postfächer</b> hinein sollen.</p>"

            "<p style='margin-top:14px'><b>Ihre Postfächer werden nur "
            "gelesen.</b> Mehr nicht. MailBurg löscht dort nichts, verschiebt "
            "nichts und markiert nichts als gelesen. In Ihrem Mailprogramm "
            "sieht hinterher alles aus wie vorher; was ungelesen war, ist es "
            "weiterhin. Und sollten Sie MailBurg eines Tages nicht mehr "
            "verwenden, finden Sie Ihre Postfächer unverändert vor.</p>"

            "<p><b>Wohin Ihre Post geht,</b> bestimmen Sie gleich selbst: auf "
            "die Platte im Rechner, auf eine externe Platte oder in Ihre "
            "eigene Nextcloud.</p>"
            "<p>Die Cloud ist dabei ausdrücklich vorgesehen und keine "
            "Notlösung. Jede Mail ist eine eigene Datei, und was einmal "
            "abgelegt ist, ändert sich nie wieder – das ist ja der Sinn "
            "eines Archivs. Ihre Cloud muss jede Mail deshalb genau einmal "
            "übertragen und danach nie wieder anfassen. Programme, die alles "
            "in eine einzige große Datei schreiben, müssen die bei jeder "
            "neuen Nachricht erneut abgleichen.</p>"
            "<p><b>Was nicht passiert:</b> MailBurg baut Verbindungen "
            "ausschließlich zu Ihren eigenen Mailservern auf, um die Post "
            "abzuholen. Sonst zu niemandem. Es gibt keine Anmeldung bei uns, "
            "keinen Lizenzschlüssel und keine Kennnummer, unter der Sie "
            "irgendwo geführt würden. Es wird auch nicht gezählt, wie oft Sie "
            "das Programm öffnen oder wonach Sie suchen, und es werden keine "
            "Fehlerberichte verschickt.</p>"
            "<p><b>Auch nicht nach Aktualisierungen.</b> Viele Programme "
            "fragen beim Start beim Hersteller nach, ob es eine neuere "
            "Fassung gibt. Das klingt harmlos, ist aber ein regelmäßiger "
            "Anruf, bei dem Ihr Rechner verrät, dass und wann jemand das "
            "Programm benutzt – mitsamt Ihrer Internetadresse. MailBurg tut "
            "das nicht. Der Preis dafür: Sie erfahren von neuen Fassungen "
            "nicht von selbst, sondern müssen gelegentlich nachsehen.</p>"
            f"<p><b>Transparenz ist uns wichtig:</b> Der gesamte "
            f"{farben.verweis(QUELLTEXT_URL, 'Quelltext')} ist offen einsehbar – "
            f"wer nachprüfen möchte, was das Programm tut, kann es tun, und "
            f"wer es selbst nicht kann, kann jemanden fragen, der es kann. "
            f"Das ist der Unterschied zu einem Versprechen.</p>"

            "<p><b>Sie bleiben unabhängig.</b> Jede Mail liegt einzeln im "
            "Archiv, in dem Format, in dem Mails nun einmal gespeichert "
            "werden. Auch ohne MailBurg kommen Sie an jede einzelne heran – "
            "mit jedem Mailprogramm, das <i>.eml</i>-Dateien öffnen kann. Sie "
            "sind an dieses Programm nicht gebunden.</p>"

            f"<p><b>Ihre Passwörter</b> brauchen wir, um die Postfächer "
            f"abzurufen – sonst nichts. Sie kommen {_schluesselbund_satz()}, "
            f"also dorthin, wo auch Ihr Mailprogramm seine Passwörter "
            f"aufbewahrt. In keine Datei, die man kopieren könnte, und schon "
            f"gar nicht ins Internet.</p>"

            "<p style='margin-top:14px'><i>Sie haben schon ein Archiv? Geben "
            "Sie im nächsten Schritt dessen Ordner an – MailBurg erkennt es "
            "und verwendet es weiter.</i></p>"
        )
        text.setWordWrap(True)
        text.setTextFormat(Qt.RichText)
        # Ohne das wäre der Verweis nur blauer Text: Qt öffnet Adressen im
        # Browser erst, wenn man es ausdrücklich erlaubt.
        text.setOpenExternalLinks(True)
        text.setTextInteractionFlags(
            Qt.TextBrowserInteraction | Qt.TextSelectableByMouse
        )

        rollbar = QScrollArea()
        rollbar.setWidget(text)
        rollbar.setWidgetResizable(True)
        rollbar.setFrameShape(QScrollArea.NoFrame)
        # **Der Rollbalken bleibt sichtbar.** Auf 1280 x 800 - keine
        # seltene Größe, viele ältere Notebooks haben sie - passt dieser
        # Text nicht auf eine Seite. Qt blendet den Balken dann zwar ein,
        # aber so zurückhaltend, dass man ihn übersieht: Der Text wirkt
        # zu Ende, und wer nicht scrollt, erfährt nie, dass MailBurg
        # nichts nach Hause meldet und die Passwörter im Schlüsselbund
        # liegen. Ausgerechnet das, wofür dieser Text da ist.
        #
        # Gekürzt wird er nicht - die Ausführlichkeit ist Absicht. Also
        # muss sichtbar sein, dass es weitergeht (2026-08-28).
        rollbar.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOn)

        aufbau = QVBoxLayout(self)
        aufbau.addWidget(self.banner)
        aufbau.addWidget(rollbar, 1)

    def validatePage(self) -> bool:
        """Was fehlt, kommt hier zur Sprache – vor allem anderen.

        **Die beste Stelle im ganzen Programm.** Wer MailBurg zum
        ersten Mal startet, soll nicht auf halbem Weg merken, dass
        die Hälfte nicht geht – und schon gar nicht erst Wochen
        später, wenn eine eingescannte Rechnung unauffindbar bleibt.

        Am 2026-11-25 richtete Stephan MailBurg auf einem frischen
        GuideOS ein und stolperte nacheinander über drei fehlende
        Pakete, jedes an einer anderen Stelle und jedes mit einem
        Befehl zum Abtippen. Seine Vorgabe danach: *»Das muss an jeder
        Stelle, wo was nachinstalliert werden muss, gleich sein.«*

        **Ein »Nein« hält hier niemanden auf.** Wer abbricht, kommt
        trotzdem weiter: Ohne Texterkennung ist MailBurg benutzbar,
        nur eingescannte PDF bleiben unauffindbar. Der Dialog hat es
        gesagt – das ist mehr, als vorher geschah.
        """
        from mailburg.ui.nachruesten import fehlendes_nachruesten

        fehlendes_nachruesten(self)
        return True


def ist_archiv(ordner: Path) -> bool:
    """Liegt in diesem Ordner schon ein Archiv?

    Am ``archive.json`` erkannt und nicht über ``Archive.open()``: Die
    Frage stellt sich, bevor irgendetwas geöffnet wird, und ein
    verschlüsseltes Archiv verlangte sonst hier schon das Passwort.
    """
    return (ordner / "archive.json").is_file()


def zielordner(gewaehlt: Path) -> Path:
    """Welcher Ordner aus der Wahl des Anwenders wirklich wird.

    **Ein vorhandenes Archiv bleibt, wie es ist.** Das war der Fehler,
    den joka63 am 2026-12-02 aus einer frischen NixOS-Installation
    gemeldet hat:

        Jetzt ist es unmöglich (geworden?), einen Ordner mit einem
        anderen Namen als »Mailarchiv« auszuwählen. Aus z.B.
        $HOME/Archiv/E-Mails macht MailBurg immer
        $HOME/Archiv/E-Mails/Mailarchiv.

    Die Regel »nicht leer, also einen Unterordner anlegen« ist für
    sich richtig – sie verhindert, dass jemand aus Versehen sein
    ganzes Benutzerverzeichnis zum Archiv macht. Nur ist ein
    vorhandenes Archiv eben auch nicht leer, und dann griff sie
    falsch.

    **Schlimmer als der umbenannte Ordner:** Dadurch wurde die
    Weiterverwenden-Frage unerreichbar. Sie steht in
    ``validatePage()`` und prüft, ob im Ziel ein ``archive.json``
    liegt – nur zeigte das Ziel da längst auf den neuen Unterordner.
    Der Assistent sagt auf der ersten Seite zu: *»Sie haben schon ein
    Archiv? Geben Sie im nächsten Schritt dessen Ordner an – MailBurg
    erkennt es und verwendet es weiter.«* Über den Knopf ging genau
    das nicht mehr; nur wer den Pfad von Hand eintippte, kam durch.

    *Eine Zusage, die der Code nicht hält, ist schlimmer als eine
    fehlende Funktion* – sie schickt den Anwender auf einen Weg, den
    es nicht gibt.
    """
    if ist_archiv(gewaehlt):
        return gewaehlt
    # Wer einen leeren Ordner wählt, meint ihn selbst. Wer sein
    # Benutzerverzeichnis wählt, meint das sicher nicht – dort kommt
    # ein Unterordner hinein.
    if gewaehlt == Path.home() or any(gewaehlt.iterdir()):
        return gewaehlt / orte.VORGABENAME
    return gewaehlt


class ArchivSeite(QWizardPage):
    """Wohin das Archiv kommt und nach welchen Regeln es geführt wird."""

    def __init__(self) -> None:
        super().__init__()
        self.setTitle("Das Archiv")
        self.setSubTitle("Wo sollen Ihre Mails liegen?")

        # Was tatsächlich zur Verfügung steht, statt eines einzelnen
        # Vorschlags: Dass der Ort frei wählbar ist, sieht man einem
        # Eingabefeld nicht an – und was hinter »Auswählen…« steckt,
        # erfährt nur, wer daraufklickt.
        self.orte = orte.vorschlagen()
        self.ortswahl = QComboBox()
        self.ortswahl.setAccessibleName("Ablageort")
        for ort in self.orte:
            beschriftung = ort.beschriftung
            if ort.freier_platz:
                beschriftung += f"   ({ort.freier_platz})"
            self.ortswahl.addItem(beschriftung, ort)
        self.ortswahl.addItem("Anderer Ordner …", None)
        self.ortswahl.currentIndexChanged.connect(self._ort_gewaehlt)

        self.pfad = QLineEdit()
        self.pfad.setPlaceholderText("noch nichts gewählt")
        self.pfad.setText(str(self.orte[0].pfad) if self.orte else str(Path.home()))
        # Damit Vorlesehilfen etwas anzusagen haben.
        self.pfad.setAccessibleName("Ort des Archivs")

        # **Er sah aus wie ein Beiwerk und ist der Hauptweg.** Ein
        # Anwender aus dem Linux-Guides-Forum hat ihn beim ersten
        # Einrichten fast übersehen. Das ist gravierender, als es klingt:
        # Wo das Archiv liegt, ist die wichtigste Entscheidung des ganzen
        # Assistenten – und wer den Knopf nicht findet, nimmt den
        # Vorschlag, statt zu wählen.
        #
        # Ein Symbol und ein deutlicherer Text kosten nichts. Als
        # Vorgabeknopf der Seite wird er außerdem hervorgehoben
        # dargestellt.
        blaettern = QPushButton("Ordner auswählen …")
        blaettern.setIcon(
            self.style().standardIcon(QStyle.SP_DirOpenIcon)
        )
        blaettern.setDefault(True)
        blaettern.setToolTip(
            "Einen anderen Ordner für das Archiv wählen"
        )
        blaettern.clicked.connect(self._waehlen)

        zeile = QHBoxLayout()
        zeile.addWidget(self.pfad, 1)
        zeile.addWidget(blaettern)


        self.platzhinweis = QLabel()
        self.platzhinweis.setWordWrap(True)
        self.platzhinweis.hide()

        # **Warum »Weiter« grau ist.** Das Archiv soll bewusst platziert
        # werden, deshalb legt MailBurg keinen Ordner von sich aus an -
        # wer zwanzig Jahre Post irgendwohin legt, soll diesen Ort
        # ausgewählt haben. Nur sah man dem toten Knopf das nicht an: Im
        # Feld stand ein Pfad, der Knopf blieb grau, und der naheliegende
        # Schluss war "das Programm ist kaputt". Am 2026-08-27 unter
        # Windows aufgefallen, wo der vorgeschlagene Ordner regelmäßig
        # noch nicht existiert.
        self.ordnerhinweis = QLabel()
        self.ordnerhinweis.setWordWrap(True)
        self.ordnerhinweis.hide()
        self.pfad.textChanged.connect(self._ordner_pruefen)

        hinweis = QLabel(
            "<p>Eine interne Platte, eine externe Platte oder ein Ordner, den "
            "Nextcloud abgleicht – alles möglich. Sie können das Archiv "
            "später auch verschieben; MailBurg findet es wieder.</p>"
            "<p><b>Was in diesem Ordner entsteht:</b> ein Unterordner "
            "<i>mail</i> mit Ihren Nachrichten, nach Monaten sortiert, und "
            "ein Unterordner <i>meta</i> mit dem Protokoll darüber, was wann "
            "aufgenommen wurde. Sonst nichts.</p>"
            "<p><b>Dieser Ordner braucht eine Sicherung.</b> Solange Ihre "
            "Post auch noch im Postfach liegt, wäre ein Plattendefekt "
            "ärgerlich. Sobald Sie aber anfangen, das Postfach zu entlasten, "
            "ist dieses Archiv die <i>einzige</i> Kopie – und dann hängt "
            "alles an einer einzigen Platte.</p>"
            "<p>Deshalb: möglichst nicht auf derselben Platte wie das "
            "System, und in jedem Fall regelmäßig woandershin sichern. Der "
            "Suchindex gehört nicht dazu – der liegt getrennt und lässt sich "
            "jederzeit aus dem Archiv neu erzeugen.</p>"
        )
        hinweis.setWordWrap(True)
        hinweis.setTextFormat(Qt.RichText)

        self.privat = QRadioButton("Privatarchiv")
        self.privat.setChecked(True)
        self.geschaeftlich = QRadioButton("Geschäftsarchiv")

        privat_text = QLabel(
            "Für Ihre eigene Post. Keine Aufbewahrungsfristen, löschen "
            "können Sie jederzeit. Das entspricht der Rechtslage: Wer "
            "ausschließlich eigene Mails archiviert, unterliegt der DSGVO "
            "gar nicht."
        )
        geschaeft_text = QLabel(
            "Für geschäftliche Post. Jeder Vorgang wird protokolliert und "
            "die Kette der Einträge gegen nachträgliche Änderungen "
            "gesichert; gelöscht wird nur mit Vermerk, und "
            "Aufbewahrungsfristen bremsen zu frühes Löschen.\n\n"
            "MailBurg unterstützt damit einen revisionssicheren Betrieb – "
            "herstellen kann ihn keine Software allein. Dazu gehören eine "
            "Verfahrensdokumentation und geregelte Abläufe bei Ihnen im "
            "Betrieb. Wer etwas anderes verspricht, macht Sie angreifbar."
        )
        for beschriftung in (privat_text, geschaeft_text):
            beschriftung.setWordWrap(True)
            beschriftung.setIndent(24)
            beschriftung.setEnabled(False)

        self.rechtsraum = QComboBox()
        for gebiet, name in (
            (Jurisdiction.DE, "Deutschland"),
            (Jurisdiction.AT, "Österreich"),
            (Jurisdiction.CH, "Schweiz"),
        ):
            self.rechtsraum.addItem(name, gebiet)
        self.rechtsraum.setEnabled(False)
        self.rechtsraum.setAccessibleName("Rechtsraum für die Aufbewahrungsfristen")

        # Die Fundstelle zum gewählten Recht, damit niemand unserer
        # Zusammenfassung glauben muss. Amtliche Quellen, keine
        # Kanzleiseiten.
        self.quelle = QLabel()
        self.quelle.setOpenExternalLinks(True)
        self.quelle.setTextFormat(Qt.RichText)
        self.quelle.setWordWrap(True)
        self.quelle.setIndent(4)
        self.rechtsraum.currentIndexChanged.connect(self._quelle_erneuern)

        fristen = QFormLayout()
        fristen.addRow("Fristen nach dem Recht von:", self.rechtsraum)
        fristen.addRow("", self.quelle)
        self.geschaeftlich.toggled.connect(self.rechtsraum.setEnabled)
        self.geschaeftlich.toggled.connect(self.quelle.setEnabled)
        self.quelle.setEnabled(False)

        art = QGroupBox("Wofür ist das Archiv?")
        innen = QVBoxLayout(art)
        innen.addWidget(self.privat)
        innen.addWidget(privat_text)
        innen.addWidget(self.geschaeftlich)
        innen.addWidget(geschaeft_text)
        innen.addLayout(fristen)

        # **Nicht vorangekreuzt.** Verschlüsselung ist die richtige Wahl
        # für ein Archiv, das aus dem Haus geht - und die falsche für
        # jemanden, der beim Einrichten schnell weiterklickt und Jahre
        # später vor einem Passwort steht, das er nie bewusst vergeben
        # hat. Wer sie einschaltet, soll das gemeint haben.
        self.verschluesseln = QCheckBox("Das Archiv verschlüsseln (neu)")
        self.verschluesseln.setAccessibleName("Archiv verschlüsseln")
        verschluesselung_text = QLabel(
            "Sinnvoll, wenn das Archiv auf einer externen Platte liegt, in "
            "eine Cloud gesichert wird oder auf einem Server steht. Sie "
            "vergeben gleich ein Passwort und bekommen einen Notschlüssel "
            "zum Ausdrucken.\n\n"
            "Ohne eines von beidem kommt niemand mehr an die Mails, auch "
            "der Hersteller nicht. Und nachträglich lässt sich ein Archiv "
            "nicht verschlüsseln.\n\n"
            "Neu in dieser Fassung und im Alltag noch nicht erprobt: Legen "
            "Sie damit vorerst kein Archiv an, dessen Mails Sie nicht auch "
            "anderswo noch haben."
        )
        verschluesselung_text.setWordWrap(True)
        verschluesselung_text.setIndent(24)

        schutz = QGroupBox("Schutz")
        schutz_innen = QVBoxLayout(schutz)
        schutz_innen.addWidget(self.verschluesseln)
        schutz_innen.addWidget(verschluesselung_text)

        inhalt = QWidget()
        innen = QVBoxLayout(inhalt)
        innen.setContentsMargins(0, 0, 12, 0)
        innen.addWidget(QLabel("Wo soll das Archiv liegen?"))
        innen.addWidget(self.ortswahl)
        innen.addWidget(self.pfad_beschriftung())
        innen.addLayout(zeile)
        innen.addWidget(self.ordnerhinweis)
        innen.addWidget(self.platzhinweis)
        innen.addWidget(hinweis)
        innen.addSpacing(12)
        innen.addWidget(art)
        innen.addSpacing(12)
        innen.addWidget(schutz)
        innen.addStretch()

        # Wie auf der Willkommensseite: Lieber rollen als abschneiden.
        # Ortsauswahl, Erklärung, Betriebsart und Fundstelle zusammen
        # brauchen mehr Höhe, als ein Fenster vernünftigerweise hat.
        rollbar = QScrollArea()
        rollbar.setWidget(inhalt)
        rollbar.setWidgetResizable(True)
        rollbar.setFrameShape(QScrollArea.NoFrame)
        # Wie auf der Willkommensseite: sichtbar, dass es weitergeht.
        rollbar.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOn)
        rollbar.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

        aufbau = QVBoxLayout(self)
        aufbau.setContentsMargins(0, 0, 0, 0)
        aufbau.addWidget(rollbar)

        self._quelle_erneuern()
        self.registerField("archivpfad*", self.pfad)

        # Einmal von Hand: Der Hinweis hängt sonst an einem Wechsel, und
        # der findet für die Vorauswahl nie statt - ausgerechnet dort, wo
        # er am nötigsten ist.
        if self.orte:
            self._ort_gewaehlt(0)

    def _quelle_erneuern(self) -> None:
        """Zeigt die Vorschrift, nach der gerechnet wird."""
        gebiet = self.rechtsraum.currentData()
        bezeichnung, adresse = QUELLEN[gebiet]
        self.quelle.setText(
            f"Maßgeblich ist {farben.verweis(adresse, bezeichnung)}. "
            f"MailBurg rechnet danach – entscheiden müssen Sie oder Ihre "
            f"Steuerberatung."
        )

    def pfad_beschriftung(self) -> QLabel:
        beschriftung = QLabel("Vollständiger Pfad:")
        beschriftung.setBuddy(self.pfad)
        return beschriftung

    def _ordner_pruefen(self, text: str) -> None:
        """Sagt, wenn der gewählte Ordner noch nicht existiert.

        Ohne Vorwurf und ohne Ausrufezeichen: Es ist kein Fehler, einen
        Ordner noch nicht angelegt zu haben. Es muss nur dastehen.
        """
        wo = text.strip()
        if wo and not Path(wo).expanduser().is_dir():
            self.ordnerhinweis.setText(
                "Diesen Ordner gibt es noch nicht. Wählen Sie über "
                "<i>Auswählen …</i> einen vorhandenen aus oder legen Sie ihn "
                "dort an – erst dann geht es weiter."
            )
            self.ordnerhinweis.setTextFormat(Qt.RichText)
            self.ordnerhinweis.show()
        else:
            self.ordnerhinweis.hide()

    def _ort_gewaehlt(self, stelle: int) -> None:
        ort = self.ortswahl.itemData(stelle)
        if ort is None:
            # "Anderer Ordner …" - dann gleich den Dateidialog öffnen.
            self._waehlen()
            return

        self.pfad.setText(str(ort.pfad))

        if ort.auf_systemplatte:
            self.platzhinweis.setText(
                "<b>Das liegt auf derselben Platte wie Ihr System.</b> Geht "
                "sie kaputt, sind Rechner und Archiv zugleich weg. Eine "
                "zweite Platte oder Ihre Cloud wäre sicherer – und in jedem "
                "Fall braucht das Archiv eine Sicherung."
            )
            self.platzhinweis.setTextFormat(Qt.RichText)
            self.platzhinweis.show()
            return

        if ort.eng:
            self.platzhinweis.setText(
                f"<b>Wenig Platz:</b> Dort sind nur noch {ort.freier_platz.split(' von')[0]}. "
                f"Ein Mailarchiv wächst über die Jahre – rechnen Sie mit "
                f"etwa der Hälfte dessen, was Ihre Postfächer belegen."
            )
            self.platzhinweis.setTextFormat(Qt.RichText)
            self.platzhinweis.show()
        elif ort.art == "extern":
            self.platzhinweis.setText(
                "Auf einer externen Platte ist das Archiv nur erreichbar, "
                "solange sie angesteckt ist. Der Abruf im Hintergrund "
                "scheitert dann, solange sie fehlt – verloren geht dabei "
                "nichts, es wird nur nachgeholt."
            )
            self.platzhinweis.setTextFormat(Qt.RichText)
            self.platzhinweis.show()
        elif ort.art == "cloud":
            self.platzhinweis.setText(
                "Gut gewählt: In der Cloud liegt das Archiv auch dann noch, "
                "wenn dieser Rechner einmal ausfällt. Nur sollten nicht zwei "
                "Rechner gleichzeitig hineinschreiben – MailBurg verhindert "
                "das mit einer Sperre."
            )
            self.platzhinweis.setTextFormat(Qt.RichText)
            self.platzhinweis.show()
        else:
            self.platzhinweis.hide()

    def _waehlen(self) -> None:
        gewaehlt = QFileDialog.getExistingDirectory(
            self, "Ordner für das Archiv", self.pfad.text()
        )
        if gewaehlt:
            self.pfad.setText(str(zielordner(Path(gewaehlt))))

    @staticmethod
    def _archivname(ziel: Path) -> str:
        """Der Name, den der Anwender gewählt hat – nicht unserer.

        `_waehlen()` hängt an einen nicht leeren Ordner noch
        `VORGABENAME` an, damit niemand aus Versehen sein ganzes
        Benutzerverzeichnis zum Archiv macht. Das ist richtig. Falsch
        war, den *Namen* des Archivs aus diesem angehängten Teil zu
        ziehen: Wer »Gmail-Test« wählt, bekam ein Archiv namens
        »Mailarchiv« – unseren Vorgabenamen, nicht seinen.

        Sichtbar wurde es am 2026-09-22 im Zuordnungsdialog, der nur
        Namen anzeigt: Dort stand »Mailarchiv« zwischen drei echten
        Archiven, und der Anwender konnte nicht erkennen, welches sein
        Testarchiv war. Bei einer Entscheidung, vor deren Folgen
        derselbe Dialog in drei Zeilen warnt.

        Ein eigenes Namensfeld wäre die vollständige Antwort und steht
        in der TODO. Hier wird nur der Name genommen, den der Anwender
        ohnehin eingetippt hat.
        """
        if ziel.name == orte.VORGABENAME and ziel.parent != Path.home():
            # Der Elternordner ist der, den der Anwender gewählt hat.
            # Ausgenommen das Benutzerverzeichnis: »stephan« wäre kein
            # Archivname, sondern ein Kontoname.
            return ziel.parent.name
        return ziel.name

    @property
    def betriebsart(self) -> Mode:
        return Mode.GESCHAEFTLICH if self.geschaeftlich.isChecked() else Mode.PRIVAT

    @staticmethod
    def _archiv_darueber(ziel: Path) -> Path | None:
        """Liegt über dem Ziel schon ein Archiv? Dann nicht hineinbauen.

        **Ein Archiv im Archiv bringt alles durcheinander, was den
        Ordner als Ganzes nimmt.** `sicherung.packen()` liest ihn mit
        `rglob("*")` – eine Sicherung des äußeren Archivs enthielte das
        innere samt eigener Hash-Kette und eigenem Journal. Beim
        Zurückspielen wäre das ein Knäuel.

        Entstanden ist der Fall am 2026-09-21 aus zwei harmlosen Regeln,
        die zusammen etwas Unerwünschtes ergeben: Wer denselben Ordner
        ein zweites Mal wählt, findet ihn nicht mehr leer vor – dort
        liegt ja das Archiv vom ersten Mal –, und daraufhin hängt
        `_waehlen()` seinen Vorgabenamen an. Das neue Archiv landete so
        *im* alten. Zwei Archive, sieben Minuten auseinander, ineinander
        verschachtelt, und im Zuordnungsdialog nebeneinander stehend,
        als wären sie gleichwertig.

        Geprüft wird bis zur Wurzel und nicht nur eine Ebene hoch: Der
        Vorgabename kann auch von Hand ergänzt worden sein.
        """
        for oben in ziel.parents:
            if (oben / "archive.json").is_file():
                return oben
        return None

    def validatePage(self) -> bool:
        ziel = Path(self.pfad.text()).expanduser()

        darueber = self._archiv_darueber(ziel)
        if darueber is not None:
            QMessageBox.warning(
                self,
                "Archiv im Archiv",
                f"In {darueber} liegt bereits ein Archiv – {ziel} läge "
                f"darin.\n\n"
                f"Das geht nicht gut aus: Eine Sicherung des äußeren "
                f"Archivs nähme das innere mit, samt dessen Journal und "
                f"Hash-Kette.\n\n"
                f"Wählen Sie einen Ordner daneben. Wenn Sie das "
                f"vorhandene Archiv erweitern wollen, geben Sie "
                f"{darueber} selbst an.",
            )
            return False

        if (ziel / "archive.json").exists():
            antwort = QMessageBox.question(
                self,
                "Archiv vorhanden",
                f"In {ziel} liegt bereits ein Archiv.\n\n"
                f"Möchten Sie dieses weiterverwenden?",
                QMessageBox.Yes | QMessageBox.No,
            )
            if antwort == QMessageBox.Yes:
                self.wizard().archiv_pfad = ziel
                # **Auch hier die Kennung merken, nicht nur den Pfad.**
                # Sonst bleibt `archiv_kennung` leer, die Zuordnung am
                # Ende des Assistenten läuft ins Leere, und der Anwender
                # steht vor »Diesem Archiv ist kein Postfach zugeordnet«
                # – nach einer Einrichtung, die er gerade durchlaufen
                # hat.
                #
                # Am 2026-09-22 an einem echten Gmail-Konto aufgefallen.
                # Derselbe Fehler war am 2026-08-27 schon einmal da und
                # wurde nur im Anlege-Zweig behoben; dieser hier blieb
                # liegen. Zwei Wege, einer nachgezogen, der andere nicht.
                #
                # Gelesen wird aus `archive.json`, nicht über
                # `Archive.open()`: Die Kennung steht dort im Klartext,
                # und ein verschlüsseltes Archiv verlangte sonst hier
                # schon das Passwort.
                try:
                    daten = json.loads(
                        (ziel / "archive.json").read_text(encoding="utf-8")
                    )
                    self.wizard().archiv_kennung = daten.get("uuid", "")
                except (OSError, ValueError):
                    # Unlesbar? Dann scheitert gleich das Öffnen mit
                    # einer besseren Meldung als hier. Die fehlende
                    # Zuordnung ist dann das kleinere Problem.
                    pass
                return True
            return False

        if ziel.exists() and any(ziel.iterdir()):
            QMessageBox.warning(
                self,
                "Ordner nicht leer",
                f"In {ziel} liegen bereits Dateien.\n\nBitte wählen Sie einen "
                f"leeren oder einen neuen Ordner – so bleibt später "
                f"nachvollziehbar, was zum Archiv gehört und was nicht.",
            )
            return False

        passwort = ""
        if self.verschluesseln.isChecked():
            from mailburg.ui.archivpasswort import NeuesPasswortFragen

            dialog = NeuesPasswortFragen(self)
            if not dialog.exec():
                # Kein Archiv anlegen. Wer die Verschlüsselung
                # abbricht, will keines ohne - sonst hätte er das
                # Häkchen nicht gesetzt.
                return False
            passwort = dialog.passwort

        try:
            archiv = Archive.create(
                ziel,
                name=self._archivname(ziel),
                mode=self.betriebsart,
                jurisdiction=self.rechtsraum.currentData(),
                passwort=passwort,
            )
        except (ArchiveError, OSError) as exc:
            QMessageBox.critical(self, "Anlegen gescheitert", str(exc))
            return False
        except KryptoFehler as exc:
            # Fehlt »cryptography«, ist hier Schluss - und zwar bevor
            # ein halbes Archiv dasteht. Die Meldung sagt, was zu tun
            # ist.
            QMessageBox.critical(self, "Verschlüsseln nicht möglich", str(exc))
            return False

        if passwort:
            from mailburg.ui.archivpasswort import NotschluesselZeigen

            self.wizard().archiv_passwort = passwort
            NotschluesselZeigen(archiv.notschluessel, self).exec()

        # Die Kennung merken, nicht nur den Pfad: Postfächer werden ihr
        # zugeordnet, und ein Archiv auf einer externen Platte liegt
        # morgen woanders.
        self.wizard().archiv_kennung = archiv.uuid
        archiv.close()
        self.wizard().archiv_pfad = ziel
        return True


class KontoZeile(QWidget):
    """Ein Postfach im Einrichtungsschritt, mit Passwortfeld und Zustand."""

    def __init__(self, konto: Konto, gitter: QGridLayout, zeile: int) -> None:
        super().__init__()
        self.konto = konto
        self.laeufer: Läufer | None = None

        self.ankreuz = QCheckBox(konto.name)
        self.ankreuz.setChecked(True)
        self.ankreuz.setToolTip(f"{konto.benutzer} auf {konto.server}:{konto.port}")

        # Nur das zeigen, was nicht schon im Namen steht. Bei Konten aus
        # Thunderbird ist der Name die Mailadresse – sie ein zweites Mal
        # danebenzuschreiben, füllt die Zeile ohne jeden Gewinn.
        if konto.name.casefold() == konto.benutzer.casefold():
            beschreibung = f"{konto.server}:{konto.port}"
        else:
            beschreibung = f"{konto.benutzer} — {konto.server}:{konto.port}"
        if konto.ist_lokale_bruecke:
            beschreibung += "   (Brücke auf diesem Rechner)"
        self.beschreibung = QLabel(beschreibung)
        self.beschreibung.setEnabled(False)
        # Umbrechen statt überstehen: Eine lange Adresse auf einem
        # Brückenport ist breiter als manches Fenster.
        self.beschreibung.setWordWrap(True)
        # Nebeneinander bräuchten Name und Beschreibung zusammen mehr
        # Breite, als ein Fenster vernünftigerweise hat – dann steht die
        # Hälfte außerhalb, und man rollt waagerecht.
        self.beschreibung.setIndent(22)

        # **Deutlich als Eingabefeld erkennbar.** Auch das kam aus dem
        # Forum: Zwischen Ankreuzfeld und Zustandstext ging es unter.
        # Wer es nicht als Feld erkennt, klickt weiter – und steht dann
        # vor einem Abruf, der ohne Passwort nichts holt.
        self.passwort = QLineEdit()
        self.passwort.setEchoMode(QLineEdit.Password)
        self.passwort.setPlaceholderText("Passwort eingeben")
        self.passwort.setAccessibleName(f"Passwort für {konto.name}")
        self.passwort.setMinimumWidth(190)
        sichtbarkeit_anbieten(self.passwort)

        self.zustand = QLabel("")
        self.zustand.setWordWrap(True)
        self.zustand.setMinimumWidth(150)

        # **Eine Beschriftung vor dem Feld.** Ohne sie stand dort ein
        # leeres Kästchen weit rechts vom Kontonamen – ein Anwender aus
        # dem Linux-Guides-Forum hat gemeldet, dass die Passwortfelder
        # untergehen. Wer sie nicht als Eingabe erkennt, klickt weiter
        # und steht danach vor einem Abruf, der nichts holt.
        self.beschriftung = QLabel("Passwort:")
        self.beschriftung.setBuddy(self.passwort)

        # Zwei Zeilen je Postfach: oben Name, Passwort und Zustand,
        # darunter eingerückt, worum es sich handelt.
        oben = zeile * 2
        gitter.addWidget(self.ankreuz, oben, 0)
        gitter.addWidget(self.beschriftung, oben, 1)
        gitter.addWidget(self.passwort, oben, 2)
        gitter.addWidget(self.zustand, oben, 3)
        gitter.addWidget(self.beschreibung, oben + 1, 0, 1, 4)

        # **Der freie Platz gehört ganz nach unten.** Ohne diese Zeile
        # verteilt QGridLayout ihn gleichmäßig auf alle Zeilen - bei
        # einem einzigen Postfach steht der Name dann oben und die
        # Beschreibung in der Mitte des Fensters, mit einer Handbreit
        # Leere dazwischen. Am 2026-08-28 in der Windows-Fassung
        # aufgefallen, wo genau ein Postfach eingetragen war.
        # Die Dehnung wandert mit: Zeile `oben + 2` war beim vorigen
        # Postfach noch das Ende der Liste und muss zurückgenommen
        # werden, sonst klafft es mittendrin.
        gitter.setRowStretch(oben, 0)
        gitter.setRowStretch(oben + 1, 0)
        gitter.setRowStretch(oben + 2, 1)

    @property
    def gewaehlt(self) -> bool:
        return self.ankreuz.isChecked()

    def melden(self, text: str, gut: bool | None = None) -> None:
        self.zustand.setStyleSheet(farben.stil(gut))
        self.zustand.setText(text)


class KontenSeite(QWizardPage):
    """Postfächer eintragen – vorbelegt aus dem Mailprogramm, wenn möglich."""

    def __init__(self) -> None:
        super().__init__()
        self.setTitle("Ihre Postfächer")
        self.setSubTitle("Welche Postfächer sollen archiviert werden?")
        self.zeilen: list[KontoZeile] = []
        self._laeufer: list[Läufer] = []
        self._zu_zeile: dict = {}
        self._durchgewinkt = False
        self._offen = 0

        self.herkunft = QLabel()
        self.herkunft.setWordWrap(True)

        self.gitter = QGridLayout()
        # **Der freie Platz gehört nach rechts, nicht in die Mitte.**
        # Vorher dehnte sich die Namensspalte, und zwischen Postfach und
        # Passwortfeld klaffte eine Lücke über den halben Dialog – die
        # beiden gehören aber zusammen. Jetzt stehen sie nebeneinander,
        # und der Platz sammelt sich hinter der Zustandsspalte.
        self.gitter.setColumnStretch(0, 0)   # Name
        self.gitter.setColumnStretch(1, 0)   # »Passwort:«
        self.gitter.setColumnStretch(2, 0)   # das Feld
        self.gitter.setColumnStretch(3, 1)   # Zustand nimmt den Rest
        self.gitter.setVerticalSpacing(2)

        inhalt = QWidget()
        inhalt.setLayout(self.gitter)
        rollbereich = QScrollArea()
        rollbereich.setWidget(inhalt)
        rollbereich.setWidgetResizable(True)
        rollbereich.setMinimumHeight(260)
        # Waagerecht rollen zu müssen ist immer ein Fehler im Aufbau.
        rollbereich.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

        weiteres = QPushButton("Weiteres Postfach von Hand eintragen …")
        weiteres.clicked.connect(self._von_hand)

        # **Die Erklärung rollt mit.** Sie stand fest über der Liste und
        # bekam den Platz, den die Liste übrig ließ. Bei eingestellter
        # Schriftgröße war das zu wenig: Bei 16 pt brach sie nach der
        # Hälfte ab, bei 24 pt hätte sie mehr Höhe gebraucht als das
        # ganze Fenster hat - da hilft keine Größenrichtlinie mehr,
        # sondern nur Rollen.
        #
        # Ausgerechnet der Absatz, der erklärt, warum MailBurg die
        # Passwörter nicht aus Thunderbird ausliest. Wer den nicht
        # liest, hält das Nachfragen für eine Schikane.
        oben = QWidget()
        oben_aufbau = QVBoxLayout(oben)
        oben_aufbau.setContentsMargins(0, 0, 0, 0)
        oben_aufbau.addWidget(self.herkunft)
        oben_aufbau.addWidget(rollbereich, 1)

        alles = QScrollArea()
        alles.setWidget(oben)
        alles.setWidgetResizable(True)
        alles.setFrameShape(QScrollArea.NoFrame)
        alles.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

        aufbau = QVBoxLayout(self)
        aufbau.addWidget(alles, 1)
        aufbau.addWidget(weiteres)

    def initializePage(self) -> None:
        if self.zeilen:
            return
        self._aus_thunderbird_laden()

    def _aus_thunderbird_laden(self) -> None:
        """Übernimmt, was auf dem Rechner an Postfächern eingerichtet ist.

        Seit dem 2026-09-03 nicht mehr nur aus Thunderbird: Ein Anwender
        ist unter GNOME auf Evolution umgestiegen und wünschte sich, dass
        auch dessen Konten mitkommen. Welche Programme in Frage kommen,
        weiß ``uebernahme.alle_quellen()`` – damit die nächste Ergänzung
        an einer Stelle geschieht und nicht an dreien.
        """
        from mailburg.core import uebernahme

        gefunden: list[Konto] = []
        vergeben: set[str] = set()
        programme: list[str] = []

        for quelle in uebernahme.alle_quellen():
            try:
                funde = quelle.funde()
            except (FileNotFoundError, OSError):
                continue
            # Was sich nicht über IMAP abrufen lässt, wird stillschweigend
            # übergangen. Es aufzuzählen hieße, in einem Mailarchiv fremde
            # Postfächer aufzulisten - darunter Testprofile ganz anderer
            # Programme, die in MailBurg nichts verloren haben.
            brauchbar = [f for f in funde if f.brauchbar]
            uebernahme.namen_entzerren(brauchbar, vergeben)
            gefunden += [f.konto for f in brauchbar]
            if brauchbar and quelle.programm not in programme:
                programme.append(quelle.programm)

        bund = accounts.schluesselbund_name()
        ablage = (
            f"Ihre Passwörter kommen in die <b>{bund}</b>"
            if bund
            else f"<b>Achtung:</b> {accounts.schluesselbund_lage()[1]} "
                 f"Gespeichert werden sie nicht."
        )

        # »aus Thunderbird« oder »aus Thunderbird und Evolution« – wer
        # beides benutzt, soll sehen, dass beides gelesen wurde.
        woher = " und ".join(programme) if programme else "Ihrem Mailprogramm"

        if gefunden:
            text = (
                f"<p><b>{len(gefunden)} Postfächer aus {woher} "
                f"übernommen.</b> Server, Benutzername und Verschlüsselung "
                f"sind bereits eingetragen – ergänzen Sie bitte nur noch die "
                f"Passwörter.</p>"

                f"<p><b>Warum müssen Sie die Passwörter noch einmal "
                f"eingeben?</b> Weil MailBurg sie dort nicht "
                f"ausliest. Technisch ginge das – aber ein Programm, das die "
                f"Passwörter anderer Programme abgreift, verhält sich wie "
                f"Schadsoftware. Einem Archiv vertrauen Sie jahrzehntealte "
                f"Post an; dieses Vertrauen ist mehr wert als die gesparte "
                f"Tipparbeit. Übernommen haben wir deshalb nur die "
                f"Einstellungen, die in einer gewöhnlichen Textdatei stehen.</p>"

                f"<p>{ablage}. Verwendet werden sie ausschließlich, um Ihre "
                f"Post abzuholen. Jedes Postfach wird gleich einmal "
                f"ausprobiert, damit Sie sofort sehen, ob es klappt.</p>"
            )
        else:
            text = (
                "<p><b>Kein Mailprogramm gefunden, aus dem sich etwas "
                "übernehmen ließe.</b> Gesucht wurde nach Thunderbird und "
                "Evolution. Tragen Sie Ihre "
                "Postfächer bitte von Hand ein – Sie brauchen dafür den "
                "IMAP-Server Ihres Anbieters, Ihre Mailadresse und das "
                "Passwort.</p>"
                f"<p>{ablage}.</p>"
                "<p><i>Bei Gmail, GMX und Web.de genügt das Kennwort "
                "der Weboberfläche nicht – diese Anbieter verlangen ein eigens "
                "erzeugtes App-Passwort. Outlook und Microsoft 365 nehmen "
                "überhaupt kein Passwort mehr an; dort führt der Weg über "
                "<i>Postfächer → Anmelden …</i>.</i></p>"
            )
        self.herkunft.setText(text)

        for konto in gefunden:
            self._zeile_anlegen(konto)

    def _zeile_anlegen(self, konto: Konto):
        """Legt eine Zeile an und gibt sie zurück.

        Der Rückgabewert wird gebraucht, um das im Dialog eingegebene
        Passwort zu übernehmen.
        """
        zeile = KontoZeile(konto, self.gitter, len(self.zeilen))

        # Dasselbe Postfach nicht zweimal einrichten. Der Name ist frei
        # gewählt und sagt darüber nichts aus - wer beim ersten Mal "Firma"
        # eingetragen hat, bekäme es hier als "post@example.org" erneut
        # angeboten und riefe es fortan doppelt ab.
        schon_da = Kontenliste().finden_nach_postfach(konto.benutzer, konto.server)
        if schon_da is not None:
            # Nicht vorangekreuzt, aber auch nicht gesperrt: Es könnte
            # Gründe geben, dasselbe Postfach ein zweites Mal einzurichten.
            # Die Entscheidung bleibt beim Anwender, er soll sie nur nicht
            # aus Versehen treffen.
            zeile.ankreuz.setChecked(False)
            zeile.melden(f"schon als »{schon_da.name}« eingerichtet")
            zeile.bereits_da = True

        self.zeilen.append(zeile)
        return zeile

    def _von_hand(self) -> None:
        dialog = KontoDialog(self)
        if not dialog.exec():
            return

        zeile = self._zeile_anlegen(dialog.konto())

        # **Das Passwort mitnehmen.** Es steht schon im Dialog – wer es
        # dort eingetippt hat, will es nicht gleich noch einmal
        # eintippen. Ohne diese Zeile blieb das Feld in der Liste leer,
        # und beim Weitergehen kam »Für dieses Postfach fehlt noch das
        # Passwort«.
        #
        # Zusammen mit »Ohne Prüfung übernehmen« wurde daraus eine
        # Sackgasse: Postfach auslassen hieß »kein Postfach gewählt«,
        # Postfach ankreuzen hieß »Passwort fehlt«. Am 2026-08-29 unter
        # Windows gelandet, beim Anlegen eines Beispielarchivs für die
        # Anleitung.
        if zeile is not None and dialog.passwort.text():
            zeile.passwort.setText(dialog.passwort.text())

    def validatePage(self) -> bool:
        if self._durchgewinkt:
            # Die Anmeldungen laufen nebenläufig. Deshalb sagt diese
            # Methode zunächst Nein und schickt die Seite selbst weiter,
            # sobald alle Antworten da sind - und genau dieses
            # Weiterschicken landet hier ein zweites Mal. Wer das nicht
            # abfängt, prüft erneut, schickt erneut weiter, prüft erneut:
            # Die Zustandsspalte flackerte zwischen »prüfe …« und »in
            # Ordnung«, und der Mailserver bekam bei jedem Umlauf drei
            # frische Anmeldungen.
            self._durchgewinkt = False
            return True

        zu_pruefen = [z for z in self.zeilen if z.gewaehlt]
        if not zu_pruefen:
            # Schon eingerichtete Postfächer sind Grund genug weiterzugehen.
            # Es müssen ausdrücklich nicht *alle* sein: Wer acht Postfächer
            # hat, sechs eingerichtet und zwei bewusst ausgelassen, wurde
            # hier sonst festgehalten und um eine Auswahl gebeten, die er
            # gerade absichtlich nicht getroffen hat.
            fertige = [z for z in self.zeilen if getattr(z, "bereits_da", False)]
            if fertige:
                self.wizard().konten = [z.konto for z in fertige]
                return True
            # **Fragen, nicht verbieten.** »Ohne Postfach gibt es nichts
            # zu archivieren« stimmt nicht: Wer ein Archiv anlegt, um
            # ein Thunderbird-Profil oder eine Sicherung hineinzulesen,
            # braucht kein Postfach. Bis zum 2026-08-29 kam er hier
            # nicht weiter – aufgefallen, als Stephan für die Anleitung
            # ein Beispielarchiv anlegen wollte.
            antwort = QMessageBox.question(
                self,
                "Kein Postfach gewählt",
                "Ohne Postfach wird beim Abruf nichts geholt.\n\n"
                "Das kann gewollt sein – etwa für ein Archiv, in das Sie "
                "nur ein Thunderbird-Profil oder eine Sicherung "
                "einlesen. Postfächer lassen sich jederzeit nachtragen "
                "unter Einstellungen → Postfächer verwalten.\n\n"
                "Ohne Postfach fortfahren?",
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No,
            )
            if antwort == QMessageBox.Yes:
                self.wizard().konten = []
                return True
            return False

        # Ein eingerichtetes Postfach hat sein Passwort im Schlüsselbund;
        # das Eingabefeld bleibt deshalb absichtlich leer. Wer nur aufs
        # Feld schaut, hält es für vergessen und fragt danach - nach einem
        # Passwort, das MailBurg längst besitzt und schon erprobt hat.
        versorgt = [z for z in zu_pruefen if self._schon_versorgt(z)]
        neu = [z for z in zu_pruefen if z not in versorgt]

        ohne_passwort = [z for z in neu if not z.passwort.text()]
        for zeile in ohne_passwort:
            # Nicht ermahnen, sondern fragen. Wer acht Postfächer vor sich
            # hat, übersieht leicht eines - ihn dann zurückzuschicken, statt
            # ihm das Feld hinzuhalten, ist unnötige Arbeit.
            dialog = PasswortNachfrage(
                zeile.konto,
                "Für dieses Postfach fehlt noch das Passwort.",
                self,
            )
            if dialog.exec() and dialog.passwort.text():
                zeile.passwort.setText(dialog.passwort.text())
            else:
                zeile.ankreuz.setChecked(False)
                zeile.melden("ohne Passwort übergangen")
                zeile.zustand.setToolTip(
                    "Sie können dieses Postfach später über "
                    "»Postfächer verwalten« nachtragen."
                )

        zu_pruefen = [z for z in neu if z.gewaehlt and z.passwort.text()]
        if not zu_pruefen:
            # Nichts Neues zu prüfen. Sind versorgte Postfächer angekreuzt,
            # ist alles beisammen und es geht weiter.
            if any(z.gewaehlt for z in versorgt):
                self._speichern()
                return True
            return False

        # Anmeldungen laufen nebenläufig; die Seite gibt erst frei, wenn
        # alle durch sind. Sonst stünde der Anwender vor einem Fenster, das
        # sich nicht mehr rührt.
        self._offen = len(zu_pruefen)
        self._weiter_freigeben(False)
        for zeile in zu_pruefen:
            self._pruefen(zeile)
        return False

    def _pruefen(self, zeile: KontoZeile) -> None:
        zeile.melden("prüfe …")
        auftrag = Anmeldeprobe(zeile.konto, zeile.passwort.text())
        laeufer = Läufer(auftrag)
        self._laeufer.append(laeufer)

        # Gebundene Methoden dieser Seite, ausdrücklich keine Lambdas.
        # Siehe die Regel in ``ui/arbeit.py``: Ein Lambda hat keine
        # Fadenzugehörigkeit, Qt ruft es deshalb im Arbeitsfaden auf – und
        # die Zeilen darunter fassen Widgets an. Welche Zeile gemeint ist,
        # steht im Wörterbuch; den Auftrag liefert ``sender()``.
        self._zu_zeile[auftrag] = zeile
        auftrag.fertig.connect(self._probe_geglueckt)
        auftrag.gescheitert.connect(self._probe_gescheitert)
        laeufer.starten()

    def _probe_geglueckt(self, ordner: list[str]) -> None:
        zeile = self._zu_zeile.pop(self.sender(), None)
        if zeile is not None:
            self._geklappt(zeile, ordner)

    def _probe_gescheitert(self, text: str) -> None:
        zeile = self._zu_zeile.pop(self.sender(), None)
        if zeile is not None:
            self._misslungen(zeile, text)

    def _geklappt(self, zeile: KontoZeile, ordner: list[str]) -> None:
        zeile.melden(f"in Ordnung, {len(ordner)} Ordner", gut=True)
        zeile.fehler = ""
        self._abschliessen()

    def _misslungen(self, zeile: KontoZeile, text: str) -> None:
        # Hier wird nur vermerkt, nicht gefragt. Scheitern drei Postfächer
        # fast gleichzeitig, kämen sonst drei modale Dialoge ineinander -
        # verschachtelte Ereignisschleifen, und die Oberfläche steht.
        # Gefragt wird gesammelt, wenn alle Prüfungen durch sind.
        zeile.melden("Anmeldung gescheitert", gut=False)
        zeile.fehler = text
        zeile.zustand.setToolTip(text)
        self._abschliessen()

    def _namen_anbieten(self, zeile: KontoZeile) -> bool:
        """Fragt, ob der beglaubigte Name verwendet werden soll.

        Der Vorschlag wird eigens ermittelt und nicht aus der
        Fehlermeldung herausgelesen: Ein Text, an dem eine Funktion hängt,
        lässt sich nicht mehr umformulieren, ohne sie zu zerbrechen – und
        umformuliert wird an Fehlermeldungen ständig.
        """
        from mailburg.core import tlsdiagnose

        befund = tlsdiagnose.untersuchen(
            zeile.konto.server, zeile.konto.port, starttls=not zeile.konto.ssl
        )
        if not befund.vorschlag:
            return False
        vorschlag = befund.vorschlag

        antwort = QMessageBox.question(
            self.window(),
            "Anderer Servername nötig",
            f"<p>Das Zertifikat von <b>{zeile.konto.server}</b> ist nicht auf "
            f"diesen Namen ausgestellt.</p>"
            f"<p>Das ist bei Anbietern mit vielen Kunden der Normalfall: Der "
            f"Mailserver läuft unter dem Namen des Anbieters, Ihre Adresse "
            f"zeigt nur dorthin.</p>"
            f"<p>Soll stattdessen <b>{vorschlag}</b> verwendet werden? Das ist "
            f"derselbe Server – nur unter dem Namen, für den sein Zertifikat "
            f"gilt. Die Verbindung wird dann vollständig geprüft.</p>",
            QMessageBox.Yes | QMessageBox.No,
        )
        if antwort != QMessageBox.Yes:
            return False

        zeile.konto.server = vorschlag
        zeile.beschreibung.setText(f"{vorschlag}:{zeile.konto.port}")
        zeile.fehler = ""
        zeile.melden("Servername berichtigt")
        return True

    def _schon_versorgt(self, zeile: KontoZeile) -> bool:
        """Eingerichtet, mit erprobtem Passwort im Schlüsselbund."""
        if not getattr(zeile, "bereits_da", False):
            return False
        return bool(accounts.passwort_holen(zeile.konto))

    def _weiter_freigeben(self, frei: bool) -> None:
        """Sperrt »Weiter«, solange Anmeldungen laufen."""
        assistent = self.wizard()
        if assistent is None:
            return
        for knopf in (QWizard.NextButton, QWizard.BackButton):
            assistent.button(knopf).setEnabled(frei)

    def _abschliessen(self) -> None:
        self._offen -= 1
        if self._offen > 0:
            return

        self._weiter_freigeben(True)
        gescheitert = [z for z in self.zeilen if z.gewaehlt and getattr(z, "fehler", "")]

        if gescheitert:
            nochmal = []

            # Zuerst die Zertifikatsfälle: Dort liegt es am Servernamen,
            # nicht am Passwort. Wer hier nach dem Passwort gefragt würde,
            # gäbe dasselbe noch einmal ein - und es scheiterte wieder.
            for zeile in list(gescheitert):
                if "gilt nicht für" in zeile.fehler and self._namen_anbieten(zeile):
                    gescheitert.remove(zeile)
                    nochmal.append(zeile)

            for zeile in gescheitert:
                dialog = PasswortNachfrage(zeile.konto, zeile.fehler, self.window())
                if dialog.exec() and dialog.passwort.text():
                    zeile.passwort.setText(dialog.passwort.text())
                    zeile.fehler = ""
                    nochmal.append(zeile)
                else:
                    # Sichtbar stehen lassen, statt stillschweigend
                    # abzuwählen - und dazuschreiben, woran es lag. "Nicht
                    # eingerichtet" allein ließe den Anwender rätseln, ob
                    # er etwas falsch gemacht hat.
                    grund = zeile.fehler
                    zeile.ankreuz.setChecked(False)
                    zeile.fehler = ""
                    zeile.melden("nicht eingerichtet – Anmeldung schlug fehl", gut=False)
                    zeile.zustand.setToolTip(
                        f"{grund}\n\nSie können es später über »Postfächer "
                        f"verwalten« nachtragen."
                    )

            if nochmal:
                self._offen = len(nochmal)
                self._weiter_freigeben(False)
                for zeile in nochmal:
                    self._pruefen(zeile)
                return

            if not any(z.gewaehlt for z in self.zeilen):
                QMessageBox.information(
                    self,
                    "Kein Postfach eingerichtet",
                    "Es wurde kein Postfach eingerichtet. Sie können später "
                    "jederzeit welche hinzufügen.",
                )
                return

        self._speichern()
        self._durchgewinkt = True
        self.wizard().next()

    def _speichern(self) -> None:
        liste = Kontenliste()
        for zeile in self.zeilen:
            if not zeile.gewaehlt:
                continue
            if liste.finden(zeile.konto.name) or liste.finden_nach_postfach(
                zeile.konto.benutzer, zeile.konto.server
            ):
                continue
            liste.hinzufuegen(zeile.konto)
            accounts.passwort_setzen(zeile.konto, zeile.passwort.text())

        # **Und dem soeben angelegten Archiv zuordnen.** Ohne das steht
        # der Anwender nach der Einrichtung vor der Meldung "Diesem
        # Archiv ist kein Postfach zugeordnet" - die Einrichtung führte
        # dann in eine Sackgasse.
        #
        # Am 2026-08-27 unter Windows aufgefallen, einen Tag nachdem die
        # Zuordnung eingeführt wurde: Abruf, Zeitplan und Hauptfenster
        # waren umgestellt, der Assistent nicht. Wer neu einrichtet,
        # merkt so etwas sofort - wer das Programm gebaut hat, nie.
        kennung = getattr(self.wizard(), "archiv_kennung", "")
        if kennung:
            for zeile in self.zeilen:
                if zeile.gewaehlt:
                    liste.zuordnen(zeile.konto.name, kennung)
        self.wizard().konten = [z.konto for z in self.zeilen if z.gewaehlt]


class KontoDialog(QDialog):
    """Ein Postfach von Hand – für alles, was kein Mailprogramm schon weiß."""

    def __init__(self, eltern=None) -> None:
        super().__init__(eltern)
        self.setWindowTitle("Postfach eintragen")

        self.name = QLineEdit()
        self.name.setPlaceholderText("z. B. Firma")
        self.benutzer = QLineEdit()
        self.benutzer.setPlaceholderText("post@example.org")
        self.server = QLineEdit()
        self.server.setPlaceholderText("imap.example.org")
        self.passwort = QLineEdit()
        self.passwort.setEchoMode(QLineEdit.Password)
        self.passwort.setPlaceholderText("Passwort oder App-Passwort")
        self.passwort.setAccessibleName("Passwort")
        sichtbarkeit_anbieten(self.passwort)

        self.port = QSpinBox()
        self.port.setRange(1, 65535)
        self.port.setValue(993)
        self.verschluesselung = QComboBox()
        self.verschluesselung.addItem("Durchgehend verschlüsselt (Port 993)", True)
        self.verschluesselung.addItem("STARTTLS (Port 143)", False)
        self.verschluesselung.currentIndexChanged.connect(self._port_anpassen)

        # **Die Protokollwahl steht oben, nicht unten.** Sie bestimmt,
        # was die Felder darunter überhaupt bedeuten: Bei JMAP ist der
        # »Server« eine Adresse mit https://, es gibt keinen Port und
        # keine Verschlüsselungswahl, und das Passwort ist meist eine
        # Zugriffsmarke.
        #
        # Wer sie unten fände, hätte die Felder darüber schon falsch
        # ausgefüllt.
        self.protokoll = QComboBox()
        self.protokoll.addItem("IMAP (fast überall)", "imap")
        self.protokoll.addItem("JMAP (Fastmail, Stalwart, Cyrus)", "jmap")
        self.protokoll.setAccessibleName("Abrufweg")
        self.protokoll.currentIndexChanged.connect(self._protokoll_gewechselt)

        # Die Beschriftungen werden festgehalten, nicht später ersetzt:
        # ``QFormLayout.setWidget`` weigert sich, eine belegte Zelle neu
        # zu besetzen ("Cell already occupied") - der Text lässt sich
        # aber jederzeit ändern.
        self._schild_benutzer = QLabel("Mailadresse:")
        self._schild_server = QLabel("IMAP-Server:")
        self._schild_passwort = QLabel("Passwort:")
        self._schild_verschluesselung = QLabel("Verschlüsselung:")
        self._schild_port = QLabel("Port:")

        formular = QFormLayout()
        self._formular = formular
        formular.addRow("Abrufweg:", self.protokoll)
        formular.addRow("Name im Archiv:", self.name)
        formular.addRow(self._schild_benutzer, self.benutzer)
        formular.addRow(self._schild_server, self.server)
        formular.addRow(self._schild_verschluesselung, self.verschluesselung)
        formular.addRow(self._schild_port, self.port)
        formular.addRow(self._schild_passwort, self.passwort)

        # Erst prüfen, dann übernehmen: Ein Postfach, das sich nicht
        # anmelden kann, in der Liste zu haben, führt nur dazu, dass jeder
        # Abruf mit einem Fehler endet - und irgendwann sieht niemand mehr
        # hin. Deshalb bleibt "Übernehmen" gesperrt, bis der Test durch ist.
        self.pruefknopf = QPushButton("Verbindung testen")
        self.pruefknopf.clicked.connect(self._pruefen)
        self.pruefstand = QLabel("Noch nicht geprüft")
        self.pruefstand.setWordWrap(True)
        self.pruefstand.setEnabled(False)

        pruefzeile = QHBoxLayout()
        pruefzeile.addWidget(self.pruefknopf)
        pruefzeile.addWidget(self.pruefstand, 1)

        knoepfe = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        self.uebernehmen_knopf = knoepfe.button(QDialogButtonBox.Ok)
        self.uebernehmen_knopf.setText("Übernehmen")
        self.uebernehmen_knopf.setEnabled(False)
        knoepfe.accepted.connect(self.accept)
        knoepfe.rejected.connect(self.reject)

        # **Ein Ausweg für den Fall, dass der Server gerade nicht da ist.**
        # Die Prüfung vor dem Übernehmen ist richtig - ein Postfach, das
        # sich nicht anmelden kann, führt zu Abrufen, die immer scheitern,
        # und irgendwann sieht niemand mehr hin.
        #
        # Sie ist aber nicht in jeder Lage zu erfüllen: Wer offline
        # einrichtet, wer die Proton-Brücke noch nicht gestartet hat oder
        # wessen Server gerade wartet, kam bisher gar nicht weiter - der
        # Assistent verlangt mindestens ein Postfach. Am 2026-08-28 in der
        # Windows-Fassung aufgefallen, als ein erfundener Server für die
        # Anleitungsbilder eingetragen werden sollte.
        #
        # Deshalb ein zweiter Weg, deutlich als solcher gekennzeichnet.
        self.ungeprueft_knopf = QPushButton("Ohne Prüfung übernehmen")
        self.ungeprueft_knopf.setToolTip(
            "Für den Fall, dass der Server gerade nicht erreichbar ist – "
            "etwa ohne Netz oder wenn ein Brückenprogramm noch nicht läuft. "
            "Beim ersten Abruf zeigt sich, ob die Angaben stimmen."
        )
        self.ungeprueft_knopf.clicked.connect(self._ohne_pruefung)
        knoepfe.addButton(self.ungeprueft_knopf, QDialogButtonBox.ActionRole)
        # **Erst nach einem Versuch.** Solange »Übernehmen« ausgegraut
        # ist, wäre dies der einzige anklickbare Weg nach vorn – und
        # damit läge der ungeprüfte Weg näher als der geprüfte. Am
        # 2026-08-29 unter Windows aufgefallen: »Ohne Prüfung durchkommen
        # kommt jetzt schon, vor dem Verbindungstest.«
        #
        # Wer den Test nicht bestehen *kann* – ohne Netz, Brücke noch
        # nicht gestartet –, drückt einmal auf »Verbindung testen«, sieht
        # das Scheitern und bekommt den Knopf dann angeboten. Ein Klick
        # mehr, aber einer, nach dem man weiß, woran man ist.
        self.ungeprueft_knopf.setVisible(False)

        aufbau = QVBoxLayout(self)
        aufbau.addLayout(formular)
        aufbau.addLayout(pruefzeile)
        aufbau.addWidget(knoepfe)

        # Jede Änderung macht das Prüfergebnis wertlos.
        for feld in (self.name, self.benutzer, self.server, self.passwort):
            feld.textChanged.connect(self._ungeprueft)
        self.port.valueChanged.connect(self._ungeprueft)
        self.verschluesselung.currentIndexChanged.connect(self._ungeprueft)

        self._laeufer = None
        self.ordner: list[str] = []

    def _port_anpassen(self, stelle: int) -> None:
        self.port.setValue(993 if self.verschluesselung.itemData(stelle) else 143)

    def _ungeprueft(self) -> None:
        """Setzt den Prüfstand zurück, sobald sich etwas ändert."""
        self.uebernehmen_knopf.setEnabled(False)
        self.pruefstand.setText("Noch nicht geprüft")
        self.pruefstand.setStyleSheet("")
        # Auch den zweiten Weg wieder verbergen: Wer den Servernamen
        # ändert, hat einen neuen Versuch verdient - und soll ihn nicht
        # überspringen können, ohne ihn gesehen zu haben.
        self.ungeprueft_knopf.setVisible(False)

    def _ohne_pruefung(self) -> None:
        """Übernimmt das Postfach, ohne dass die Verbindung stand.

        Mit Rückfrage: Wer hier landet, hat meist einen Tippfehler im
        Servernamen – und der fiele sonst erst beim ersten Abruf auf,
        wenn niemand mehr davorsitzt.
        """
        if not self.benutzer.text().strip() or not self.server.text().strip():
            QMessageBox.information(
                self,
                "Angaben fehlen",
                "Mailadresse und Server brauchen wir in jedem Fall.",
            )
            return

        antwort = QMessageBox.question(
            self,
            "Ohne Prüfung übernehmen?",
            f"Die Verbindung zu <b>{self.server.text().strip()}</b> wurde "
            f"nicht geprüft.<br><br>"
            f"Das ist sinnvoll, wenn der Server gerade nicht erreichbar ist – "
            f"ohne Netz etwa, oder wenn ein Brückenprogramm noch nicht läuft. "
            f"Stimmen die Angaben nicht, merken Sie es beim ersten Abruf.<br><br>"
            f"Trotzdem übernehmen?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )
        if antwort == QMessageBox.Yes:
            self.accept()

    def _pruefen(self) -> None:
        """Meldet sich einmal an und holt die Ordnerliste."""
        konto = self.konto()
        if not konto.server or not konto.benutzer:
            self.pruefstand.setText("Bitte Mailadresse und Server angeben.")
            return
        if not self.passwort.text():
            self.pruefstand.setText("Ohne Passwort lässt sich nichts prüfen.")
            return

        self.pruefknopf.setEnabled(False)
        self.pruefstand.setStyleSheet("")
        self.pruefstand.setText("Verbinde …")

        auftrag = Anmeldeprobe(konto, self.passwort.text())
        auftrag.fertig.connect(self._geglueckt)
        auftrag.gescheitert.connect(self._misslungen)
        self._laeufer = Läufer(auftrag)
        self._laeufer.starten()

    def _geglueckt(self, ordner: list) -> None:
        self.ordner = list(ordner)
        self.pruefknopf.setEnabled(True)
        self.pruefstand.setStyleSheet(farben.stil(True))
        self.pruefstand.setText(
            f"Anmeldung in Ordnung – {len(ordner)} Ordner würden archiviert."
        )
        self.uebernehmen_knopf.setEnabled(True)
        self.uebernehmen_knopf.setFocus()

    def done(self, ergebnis: int) -> None:
        alle_abbrechen()
        super().done(ergebnis)

    def _misslungen(self, text: str) -> None:
        self.pruefknopf.setEnabled(True)
        self.pruefstand.setStyleSheet(farben.stil(False))
        # Nur die erste Zeile: Die ausführliche Erklärung steht im Dialog,
        # der beim Abruf erscheint, und würde hier den Platz sprengen.
        self.pruefstand.setText(text.split("\n")[0])
        self.uebernehmen_knopf.setEnabled(False)
        # **Jetzt erst der zweite Weg.** Wer bis hierher kommt, hat es
        # versucht und weiß, woran er ist – unterwegs ohne Netz, eine
        # Brücke, die nicht läuft, ein Server, den es erst morgen gibt.
        # Vorher angeboten wäre er der einzige anklickbare Knopf gewesen
        # und damit eine Einladung, die Prüfung zu überspringen.
        self.ungeprueft_knopf.setVisible(True)

    def _protokoll_gewechselt(self) -> None:
        """Stellt die Felder auf den gewählten Abrufweg um.

        **Ein Feld, das nicht gilt, gehört nicht angezeigt.** JMAP kennt
        keinen Port und keine Wahl der Verschlüsselung – es ist immer
        HTTPS. Wer die Felder trotzdem sähe, füllte sie aus und wunderte
        sich, dass es nichts ändert.
        """
        ist_jmap = self.protokoll.currentData() == "jmap"

        for teil in (self._schild_port, self.port,
                     self._schild_verschluesselung, self.verschluesselung):
            teil.setVisible(not ist_jmap)

        self._schild_server.setText("Adresse:" if ist_jmap else "IMAP-Server:")
        self.server.setPlaceholderText(
            "https://api.fastmail.com/jmap/session" if ist_jmap
            else "imap.example.org"
        )
        self._schild_benutzer.setText(
            "Benutzername:" if ist_jmap else "Mailadresse:"
        )
        self.benutzer.setPlaceholderText(
            "leer lassen, wenn Sie eine Marke benutzen" if ist_jmap
            else "post@example.org"
        )
        self._schild_passwort.setText(
            "Marke oder Passwort:" if ist_jmap else "Passwort:"
        )
        self.passwort.setPlaceholderText(
            "Zugriffsmarke des Anbieters" if ist_jmap
            else "Passwort oder App-Passwort"
        )

        # Der Abrufweg ändert alles darunter - eine Prüfung von vorher
        # sagt über den neuen nichts mehr.
        self.pruefstand.setText("Noch nicht geprüft")
        self.pruefstand.setStyleSheet("")
        self.pruefstand.setEnabled(False)
        self.uebernehmen_knopf.setEnabled(False)

    def konto(self) -> Konto:
        server = self.server.text().strip()
        ist_jmap = self.protokoll.currentData() == "jmap"
        return Konto(
            name=self.name.text().strip() or self.benutzer.text().strip()
                 or server,
            server=server,
            benutzer=self.benutzer.text().strip(),
            # JMAP läuft immer über HTTPS; Port und Verschlüsselung
            # stehen dort in der Adresse, nicht in eigenen Feldern.
            port=443 if ist_jmap else self.port.value(),
            ssl=True if ist_jmap else bool(self.verschluesselung.currentData()),
            bruecke=(not ist_jmap
                     and server.lower() in accounts.LOKALE_ADRESSEN),
            protokoll="jmap" if ist_jmap else "imap",
        )


class AbschlussSeite(QWizardPage):
    def __init__(self) -> None:
        super().__init__()
        self.setTitle("Fertig")
        self.text = QLabel()
        self.text.setWordWrap(True)
        self.text.setTextFormat(Qt.RichText)

        self.gleich_abrufen = QCheckBox("Jetzt den ersten Abruf starten")
        self.gleich_abrufen.setChecked(True)

        # **Auch diese Seite rollt.** Willkommen und Archiv tun es seit
        # jeher, die Abschlussseite nicht - sie war kurz genug. Bei
        # eingestellter Schriftgröße ist sie es nicht mehr: Bei 16 pt
        # brach der Satz über den Hintergrundabruf unten ab, und der
        # Nachsatz »alles lässt sich später ändern« fehlte ganz.
        #
        # Ausgerechnet bei jemandem, der die Schrift vergrößert, weil er
        # sonst schlecht liest. Am 2026-08-31 mit
        # werkzeuge/lesbarkeit.py bei 11, 13 und 16 pt nachgemessen.
        inhalt = QWidget()
        aufbau = QVBoxLayout(inhalt)
        aufbau.setContentsMargins(0, 0, 12, 0)
        # Der Hintergrundabruf wurde bisher als Terminalbefehl empfohlen -
        # mitten in einer grafischen Einrichtung, und noch dazu einer, der
        # das Quellverzeichnis voraussetzt. Wer MailBurg installiert hat,
        # hat es gerade nicht. Angelegt werden zwei Textdateien im eigenen
        # Benutzerverzeichnis; das kann das Programm selbst.
        self.plan = Zeitplanwahl()

        ueberschrift = QLabel("<b>Damit es von allein weiterläuft</b>")
        ueberschrift.setTextFormat(Qt.RichText)

        aufbau.addWidget(self.text)
        aufbau.addSpacing(12)
        aufbau.addWidget(ueberschrift)
        aufbau.addWidget(self.plan)
        aufbau.addSpacing(12)
        aufbau.addWidget(self.gleich_abrufen)

        # Ganz zum Schluss, nicht mittendrin: Der Satz nimmt dem Ganzen die
        # Endgültigkeit, und das wirkt erst, wenn alles gesagt ist.
        nachsatz = QLabel(
            "<i>Alles hier Eingestellte lässt sich später ändern. Postfächer "
            "kommen hinzu oder fallen weg, der Abstand ist verstellbar, das "
            "Archiv darf umziehen.</i>"
        )
        nachsatz.setWordWrap(True)
        nachsatz.setTextFormat(Qt.RichText)
        aufbau.addSpacing(12)
        aufbau.addWidget(nachsatz)
        aufbau.addStretch()

        rollbar = QScrollArea()
        rollbar.setWidget(inhalt)
        rollbar.setWidgetResizable(True)
        rollbar.setFrameShape(QScrollArea.NoFrame)
        rollbar.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

        aussen = QVBoxLayout(self)
        aussen.setContentsMargins(0, 0, 0, 0)
        aussen.addWidget(rollbar)

    def validatePage(self) -> bool:
        # Erst hier anlegen, nicht schon beim Anklicken: Wer den Assistenten
        # noch abbricht, soll keinen Zeitplan hinterlassen haben.
        self.plan.archiv = self.wizard().archiv_pfad
        geklappt, text = self.plan.anwenden()
        if not geklappt and text:
            QMessageBox.information(self, "Abruf im Hintergrund", text)
        return True

    def initializePage(self) -> None:
        assistent = self.wizard()
        anzahl = len(getattr(assistent, "konten", []))
        bund = accounts.schluesselbund_name()

        # »Das Archiv liegt in None, 0 Postfächer sind eingerichtet« stand
        # einmal auf einem Bild in der Anleitung. Der Pfad ist ausdruecklich
        # Path | None – wer diese Seite ohne gesetzten Pfad erreicht, soll
        # kein Python zu sehen bekommen. Und bei genau einem Postfach hiess
        # es »1 Postfächer sind«.
        eingerichtet = (
            f"{sprache.postfaecher(anzahl)} "
            + ("ist" if anzahl == 1 else "sind")
            + " eingerichtet"
        )
        satz = (
            f"Das Archiv liegt in <b>{assistent.archiv_pfad}</b>, "
            f"{eingerichtet}"
            if assistent.archiv_pfad
            else eingerichtet[0].upper() + eingerichtet[1:]
        )

        self.text.setText(
            f"<p>{satz}"
            + (f", die Passwörter in der {bund}." if bund else ".")
            + "</p>"

            "<p style='margin-top:12px'><b>Was jetzt passiert</b></p>"
            "<p>Der erste Abruf holt alles, was in den Postfächern liegt. Bei "
            "einem gewachsenen Bestand kann das eine Weile dauern – Sie "
            "können in der Zwischenzeit weiterarbeiten, und wenn Sie "
            "abbrechen, macht der nächste Abruf dort weiter, wo dieser "
            "aufgehört hat. Verloren geht dabei nichts.</p>"
            "<p>Danach wird nur noch geholt, was neu dazugekommen ist. Das "
            "dauert dann Sekunden.</p>"

        )


class Einrichtungsassistent(QWizard):
    """Führt durch die Ersteinrichtung."""

    def __init__(self, eltern=None) -> None:
        super().__init__(eltern)
        self.archiv_pfad: Path | None = None
        #: Nur gesetzt, wenn gerade ein verschlüsseltes Archiv angelegt
        #: wurde. Damit das Hauptfenster es gleich öffnen kann, ohne
        #: unmittelbar nach dem Anlegen wieder danach zu fragen.
        self.archiv_passwort: str = ""
        self.konten: list[Konto] = []

        self.setWindowTitle(f"{APP_NAME} einrichten")
        self.setWizardStyle(QWizard.ModernStyle)

        # Auch ohne Qts Übersetzungsdateien deutsch. Die fehlen in
        # abgespeckten Installationen gern einmal, und "Next" neben
        # "Willkommen" sieht nach halber Arbeit aus.
        self.setButtonText(QWizard.NextButton, "&Weiter >")
        self.setButtonText(QWizard.BackButton, "< &Zurück")
        self.setButtonText(QWizard.CancelButton, "Abbrechen")
        self.setButtonText(QWizard.FinishButton, "&Fertig")
        self.setButtonText(QWizard.HelpButton, "Hilfe")
        # Der Anwender soll jederzeit zurück können, ohne etwas zu verlieren.
        self.setOption(QWizard.NoBackButtonOnStartPage, True)
        # Eine Größe für alle Schritte. Ein Assistent, dessen Fenster bei
        # jedem Weiter springt, wirkt unfertig - und man verliert die
        # Stelle, an der man gerade gelesen hat.
        # **So groß, wie der Bildschirm es zulässt.** 880x720 war eine
        # geratene Zahl und saß bei größerer Schrift falsch: Die
        # Willkommensseite rollte dann schon beim Öffnen, obwohl
        # daneben noch Platz war. In der Standardgröße soll alles ohne
        # Rollen lesbar sein – gerollt wird nur, wenn es physisch nicht
        # anders geht.
        from PySide6.QtWidgets import QApplication

        breite, hoehe = 880, 720
        schirm = self.screen() or QApplication.primaryScreen()
        if schirm is not None:
            frei = schirm.availableGeometry()
            breite = min(max(breite, int(frei.width() * 0.55)), frei.width() - 60)
            hoehe = min(max(hoehe, int(frei.height() * 0.85)), frei.height() - 60)

        self.setMinimumSize(min(880, breite), min(600, hoehe))
        self.resize(breite, hoehe)

        self.addPage(WillkommenSeite())
        self.addPage(ArchivSeite())
        self.addPage(KontenSeite())
        self.abschluss = AbschlussSeite()
        self.addPage(self.abschluss)

    @property
    def soll_abrufen(self) -> bool:
        return self.abschluss.gleich_abrufen.isChecked()

    def done(self, ergebnis: int) -> None:
        """Beim Schließen die Prüfläufe abbestellen – ohne zu warten.

        Warten würde die Oberfläche einfrieren, und zwar ausgerechnet
        dann, wenn jemand abbrechen will, weil etwas hängt. Die Fäden
        halten sich selbst am Leben und räumen sich auf.
        """
        alle_abbrechen()
        super().done(ergebnis)
