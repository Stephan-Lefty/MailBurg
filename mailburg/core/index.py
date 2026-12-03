"""Der Suchindex.

Eine SQLite-Datenbank mit FTS5. Sie liegt bewusst **nicht** im Archiv,
sondern im Anwendungsverzeichnis des jeweiligen Rechners. Zwei Gründe:

1. SQLite auf einem synchronisierten Netzlaufwerk geht früher oder später
   kaputt. Die Sperren, auf die sich die Datenbank verlässt, funktionieren
   über Nextcloud oder SMB schlicht nicht. Das ist der häufigste Weg, wie
   sich Leute ihr Archiv zerschießen.
2. Der Index ist ohnehin entbehrlich – aus ``mail/`` und ``meta/`` lässt er
   sich jederzeit vollständig neu erzeugen. Was wegwerfbar ist, gehört nicht
   in den Datenbestand, der gesichert werden muss.

**Zwei Indizes, mit Absicht.** Der Haupt-Index zerlegt in Wörter und kann
Präfixe – ``rechn*`` findet ``Rechnung``. Was er nicht kann: mitten in ein
Wort greifen. Genau das braucht man im Deutschen aber ständig, weil wir
zusammenschreiben: Wer ``rechnung`` sucht, will auch ``Schlussrechnung``
und ``Rechnungskorrektur`` finden. Dafür gibt es den zweiten Index mit
Dreizeichengruppen.

Der läuft allerdings nur über **Betreff, Absender, Empfänger und
Anhangsnamen** – kurze Felder. Ihn auch über den Fließtext zu legen, würde
den Index bei einem großen Archiv um etliche Gigabyte aufblähen, ohne dass
der Gewinn dafürsteht.
"""

from __future__ import annotations

import sqlite3
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

#: Schemafassung. Steigt sie, wird der Index verworfen und neu gebaut –
#: was gefahrlos ist, weil er sich vollständig aus dem Archiv ergibt.
#: Fassung 2 seit dem 2026-08-31: die Spalte ``gespraech`` für
#: Verläufe. Ein älterer Index verlangt einen Neuaufbau – die
#: Kopfzeilen stehen in den archivierten Mails, verloren ist nichts.
SCHEMA_VERSION = 2

_SCHEMA = """
CREATE TABLE IF NOT EXISTS messages (
    id              INTEGER PRIMARY KEY,
    hash            TEXT    NOT NULL UNIQUE,
    bucket          TEXT    NOT NULL,
    date            TEXT,
    year            INTEGER,
    from_addr       TEXT,
    from_name       TEXT,
    subject         TEXT,
    size            INTEGER NOT NULL DEFAULT 0,
    has_attachments INTEGER NOT NULL DEFAULT 0,
    category        TEXT    NOT NULL DEFAULT 'unbestimmt',
    message_id      TEXT,
    -- Zu welchem Gespräch diese Mail gehört: die Kennung der Mail, mit
    -- der es anfing. Kommt aus References beziehungsweise In-Reply-To,
    -- nicht aus dem Betreff - der lässt sich ändern, und "Re: Re: AW:"
    -- ist keine verlässliche Zusammengehörigkeit.
    gespraech       TEXT,
    -- Wann die Mail ins Archiv kam, nicht wann sie geschrieben wurde.
    -- "Was ist diese Woche hereingekommen?" ist die Frage nach jedem
    -- Abruf - und für eine Verfahrensdokumentation gehört sie
    -- beantwortbar. Steht im Journal, hier für die Suche.
    archiviert      TEXT,
    -- hoch, normal oder niedrig; aus Importance, X-Priority oder Priority.
    wichtigkeit     TEXT NOT NULL DEFAULT 'normal',
    -- Wonach die Trefferliste sortiert: das Datum der Mail, aber
    -- höchstens der Zeitpunkt ihrer Aufnahme.
    --
    -- **Eine Mail kann kein Datum tragen, das nach ihrer Archivierung
    -- liegt** - sie war ja vorher da. Steht dort trotzdem eines, ist
    -- es gefälscht oder von einem kaputten Mailprogramm gesetzt. Ohne
    -- diese Spalte klebt eine solche Mail dauerhaft über allem
    -- anderen: Im Firmenarchiv stehen seit Wochen zwei
    -- Spam-Nachrichten mit 2029 und 2030 vor jeder echten Post.
    --
    -- Gemessen an 600.000 Zeilen am 27.11.2026: Die beiden rutschen
    -- damit von Rang 1 und 2 auf Rang 12.001 - also dorthin, wo sie
    -- aufgenommen wurden. Die Sortierung bleibt bei 0,15 ms, weil ein
    -- eigener Index darauf liegt.
    --
    -- **Nicht gebaut: MIN(date, jetzt) in der Abfrage.** Derselbe
    -- Effekt, aber ein Ausdruck im ORDER BY macht jeden Index
    -- unbrauchbar - gemessen 78 ms statt 0,15, also das
    -- Vierhundertfache.
    --
    -- **Das angezeigte Datum bleibt das echte.** Hier wird nur
    -- sortiert; was in der Mail steht, verändert MailBurg nicht.
    sortdatum       TEXT
);

CREATE INDEX IF NOT EXISTS idx_messages_date  ON messages(date);
CREATE INDEX IF NOT EXISTS idx_messages_year  ON messages(year);
CREATE INDEX IF NOT EXISTS idx_messages_from  ON messages(from_addr);
CREATE INDEX IF NOT EXISTS idx_messages_msgid ON messages(message_id);
CREATE INDEX IF NOT EXISTS idx_messages_gespraech ON messages(gespraech);
CREATE INDEX IF NOT EXISTS idx_messages_arch  ON messages(archiviert);
CREATE INDEX IF NOT EXISTS idx_messages_sortdatum ON messages(sortdatum);
-- **Damit die Summe der Mailgrößen nicht die ganze Tabelle liest.**
-- Die Statusseite des Dienstes zeigt sie bei jedem Aufruf; ohne
-- diesen Index ist das ein voller Scan über alle Spalten, mit ihm
-- liest SQLite nur den schlanken Index (SCAN USING COVERING INDEX).
-- Gemessen an 600.000 Zeilen: 19 ms statt 46 - und das warm. Kalt
-- entscheidet, wie viele Bytes von der Platte kommen, und das sind
-- hier ein Bruchteil.
CREATE INDEX IF NOT EXISTS idx_messages_size  ON messages(size);

-- Empfänger einzeln, nach Art getrennt. Der Volltextindex wirft An und
-- Kopie in ein Feld; wer wissen will, ob er direkt angeschrieben war oder
-- nur im Verteiler stand, kann das dort nicht unterscheiden.
CREATE TABLE IF NOT EXISTS recipients (
    msg_id INTEGER NOT NULL REFERENCES messages(id) ON DELETE CASCADE,
    addr   TEXT    NOT NULL,
    art    TEXT    NOT NULL          -- to, cc oder bcc
);

CREATE INDEX IF NOT EXISTS idx_recipients_msg  ON recipients(msg_id);
CREATE INDEX IF NOT EXISTS idx_recipients_addr ON recipients(addr, art);

-- Wo dieselbe Mail überall lag. Eine Mail kann in mehreren Konten und
-- Ordnern stecken, deshalb eine eigene Tabelle statt Spalten in messages.
CREATE TABLE IF NOT EXISTS locations (
    id         INTEGER PRIMARY KEY,
    msg_id     INTEGER NOT NULL REFERENCES messages(id) ON DELETE CASCADE,
    account    TEXT    NOT NULL,
    folder     TEXT    NOT NULL,
    uid        INTEGER,
    flags      TEXT,
    UNIQUE(msg_id, account, folder)
);

CREATE INDEX IF NOT EXISTS idx_locations_account ON locations(account, folder);

CREATE TABLE IF NOT EXISTS attachments (
    id        INTEGER PRIMARY KEY,
    msg_id    INTEGER NOT NULL REFERENCES messages(id) ON DELETE CASCADE,
    filename  TEXT    NOT NULL,
    extension TEXT,
    mime_type TEXT,
    size      INTEGER NOT NULL DEFAULT 0,
    -- Wie viele Zeichen Text aus diesem Anhang kamen. -1 heißt: nicht
    -- nachgesehen (so stehen alte Indizes da). Ein umfangreiches PDF mit 0
    -- ist ein Scan und braucht Texterkennung.
    text_zeichen INTEGER NOT NULL DEFAULT -1,
    -- Gehört zur Darstellung statt zur Sendung: Signaturlogos und
    -- Ähnliches. Wird archiviert, gilt aber nicht als Anhang.
    inline INTEGER NOT NULL DEFAULT 0
);

CREATE INDEX IF NOT EXISTS idx_attachments_msg ON attachments(msg_id);
CREATE INDEX IF NOT EXISTS idx_attachments_ext ON attachments(extension);

-- Volltext über alles. Der Inhalt wird hier mitgespeichert, nicht nur der
-- Index: nur so liefert snippet() Fundstellen mit Umgebung, und der Platz
-- ist verschmerzbar, weil diese Datei jederzeit neu entstehen kann.
CREATE VIRTUAL TABLE IF NOT EXISTS search USING fts5(
    subject,
    sender,
    recipients,
    body,
    attachment_names,
    attachment_text,
    tokenize = "unicode61 remove_diacritics 2",
    prefix = '2 3 4'
);

-- Dreizeichengruppen für die Suche mitten im Wort. Nur kurze Felder,
-- siehe Modulbeschreibung.
-- remove_diacritics, damit "muller" auch "Müller" findet. Wer den Umlaut
-- auf der Tastatur nicht trifft oder ihn aus einer fremden Quelle kopiert
-- hat, soll trotzdem etwas finden. Die Umschreibung "mueller" deckt das
-- allerdings nicht ab – das kann SQLite nicht, das müsste die Suchanfrage
-- selbst auffächern.
CREATE VIRTUAL TABLE IF NOT EXISTS search_tri USING fts5(
    subject,
    sender,
    recipients,
    attachment_names,
    tokenize = 'trigram remove_diacritics 1'
);
"""


@dataclass(frozen=True)
class Hit:
    """Ein Suchtreffer."""

    hash: str
    bucket: str
    subject: str
    from_addr: str
    from_name: str
    date: str | None
    size: int
    has_attachments: bool
    snippet: str = ""

    message_id: str = ""
    """Die Kennung aus dem Kopf der Nachricht, ohne spitze Klammern.

    Mitgeführt seit dem 2026-09-04, für das Zurückspielen in ein
    Postfach: Sie ist dort der **einzige** Anker, an dem sich erkennen
    lässt, ob eine Mail schon im Zielordner liegt. Über IMAP legt
    ``APPEND`` sonst bei jedem Lauf eine neue Kopie an.
    """

    category: str = "unbestimmt"
    """Wozu die Mail aufbewahrungsrechtlich zählt.

    Mitgeführt, damit ein Aufrufer nicht für jeden Treffer einzeln
    nachfragen muss – »was ist hier noch nicht eingestuft?« ist die
    häufigste Frage an eine Trefferliste in einem Geschäftsarchiv.
    """

    @property
    def sender_display(self) -> str:
        """Absender so, wie man ihn einer Liste zeigt."""
        return f"{self.from_name} <{self.from_addr}>" if self.from_name else self.from_addr


class Index:
    """Der Suchindex eines Archivs."""

    def __init__(self, path: Path) -> None:
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(path)
        self.db.row_factory = sqlite3.Row
        # **Scheitert das Einrichten, muss die Verbindung zu sein.**
        # Sonst gibt es kein Objekt, an dem noch jemand ``close()``
        # rufen könnte – die Datei bleibt offen, bis der Müllsammler
        # vorbeikommt. Unter Windows ist eine offene SQLite-Datei
        # gesperrt; aus dieser Ecke kamen die ``WinError 32`` beim
        # Aufräumen der Testordner. Zum Tragen kommt es bei
        # ``IndexOutdated``, ``SqliteZuAlt`` und jeder abgebrochenen
        # Nachrüstung.
        try:
            self._configure()
            self._ensure_schema()
        except BaseException:
            self.db.close()
            raise

    def _configure(self) -> None:
        # WAL macht Lesen und Schreiben gleichzeitig möglich – die
        # Oberfläche kann also suchen, während im Hintergrund archiviert
        # wird. Zulässig nur, weil diese Datei lokal liegt.
        self.db.execute("PRAGMA journal_mode = WAL")
        # NORMAL statt FULL: Bei einem Stromausfall verlieren wir
        # schlimmstenfalls die letzten Indexeinträge. Das Archiv selbst ist
        # davon nicht betroffen, und der Index lässt sich neu bauen.
        self.db.execute("PRAGMA synchronous = NORMAL")
        self.db.execute("PRAGMA foreign_keys = ON")
        self.db.execute("PRAGMA temp_store = MEMORY")
        self.db.execute("PRAGMA cache_size = -64000")  # 64 MB

    def _ensure_schema(self) -> None:
        version = self.db.execute("PRAGMA user_version").fetchone()[0]
        if version and version != SCHEMA_VERSION:
            raise IndexOutdated(version, SCHEMA_VERSION)
        # Erst nachrüsten, dann das Schema anwenden: Zum Schema gehören auch
        # Indizes über die neuen Spalten, und die ließen sich sonst nicht
        # anlegen. Bei einer noch leeren Datenbank tut das Nachrüsten
        # nichts – dort entstehen die Tabellen gleich vollständig.
        self._spalten_ergaenzen()
        try:
            self.db.executescript(_SCHEMA)
        except sqlite3.OperationalError as fehler:
            # **Ein Traceback ist keine Auskunft.** Genau hier brach am
            # 2026-09-16 der Lauf in einem Debian-12-Container ab, mit
            # »error in tokenizer constructor« und sieben Zeilen
            # Aufrufliste darüber. Wer das liest, weiß nicht, dass sein
            # SQLite zu alt ist, und erst recht nicht, was zu tun wäre.
            #
            # Geprüft wird erst *hier*, nicht vorsorglich bei jedem
            # Start: Solange nichts schiefgeht, hat niemand eine Frage.
            if not trigramm_moeglich():
                raise SqliteZuAlt(sqlite3.sqlite_version) from fehler
            raise
        self.db.execute(f"PRAGMA user_version = {SCHEMA_VERSION}")
        self.db.commit()

    def _spalten_ergaenzen(self) -> None:
        """Rüstet Spalten nach, die es in älteren Indizes noch nicht gab.

        ``CREATE TABLE IF NOT EXISTS`` lässt eine vorhandene Tabelle in
        Ruhe – auch wenn ihr Spalten fehlen. Ohne das Nachrüsten liefe
        jedes Einfügen in einen älteren Index auf einen Fehler, und ein
        gewachsenes Archiv wäre nach einer Programmaktualisierung nicht
        mehr zu benutzen.

        Den Index einfach zu verwerfen wäre die Alternative – er ist ja
        wegwerfbar. Aber sein Neuaufbau dauert bei zehntausend Mails
        Minuten und bei einer halben Million Stunden; dafür sind zwei
        Spalten kein Anlass. Neue Zeilen bekommen den richtigen Wert, alte
        stehen auf dem Vorgabewert, und wer das genauer braucht, baut den
        Index bei Gelegenheit neu.

        **Erledigt ist eine Nachrüstung erst, wenn sie vermerkt ist –
        nicht, wenn die Spalte da ist.** Siehe ``_nachruesten``.
        """
        # Der Vermerk muss stehen, bevor die erste Nachrüstung ihn
        # braucht; ``_SCHEMA`` läuft erst danach.
        self.db.execute(
            """CREATE TABLE IF NOT EXISTS nachruestung (
                   marke    TEXT PRIMARY KEY,
                   erledigt TEXT NOT NULL
               )"""
        )
        vermerkt = {
            zeile[0] for zeile in self.db.execute("SELECT marke FROM nachruestung")
        }

        nachzuruesten = {
            "attachments": {
                "text_zeichen": "INTEGER NOT NULL DEFAULT -1",
                "inline": "INTEGER NOT NULL DEFAULT 0",
            },
            "messages": {
                "archiviert": "TEXT",
                "wichtigkeit": "TEXT NOT NULL DEFAULT 'normal'",
                "sortdatum": "TEXT",
            },
        }
        for tabelle, spalten in nachzuruesten.items():
            vorhanden = {
                zeile[1]
                for zeile in self.db.execute(f"PRAGMA table_info({tabelle})")
            }
            if not vorhanden:
                # Die Tabelle gibt es noch gar nicht – gleich darauf legt
                # das Schema sie vollständig an. Hier nachrüsten zu wollen
                # hieße, in eine leere Datenbank hineinzuändern.
                #
                # **Der Vermerk muss trotzdem sein.** Ein neu
                # angelegtes Archiv entsteht vollständig; ohne Vermerk
                # hielte es sich bei jedem Öffnen für nachrüstbedürftig
                # und holte sich dafür eine Schreibsperre – bei einem
                # Archiv, das vielleicht nur gelesen werden soll.
                self._vermerken(
                    f"{tabelle}.{name}"
                    for name in spalten
                    if (tabelle, name) in self.NACHTRAEGLICH_FUELLEN
                )
                continue
            for name, art in spalten.items():
                fuellen = self.NACHTRAEGLICH_FUELLEN.get((tabelle, name))
                marke = f"{tabelle}.{name}"
                fehlt = name not in vorhanden
                if not fehlt and (not fuellen or marke in vermerkt):
                    continue
                self._nachruesten(tabelle, name, art, fehlt, fuellen, marke)

    #: Was eine frisch nachgerüstete Spalte bekommt, bevor sie benutzt
    #: wird. Nur für Spalten, bei denen der Vorgabewert nicht genügt.
    NACHTRAEGLICH_FUELLEN = {
        # **Sonst stünde der ganze Altbestand auf NULL**, und in SQLite
        # ist NULL der kleinste Wert: Bei absteigender Sortierung
        # rutschte jede vorhandene Mail ans Ende der Liste. Der Index
        # wäre nicht kaputt, er sähe nur leer aus.
        #
        # **``WHERE sortdatum IS NULL`` ist nicht Kosmetik.** Es macht
        # den Befehl wiederholbar: Wem die Nachrüstung am 2026-12-01
        # durchlief, der hat gefüllte Spalten, aber noch keinen
        # Vermerk – bei ihm greift der Befehl dank
        # ``idx_messages_sortdatum`` auf keine einzige Zeile zu und ist
        # sofort fertig, statt eine halbe Million Zeilen ein zweites
        # Mal zu schreiben.
        ("messages", "sortdatum"): """
            UPDATE messages SET sortdatum =
                CASE WHEN archiviert IS NOT NULL AND date > archiviert
                     THEN archiviert ELSE date END
            WHERE sortdatum IS NULL
        """,
    }

    def _nachruesten(
        self,
        tabelle: str,
        spalte: str,
        art: str,
        fehlt: bool,
        fuellen: str | None,
        marke: str,
    ) -> None:
        """Legt eine Spalte an, füllt sie und vermerkt beides – **oder
        nichts davon.**

        **Hier steckte der Fehler, der am 2026-12-03 im Firmenarchiv
        auffiel.** Stephan fragte: *»Warum sind bei der Suche die
        Mails nicht mehr chronologisch aufgeführt?«* Nachgesehen
        waren von 595.701 Mails genau 221 mit einem Sortierdatum
        versehen – die 221, die nach der Aktualisierung neu
        hereinkamen. Der ganze Altbestand stand auf NULL, und dann
        zeigt SQLite die Einfügereihenfolge.

        **Warum.** Pythons ``sqlite3`` eröffnet eine Transaktion nur
        vor INSERT, UPDATE und DELETE – nicht vor DDL. Nachgestellt
        am 2026-12-03: Nach ``ALTER TABLE`` ist
        ``db.in_transaction`` falsch, nach dem ``UPDATE`` wahr. Die
        neue Spalte ist also schon festgeschrieben, während das
        Füllen noch läuft. Wird der Dienst in diesem Fenster
        gestoppt – und es ist bei einem 7,26-GB-Index minutenlang
        offen –, rollt SQLite **nur das Füllen** zurück. Übrig bleibt
        eine leere Spalte.

        **Und die alte Prüfung sah genau darauf.** Sie fragte »gibt
        es die Spalte?«; die Antwort war ja, also lief das Füllen nie
        wieder an. Ein einmaliger Abbruch war damit endgültig, ohne
        Fehlermeldung, ohne zweite Chance – nur eine Trefferliste in
        willkürlicher Ordnung.

        **Deshalb liegt beides jetzt in einer Transaktion**, und der
        Vermerk in ``nachruestung`` entsteht in derselben. Bricht es
        ab, ist auch die Spalte wieder weg und alles läuft erneut;
        steht der Vermerk, ist es wirklich erledigt. Der Vermerk,
        nicht die Spalte, ist das Zeugnis.

        **Warum nicht einfach auf NULL prüfen.** Weil ``date`` leer
        sein darf: Eine Mail ohne Datum behält auch nach dem Füllen
        NULL. Eine NULL-Prüfung würde das volle ``UPDATE`` dann bei
        **jedem** Öffnen des Archivs neu anwerfen – aus einem einmal
        zu langen Start würde ein dauerhaft zu langer.

        *Das ist keine Theorie.* Beim Nachfüllen des Firmenarchivs am
        2026-12-03 bekamen 591.645 von 595.702 Mails ein
        Sortierdatum; **4.057 blieben leer**, weil sie keine
        ``Date:``-Kopfzeile tragen. Eine NULL-Prüfung fände also bei
        jedem Start 4.057 offene Zeilen und liefe wieder los.

        **Wie lange es dauert, hängt am Rechner – und die Zahl, die
        hier stand, war irreführend.** Gemessen waren 0,7 Sekunden
        an einer selbstgebauten Tabelle mit acht Spalten und 140 MB
        auf einer lokalen NVMe. Am 2026-12-01 lief dieselbe
        Migration auf dem Firmenserver gegen einen Index von
        7,26 GB – und blockierte dabei den Dienst so lange, dass die
        Weboberfläche »timed out« meldete und die Zugänge »database
        is locked«. Von außen sah das aus wie ein kaputter Server.

        *Ein Testdatensatz, der nicht aussieht wie die Wirklichkeit,
        misst sie nicht* – und eine daraus gewonnene Zahl
        weiterzugeben ist schlimmer, als gar keine zu nennen: Sie
        verleitet dazu, im laufenden Betrieb zu aktualisieren.

        **Seit dem 2026-12-03 gibt es eine gemessene Zahl**, und sie
        stammt vom Objekt selbst: Das Nachfüllen desselben Index –
        7,26 GB, 595.702 Zeilen, Windows Server 2025, Dienst
        angehalten – dauerte **194 Sekunden**. Also gut drei Minuten,
        in denen nichts antwortet.

        Das ist keine Erwartung für andere Rechner, sondern eine
        Größenordnung für diesen: Wer aktualisiert, tut es außerhalb
        der Arbeitszeit.
        """
        # Ein offener Vermerk aus dem Zweig für neue Tabellen würde das
        # ``BEGIN`` sonst mit »cannot start a transaction within a
        # transaction« abweisen.
        if self.db.in_transaction:
            self.db.commit()
        # IMMEDIATE und nicht DEFERRED: Die Schreibsperre gehört
        # geholt, bevor die erste Zeile geändert ist. Sonst scheitert
        # eine minutenlange Nachrüstung am Ende an einem fremden
        # Schreiber – und beginnt beim nächsten Start von vorn.
        self.db.execute("BEGIN IMMEDIATE")
        try:
            if fehlt:
                self.db.execute(f"ALTER TABLE {tabelle} ADD COLUMN {spalte} {art}")
            if fuellen:
                self.db.execute(fuellen)
                self._vermerken([marke])
            self.db.commit()
        except BaseException:
            self.db.rollback()
            raise

    def _vermerken(self, marken: Iterable[str]) -> None:
        """Hält fest, dass eine Nachrüstung durch ist.

        **Schreibt nur, committet nicht.** Der Vermerk gehört in die
        Transaktion dessen, was er bezeugt – getrennt festgeschrieben
        wäre er genau der Zeuge, der schon unterschreibt, während die
        Arbeit noch läuft. Das war der Fehler, den er verhindern soll.
        """
        jetzt = datetime.now().isoformat(timespec="seconds")
        self.db.executemany(
            "INSERT OR REPLACE INTO nachruestung (marke, erledigt) VALUES (?, ?)",
            [(marke, jetzt) for marke in marken],
        )

    # --------------------------------------------------------------- Füllen

    def add(
        self,
        *,
        digest: str,
        bucket: str,
        parsed,  # mailburg.extract.message.ParsedMessage
        size: int,
        account: str,
        folder: str,
        uid: int | None = None,
        flags: str = "",
        attachment_text: str = "",
        archiviert: str | None = None,
    ) -> bool:
        """Nimmt eine Mail in den Index auf.

        Gibt ``False`` zurück, wenn sie schon drin war – dann wird nur der
        neue Fundort ergänzt. Das ist der Fall, wenn dieselbe Mail in einem
        zweiten Konto oder Ordner auftaucht.
        """
        existing = self.db.execute(
            "SELECT id FROM messages WHERE hash = ?", (digest,)
        ).fetchone()

        if existing is not None:
            self._add_location(existing["id"], account, folder, uid, flags)
            return False

        cursor = self.db.execute(
            """INSERT INTO messages
               (hash, bucket, date, year, from_addr, from_name, subject,
                size, has_attachments, message_id, gespraech, archiviert,
                wichtigkeit, sortdatum)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?,
                       -- Das Datum, aber höchstens der Zeitpunkt der
                       -- Aufnahme. **In SQL gerechnet und nicht in
                       -- Python**, damit die Regel genau einmal
                       -- dasteht: Das Nachrüsten alter Indizes
                       -- (NACHTRAEGLICH_FUELLEN) benutzt denselben
                       -- Ausdruck, und zwei Fassungen derselben Regel
                       -- laufen in diesem Projekt verlässlich
                       -- auseinander.
                       --
                       -- ?3 ist das Datum, ?12 der Zeitpunkt der
                       -- Aufnahme – gezählt wird ab eins, und die
                       -- unnummerierten Fragezeichen davor belegen
                       -- 1 bis 13. Wer oben eine Spalte einfügt, muss
                       -- diese beiden Zahlen mitziehen; ein Test hält
                       -- das fest.
                       CASE WHEN ?12 IS NOT NULL AND ?3 > ?12
                            THEN ?12 ELSE ?3 END)""",
            (
                digest,
                bucket,
                parsed.date.isoformat() if parsed.date else None,
                parsed.date.year if parsed.date else None,
                parsed.from_addr,
                parsed.from_name,
                parsed.subject,
                size,
                int(parsed.has_attachments),
                parsed.message_id,
                parsed.gespraech,
                # Ohne Angabe der Zeitpunkt jetzt. Beim Neuaufbau reicht der
                # Aufrufer den Zeitpunkt aus dem Journal nach - sonst stünde
                # dort der Tag des Neuaufbaus, und die Auskunft "wann kam
                # das ins Archiv" wäre falsch.
                archiviert or datetime.now().astimezone().isoformat(timespec="seconds"),
                getattr(parsed, "wichtigkeit", "normal"),
            ),
        )
        msg_id = cursor.lastrowid
        self._add_location(msg_id, account, folder, uid, flags)

        for art, adressen in (
            ("to", parsed.to_addrs),
            ("cc", parsed.cc_addrs),
            ("bcc", getattr(parsed, "bcc_addrs", [])),
        ):
            for adresse in adressen:
                self.db.execute(
                    "INSERT INTO recipients (msg_id, addr, art) VALUES (?, ?, ?)",
                    (msg_id, adresse.lower(), art),
                )

        names = []
        for att in parsed.attachments:
            self.db.execute(
                """INSERT INTO attachments
                       (msg_id, filename, extension, mime_type, size,
                        text_zeichen, inline)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (msg_id, att.filename, att.extension, att.mime_type, att.size,
                 getattr(att, "text_zeichen", -1),
                 int(getattr(att, "inline", False))),
            )
            if getattr(att, "ist_nutzanhang", True):
                names.append(att.filename)

        sender = f"{parsed.from_name} {parsed.from_addr}".strip()
        joined_names = " ".join(names)

        # Beide Volltexttabellen bekommen dieselbe Zeilennummer wie
        # messages, damit sich Treffer ohne Umweg zuordnen lassen.
        self.db.execute(
            """INSERT INTO search
               (rowid, subject, sender, recipients, body, attachment_names, attachment_text)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (
                msg_id,
                parsed.subject,
                sender,
                parsed.all_recipients,
                parsed.body,
                joined_names,
                attachment_text,
            ),
        )
        self.db.execute(
            """INSERT INTO search_tri (rowid, subject, sender, recipients, attachment_names)
               VALUES (?, ?, ?, ?, ?)""",
            (msg_id, parsed.subject, sender, parsed.all_recipients, joined_names),
        )
        return True

    def has_location(self, digest: str, account: str, folder: str) -> bool:
        """Sagt, ob diese Mail aus diesem Ordner schon aufgenommen wurde.

        Damit beim wiederholten Einlesen derselben Quelle nicht jedes Mal
        ein neuer Journaleintrag entsteht – archiviert wurde sie ja bereits,
        und zwar genau von dort.
        """
        return (
            self.db.execute(
                """SELECT 1 FROM locations l
                   JOIN messages m ON m.id = l.msg_id
                   WHERE m.hash = ? AND l.account = ? AND l.folder = ?""",
                (digest, account, folder),
            ).fetchone()
            is not None
        )

    def _add_location(
        self, msg_id: int, account: str, folder: str, uid: int | None, flags: str
    ) -> None:
        self.db.execute(
            """INSERT OR IGNORE INTO locations (msg_id, account, folder, uid, flags)
               VALUES (?, ?, ?, ?, ?)""",
            (msg_id, account, folder, uid, flags),
        )

    def remove(self, digest: str) -> bool:
        """Wirft eine Mail aus dem Index – etwa nachdem sie gelöscht wurde."""
        row = self.db.execute("SELECT id FROM messages WHERE hash = ?", (digest,)).fetchone()
        if row is None:
            return False
        msg_id = row["id"]
        self.db.execute("DELETE FROM search WHERE rowid = ?", (msg_id,))
        self.db.execute("DELETE FROM search_tri WHERE rowid = ?", (msg_id,))
        self.db.execute("DELETE FROM messages WHERE id = ?", (msg_id,))
        return True

    def set_category(self, digest: str, category: str) -> None:
        """Setzt die Aufbewahrungskategorie einer Mail."""
        self.db.execute(
            "UPDATE messages SET category = ? WHERE hash = ?", (category, digest)
        )

    def commit(self) -> None:
        self.db.commit()

    # --------------------------------------------------------------- Suchen

    #: Wonach sich sortieren lässt, und die Spalte dahinter. Als feste
    #: Zuordnung und nicht als durchgereichter Text: Ein Sortierfeld
    #: landet ungeschützt im SQL, weil es sich nicht als Parameter binden
    #: lässt. Was hier nicht steht, kommt nicht in die Abfrage.
    SORTIERFELDER = {
        # **``sortdatum`` und nicht ``date``.** Eine Mail, deren Datum
        # nach ihrer Aufnahme liegt, trägt ein gefälschtes – und klebt
        # sonst dauerhaft über allem anderen. Angezeigt wird weiterhin
        # das echte Datum; die Begründung steht am Schema.
        "datum": "m.sortdatum",
        "absender": "lower(coalesce(nullif(m.from_name, ''), m.from_addr))",
        "betreff": "lower(m.subject)",
        "groesse": "m.size",
        "anhang": "m.has_attachments",
    }

    @staticmethod
    def _mit_sicht(where: str, params, sicht) -> tuple[str, list]:
        """Hängt die Rechteprüfung an eine Bedingung an.

        An *einer* Stelle, damit sie nirgends vergessen wird. Ohne
        Sicht gilt »alles« – auf dem Arbeitsplatz gibt es keine
        Benutzer, und wer am Rechner sitzt, hat das Archiv ohnehin.
        """
        from mailburg.core.sicht import Sicht

        recht, werte = (sicht or Sicht.alles_sehen()).bedingung("m")
        if recht == "1":
            return where, list(params)
        return f"({where}) AND {recht}", [*params, *werte]

    def search(self, expression: str, limit: int = 200, offset: int = 0,
               sortierung: str = "datum", absteigend: bool = True,
               sicht=None) -> list[Hit]:
        """Führt eine vorbereitete Suchanfrage aus.

        Erwartet den fertigen SQL-Baustein aus
        :mod:`mailburg.search.query` – hier wird nicht mehr geparst.

        ``sicht`` grenzt auf die Postfächer ein, die der Abfragende
        sehen darf. Ohne Angabe gilt »alles«; siehe
        :mod:`mailburg.core.sicht`.
        """
        from mailburg.search.query import build

        where, params = build(expression)
        where, params = self._mit_sicht(where, params, sicht)
        feld = self.SORTIERFELDER.get(sortierung, self.SORTIERFELDER["datum"])
        richtung = "DESC" if absteigend else "ASC"
        # Das Datum als zweiter Schlüssel: Bei gleichem Absender oder
        # gleicher Größe wäre die Reihenfolge sonst beliebig und änderte
        # sich beim Nachladen - die Liste sprünge dem Anwender weg.
        #
        # **Auch hier das Sortierdatum.** Stünde hier ``m.date``, käme
        # eine Mail aus der Zukunft bei gleichem Erstschlüssel doch
        # wieder nach oben - und nach der Umstellung auf 2026-10-07
        # teilen sich im Firmenarchiv 589.058 Mails genau diesen Wert.
        # Gemessen am 27.11.2026: Mit ``m.date`` als zweitem Schlüssel
        # standen die beiden Spam-Nachrichten wieder auf Rang 1 und 2.
        rows = self.db.execute(
            f"""SELECT m.hash, m.bucket, m.subject, m.from_addr, m.from_name,
                       m.date, m.size, m.has_attachments, m.category,
                       m.message_id
                FROM messages m
                WHERE {where}
                ORDER BY {feld} {richtung}, m.sortdatum DESC
                LIMIT ? OFFSET ?""",
            (*params, limit, offset),
        ).fetchall()

        return [
            Hit(
                hash=row["hash"],
                bucket=row["bucket"],
                subject=row["subject"] or "(ohne Betreff)",
                from_addr=row["from_addr"] or "",
                from_name=row["from_name"] or "",
                date=row["date"],
                size=row["size"],
                has_attachments=bool(row["has_attachments"]),
                category=row["category"] or "unbestimmt",
                message_id=row["message_id"] or "",
            )
            for row in rows
        ]

    def nachricht(self, digest: str, sicht=None) -> Hit | None:
        """Eine einzelne Nachricht über ihren Hash – oder nichts.

        **Mit derselben Rechteprüfung wie die Suche.** Ein eigener Weg
        »hole Mail mit Hash X« ohne sie wäre genau die Stelle, an der
        ein Leck entsteht: Wer eine Kennung errät, aus einer alten
        Verknüpfung kennt oder in einer weitergeleiteten Adresse findet,
        käme sonst an jede Mail im Archiv.

        Gibt auch dann nichts zurück, wenn es die Mail gibt, der
        Abfragende sie aber nicht sehen darf – die Unterscheidung
        gehört nicht hierher, sondern verrät sie.
        """
        where, params = self._mit_sicht("m.hash = ?", [digest], sicht)
        row = self.db.execute(
            f"""SELECT m.hash, m.bucket, m.subject, m.from_addr, m.from_name,
                       m.date, m.size, m.has_attachments, m.category,
                       m.message_id
                FROM messages m
                WHERE {where} LIMIT 1""",
            params,
        ).fetchone()
        if row is None:
            return None
        return Hit(
            hash=row["hash"],
            bucket=row["bucket"],
            subject=row["subject"] or "(ohne Betreff)",
            from_addr=row["from_addr"] or "",
            from_name=row["from_name"] or "",
            date=row["date"],
            size=row["size"],
            has_attachments=bool(row["has_attachments"]),
            category=row["category"] or "unbestimmt",
            message_id=row["message_id"] or "",
        )

    def verlauf(self, digest: str, sicht=None) -> list[Hit]:
        """Alle Nachrichten desselben Gesprächs, älteste zuerst.

        Zusammengehalten über ``References`` beziehungsweise
        ``In-Reply-To``, wie RFC 5322 es vorsieht – nicht über den
        Betreff. Der lässt sich ändern, und zwei Mails mit dem Betreff
        »Rechnung« haben oft nichts miteinander zu tun.

        **Mit derselben Rechteprüfung wie überall.** Ein Gespräch kann
        über mehrere Postfächer laufen; wer nur eines sehen darf, bekommt
        auch nur die Teile daraus. Das ist keine Lücke, sondern der Sinn
        der Sache – aber es heißt auch, dass ein angezeigter Verlauf nie
        die Gewähr trägt, vollständig zu sein.

        Eine Mail ohne Kennung gehört zu keinem Gespräch; dann kommt
        eine leere Liste zurück statt aller kennungslosen Mails.
        """
        zeile = self.db.execute(
            "SELECT gespraech FROM messages WHERE hash = ?", (digest,)
        ).fetchone()
        if zeile is None or not zeile["gespraech"]:
            return []

        where, params = self._mit_sicht(
            "m.gespraech = ?", [zeile["gespraech"]], sicht
        )
        rows = self.db.execute(
            f"""SELECT m.hash, m.bucket, m.subject, m.from_addr, m.from_name,
                       m.date, m.size, m.has_attachments, m.category,
                       m.message_id
                FROM messages m
                WHERE {where}
                ORDER BY m.date ASC""",
            params,
        ).fetchall()

        return [
            Hit(
                hash=row["hash"],
                bucket=row["bucket"],
                subject=row["subject"] or "(ohne Betreff)",
                from_addr=row["from_addr"] or "",
                from_name=row["from_name"] or "",
                date=row["date"],
                size=row["size"],
                has_attachments=bool(row["has_attachments"]),
                category=row["category"] or "unbestimmt",
                message_id=row["message_id"] or "",
            )
            for row in rows
        ]

    def count(self, expression: str = "", sicht=None) -> int:
        """Zählt, wie viele Mails auf eine Anfrage passen.

        **Mit derselben Einschränkung wie die Suche.** Eine Trefferzahl,
        die mehr nennt, als die Liste zeigt, verrät genau das, was die
        Rechte verbergen sollen.
        """
        from mailburg.search.query import build

        where, params = build(expression)
        where, params = self._mit_sicht(where, params, sicht)
        return self.db.execute(
            f"SELECT COUNT(*) FROM messages m WHERE {where}", params
        ).fetchone()[0]

    def known_hashes(self) -> set[str]:
        """Alle Hashes im Index – für den Abgleich mit der Ablage."""
        return {r[0] for r in self.db.execute("SELECT hash FROM messages")}

    def fundorte(self, digest: str, sicht=None) -> list[tuple[str, str, str]]:
        """Wo eine Mail überall lag – Konto, Ordner und ihre Marken.

        Für das Zurückspielen: Ohne die Fundorte landet alles in einem
        Topf, und ein wiederhergestelltes Postfach hat keine Ordner mehr.

        **Auch das gehorcht den Rechten.** Sonst verriete die Ordnerliste
        einer sichtbaren Mail, in welchen fremden Postfächern sie sonst
        noch liegt – und Ordnernamen sind selbst eine Auskunft.
        """
        from mailburg.core.sicht import Sicht

        blick = sicht or Sicht.alles_sehen()
        return [
            (r["account"], r["folder"], r["flags"] or "")
            for r in self.db.execute(
                """SELECT l.account, l.folder, l.flags
                   FROM locations l JOIN messages m ON m.id = l.msg_id
                   WHERE m.hash = ?
                   ORDER BY l.account, l.folder""",
                (digest,),
            )
            if blick.darf_sehen(r["account"])
        ]

    def accounts(self, sicht=None) -> list[tuple[str, str, int]]:
        """Konten und Ordner mit ihrer jeweiligen Anzahl – für den Ordnerbaum.

        **Auch der Baum gehorcht den Rechten.** Sonst stünden dort die
        Namen aller Postfächer im Haus – und die verraten schon für sich
        genommen einiges, auch ohne dass eine einzige Mail lesbar wäre.
        """
        from mailburg.core.sicht import Sicht

        blick = sicht or Sicht.alles_sehen()
        return [
            (r["account"], r["folder"], r["n"])
            for r in self.db.execute(
                """SELECT account, folder, COUNT(*) AS n
                   FROM locations GROUP BY account, folder
                   ORDER BY account, folder"""
            )
            if blick.darf_sehen(r["account"])
        ]

    def account_totals(self, sicht=None) -> dict[str, int]:
        """Je Konto, wie viele *Mails* dort liegen – nicht wie viele Fundorte.

        Der Unterschied ist bei Proton beträchtlich: Dort trägt jede Mail
        neben ihrem Ordner noch Etiketten, und jedes Etikett ist ein
        weiterer Fundort. Wer die Fundorte addiert, kommt auf eine Zahl,
        die es nicht gibt – gemessen 2.877 statt der tatsächlichen 2.078.
        """
        from mailburg.core.sicht import Sicht

        blick = sicht or Sicht.alles_sehen()
        return {
            r["account"]: r["n"]
            for r in self.db.execute(
                """SELECT account, COUNT(DISTINCT msg_id) AS n
                   FROM locations GROUP BY account"""
            )
            if blick.darf_sehen(r["account"])
        }

    def ordner_umbenennen(self, account: str, alt: str, neu: str) -> int:
        """Zieht alle Fundorte eines Ordners auf den neuen Namen um.

        Gibt zurück, wie viele umgezogen sind. Gibt es den neuen Namen
        schon – etwa weil ein früherer Lauf ihn bereits angelegt hat –,
        werden die Doppelten still verworfen: Dieselbe Mail zweimal im
        selben Ordner ist kein Fundort mehr, sondern ein Fehler.
        """
        vorher = self.db.execute(
            "SELECT COUNT(*) FROM locations WHERE account = ? AND folder = ?",
            (account, alt),
        ).fetchone()[0]
        if not vorher:
            return 0

        self.db.execute(
            """UPDATE OR REPLACE locations SET folder = ?
               WHERE account = ? AND folder = ?""",
            (neu, account, alt),
        )
        return vorher

    def max_uid(self, account: str, folder: str) -> int:
        """Die höchste UID, die aus diesem Ordner tatsächlich im Archiv liegt.

        Der Anhaltspunkt für den nächsten IMAP-Abruf. Bewusst aus dem Index
        und nicht aus einer mitgeschriebenen Zahl – siehe
        ``mailburg.core.sync``.
        """
        row = self.db.execute(
            """SELECT MAX(uid) FROM locations WHERE account = ? AND folder = ?""",
            (account, folder),
        ).fetchone()
        return int(row[0]) if row and row[0] is not None else 0

    def uids_im_ordner(self, account: str, folder: str) -> set[int]:
        """Alle UIDs, die aus diesem Ordner im Archiv liegen.

        Für den Abgleich mit dem Postfach: Was der Server hat und hier
        fehlt, ist noch nicht archiviert – und darf dort nicht gelöscht
        werden.
        """
        return {
            int(zeile[0])
            for zeile in self.db.execute(
                "SELECT uid FROM locations WHERE account = ? AND folder = ? "
                "AND uid IS NOT NULL",
                (account, folder),
            )
        }

    def statistics(self, sicht=None) -> dict[str, int]:
        """Kennzahlen für die Übersicht.

        **Auch hier gilt die Sicht.** »2.431 Mails im Archiv« ist für
        jeden Benutzer eine andere Zahl; eine gemeinsame verriete den
        Umfang dessen, was er nicht sehen darf.
        """
        from mailburg.core.sicht import Sicht

        recht, werte = (sicht or Sicht.alles_sehen()).bedingung("m")
        if recht == "1":
            one = lambda sql: self.db.execute(sql).fetchone()[0]  # noqa: E731
            return {
                "mails": one("SELECT COUNT(*) FROM messages"),
                "anhaenge": one("SELECT COUNT(*) FROM attachments"),
                "fundorte": one("SELECT COUNT(*) FROM locations"),
                "bytes": one("SELECT COALESCE(SUM(size), 0) FROM messages"),
            }

        def gezaehlt(sql: str) -> int:
            return self.db.execute(sql, werte).fetchone()[0]

        return {
            "mails": gezaehlt(
                f"SELECT COUNT(*) FROM messages m WHERE {recht}"),
            "anhaenge": gezaehlt(
                f"""SELECT COUNT(*) FROM attachments a
                    JOIN messages m ON m.id = a.msg_id WHERE {recht}"""),
            # Nur die Fundorte in erlaubten Postfächern: Die Zahl aller
            # Fundorte einer sichtbaren Mail verriete, in wie vielen
            # weiteren Postfächern sie noch liegt.
            "fundorte": self.db.execute(
                f"""SELECT COUNT(*) FROM locations l
                    WHERE l.account IN ({','.join('?' for _ in werte)})""",
                werte,
            ).fetchone()[0],
            "bytes": gezaehlt(
                f"SELECT COALESCE(SUM(m.size), 0) FROM messages m WHERE {recht}"),
        }

    def optimize(self) -> None:
        """Verdichtet die Volltextindizes. Lohnt nach einem großen Durchlauf."""
        self.db.execute("INSERT INTO search(search) VALUES('optimize')")
        self.db.execute("INSERT INTO search_tri(search_tri) VALUES('optimize')")
        self.db.commit()
        self.db.execute("ANALYZE")

    def close(self) -> None:
        self.db.commit()
        self.db.close()
        self.geschlossen = True

    #: Ob dieser Index schon zugemacht wurde.
    #:
    #: **Warum das nach außen sichtbar ist.** Ein geschlossenes
    #: ``sqlite3``-Objekt sieht von außen aus wie ein offenes; erst der
    #: Zugriff wirft. Die Oberfläche hält das Modell und den Index
    #: getrennt, und beim Schließen eines Fensters kommt Qt noch einmal
    #: mit einem ``sort()`` – dann steht ein Traceback im Protokoll, wo
    #: nichts mehr zu tun war.
    geschlossen = False

    def __enter__(self) -> Index:
        return self

    def __exit__(self, *exc: object) -> None:
        self.close()


class SqliteZuAlt(RuntimeError):
    """Das SQLite dieses Systems kann den Zweitindex nicht anlegen.

    **Gefunden am 2026-09-16 beim ersten AppImage-Bau.** In einem
    Debian-12-Container brach das Anlegen eines Archivs ab mit
    ``sqlite3.OperationalError: error in tokenizer constructor`` – mitten
    in einem Traceback, ohne ein Wort darüber, was dem System fehlt.

    Betroffen ist nicht nur das AppImage: **Wer MailBurg auf einer
    älteren Distribution aus dem Quelltext einrichtet, bekommt beim
    ersten Archiv genau diesen Absturz.** Die Anforderung stand nirgends
    und wurde nirgends geprüft.

    Dieselbe Sorte Fehler wie zwei Tage zuvor bei PySide6, nur eine
    Schicht tiefer: Eine Voraussetzung fehlt, und statt einer Auskunft
    kommt ein Absturz.
    """

    def __init__(self, vorhanden: str) -> None:
        self.vorhanden = vorhanden
        super().__init__(
            f"Das SQLite dieses Systems ist zu alt für MailBurgs "
            f"Zweitindex.\n"
            f"Vorhanden ist {vorhanden}; gebraucht wird eine Fassung, die "
            f"beim Dreizeichen-Index\ndie Angabe »remove_diacritics« "
            f"annimmt.\n\n"
            f"Dieser Index ist es, der »muller« auch »Müller« finden lässt "
            f"und\n»rechnung« auch in »Schlussrechnung«.\n\n"
            f"Nachgemessen am 16.09.2026:\n"
            f"  Debian 12, Ubuntu 22.04 und Linux Mint 21   reichen nicht\n"
            f"  Debian 13, Ubuntu 24.04, Mint 22, Fedora, Arch   reichen\n\n"
            f"Abhilfe ist eine neuere Distribution. **Das AppImage hilft "
            f"hier nicht:**\nEs bringt zwar sein eigenes SQLite mit, "
            f"verlangt aber selbst ein System\nab Ubuntu 24.04 oder "
            f"Debian 13."
        )


def trigramm_moeglich() -> bool:
    """Ob dieses SQLite den Zweitindex anlegen kann.

    **Ausprobiert, nicht an der Versionsnummer abgelesen.** Welche
    SQLite-Fassung die Angabe ``remove_diacritics`` beim
    Dreizeichen-Index annimmt, ließe sich nachschlagen – aber
    Distributionen portieren Änderungen zurück, und dann stimmt die
    Nummer nicht mehr mit der Fähigkeit überein. Gefragt wird deshalb das
    SQLite selbst, in einer Datenbank im Arbeitsspeicher.

    Kostet eine knappe Millisekunde und wird einmal je Archiv gebraucht.
    """
    try:
        with sqlite3.connect(":memory:") as probe:
            probe.execute(
                "CREATE VIRTUAL TABLE probe USING fts5("
                "feld, tokenize = 'trigram remove_diacritics 1')"
            )
    except sqlite3.Error:
        return False
    return True


class IndexOutdated(RuntimeError):
    """Der vorhandene Index passt nicht zur Programmfassung.

    Trägt die Fassungsnummern mit, damit ein Aufrufer entscheiden kann,
    statt nur eine Zeichenkette weiterzureichen.
    """

    def __init__(self, vorhanden: int, gebraucht: int) -> None:
        self.vorhanden = vorhanden
        self.gebraucht = gebraucht
        super().__init__(
            f"Der Suchindex stammt aus Fassung {vorhanden}, gebraucht wird "
            f"{gebraucht}. Er muss neu aufgebaut werden – die Mails sind "
            f"davon nicht betroffen.\n"
            f"    mailburg neuaufbau ARCHIVVERZEICHNIS"
        )


def verwerfen(pfad: Path) -> None:
    """Löscht eine Indexdatei samt ihrer Begleitdateien.

    WAL und SHM gehören dazu. Bleibt eines von beiden liegen, öffnet
    SQLite die neue, leere Datei und spielt den alten Schreibvorrat
    darüber – heraus käme ein Index, der halb aus der alten Fassung
    stammt. Genau davor sollte das Löschen ja schützen.
    """
    pfad.unlink(missing_ok=True)
    for anhang in ("-wal", "-shm"):
        pfad.with_name(pfad.name + anhang).unlink(missing_ok=True)
