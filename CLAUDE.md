# CLAUDE.md

Landkarte des Repositorys. Ergänzt [README.md](README.md) und
[TODO.md](TODO.md), wiederholt sie nicht.

## Hier war Schluss (Stand 2026-12-03, Donnerstag) – zwei Befunde aus dem Betrieb

### Nachmittags: die Trefferliste sprang beim Öffnen eines Anhangs nach oben

Stephans erste Fassung des Befundes war mehrdeutig – *»wenn man auf
der rechten Seite reinklickt«* –, und ich habe gesagt, dass ich sie so
verstehe: einen Treffer anklicken. **Das war falsch**, und nachgefragt
kam der eigentliche Ablauf:

> wenn ich etwas runter scrolle und dann auf eine Mail links klicke,
> dann sieht man das rechts und wenn ich dann auf die rechte Seite
> klicke, weil dort eine pdf drin ist, die öffnen möchte, dann scrollt
> die linke Leiste wieder ganz nach oben

*Die Rückfrage hat fünf Minuten gekostet und eine falsche Korrektur
verhindert.* Beim Raten hätte ich nur die Trefferzeilen angefasst und
den Anhang-Link übersehen – also genau die Stelle, die Stephan meinte.

**Die Ursache:** Dem Anhang-Link fehlte `download`. Der Browser hielt
ihn für eine Navigation, verließ die Seite, bekam
`Content-Disposition: attachment` und lud doch nur herunter. Die Reise
war umsonst, aber die Seite war durch sie hindurch.

**Der Beleg, dass es so gemeint war, stand im eigenen Code:** Das
Skript des Rahmens schaltet den Hinweis »MailBurg sucht …« bei jedem
Klick auf einen eigenen Link ein – `!a.hasAttribute("download")`. Die
Ausnahme war vorgesehen, die Anhänge haben das Attribut nur nie
bekommen. Nebenbei blitzte der Suchhinweis deshalb bei jedem Anhang
auf.

**An der Funktion ändert das nichts.** `lesen.py` liefert jeden Anhang
als `application/octet-stream` mit `attachment` aus, damit kein fremdes
HTML im Kontext des Dienstes läuft. Der Browser lädt also sowieso
herunter; `download` sagt ihm das nur vorher.

Dazu bekam jede Trefferzeile eine Sprungmarke `#t-…`, auf die ihr
eigener Link zeigt – damit hält auch der Klick auf einen Treffer die
Stelle. Beides ohne JavaScript.

**Und dann zeigte Stephans drittes Bildschirmfoto eine Stelle, die
ich übersehen hatte:** den Knopf »Als Datei speichern (.eml)«. Derselbe
Mangel, und er steht an zwei Orten – unter der Mail und oben in der
Werkzeugleiste. *Genau das Muster, das in diesem Projekt schon
mehrfach auseinandergelaufen ist: das Wappen, der doppelt geöffnete
Anhang, die AppStream-Datei, PySide6 in den Abhängigkeiten.*

**Aber nicht pauschal.** Die drei Knöpfe sehen verwandt aus und sind
es nicht:

| Knopf | `lesen.py` sendet | `download`? |
|---|---|---|
| Als Datei speichern (.eml) | `attachment` | ja |
| Im Mailprogramm öffnen | `inline` | **nein** |
| Ganze Seite | HTML | nein |

»Im Mailprogramm öffnen« liefert absichtlich `inline` aus, damit der
Browser die Nachricht dem Betriebssystem überlässt – und das ist das
eingerichtete Mailprogramm. Ein `download` dort hätte dem Knopf genau
seinen Zweck genommen. **Eine pauschale Korrektur hätte eine
Funktion zerstört, um eine andere zu reparieren**; deshalb steht die
Unterscheidung jetzt in einem Test und nicht nur in einem Kommentar.

Die Werkzeugleiste nimmt dafür ein freiwilliges fünftes Feld. Alte
Vier-Tupel bleiben gültig – auch das geprüft, denn die Leiste wird
von fünf Seiten aufgerufen.

### Abends: alle drei Befunde hatten dieselbe Wurzel

Nach dem Einspielen der 1.9.4 auf dem Firmenserver kamen zwei
weitere Meldungen, und beide waren Folgen der ersten Korrektur:

1. *»Die linke Leiste funktioniert jetzt, aber die Mail wird rechts
   nicht angezeigt!«* – der Vorschau fehlte `position: sticky`, seit
   es sie gibt. Die Postfachspalte daneben hatte es von Anfang an.
2. *»Man muss bei jeder Mail mit der Maus auf der rechten Seite nach
   oben gehen!«* – der Browser überträgt die Rollposition der
   rechten Spalte von der vorigen Mail auf die neue.

**Beide waren vorher unsichtbar**, weil die Seite bei jedem Klick an
den Anfang sprang. Erst dadurch, dass die Liste stehenblieb, traten
sie hervor. *Eine Korrektur, die einen Mangel aufdeckt, hat ihn
nicht verursacht – aber für den Anwender sieht es genauso aus.*

Dann der eigentliche Punkt:

> Das sieht dann jedes mal aus wie ein Sekundenbruchteil aus- und
> wieder angeschaltet und das ist nicht augenfreundlich und sieht
> nicht professionell aus!

**Damit war klar, dass die drei Flicken das Symptom behandelt
hatten.** Die Wurzel ist, dass jeder Klick die ganze Seite neu lädt:

| Befund | Ursache |
|---|---|
| Liste springt nach oben | Seite neu |
| Vorschau außer Sicht | Seite neu |
| Mail beginnt in der Mitte | Seite neu |
| Flackern | Seite neu |

Die ersten drei ließen sich einzeln flicken, das vierte nicht – kein
Kniff macht einen Seitenneuaufbau unsichtbar.

### Der Maßstab ist MailStore, und das gehört so

Auf die Frage, was genau fehlt, kam nicht »Flackern weg«, sondern
ein Vergleich:

> Da ist es so, dass die linke Seite an der Position stehen bleibt
> egal ob ich eine Mail von weiter oben oder unten nehme. Und das
> "Fenster" auf der rechten Seite ist fix. Deshalb bewegt sich da
> dann optisch nur im rechten Fenster etwas.

**Das ist die Software, die die Mitarbeiter täglich benutzen.** Wer
beide kennt, misst die eine an der anderen – und MailStore ist ein
Programmfenster, in dem so etwas selbstverständlich ist.

**Deshalb tauscht die Weboberfläche jetzt nur die rechte Spalte.**
Beim Klick auf einen Treffer holt das Skript die Seite per `fetch`,
schneidet die `.vorschau` heraus und ersetzt die vorhandene. Links
wird gar nichts angefasst.

Damit ist auch die Hälfte der Flicken von vorher überflüssig
geworden – die gemerkte Scrollposition etwa greift nur noch, wenn
jemand ohne JavaScript arbeitet oder die Seite neu lädt. Sie bleibt
trotzdem: Sie ist die Grundlage, auf der der Austausch nur eine
Verbesserung ist.

**Was dabei nicht kaputtgehen durfte**, und jedes davon ist ein
eigener ausgeführter Test:

- Strg-Klick, Mittelklick und Umschalt-Klick öffnen weiterhin einen
  neuen Tab beziehungsweise ein neues Fenster – mit der *ganzen*
  Seite.
- Ohne `fetch`, `DOMParser`, `history.pushState` oder `replaceWith`
  greift das Skript gar nicht erst ein.
- Scheitert der Austausch, wird navigiert. **Das deckt »Anmeldung
  abgelaufen« mit ab:** Dann kommt die Anmeldeseite zurück, in der
  es keine `.vorschau` gibt, und der Browser geht den gewöhnlichen
  Weg dorthin, statt stumm stehenzubleiben.
- Die Adresse kommt per `pushState` in den Verlauf; sonst zeigte ein
  Neuladen etwas anderes als der Bildschirm.

**Der Testtreiber ist dafür neu geschrieben worden, nicht
geflickt.** Er prüft 17 Fälle durch Ausführen. Dabei fiel ein Fehler
im Treiber selbst auf: Dem Attrappen-Element für `a.offen` fehlte
`scrollIntoView`, und prompt meldete Fall 6 eine 0 statt einer 1.
*Hätte ich die Ausgabe nur überflogen, wäre der Test stumm wertlos
geworden.*

Stephan hat alles am Firmenserver bestätigt, Strg-Klick
eingeschlossen.

### Nur die Weboberfläche, und das ist kein Zufall

Stephan: *»Das ist aber nur bei der Browser-Lösung so, in meiner
MailBurg-Installation hier auf dem Rechner ist das nicht so!«*

Richtig, und der Grund benennt den Unterschied der beiden Fassungen:
Im Fenster ist die Trefferliste ein Qt-Element, das seine Stelle
behält. Im Browser ist jeder Klick eine neue Seite, und eine neue
Seite beginnt oben.

**Das ist zugleich der Maßstab.** Wer beide Fassungen benutzt,
erwartet im Browser, was er im Fenster kennt.

### Und die Begründung hat die Lösung geändert

Auf die Frage, ob die Sprungmarke genügt, kam nicht »ja« oder
»nein«, sondern der Arbeitsablauf dahinter:

> Ich suche von einen Kunden eine Mail, finde aber bei der Suche 40
> Mails, dann möchte ich auf der linken Seite immer sehen in welcher
> Mail ich mich befinde um dann die nächste zu nehmen und so
> chronologisch vorzugehen!

**Damit war die Marke zu wenig** – sie zieht den Treffer nach oben,
und die Mails davor sind weg. Wer eine Liste durchgeht, braucht die
Nachbarn in beide Richtungen.

**Und sie verriet einen zweiten Fall**, den ich sonst übersehen
hätte: Wer den untersten sichtbaren Treffer anklickt, bekommt ihn
mit der genauen Stelle zwar zurück – aber halb abgeschnitten am
Rand, und die Markierung sieht man nicht. Dann ist »wo bin ich«
wieder offen, obwohl die Liste stillstand. Deshalb rückt das Skript
den gewählten Treffer hinterher ins Bild, mit `block: "nearest"`:
Steht er schon da, geschieht gar nichts.

*Nach dem Was zu fragen hätte »ja, exakt« ergeben. Nach dem Warum zu
fragen hat einen zweiten Mangel mitgefunden.*

### Zwei Lagen, und die untere trägt ohne Skript

- **Ohne JavaScript:** die Sprungmarke `#t-…`. Der Treffer kommt
  wenigstens ins Bild.
- **Mit JavaScript:** die genaue Stelle aus `sessionStorage`, dazu
  das Hineinrücken. Genauigkeit statt Funktion – ein Browser ohne
  Skripte verliert nur die erste.

`sessionStorage` und nicht `localStorage`: Zwei Fenster nebeneinander
sind in einem Archiv der Normalfall, und das eine soll das andere
nicht verschieben. Jeder Zugriff in `try` – in privaten Fenstern
wirft schon das Lesen, und eine Stelle in einer Liste ist es nicht
wert, dass daran eine Seite zerbricht.

### Das Skript wird ausgeführt, nicht gelesen

`tests/skript_ausfuehren.js` holt den Block aus der **gebauten**
Seite – eine Kopie wäre beim nächsten Eingriff still veraltet – und
lässt ihn in einem von Hand gebauten DOM laufen (kein jsdom; eine
Fremdabhängigkeit für vierzig Zeilen Skript wäre unverhältnismäßig).
`tests/test_stelle_bleibt.py` ruft ihn auf und prüft sieben Fälle.

**Ob `sessionStorage.setItem` im Quelltext steht, sagt nichts
darüber, ob es beim richtigen Klick aufgerufen wird.** Beide
Gegenproben belegen das: ohne `scrollIntoView` zwei rote Tests, ohne
die Einschränkung auf Treffer-Links einer.

Node liegt auf allen drei CI-Läufern vor. Fehlt es, ist der Test
übersprungen – und das steht dann auch da.

**Geprüft am gerenderten HTML**, nicht nur an Tests: 27 Zeilen, alle
mit passendem Sprungziel, keine doppelte Marke. Dabei fiel auf, dass
die erste Messung »0 Anhang-Links« ergab – die gewählte Mail hatte
gar keinen Anhang. *Eine Null, die wie ein Erfolg aussieht, ist der
gefährlichste Messwert.*

Werkzeug dafür im Notizordner: `trefferliste()` ist eine reine
Funktion, Treffer rein, HTML raus. Für das Ansehen der Oberfläche
braucht es **keinen** Webserver – was gut ist, weil `uvicorn` und
`fastapi` auf diesem Rechner gar nicht installiert sind (daher auch
die 96 übersprungenen Tests).

### Vormittags: eine Migration, die beim Abbruch aufgibt

**Ein Regressionsfehler meiner eigenen Änderung vom 01.12., zwei Tage
im Produktivbetrieb unbemerkt.** Stephan mit einem Bildschirmfoto:
*»Warum sind bei der Suche die Mails nicht mehr chronologisch
aufgeführt?«*

### Die Messung, die alles klärte – zwei Zahlen

Die Trefferliste zeigte bei 24 Treffern ein Muster, das nach
Einfügereihenfolge aussah: 02.12.2026, 30.11.2026, dann 14.10.2025,
20.10.2025, 23.10.2025, 30.12.2025 … gruppenweise aufsteigend. Aus
dem Quelltext war nichts zu sehen – `ORDER BY m.sortdatum DESC` stand
richtig da, die Suchbedingung war richtig, die Migration richtig.

**Statt weiter zu lesen, habe ich gemessen.** Ein Befehl an Stephan:

```powershell
python -c "import sqlite3; db=sqlite3.connect(r'…\index\….db'); print(db.execute('SELECT COUNT(*), COUNT(sortdatum) FROM messages').fetchone())"
```

Antwort: **595701, 221**. Von 595.701 Mails hatten 221 ein
Sortierdatum – genau die, die nach der Aktualisierung neu
hereinkamen. Der ganze Altbestand stand auf NULL, und dann zeigt
SQLite die Einfügereihenfolge.

*Dieselbe Lehre wie am 02.12., nur einen Tag später angewandt statt
vier Wochen.*

### Warum eine festgeschriebene Spalte eine leere Spalte sein kann

Nachgestellt, nicht erinnert – 30 Zeilen in den Notizordner:

```python
db.execute("ALTER TABLE messages ADD COLUMN sortdatum TEXT")
print(db.in_transaction)      # False
db.execute("UPDATE messages SET sortdatum = date")
print(db.in_transaction)      # True
db.close()                    # ohne commit
# Ergebnis: Spalte vorhanden, 0 von 5000 gefüllt
```

**Pythons `sqlite3` eröffnet eine Transaktion nur vor `INSERT`,
`UPDATE` und `DELETE` – nicht vor DDL.** Die neue Spalte ist also
schon festgeschrieben, während das Füllen noch läuft. Wird der
Prozess in diesem Fenster beendet, rollt SQLite **nur das Füllen**
zurück.

Bei 7,26 GB ist dieses Fenster minutenlang offen. Am 01.12. sah die
Migration auf dem Firmenserver wie ein Hänger aus – »timed out«,
»database is locked« –, der Dienst wurde gestoppt, und damit war die
Nachrüstung für immer halb erledigt.

### Der eigentliche Konstruktionsfehler

`_spalten_ergaenzen()` fragte »gibt es die Spalte?«. Die Antwort war
ja, also lief das Füllen nie wieder an.

**Ein einmaliger Abbruch war endgültig.** Ohne Fehlermeldung, ohne
zweite Chance – nur eine Trefferliste in willkürlicher Ordnung, die
niemand als Fehler erkennt, bis jemand genau hinsieht.

**Behoben über eine Vermerktabelle `nachruestung`.** Spalte anlegen,
füllen und vermerken liegen jetzt in einer Transaktion
(`BEGIN IMMEDIATE`). Bricht es ab, ist auch die Spalte wieder weg und
alles läuft beim nächsten Start erneut. *Der Vermerk, nicht die
Spalte, ist das Zeugnis.*

Drei Feinheiten, die dazugehören:

- **`WHERE sortdatum IS NULL` im Nachfüllbefehl.** Wem die 1.9.0
  durchlief, der hat gefüllte Spalten aber keinen Vermerk – bei ihm
  greift der Befehl auf keine einzige Zeile zu. Ohne das `WHERE`
  würde die Korrektur alle bestrafen, bei denen es geklappt hat.
- **Nicht auf NULL prüfen statt auf den Vermerk.** `date` darf leer
  sein; eine Mail ohne Datum behält auch nach dem Füllen NULL. Eine
  NULL-Prüfung würde das volle `UPDATE` bei *jedem* Öffnen neu
  anwerfen – aus einem einmal zu langen Start würde ein dauerhaft zu
  langer.
- **Ein neu angelegtes Archiv bekommt den Vermerk sofort.** Es
  entsteht vollständig und braucht keine Nachrüstung; ohne Vermerk
  hielte es sich bei jedem Öffnen für nachrüstbedürftig und holte
  sich dafür eine Schreibsperre – auch dort, wo nur gelesen wird.
  **Dieses Loch steckte in meiner ersten Fassung der Korrektur.**

### Zwei Gegenproben, und die erste war wertlos

Der erste Versuch: alter Code, neue Tests. **Rot – aber aus dem
falschen Grund.** Die Tests scheiterten an fehlenden Namen
(`_nachruesten`, `nachruestung`), nicht an falschem Verhalten. Das
beweist nichts.

Die richtige Gegenprobe dreht die *geprüfte Entscheidung* zurück und
lässt alles andere stehen:

```
if not fehlt:   # GEGENPROBE: die alte Pruefung
    continue
```

→ `AssertionError: 3 != 0` – genau Stephans Fehler. Und ohne
`BEGIN IMMEDIATE` → `'sortdatum' unexpectedly found in {…}`.

**Der zweite Test war anfangs auch zu schwach.** Er prüfte, ob beim
Vermerk eine Transaktion offen ist – nach einem `UPDATE` ist sie das
immer, auch ohne `BEGIN`. Er wäre grün geblieben. Jetzt prüft er, ob
die **Spalte** nach dem Abbruch weg ist; nur das beweist, dass die
Transaktion beides umfasste.

### Was daraus als Regel folgt

**Eine Migration, die Minuten dauert, muss den Abbruch als Normalfall
einplanen – nicht als Ausnahme.** Niemand wartet minutenlang vor
einem scheinbar hängenden Server, ohne irgendwann abzubrechen. Dass
er es tut, ist vorhersehbar und gehört in den Entwurf, nicht in die
Fehlersuche danach.

### Nebenbefund aus einer ResourceWarning

Wirft `_ensure_schema()`, blieb die Datenbankverbindung offen – es
gab kein Objekt mehr, an dem jemand `close()` hätte rufen können.
Betroffen: `IndexOutdated`, `SqliteZuAlt`, jede abgebrochene
Nachrüstung. **Unter Windows ist eine offene SQLite-Datei gesperrt;
aus dieser Ecke kamen die `WinError 32` beim Aufräumen der
Testordner.** Jetzt schließt der Konstruktor sie, bevor er
weiterwirft.

### Der Firmenindex ist nachgefüllt – und liefert die Zahl, die fehlte

Noch am selben Abend von Hand, mit angehaltenem Dienst:

```
(595702, 591645) 194 Sekunden
```

**194 Sekunden** – das ist die ehrliche Zahl für dieselbe Arbeit, die
am 01.12. wie ein Hänger aussah. Sie ersetzt die 0,7 Sekunden aus dem
Spielzeugdatensatz. *Die Lehre war nie »keine Zahlen nennen«, sondern
»keine Zahlen aus Daten, die nicht aussehen wie die Wirklichkeit«.*

**4.057 Mails blieben ohne Sortierdatum**, und das ist richtig so: Sie
tragen keine `Date:`-Kopfzeile. Ein erfundenes Datum wäre in einem
Archiv eine Verfälschung; dafür gibt es seit dem 27.11. einen eigenen
Test.

Nebenbei belegen sie eine Entwurfsentscheidung von heute Nachmittag
am Objekt: Hätte die Prüfung auf »ist die Spalte leer?« statt auf
»steht der Vermerk?« gesehen, fände sie bei **jedem** Start 4.057
offene Zeilen und würfe das 194-Sekunden-`UPDATE` wieder an. Vorher
war das eine Überlegung, jetzt ist es eine Messung.

2593 Tests grün.

## Hier war Schluss (Stand 2026-12-02, Mittwoch) – vier Wochen die falsche Abfrage gemessen

**Zwei Fassungen, beide aus Rückmeldungen.** Und der erste Befund des
Tages räumt mit einer Messreihe auf, auf die ich mich seit vier
Wochen berufen habe.

### Der Befund vom 04.11. ist erklärt, und die Erklärung ist unangenehm

Stephan früh: *»Das Vorglühen hat nix gebracht, 90 Sekunden hat es
gedauert.«* Das Vorladen war um sechs gelaufen und hatte 0,4 Sekunden
gemeldet; der erste Anwender wartete trotzdem anderthalb Minuten.

**Die Ursache:** Das Vorladen rief `count()` und `search()` *ohne*
Sicht. Die Rechteprüfung steht in diesem Projekt **in** der Abfrage
(`core/sicht.py`) und hängt an jede Zeile ein `EXISTS` über
`locations`. Ohne Sicht wird diese Tabelle überhaupt nicht angefasst.

An 595.480 Mails gemessen, warm:

| | |
|---|---|
| Trefferzahl ohne Sicht | 7,7 ms |
| Trefferzahl mit Sicht | 318 ms |
| Trefferliste mit Sicht | 0,1 ms |

**Die Liste ist billig, die Trefferzahl ist teuer** – sie prüft jede
der 595.480 Zeilen, während die Liste nach fünfzig Treffern aufhört.
Kalt, mit 596.356 Fundorten in einem 7,8-GB-Index, werden daraus 90
Sekunden.

**Und jetzt der unangenehme Teil.** Am 04.11. habe ich vier
Erklärungen für diese Wartezeit gemessen und alle vier sauber
widerlegt – Trefferzahl, Defender, Schreibprotokoll, Sortierschlüssel.
Jede einzelne davon habe ich mit `mailburg suchen` auf der
Kommandozeile gemessen. Dort gibt es keine Benutzer und damit keine
Rechteprüfung. **Vier Wochen lang habe ich sorgfältig die falsche
Abfrage vermessen** – und mich dabei auf die Projektregel berufen,
dass man misst statt vermutet.

*Messen ist nur dann besser als Raten, wenn man das Richtige misst.*
Die Regel vom 09.10. braucht diesen Zusatz: Vor der Messung steht die
Frage, ob der Messaufbau die fragliche Lage überhaupt herstellt.

**Zwei Umbauten dabei verworfen, beide nach Messung:** `IN (SELECT …)`
statt `EXISTS` halbiert die Trefferzahl-Dauer, macht die Liste aber
von 0,1 auf 178 ms langsamer – der Sortierindex verfällt. Und ein
Index auf `(account, msg_id)` verschlechtert beides, weil SQLite
danach einen schlechteren Plan wählt.

### joka63: ein Archiv im Archiv, und eine verdeckte Funktion

Aus einer frischen NixOS-Installation mit vorhandenem Archiv: Aus
`~/Archiv/E-Mails` machte der Assistent
`~/Archiv/E-Mails/Mailarchiv`. Die Regel »nicht leer, also
Unterordner« ist für sich richtig – **nur ist ein vorhandenes Archiv
eben auch nicht leer.**

**Der schwerere Teil stand nicht in der Meldung.** Dadurch wurde die
Frage »Möchten Sie dieses weiterverwenden?« unerreichbar: Sie prüft
in `validatePage()` auf ein `archive.json` im Ziel, und das Ziel
zeigte da längst auf den neuen Unterordner. Der Assistent sagt auf
seiner ersten Seite ausdrücklich zu, ein vorhandenes Archiv zu
erkennen. Über den Knopf ging genau das nicht; nur wer den Pfad
eintippte, kam durch. *Eine Zusage, die der Code nicht hält, ist
schlimmer als eine fehlende Funktion* – und sie erklärt joka63s
»(geworden?)«: Die Funktion war nie weg, nur verdeckt.

**Stephans Einschätzung war besser als meine.** Ich hatte auf die
Umwege verwiesen und für Januar vorgeschlagen; sein Satz dazu: *»Mein
Nutzer hat einen Fehler aufgezeigt, der jedem auf die Füße fallen
könnte.«* Er hat recht – wer es nicht bemerkt, legt ein zweites,
leeres Archiv im vollen an und steht vor einer Oberfläche ohne seine
Mails. Der erste Gedanke ist dann nicht »falscher Ordner«, sondern
»meine Post ist weg«.

### Zweimal derselbe Testfehler in zwei Tagen

Beide neuen Testdateien importierten aus einem `ui`-Modul und
scheiterten im CI-Job ohne PySide6. Gestern habe ich das mit `skipIf`
geflickt; heute war die richtige Antwort eine andere: **`ist_archiv()`
und `zielordner()` treffen eine Pfadentscheidung und gehören in den
Kern.** Sie stehen jetzt in `core/orte.py` und sind ohne Qt prüfbar –
dieselbe Begründung, die bei `search/maske.py` und
`server/einrichtung.py` im Modulkopf steht.

Dass die CI mich zweimal darauf stoßen musste, bevor ich die
eigentliche Frage gesehen habe, ist der lehrreichere Teil.

### Und eine Gegenprobe, die selbst falsch war

Beim Vorlade-Befund hatte ich den *Aufrufer* zurückgedreht statt die
geprüfte Methode – der Test lief grün und bewies nichts. Erst mit dem
echten alten Rumpf wurde er rot. **Eine Gegenprobe prüft nur dann
etwas, wenn sie genau die Stelle zurückdreht, auf die der Test
zeigt.**

2582 Tests, `lesbarkeit.py` ohne Befund, CI grün (`737dace`). Vier
Fassungen in zwei Tagen – 1.9.0 bis 1.9.3.

**Offen:** die kalte Messung morgen früh um sechs, jetzt mit der
richtigen Abfrage. Und der GuideOS-VM-Durchlauf, der seit Dienstag
liegt.

## Hier war Schluss (Stand 2026-12-01, Dienstag) – 1.9.0 vormittags, 1.9.1 abends

**Zwei Fassungen an einem Tag, und die zweite bestand aus dem, was
die erste beim Einrichten anrichtete.** Vormittags ging die 1.9.0
heraus, mittags wurde sie auf dem Firmenserver eingespielt – und von
da an ging eine Stunde für die Frage drauf, ob der Server kaputt ist.

### Der teuerste Fehler des Tages war eine Zahl

Die Migration – das Nachtragen der neuen Sortierspalte – läuft beim
ersten Dienststart nach dem Update und **hält dabei die Datenbank**.
Bei 7,26 GB dauert das Minuten. Für Stephan sah das so aus:
Weboberfläche »timed out«, Zugänge »database is locked«, ein Fenster,
das nicht zeichnet, und am Ende ein schwarzer Bildschirm.

**Ich hatte 0,7 Sekunden gemessen und weitergegeben.** Gemessen an
einer selbstgebauten Tabelle mit acht Spalten und 140 MB auf lokaler
NVMe. Die Regel steht seit dem 21.09. hier – *ein Testdatensatz, der
nicht aussieht wie die Wirklichkeit, misst sie nicht* –, und ich habe
die Zahl trotzdem so behandelt, als wäre sie übertragbar.

**Eine falsche Zahl ist schlimmer als keine.** Sie verleitet dazu,
im laufenden Betrieb zu aktualisieren. Sie steht jetzt weder im Code
noch im CHANGELOG; stattdessen steht da, dass es Minuten dauern kann
und man außerhalb der Arbeitszeit aktualisiert.

### Vier widerlegte Vermutungen, davon drei meine

In der Stunde danach habe ich der Reihe nach vermutet: laufende
Migration (keine Journal-Datei – widerlegt), Konsolenfenster der
`.exe` (`console=False` – widerlegt), RDP-Blackscreen (es war das
Programmfenster – widerlegt). Was blieb, war eine **liegengebliebene
Verbindung**, die der Dienstneustart wegräumte.

Dabei zweimal Befehle aus dem Gedächtnis geliefert: `Stop-Service
MailBurg` – der Dienst heißt `MailBurgServer` – und `mailburg info`
ohne das Pflichtargument. Die Regel »Befehle nachsehen, nicht
erinnern« hat an einem einzigen Nachmittag dreimal nicht gegriffen.

### Und ein Codeblock, der eine Aufforderung war

Ich habe eine **Beispielausgabe** in einen Codeblock gesetzt, um zu
zeigen, was morgen im Ereignisprotokoll stehen wird. Stephan hat sie
in die PowerShell kopiert – völlig richtig, denn Codeblöcke sind bei
uns das, was man ausführen kann.

*Wenn derjenige, der es schreibt, es verwechselbar macht, ist es eine
Falle und keine Unachtsamkeit* – derselbe Satz wie beim mitkopierten
Komma am 25.11. Steht jetzt im Gedächtnis.

### Die 1.9.1: was das Einrichten zutage gefördert hat

**Eine eingerichtete Einstellung ließ sich im Fenster nicht mehr
ändern.** Die Prüfliste war als Mängelliste gebaut: kein Mangel, kein
Knopf. Wer den Abruf einmal eingerichtet hatte, kam an den Dialog
nicht mehr heran – und dort steckte ausgerechnet die neue Einstellung
der 1.9.0. Sie war für die unerreichbar, die sie brauchen. Geholfen
hat ein Registry-Block in PowerShell.

Stephans Vorgabe danach: *»Und es muss in der GUI erscheinen, nicht
über das Terminal!«* Abruf, Zugänge, Tresor und Archiv tragen jetzt
auch bei grünem Haken einen Knopf, beschriftet mit **ändern** statt
einrichten. Das Vorladen hat eine eigene Zeile bekommen.

**»Yes« und »No« in einem deutschen Programm.** Die Qt-Standardknöpfe
werden nur mit geladener Übersetzung deutsch – das tat seit dem
30.08. allein `ui/app.py`, während das Einrichtungsfenster sich seine
eigene `QApplication` baute. **Vierte Instanz derselben Klasse** nach
Wappen, doppeltem Anhang und AppStream: zwei Wege, einer nachgezogen,
der andere nicht.

Auch die Werkzeuge waren betroffen, und dort wiegt es schwerer:
`lesbarkeit.py` maß »Cancel« statt »Abbrechen«, also kürzere
Beschriftungen, als der Anwender vor sich hat – ein Prüfwerkzeug, das
etwas anderes misst als die Wirklichkeit. Es gibt jetzt
`anwendung_holen()` als einzige Stelle und einen Wächter, der jede
weitere `QApplication` über den Syntaxbaum findet.

**Gegen den zweiten Verdacht gemessen statt vermutet:** Ob
`qtbase_de.qm` überhaupt in der gepackten `.exe` steckt, war offen.
Nachgesehen in der heruntergeladenen Datei – sie ist drin, unter
`PySide6\translations`, genau dort, wo gesucht wird. Es fehlte
wirklich nur der Aufruf.

### Was sonst noch hängenblieb

Das Release-Datum der 1.9.0 stand auf dem 27.11., veröffentlicht
wurde sie am 01.12. – mein `date`-Aufruf hatte ein falsches Datum
geliefert, und darauf beruhte auch die Begründung, warum sie »vor dem
Sammeltermin« komme. Korrigiert.

Zwei eigene Patzer beim Bauen: Ein Skript schrieb Imports
unindentiert in eingerückte Funktionen und zerlegte vier Werkzeuge
(zurückgesetzt, sauber gemacht), und die neuen Tests liefen nicht
ohne PySide6 – das Muster dagegen steht seit jeher in
`tests/test_ui.py`. Die CI hat es gefunden, nicht ich.

2573 Tests, `lesbarkeit.py` ohne Befund, CI grün (`cb4d487`).

**Offen:** Ob die halbe Minute beim ersten Seitenaufruf am
Dateisystem-Cache liegt. Die Vorladezeile im Ereignisprotokoll
beantwortet das ab dem 02.12. – die erste Messung (0,4 s) war warm
und damit wertlos. Und der GuideOS-VM-Durchlauf, der für heute
verabredet war und über dem Server liegengeblieben ist.

## Hier war Schluss (Stand 2026-11-27, Freitag) – die 1.9.0, und zwei Fragen von außen

**Die Fassung ist draußen**, vier Tage vor dem Sammeltermin.
Begründung im CHANGELOG und im Release-Text: Wer das `.deb` der
1.8.5 installiert, bekommt unter Umständen ein Programm ohne
Fenster – und GuideOS nimmt MailBurg in den nächsten Wochen auf.
Was dabei ins System wandert, ist das veröffentlichte Paket, nicht
der Stand im Quelltext.

### Der teuerste Befund: eine Korrektur in der falschen Datei

Der GuideOS-Admin meldete, MailBurg sei installiert, »die grafische
Oberflaeche fehlt aber noch« – und schrieb, das Paket gehöre in
`debian/control`. Er hatte recht, und das Repository sagte seit zwei
Tagen das Gegenteil.

**Die Korrektur gab es schon, nur an einer Stelle, die nichts mehr
tut.** Seit dem 06.11. baut die CI mit `dpkg-buildpackage` aus
`debian/`; `werkzeuge/deb_bauen.py` erzeugt kein ausgeliefertes Paket
mehr. Genau dort hatte ich am 25.11. PySide6 von *Recommends* nach
*Depends* verschoben. **Vier Testdateien prüfen dieses Skript, keine
prüfte `debian/control`** – sie waren grün und sagten nichts über das
Paket, das beim Anwender ankommt.

*Eine Prüfung, die die fragliche Umgebung nicht nachstellt, misst
etwas anderes* – hier in ihrer teuersten Form: Sie hat eine Korrektur
**bestätigt, die nirgends ankam.** Und der Kommentar im Bau-Workflow
zeigte noch auf `deb_bauen.py`, hat die Änderung also aktiv an den
falschen Ort gelenkt.

Es gibt jetzt Tests gegen `debian/control` und einen Wächter, der
beide Dateien gegeneinander hält: Was in der einen erforderlich ist,
darf in der anderen nicht empfohlen sein.

### Die Frage, die zwei weitere Fehler fand

Derselbe Admin fragte, wofür die *Recommends* eigentlich da seien.
Eine harmlose Frage, und sie hat zwei Dinge aufgedeckt:

**`poppler-utils` stand in derselben Zeile wie tesseract**, also als
»Texterkennung« einsortiert. Das war ein Denkfehler, kein Versehen:
`pdftotext` aus diesem Paket ist der Weg, auf dem MailBurg den Text
aus *gewöhnlichen* PDF-Anhängen holt – `extract/pdf.py` fragt ihn vor
pypdf. Die Paketbeschreibung sagt zu, dass die Volltextsuche auch
Anhänge erfasst; ohne poppler stimmt das nicht. Und das Fehlen sieht
nicht nach einem Fehler aus: Die Mail ist da, der Anhang lässt sich
öffnen, nur findet ihn keine Suche – **und es heilt sich nicht von
selbst**, erst `mailburg neuaufbau` holt den Text nach.

**Der Nachrüstdialog verlangte `pypdf`, obwohl poppler reicht.**
Nachgemessen: Mit poppler und ohne pypdf meldete MailBurg »Ohne das
ist der Text in PDF-Anhängen nicht durchsuchbar«, während
`pdf.verfuegbar()` »poppler« lieferte. *Zwei Prüfungen über dieselbe
Sache, die sich widersprechen* – zum zweiten Mal binnen drei Tagen,
nach den Sprachdaten der Texterkennung.

**Die Lehre über beide hinaus:** Zwei Fragen von außen haben an einem
Nachmittag mehr gefunden als der ganze eigene VM-Durchlauf zwei Tage
zuvor. *Eine Frage von außen trifft die Stelle, an der man selbst
nicht mehr hinsieht.*

### Gemessen, und der naheliegende Weg war der falsche

Für die Sortierung gegen gefälschte Datumsangaben lag
`ORDER BY MIN(date, jetzt)` nahe: keine neue Spalte, keine
Migration. An 600.000 Zeilen gemessen, bevor etwas gebaut wurde:

| | |
|---|---|
| `ORDER BY date` (vorher) | 0,15 ms, nutzt den Index |
| `MIN(date, jetzt)` | **78 ms**, Index verfällt |
| eigene Spalte + Index | 0,15 ms |

Das Vierhundertfache für dieselbe Wirkung. Gebaut ist deshalb eine
Spalte `sortdatum`: das Datum der Mail, höchstens aber der Zeitpunkt
ihrer Aufnahme – eine Mail kann kein Datum tragen, das nach ihrer
Archivierung liegt. Die beiden Spam-Nachrichten rutschen damit von
Rang 1 auf Rang 12.001. **Angezeigt bleibt das echte Datum.**

Dasselbe Vorgehen bei der Summe der Mailgrößen: ein Index auf `size`
macht daraus einen Covering-Index-Scan, 19 statt 46 ms.

### Fünf eigene Fehler, und vier davon fanden andere

1. **Mein Testaufbau nahm alle Mails im selben Augenblick auf.** Damit
   bekam die gefälschte das heutige Datum als Sortierwert und stand zu
   Recht oben – der Test war rot an der falschen Stelle. Die
   Aufnahmezeitpunkte stehen jetzt ausdrücklich da.
2. **Die CI war rot, wo es lokal grün war.** Der Nachrüst-Test
   benutzte `ALTER TABLE … DROP COLUMN`, und SQLite stolpert dabei
   über die `--`-Kommentare im Schema. *Nebenbefund, der festgehalten
   gehört: In diesem Index lässt sich keine Spalte entfernen, solange
   die Kommentare dort stehen* – das trifft jedes Reparaturskript, das
   später jemand schreibt.
3. **Die Gegenprobe landete in der Arbeitskopie.**
   `git -C <repo> worktree add gegenprobe` legt den Pfad relativ zum
   *Repo* an, nicht zum aktuellen Verzeichnis. Entfernt; die
   Gegenprobe selbst war eindeutig (8 von 11 neuen Tests rot auf dem
   Stand davor).
4. **`mailburg info` aus dem Gedächtnis geraten.** Der Befehl verlangt
   genau den Pfad, den Stephan suchte. Daraus wurde `mailburg
   archive` – aber die Regel »Befehle nachsehen, nicht erinnern« hat
   wieder nicht gegriffen.
5. **Den Release-Text eine Verzeichnisebene zu hoch geschrieben**, und
   dabei einen zweiten `.mailburg-releasetexte`-Ordner angelegt. Zwei
   Schreibweisen desselben Ortes, die absolute war falsch.

2561 Tests, `lesbarkeit.py` ohne Befund, CI grün. Alle vier
Release-Workflows durch, acht Dateien am Release.

**Offen für Anfang Dezember:** der zweite VM-Durchlauf, diesmal mit
dem veröffentlichten `.deb` statt dem Quelltext – einschließlich
Deinstallieren.

## Hier war Schluss (Stand 2026-11-25, Dienstag) – ein fremder Rechner, sieben Befunde

**MailBurg wird Bestandteil von GuideOS.** Stephans Ankündigung vom
24.11., und sie ändert mehr als die Zahl der Anwender: Bisher hat
jeder MailBurg gesucht, gefunden und sich durch die Installation
gearbeitet. Künftig finden Leute es vor, ohne danach gesucht zu
haben.

Zur Probe hat Stephan es in einer frischen GuideOS-VM aus dem `.deb`
installiert, eingerichtet, benutzt und am Ende wieder entfernt.
**Sieben Befunde, und keiner kam aus einem Test.**

### Was das Debian-Paket nicht tat

**MailBurg ließ sich gar nicht starten.** PySide6 stand unter
`Recommends`, und ein grafischer Paketinstaller zieht Empfehlungen
nicht mit – derselbe Fehler, an dem am 25.09. schon zwei
Michaela-Meldungen hingen. Die Regel stand seitdem in dieser Datei
(»Was MailBurg zum Laufen braucht, gehört unter `Depends`«), mit Qt
als ausdrücklicher Ausnahme. **Die Ausnahme hatte einen Grund, der
für GuideOS nicht mehr gilt:** Dort ist das Paket der einzige Weg,
und `python3-pyside6.qtwidgets` liegt in Debian trixie bereit
(`6.8.2.1-4`, nachgesehen, nicht angenommen).

**Und MailBurg erschien in keiner Software-Verwaltung.** Die
AppStream-Datei lag im Paket, nur an der falschen Stelle
(`dist-packages/…/paketdaten/` statt `/usr/share/metainfo/`), und ihr
fehlte `<pkgname>`. Ohne den weiß GNOME Software nicht, welches Paket
zu der Anwendung gehört – also zeigt es sie gar nicht erst unter den
installierten Programmen. Bei Paketen aus einer Distributionsquelle
ergänzt das der AppStream-Generator; bei einem von Hand
installierten `.deb` tut es niemand.

Beides ist dieselbe Klasse wie das Wappen am 02.10.: **Was
ausgeliefert werden soll, gehört ins Paket – und an die Stelle, an
der jemand danach sucht.**

### Der Nachrüstdialog, und die Vorgabe dahinter

Nachdem Stephan nacheinander PySide6, tesseract und die deutschen
Sprachdaten von Hand installiert hatte, kam die Ansage:

> Egal wo man MailBurg installiert, wir müssen dem User immer die
> Chance geben, dass er per Klick die Pakete nachinstallieren kann
> […] Alles andere macht kein Sinn und das muss an jeder Stelle, wo
> was nachinstalliert werden muss, gleich sein.

Daraus `core/nachruesten.py` und `ui/nachruesten.py` – **ein**
Fenster, kein Baukasten. Vier Festlegungen stehen im Modulkopf und
sollten nicht ohne ihren Grund aufgemacht werden: Der Befehl wird
gezeigt, bevor er läuft. Ein sichtbares Terminal statt `pkexec`.
Niemals von selbst. Und was sich nicht automatisch machen lässt,
wird gesagt statt verschwiegen.

**Gewartet wird auf eine Datei, nicht auf den Prozess.**
`gnome-terminal` kehrt sofort zurück, weil es die Arbeit an einen
Server weiterreicht – wer auf diesen Prozess wartet, wartet nicht.

**Und »erledigt« heißt nachgesehen, nicht geglaubt.** `apt-get`
meldet auch dann Erfolg, wenn es nichts zu tun fand, und ein Anwender
kann die Passwortabfrage weggeklickt haben. Gezählt wird allein, ob
der Baustein jetzt da ist.

### Die Falle, die ich zuerst Stephan zugeschrieben hätte

Die Installation scheiterte an einem Paket namens
`tesseract-ocr-deu,`. Stephan: *»ok mein Fehler ich habe das Komma
mit kopiert!«* – in der Meldung stand »… tesseract-ocr-deu, unter
Arch: …«.

**Das ist keine Unachtsamkeit, sondern eine Falle.** Wenn derjenige,
der das Programm gebaut hat, beim Kopieren danebengreift, greift
jeder Anwender daneben. Befehle stehen seitdem auf einer eigenen
Zeile ohne Satzzeichen dahinter, und ein Test wacht darüber.

### Zwei Prüfungen über dieselbe Sache, die sich widersprachen

Stephan entfernte zum Testen `tesseract-ocr-deu` – und MailBurg bot
nichts zum Nachrüsten an. `tesseract` war ja noch da. Gleichzeitig
sagte `ocr.bereit()` »nicht bereit«.

**Zwei Prüfungen, die dasselbe beurteilen sollen und zu
verschiedenen Ergebnissen kommen, sind in diesem Projekt die
häufigste Fehlerklasse überhaupt.** Daher die dritte Prüfart
`sprachdaten` im `Baustein`: Sie fragt tesseract nach seinen
Sprachen, statt nach dem Programm zu suchen.

### Was die Erprobung am fertigen Dialog fand

Beide Befunde kamen aus Bildschirmfotos, keiner aus einem Test.

**Die Aufzählung floss zu einem Absatz zusammen** – »… ihre
Sicherheitsupdates. • PDF lesen: Ohne das ist …«. `Fliesstext` setzt
`Qt.RichText`, damit werden Zeilenumbrüche zu Leerzeichen. Ich hatte
in einem Kommentar an genau dieser Stelle das Gegenteil behauptet
(»HTML wäre hier schlimmer«) und damit den Fehler begründet, den ich
baute. *Eine Annahme über die Oberfläche prüft man am Bild, nicht am
Quelltext.*

**Das Terminal landete hinter dem Dialog.** Die Passwortabfrage stand
sichtbar da – verdeckt von dem Fenster, das zum Eingeben auffordert.
Das Terminal bekommt jetzt eine Position neben dem Dialog
mitgegeben; gemessen wird gegen den Dialog und nicht gegen das
Hauptfenster, denn der Dialog steht im Weg und das Hauptfenster
füllt oft den Bildschirm.

Dabei zwei Dinge, die man leicht rät statt nachzusehen: Der Schalter
heißt bei jedem Terminal anders (`--geometry`, `--qwindowgeometry`,
`-geometry`), und hinter `x-terminal-emulator` kann jedes davon
stecken – MailBurg fragt deshalb das Programm nach seiner eigenen
Hilfe. Und mitgegeben wird **nur die Lage, keine Größe**: In
`80x24+0+0` zählen die ersten beiden Zahlen bei `gnome-terminal`
Zeichen und Zeilen, bei allem über Qt dagegen Bildpunkte.

### Die zwei, die beim Aufräumen auffielen

**Das ist der eigentliche Ertrag des Tages.** Stephan hat MailBurg am
Ende wieder entfernt – ein Weg, den in diesem Projekt noch nie
jemand gegangen ist.

**»Ein Konto namens X gibt es nicht« nennt nicht, welche es gibt.**
Die Liste schreibt »Name (Adresse auf Server:Port)«; welcher Teil der
Name ist, sieht man der Zeile nicht an. Stephan griff dreimal daneben,
einmal mit der vollständigen Zeile aus der eigenen Ausgabe des
Programms. Dieselbe Klasse wie die Komma-Falle.

**Die Kommandozeile kann die bekannten Archive nicht nennen.**
`mailburg info` verlangt genau den Pfad, den man sucht. Das Fenster
kennt die Liste, die Kommandozeile hat keinen Befehl dafür. Auf
einem Server ist das der einzige Weg überhaupt. **Ich habe den
Befehl aus dem Gedächtnis geraten statt nachzusehen** – die Regel
dagegen steht seit dem 25.09. hier.

Dazu ein dritter Befund aus dem Betrieb: **Ein ausgegrauter
Menüeintrag nennt seinen Grund nicht.** Drei graue Zeilen
untereinander im Menü *Post*, zwei völlig verschiedene Ursachen
(leere Warteschlange / Privatarchiv), und der Grund steht nur im
Statustipp. Stephans Urteil: *»Denn es funktioniert nicht.«*

### Was daraus für künftige Durchläufe folgt

**Deinstallieren gehört zum Test.** Der Rückweg wird gebaut und nie
benutzt, bis ihn jemand braucht – dasselbe Muster wie beim Restore am
02.10.

**Verabredet: Anfang Dezember erneut**, nachdem die Dezemberfassung
draußen ist. Die Reihenfolge ist nicht beliebig – geprüft wird das
`.deb` des Releases, nicht der Quelltext. Die VM ist inzwischen
leer; wer dort prüfen will, installiert neu.

2524 Tests, `lesbarkeit.py` ohne Befund, CI grün (`90f43ae`).

## Hier war Schluss (Stand 2026-11-04, Mittwoch) – die Vorschau, und fünf widerlegte Vermutungen

**Aus einem Wunsch wurde ein Umbau in beiden Oberflächen.** Ein
Mitarbeiter wollte im Browser die Mail neben der Trefferliste sehen,
wie in MailStore. Im Fenster gab es das längst – der Wunsch betraf
also nur die rote Fassung, und das ist derselbe Befund wie am 03.09.:
*Der Wunsch nach etwas Vorhandenem ist ein Befund über die Oberfläche,
nicht über den Funktionsumfang.* Nur stand das Vorhandene diesmal in
der anderen Oberfläche.

### Was dabei gebaut wurde

**Im Browser hängt die Auswahl an der Adresse** (`?q=…&zeigen=<hash>`),
nicht an einem Klickzustand. Damit bleibt es bei den dreißig Zeilen
JavaScript für den Ladehinweis, und Zurück-Taste, Lesezeichen und ein
weitergeschickter Link wirken unverändert. Ein Drittel Liste, zwei
Drittel Mail – Stephans Maß.

**Kopf und Anhangsliste kommen aus denselben Funktionen** wie die
eigene Seite der Nachricht (`_kopfzeilen`, `_anhangsliste`). Zwei
Darstellungen aus einer Quelle: Genau so entstand am 07.09. der
Anhang, der sich zweimal öffnete.

**Im Fenster zwei Umschalter unter »Ansicht«.** »Vorschau anzeigen«
holt eine zugezogene Vorschau zurück – bisher ging das nur über
»Fenster auf Standard zurücksetzen«, einen Eintrag, auf den niemand
kommt, der eine verschwundene Vorschau sucht. »Vorschau rechts« dreht
den Teiler. **Beide Haken werden beim Öffnen des Menüs gesetzt, nicht
beim Anklicken gemerkt** – was gewählt ist und was gilt, sind zwei
Dinge.

Die Vorgabe bleibt unten: Die Tabelle im Fenster hat fünf Spalten, in
einem Drittel Breite bliebe vom Betreff wenig. Die Weboberfläche
dagegen hat eine zweizeilige Liste, die schmal funktioniert. **Die
beiden Ansichten unterscheiden sich, weil die Listen sich
unterscheiden** – nicht aus Nachlässigkeit.

### Die Lehre des Tages: fünf Vermutungen, fünfmal widerlegt

Stephan meldete, der erste Seitenaufruf im Browser dauere 50 Sekunden.
Ich habe nacheinander vermutet und **jede Vermutung gemessen statt
gebaut**:

1. Die Trefferzahl über 592.315 Mails – läuft über einen Covering
   Index (`SCAN m USING COVERING INDEX idx_messages_year`).
2. Der Virenscanner – `D:\…` steht in den Defender-Ausnahmen, und der
   Index liegt darin.
3. Ein großes Schreibprotokoll, das der erste Leser durchgehen muss –
   es liegt weder eine `.db-wal` noch eine `.db-shm` dort.
4. Der doppelte Sortierschlüssel (`ORDER BY m.date DESC, m.date DESC`)
   – erzeugt zwar einen temporären B-Baum, kostet aber nichts:
   gemessen 0,1 ms mit wie ohne.
5. `statistics()` – der einzige volle Tabellenscan im ganzen
   Serverpfad, aber er liegt auf `/zustand` und nicht auf dem Weg, den
   Stephan nimmt. Als eigener Befund festgehalten.

**Keine davon war die Ursache, und das ist das Ergebnis.** Fünf
Messungen in einer Stunde statt fünf Commits in zweieinhalb – die
Regel vom 09.10. hat zum ersten Mal von Anfang an gegriffen. Die
entscheidende Messung kam dann von Stephan: Fenster und Browser
benutzen denselben Index; wer beide **kalt** nacheinander startet,
weiß hinterher, ob es an den Daten liegt oder am Dienst.

### Zwei Rückmeldungen aus dem Betrieb, zwei Stunden nach dem Bau

Stephan hat die Fassung installiert und gemeldet: **»Beim Neustart ist
das Vorschaufenster wieder unten«** und **»Größe wird auch nicht
gemerkt! Immer in Standard gestartet!«**

Beides hat dieselbe Wurzel, und sie steht im Code offen da: *Eigene
Ansicht* und *was beim Start gilt* schreiben in **dieselben Felder**.
Weil das Schließen sonst jede abgelegte Ansicht überschriebe, merkt
sich `closeEvent` ausdrücklich nichts – mit der Folge, dass auch die
Fenstergröße bei jedem Beenden verfällt.

**Zwei Kommentare sagten dazu das Gegenteil voneinander:**
`closeEvent` – »hier wird ausdrücklich *nichts* gemerkt«;
`_ansicht_speichern` – »gemerkt wird zwar ohnehin beim Schließen«. Der
zweite hat nie gestimmt. *Ein Kommentar, der eine Zusage macht,
schuldet einen Test* – dieser hatte keinen, und er hätte jede Suche
nach »warum vergisst MailBurg meine Fenstergröße« an die falsche
Stelle geschickt.

**Mein Test war grün, während es im Alltag nicht ging.** Er rief
`_groesse_merken()` von Hand auf – also genau den Weg, den das
Schließen nicht geht. *Eine Prüfung, die die fragliche Umgebung nicht
nachstellt, misst etwas anderes* – hier in ihrer teuersten Form, weil
eine Gegenprobe sie zuvor sogar bestätigt hatte.

**Gebaut, und wieder verworfen:** die Trennung in zwei Fächer, mit
automatischem Merken beim Schließen. Stephans Entscheidung danach:
*»Wir lassen das mit der Ansicht wie bisher. Wer seine Ansicht
dauerhaft verändern möchte, der muss über das Menü gehen und dort
bewusst speichern.«* Dazu hatte er eine Nachfrage beim Beenden
erwogen; davon habe ich abgeraten – ein Dialog, der bei jedem Beenden
kommt, wird nach einer Woche blind weggeklickt.

**Geblieben sind zwei Dinge:** der falsche Kommentar ist weg, und die
Statuszeile sagt beim Umschalten dazu, dass es bis zum Beenden gilt.
Im Handbuch stand es längst (»Gespeichert wird nur auf Befehl«) – nur
liest im Augenblick des Umschaltens niemand das Handbuch. *Eine
Auskunft ist erst dann eine, wenn sie dort landet, wo jemand
hinsieht.*

### Und eine Änderung, die wieder herausgeflogen ist

Ich hatte die Richtung des Teilers eigens gespeichert, mit einem
ausführlichen Kommentar darüber, dass `QSplitter.saveState` nur die
Größen festhalte. **Die Gegenprobe zeigte, dass der Test auch ohne den
Zusatz grün blieb** – Qt nimmt die Orientierung mit; nachgemessen an
einem nackten Splitter. Beides wieder draußen. *Eine Änderung, die
nichts bewirkt, gehört nicht ins Repository – sie sieht später aus wie
eine Begründung.*

Dieselbe Gegenprobe deckte einen zweiten Fehler auf: **Zwei
Testklassen hießen `FenstergroesseTest`.** Python nimmt stillschweigend
die zweite; zwei Tests liefen monatelang nicht. Derselbe Fehler steht
unter dem 21.09. – deshalb jetzt ein Wächter in
`tests/test_testlaeufer.py` und kein Merksatz.

### Zwei weitere Befunde nebenbei

**Ein `&` im Suchausdruck zerlegte beim Blättern die Adresse.** In den
Blätterlinks stand `html.escape` statt `quote`; »Meier & Sohn« kam auf
Seite 2 als »Meier« an, mit anderen Treffern und ohne erkennbaren
Grund.

**Mails mit gefälschtem Datum kleben oben.** Zwei Spam-Nachrichten aus
2029 und 2030 stehen im Firmenarchiv dauerhaft vor jeder echten Mail,
weil nach `m.date` sortiert wird und es keine Plausibilitätsprüfung
gibt. Finden lassen sie sich mit `seit:TT.MM.JJJJ`. **Nicht die
Lösung:** global auf `archiviert` umstellen – 589.058 Mails sind am
07.10. in einem Zug aufgenommen worden und tragen alle denselben
Zeitpunkt.

2454 Tests, `lesbarkeit.py` ohne Befund, CI grün.

### Die 1.8.5, und warum sie außer der Reihe kommt

**Der Vorbehalt ist ausgeräumt, noch am selben Tag.** Er stand hier
zwei Stunden lang – »am Vorführarchiv geprüft, nicht an 589.000
Mails«. Stephan hat die Fassung auf den Firmenserver gezogen und
gemeldet: *»Auf dem Server im Browser läuft das jetzt schon in der
1.8.5«* und *»Am Windows PC funktioniert es auch sauber!«* Damit ist
die Vorschau an einem echten Bestand gelaufen, nicht nur gegen meine
eigenen Annahmen.

**Die Fassung bricht die Sammelregel, und das steht im CHANGELOG.**
Nach der Schwelle vom 19.10. hätte sie bis zum 1. Dezember warten
müssen: Die Vorschau ist eine Erleichterung, kein Fehler. Der Grund
dafür ist kein Komfort, sondern ein anderer Grundsatz –
`docs/server-windows.md` sagt, ein Archivserver ziehe *keine
Zwischenstände*, er aktualisiere auf veröffentlichte Fassungen.

Beides zusammen ließ nur die Wahl zwischen zwei gebrochenen Regeln.
Stephans Entscheidung: lieber eine Fassung zu viel als ein Server,
der an der eigenen Regel vorbei beliefert wird. *Wer eine Regel
bricht, soll wenigstens sagen, welche und warum* – deshalb steht die
Begründung im CHANGELOG und im Release-Text, nicht nur hier.

**Nebenbei beantwortet:** Der Server stand auf 1.8.2 und hatte zwei
Fassungen nie bekommen. Der Updateknopf im Einrichtungsfenster hat
die 1.8.5 dann gefunden – es war also eine fehlende Gewohnheit und
kein Fehler im Knopf. Die Frage war offen und ist damit erledigt.

## Hier war Schluss (Stand 2026-10-09, Freitag) – zwei Fassungen, und eine Wand

**Das Firmenarchiv arbeitet.** 589.321 Mails, Texterkennung durch
(6.325 Dokumente mit 25.791 Seiten in der letzten Nacht), Dienst mit
verzögertem Start, Sicherung täglich 17:30 im Ruhefenster des Abrufs.
Die Suche an einem Arbeitsplatz im Büro antwortet in Sekundenbruchteilen
– bei neunfachem Bestand gegenüber der Messung vom 12.09.

**Vier Fehler kamen an diesem Vormittag heraus, und alle vier sind
dieselbe Sorte: Sie machen nichts kaputt, sie unterlassen etwas
stillschweigend.** Keiner wäre von selbst aufgefallen. Drei davon
stammen aus Fragen Stephans, nicht aus Tests.

### Die Messung, die an Platz eins gehört hätte

**Mein Commit am Vormittag ließ die CI abstürzen** – nach dem letzten
Test, mit Signal 11, beim nächsten Lauf mit Signal 6, während alle
2395 Tests »OK« meldeten. Lokal: Rückgabewert 0.

Ich habe **fünfmal** eine Vermutung gebaut und gepusht:

1. Die Trefferliste fragte einen geschlossenen Suchindex (76 Meldungen
   je Lauf). Echter Fehler, behoben – half hier nicht.
2. Ein Test schickte ein Schein-Archiv in echten Erkennungscode.
   Behoben, half nicht.
3. Den auslösenden Aufruf ganz zurückgenommen. Half nicht.
4. `atexit`-Handler, der Fenster schließt und die Anwendung beendet.
   Half nicht.
5. `atexit._run_exitfuncs()` vor `os._exit`. **Machte es schlimmer** –
   der Aufruf führt *alle* Haken aus, auch den von PySide6, der Qt
   abbaut, und stieß damit genau den Absturz an, der vermieden werden
   sollte.

**Dann die Messung: zehn Testmethoden, die nichts tun als
`assertTrue(True)`, auf den grünen Stand davor gelegt – und der Lauf
bricht ab.** 2383 gingen, 2393 nicht. Drei Minuten Arbeit, und sie
klärte, was fünf Versuche nicht geschafft hatten: Es lag nie an meinem
Code, sondern an der Zahl der Tests. Ein alter Qt-Fehler beim
Herunterfahren, bisher unter der Schwelle.

**Die Lehre ist nicht neu, sie ist nur teurer geworden.** Am 07.10.
steht hier: »Dreimal habe ich aus einer nicht gefundenen Ausgabe auf
einen Fehler geschlossen.« Heute fünfmal aus einer Vermutung auf eine
Ursache. *Wenn eine Änderung die Lage nicht ändert, ist die nächste
Handlung eine Messung und keine weitere Änderung.*

Behoben mit `tests/lauf.py` – **am Symptom, nicht an der Ursache**, und
genau so steht es im Modulkopf. Der Läufer beendet den Prozess selbst,
bevor Python seine Module zerlegt. `faulthandler` sagt, warum dort
nichts mehr zu holen ist: *Current thread: <no Python frame>*.

**Der Preis gehört dazu und steht in README, CONTRIBUTING und im
Modulkopf:** Fehler, die erst beim Aufräumen aufträten, fallen nicht
mehr auf. Acht Tests wachen über den Läufer – ein Läufer, der immer
`0` liefert, wäre schlimmer als jeder Absturz.

### Die vier Befunde

**Der Dienst machte keine Texterkennung.** `core/erkennung.py` sagt
seit jeher »nach jedem Abruf ein kleines Zeitbudget«; `ui/arbeit.py`
tat das, `server/abruf.py` rief es nie auf. Auf einem Server gibt es
kein Fenster – dort blieb **jeder** eingehende Scan stumm liegen. Die
Mail auffindbar, ihr Anhang nicht. Gefunden durch Stephans Frage
»läuft die Texterkennung auch automatisch bei neuen Mails?«

**Die Trefferliste fragte ein geschlossenes Archiv.** `suchen()` hatte
die Prüfung von Anfang an, `fetchMore` nicht. Trifft im Betrieb jeden,
der das Archiv wechselt, während Treffer angezeigt werden.

**Ein Semikolon verschluckte alle Berichtsempfänger außer dem ersten** –
und die Probe im Einrichtungsfenster meldete trotzdem Erfolg. Bei einem
Störungsbericht heißt das: Die Vertretung wartet auf eine Warnung, die
nie kommt. Aus Stephans Frage »kann ich mehrere Mailadressen mit ;
angeben?«. Dabei gemessen: `getaddresses` verwirft bei einem
Syntaxfehler die **ganze** Liste – `'chef@example.org,'` ergibt
`[('', '')]`.

**Der Protokollbefehl in der eigenen Anleitung lief in die eigene
Falle.** `-MaxEvents 50 | Where-Object` – also erst holen, dann
filtern. Genau der Fehler, der am 07.10. zum Defender-Fehlschluss
führte. Die Lehre stand seit zwei Tagen hier, der auslösende Befehl
weiter in der Anleitung.

### Zwei Fassungen an einem Tag, und warum das die Regel nicht bricht

1.8.1 um 9:30, 1.8.2 um 10:10. Beide Fehler trafen Anwender still –
genau der Fall, für den die Regel vom 25.09. eine Ausnahme vorsieht.
Gesammelt wird weiter bis zum 1. November.

### Was im Betrieb offen blieb

**Der Zustandsbericht war seit der Einrichtung nie angekommen** (falsche
Absenderadresse, vom Mailserver abgelehnt) – und das stand ausschließlich
im Ereignisprotokoll. Drei Tage lang hätte ein ausgefallener Abruf
niemanden erreicht. Behoben in der Einstellung; dass ein wiederholt
gescheiterter Versand auf die Statusseite gehört, steht in der TODO.

**Neu: die Wochenprobe.** Ein Blatt mit 52 Kennungen, eine je Woche, die
Stephan von außen an ein Firmenpostfach schickt und danach im Archiv
sucht. Es prüft, was keine Selbstprüfung kann: ob die Zufuhr überhaupt
noch läuft. Liegt außerhalb des Repos.

2412 Tests, `lesbarkeit.py` ohne Befund, CI grün.

## Hier war Schluss (Stand 2026-10-07, Mittwoch) – 589.058 Mails, und sieben Befunde

**Der MailStore-Bestand ist drin.** 589.058 Mails, Hash-Kette
unversehrt über 589.710 Einträge, und jede der 827.199 ausgegebenen
Dateien ist erklärt:

```
827.199  Dateien ausgegeben
-295.072  Papierkorb, Spamverdacht, Entwürfe – bewusst ausgelassen
 532.127  gelesen
- 13.373  bereits vorhanden (dieselbe Mail aus mehreren MailStore-Archiven)
 518.754  neu aufgenommen
+ 70.283  Bestand vorher
 589.058  im Archiv
```

**Diese Rechnung ist das eigentliche Ergebnis des Tages**, nicht die
Zahl darunter. Sie geht ohne Rest auf, von zwei Seiten gegengeprüft –
und sie hat erst aufgehört, nicht aufzugehen, nachdem ich drei falsche
Theorien darüber aufgestellt hatte.

### Meine drei Fehlschlüsse, und was sie gemeinsam haben

Alle drei sahen aus wie Befunde und waren Messfehler:

1. **»Zwei Mails fehlen, der Defender war es.«** Das Ereignisprotokoll
   mit `-MaxEvents 500` abgefragt – das holt erst die 500 jüngsten
   Ereignisse und filtert *danach*. Serverseitig gefiltert
   (`-FilterHashtable`) war am fraglichen Tag nichts.
2. **»Die Sicherung ist beim Kopieren unvollständig geblieben.«** Ich
   hielt `date` im Journal für den Aufnahmezeitpunkt. Das ist das Datum
   *der Mail*; der Zeitpunkt steht in `ts`. **Stephan hat den Fehler
   gefunden**, mit der Frage: »Hätte die Mail nicht schon im Archiv sein
   müssen, das umgezogen ist?«
3. **»295.072 Mails sind verloren.«** Nach »Übergangen« gesucht – und
   in der Protokolldatei steht »▄bergangen«, weil die Windows-Konsole in
   der OEM-Codepage schreibt und `Tee-Object` das durchreicht. Die
   Meldung stand in **jedem** der achtzehn Läufe da.

**Das Muster: Dreimal habe ich aus einer nicht gefundenen Ausgabe auf
einen Fehler geschlossen.** Eine Suche, die nichts findet, ist kein
Befund – sie ist eine Messung, und die kann falsch sein. Die Regel
»Eine Zahl ist kein Befund« vom 09.09. gilt genauso für ihr Gegenteil.

### Der schwerste Befund: eine Sicherung, die sich selbst widerspricht

Die zwei fehlenden Mails waren echt, nur die Ursache lag woanders.
`sicherung.packen()` erstellt die Dateiliste am Anfang und packt
`meta/` alphabetisch **zuletzt**. Läuft während des Packens ein Abruf,
wandert sein Journaleintrag mit – die Maildatei stand nicht mehr in der
Liste.

**Nachgewiesen am Objekt:** In der Sicherung vom 02.10. (70.140
Einträge, vollständig durchsucht) fehlen die Dateien zu den Einträgen
70763/70764, während `meta/000006.jsonl` – das damals offene Segment –
beide enthält.

**Und `packen()` meldet »Kette heil«.** Das stimmt sogar. Dass zum
Journal Dateien fehlen, prüft es nicht. Eine Sicherung, die vollständig
aussieht und es nicht ist – dieselbe Klasse wie »Alle Mails sind im
Archiv« vom 09.09., nur mit fünf Tagen Verzögerung bis zum Auffallen.
Steht als Aufgabe in der TODO.

### Was sonst noch herauskam

**`pruefen` nannte nur den Hash.** Bei einem Befund ist die erste Frage
nicht »wie viele«, sondern »welche« – und Postfach, Ordner, Datum,
Absender und Betreff stehen im Journaleintrag direkt daneben. Gebaut,
mit zehn Tests, und noch am selben Tag am echten Archiv bewährt. Dabei
getrennt ausgewiesen: das Datum der Mail und der Zeitpunkt der Aufnahme
– der Unterschied, an dem Fehlschluss 2 hing.

**Der Windows-Dienst hält den Suchindex**, und wer das nicht weiß,
sucht eine halbe Stunde: Ein `abrufen` stand nach der Bilanz still, bei
0,8 Minuten CPU in dreißig Minuten. Es rechnete nicht, es wartete –
ohne eine Zeile Meldung. Strg+C wirkt dabei nicht, weil der Aufruf tief
in SQLite steckt.

**`winget install` bringt tesseract ohne deutsche Sprachdaten.**
MailBurg meldet dann »Texterkennung: ja« und darunter klein »Benutzt
wird: eng«. Der Modulkommentar in `extract/ocr.py` sagt ausdrücklich
»Lieber gar nicht erkennen als falsch« – der Code tut das Gegenteil.
Ohne Nachsehen wären 77.721 deutsche Rechnungen mit dem englischen
Modell gelesen worden, und der Unsinn stünde im Suchindex.

**`--budget` bei der Texterkennung wirkt nicht mehr.**
`BUDGET_DOKUMENTE = 30` deckelt jeden Lauf; die Begründung im Kommentar
stammt von einer Messung mit siebzehn Sekunden je Dokument. Gemessen
sind es jetzt 3,9. Ein Lauf mit `--budget 600` endete nach 140
Sekunden.

**Doku-Änderungen laufen an der CI vorbei.** `paths-ignore` schließt
`docs/**` aus, mit der Begründung »An Text ändert sich durch einen
Testlauf nichts«. Elf Testdateien lesen die Doku.

### Zwei Zahlen, die man sich merken sollte

**Texterkennung: rund eine Sekunde je Seite.** Gemessen an zwei Läufen,
mit `tessdata` und `tessdata_fast` – zwischen beiden war **kein**
Unterschied messbar. Nicht das Sprachmodell bestimmt die Dauer, sondern
die Seitenzahl. Mein vermuteter Faktor zwei bis drei ließ sich nicht
belegen, und das steht hier, damit ihn niemand erneut annimmt.

**`info` braucht Minuten, `pruefen` Sekunden.** `disk_usage()` ruft
`stat()` für jede einzelne Datei auf – bei 589.058 Mails ebenso oft,
für eine Zeile Anzeige. Das Journal mit 589.696 Einträgen liest sich in
Sekunden.

2377 Tests, `lesbarkeit.py` ohne Befund, CI grün (`8e6e3ee`). Die
Anleitungen haben vier Lücken weniger (`09de088`): die
Vollständigkeitsrechnung, die Codepage im Protokoll, die Sprachdaten
und das Sichern neben dem Abruf.

## Hier war Schluss (Stand 2026-10-06, Dienstag) – der Server läuft

**Das Firmenarchiv ist umgezogen und arbeitet.** 70.133 Mails auf einem
Windows Server 2025, fünf Zugänge, Abruf alle 30 Minuten mit Ruhe von
17:10 bis 4:00. Die Zeile, auf die es ankam, stand um 12:52 im
Ereignisprotokoll:

```
MailBurg-Abruf: 122 neue Mails aus 7 Postfächern.
```

**Der Tag hat fünf Fehler zutage gefördert, und sie liegen übereinander
wie Schichten.** Das ist der Befund, den ich mir merken will: Jeder
wurde erst sichtbar, als der darüber behoben war.

### Der Abruf im Dienst ist nie gelaufen – seit es ihn gibt

Zwei Fehler in derselben Funktion, in zwei Fassungen behoben:

1. `for k in Kontenliste()` – **`Kontenliste` ist kein Behälter,
   sondern hat einen** (`.konten`). Wirft in der ersten Zeile jedes
   Durchgangs.
2. Danach `quelle_fuer(konto)` – **ohne Passwort, ohne Höchststand,
   ohne Abrufzustand.** Und die nächste Zeile hätte `importieren` ein
   `konto=` übergeben, das es dort gar nicht gibt.

**Diese Funktion ist nie zur Ausführung gekommen.** Es gab Tests für
Takt, Pause, ein klemmendes Postfach und dafür, dass die Schleife einen
Fehler überlebt – also für alles *um* `_einmal` herum, nie für den Weg
hinein. Dieselbe Klasse wie beim Wappen und beim Installer: *Eine
Prüfung, die die fragliche Umgebung nicht nachstellt, misst etwas
anderes.*

**Höchststand und Abrufzustand sind kein Beiwerk.** Ohne sie holte
jeder Lauf das ganze Postfach erneut, alle dreißig Minuten. Und ohne
Vormerken gescheiterter Mails zöge der Höchststand an ihnen vorbei.

### Und die Meldung dazu beruhigte

»Nichts Neues in 7 Postfächern«, während alle sieben an einem Fehler
gescheitert waren. Die Schlussmeldung zählte Versuche als Prüfungen.
**Wer das liest, sucht die ausbleibende Post anderswo.** Übersprungene
zählen jetzt getrennt; fehlt ein Passwort, nennt die Meldung
`mailburg tresor uebernehmen` statt derselben Zeile wie bei einem
Netzfehler.

Das ist die vierte Instanz der Regel »Ein Auffangnetz darf keine
Auskunft erfinden« – diesmal nicht im `except`, sondern in der Bilanz
danach.

### Zwei Wächter des Bauservers, beide falsch

Der Bau der `MailBurg-Server-Einrichten.exe` scheiterte beim Release,
**ohne dass an der Datei etwas war**:

- Der Prüfschritt suchte nach `"Pakete für den Dienst"`. Die `.exe`
  schreibt in der Konsolen-Codepage, PowerShell liest sie anders – aus
  dem `ü` wird ein Fragezeichen. Dieselbe Klasse wie der
  `schtasks.exe`-Fehler vom 30.08., nur im Bauskript.
- Danach blieb der **Rückgabewert** von `--pruefen` stehen: Der meldet
  1, wenn etwas Zwingendes fehlt – und auf einem Bauserver fehlt
  zwangsläufig alles. GitHub wertet den letzten Rückgabewert eines
  `pwsh`-Schritts als Ergebnis. **Eine richtige Auskunft, die als
  Fehler gelesen wurde.**

### Die Weboberfläche auf einem 5:4-Bildschirm

Die Postfachspalte lag quer über der Trefferliste. Ein Grid-Feld wird
nie schmaler als sein längstes unteilbares Wort, und eine Mailadresse
ist für den Browser ein Wort; `min-width: 0` stand für die
Trefferspalte seit jeher da, für die Postfachspalte nicht.

Dazu Stephans Vorschlag aus dem Betrieb: Die Spalte lässt sich
zuschieben, **und zugeschoben ist die Vorgabe** – gesucht wird über
alle Postfächer, und wer gezielt in einem sucht, nimmt die
ausführliche Suche.

### Was der Umzug sonst an Lücken gezeigt hat

- **`mailburg tresor entfernen`** gab es nicht. Ein Tresor vom
  Arbeitsplatz bringt *alle* dortigen Anmeldungen mit; die Kontenliste
  lässt sich filtern, der Tresor nicht. Geholfen hat ein
  PowerShell-Einzeiler über die JSON-Datei.
- **`mailburg zugaenge … anzeigename`** gab es nicht. Den Klarnamen
  ändern ging nur im Einrichtungsfenster – auf einem Server also gar
  nicht.
- **Das Einrichtungsfenster kann Einstellungen und Daten nicht
  trennen**: ein Feld »Gemeinsamer Ordner« setzt beide Variablen
  (`servereinrichtung.py:333`). Eine Trennung von Hand hält nur bis
  zum nächsten *Übernehmen*.
- **`sc.exe stop` kehrt zurück, bevor der Dienst unten ist.** Ein
  sofortiges `start` scheitert mit Fehler 1056.

### Nachgewiesen statt vermutet

Der erkannte Text aus 1844 gescannten Dokumenten liegt im Index –
belegt über die **Indexgröße**, nicht über Stichproben: 1.073.889.280
Bytes vor dem OCR-Ordner, 1.084.239.872 danach, bei unverändertem
Archiv. **Stichproben scheiterten**, weil der Textspeicher nach
Dokument-Fingerabdruck liegt und nicht nach Archiv: Die größten Dateien
darin waren private Scans, die im Firmenarchiv zu Recht nichts fanden.

2206 Tests, `lesbarkeit.py` ohne Befund, CI grün. Fassungen 1.7.8 und
1.7.9 an einem Tag – nach der Regel vom 25.09., dass ein Fehler, der
Anwender trifft, sofort herausgeht.

**Offen:** die 827.199 Mails aus MailStore (siehe TODO), die
Windows-Testsuite, und ob sich poppler auf dem Server einrichten lässt
– bei 827.000 Mails ist das der Unterschied zwischen zwanzig Stunden
und ein paar.

## Hier war Schluss (Stand 2026-10-05, Montagabend) – der Umzug läuft

**Das echte Firmenarchiv wird gerade auf dem Windows Server indiziert**
– 70.000 Mails, über eine Stunde. Wiederherstellen und Betriebsart sind
durch, Konten, Tresor, Abruf und Zugänge stehen noch aus.

**Der Abend hat drei Fehler zutage gefördert, und alle drei waren
meine.** Jeder einzelne betraf eine Sache, die *gebaut und geprüft*
war – und in der fraglichen Umgebung nicht wirkte.

### Die Bündelung bündelte fast nichts

Freitagabend gebaut, damit aus hunderten pypdf-Meldungen eine wird.
Beim ersten Lauf an echten Daten lief die Flut unverändert durch.

Gezählt wurde die **fertige** Meldung – und pypdf setzt in nahezu jede
Zahlen oder ganze Datenstrukturen ein, im schlimmsten Fall das
vollständige Schriftverzeichnis einer PDF-Seite. Also war jede Meldung
ihr eigener Eintrag. Zusammengefasst wurde nur, was ohnehin wortgleich
war (`EOF marker not found`), **also gerade das Harmlose.** Gemessen:

```
alt: 4 Einträge -> ['Ignoring wrong pointing object 8 (offset 0)', …]
neu: 1 Eintrag  -> ['Ignoring wrong pointing object … (offset …)']
```

Gezählt wird jetzt `satz.msg`, der Wortlaut vor dem Einsetzen. **Die
Lehre steckt in den Tests, nicht im Code:** Sie schickten wortgleiche
Meldungen, weil ich sie mir so gedacht hatte. Echte pypdf-Meldungen
sehen anders aus. *Eine Prüfung, die die fragliche Umgebung nicht
nachstellt, misst etwas anderes* – derselbe Satz wie beim Wappen, beim
Index und beim Installer, hier zum vierten Mal.

Dazu: Fehlt `fonttools`, sagt MailBurg das jetzt mit dem Befehl
daneben. Ohne das Paket kommt pypdf an die Zeichentabelle eingebetteter
Schriften nicht heran – und das trifft gewöhnliche Geschäftspost, denn
Rechnungen aus Warenwirtschaften bringen ihre Hausschrift mit.

### `os.kill(pid, 0)` ist unter Windows kein Anklopfen

**Verwaiste Sperrdateien wurden dort nie weggeräumt.** Gebaut war das am
21.09. für genau den Fall, der Stephan am 01.09. aus seinem
Geschäftsarchiv aussperrte; fünf Wochen stand die Funktion da und wirkte
unter Windows nicht.

Unter POSIX prüft `kill(pid, 0)` nur, ob gesendet werden *könnte*.
Pythons `os.kill` fängt unter Windows genau `CTRL_C_EVENT` und
`CTRL_BREAK_EVENT` ab; **jeder andere Wert führt laut Dokumentation zu
`TerminateProcess`**. Und `CTRL_C_EVENT` ist ausgerechnet **0** – der
Aufruf landet bei `GenerateConsoleCtrlEvent`, einem Strg+C an eine ganze
Konsolengruppe, das laut Microsoft bei einer Gruppennummer ungleich null
*gelingt, ohne etwas zu tun*. Belegt an `posixmodule.c` und der
MS-Dokumentation, nicht erinnert.

In jeder Lesart falsch: Entweder galt jede Sperre als von einem
laufenden Vorgang gehalten, auch eine Stunden alte, oder es kam nie eine
Antwort. Jetzt über `OpenProcess` plus `WaitForSingleObject` – ein
Handle überlebt den Prozess, den es hält, also beantwortet `OpenProcess`
allein die Frage nicht.

**Der ctypes-Aufruf selbst ist nicht geprüft** (dafür bräuchte es
Windows); geprüft ist, *dass* dieser Weg genommen wird und wie die
Fehlernummern gedeutet werden. Die Deutung steht dafür in einer eigenen
Funktion – derselbe Zuschnitt wie bei `uvicorn_einstellungen()`.

Nebenbei: `True` zählte als Prozessnummer, weil `bool` in Python ein
`int` ist. Prozess 1 gibt es immer.

### Und die Testhilfe stellte die Frage anders als der Code

`_tote_pid()` suchte eine freie Prozessnummer mit einem *eigenen*
`os.kill` – und fiel unter Windows mit `WinError 87` um. Also stürzte
ausgerechnet der Test ab, der das Wegräumen prüft. An zwei Stellen,
`test_archive` und `test_ui`.

### Der Befund, der oben in der TODO steht

**Die Suite ist unter Windows nicht grün**, und das ist der Grund, warum
der `os.kill`-Fehler fünf Wochen unentdeckt blieb. Gemessen im breiten
Lauf: 2162 Tests, 38 Fehlschläge, 39 Fehler – **62 Meldungen
`WinError 32`**, jedes Mal beim Aufräumen eines `TemporaryDirectory`
mit noch offener SQLite-Datei. Ein Testproblem, kein Programmfehler.
Aber *ein Lauf, der ohnehin rot ist, beantwortet keine Frage mehr.*

Der breite Lauf ist nur von Hand zu bekommen:

```bash
gh workflow run Tests --ref main -f breit=true
```

### Drei Lücken in den Anleitungen, alle aus diesem Abend

**Pfadnamen hinterlegen legt keine Ordner an.** Schritt 0 der
Umzugsanleitung setzte `$paket`, `$archiv`, `$daten` – und die
Sicherungsdatei lag noch im Cloud-Ordner. Stephans Befund, wörtlich:
»Da muss ich aber vorher die Verzeichnisse manuell angelegt haben und
die gepackte Datei dorthin verschoben haben.«

**Der Neuaufbau bleibt am Anfang minutenlang still.** Erst wird der alte
Index verworfen und das Archiv geöffnet. Das sieht aus wie ein hängender
Befehl – zweimal nachgefragt an diesem Abend.

**Die Kontendatei muss auf dem Server `konten.json` heißen.** Der Name
steht fest in `accounts.py`. Wer eine gefilterte Liste mitbringt, hat
sie anders benannt, und der Dienst sucht dann eine Datei, die es nicht
gibt – er läuft und ruft nichts ab.

2187 Tests, `lesbarkeit.py` ohne Befund, CI grün (`7cf39b4`, `7d08fbf`,
`8f123e3`).

## Hier war Schluss (Stand 2026-10-02, Freitagabend) – der Server trägt

**Der Umzug des Firmenarchivs ist vorbereitet, nicht vollzogen.** Die
Sicherungsdatei (11,8 GB, Prüfsumme `7a33d58b25bc87c0…`) lädt über die
Nextcloud zum Server; Stephan meldet sich Samstag oder Sonntag. Was dann
zu tun ist, steht unten unter *Was am Wochenende ansteht* – die
Reihenfolge dort ist nicht beliebig.

**Sieben Fehler an einem Tag, und keiner war vorhersehbar.** Alle kamen
aus dem ersten echten Betrieb. Der Abschnitt darunter beschreibt den
Vormittag; hier steht, was danach noch dazukam.

### Die drei, die den 15.10. gekippt hätten

**Der Dienst fand den Suchindex nicht – und sagte es nicht.** Er läuft
als LocalSystem und hat ein anderes `%LOCALAPPDATA%` als der Mensch, der
das Archiv anlegt. Die Anmeldung ging trotzdem (Zugänge liegen *im*
Archiv), jede Suche blieb leer. **Nichts daran sieht nach einer Störung
aus.** Gelöst über `MAILBURG_DATEN` – und die Statusseite hält jetzt
Index gegen Journal, was den Satz »Das Journal ist die Wahrheit, der
Index ist Beiwerk« zum ersten Mal nachprüft statt behauptet.

**Der Abruf wäre sonntagabends nie gelaufen.** `aufgabenplanung.py`
trägt `<LogonType>InteractiveToken</LogonType>`: Die Aufgabe läuft nur
bei angemeldetem Benutzer. Auf einem Server ist niemand angemeldet – sie
stünde in der Liste und täte nichts. **Aufgefallen durch einen Satz
Stephans** (»es muss am Sonntag Abend auf dem Server laufen«), nicht
durch einen Test. Der Abruf liegt jetzt im Dienst (`server/abruf.py`),
und damit schreibt genau ein Prozess ins Archiv – die Lehre vom 21.09.,
diesmal von vornherein eingebaut.

**Das Wappen fehlte beim Anwender.** `pip install` nimmt nur mit, was
*im* Paket steht; `assets/` lag daneben. **Auf einem Rechner mit
Quelltext fällt das nie auf** – dort findet `bilder.finden()` es im
Repo, der Test wird grün, und beim Anwender kommt nichts an. Dieselbe
Klasse wie der Messfehler vom 22.09.: Eine Prüfung, die die fragliche
Umgebung nicht nachstellt, misst etwas anderes.

### Zwei weitere aus dem Betrieb

**»Übernehmen« warf zweimal weg, was es nicht kannte.** Es überschrieb
den ganzen `Environment`-Wert am Dienstschlüssel statt ihn zu ergänzen –
erst Stephans `LOCALAPPDATA`, später die Adresse. Beim Tresor stand es
von Anfang an richtig (»dazu, nicht statt«); hier nicht. Zwei Stellen,
eine nachgezogen, die andere nicht.

**Der Rat zum Tresorschlüssel zeigt auf `/etc/mailburg`**, einen
Serverpfad, und legt das Verzeichnis nicht an. Offen, siehe TODO.

### Was dabei entstanden ist

`mailburg-server-einrichten` – eine Prüfliste statt zehn abgetippter
Befehle, mit Knöpfen für Archiv, Zugänge, Dienst, Starttyp, Tresor,
Abruf, Symbole und Updates. **Die Prüfungen liegen im Kern**
(`server/einrichtung.py`), nicht im Fenster: Sie handeln von Dingen, die
nur unter Windows passieren, und wären sonst nirgends prüfbar. Dafür gibt
es eine enge Ausnahme von der Schichtenregel, mit Begründung im Test und
zwei Wächtern daneben. `anlauf.py` musste dagegen nach `mailburg/`
wandern – der Server darf die Oberfläche nicht kennen.

In der Weboberfläche: Werkzeugleiste mit SVG-Symbolen, zweizeilige
Trefferliste (wie MailStore, das die Mitarbeiter kennen), Postfächer
links als Spalte, Hilfe, Einstellungen mit Hell/Dunkel, Lizenzseite,
»Im Mailprogramm öffnen«. Dazu `mailburg betriebsart` – Stephans
Firmenarchiv stand ein Jahr auf `privat` – und `docs/server-windows.md`,
eine Anleitung, in der jeder Schritt gelaufen ist.

**Fünfmal schlug ein Wächtertest an, der einen Wortlaut festhielt statt
seinen Sinn.** Die Regel steht seit dem 07.09. hier; an einem Tag mit
viel Umbau zeigt sich, wie oft sie gebraucht wird.

### Was am Wochenende ansteht

1. Prüfsumme der Sicherungsdatei vergleichen
2. `wiederherstellen` auf das RAID des Servers (Pfad im Gedächtnis, nicht
   hier – das Repo ist öffentlich)
3. **Betriebsart auf geschäftlich** – steht noch auf `privat`
4. Index bauen, `MAILBURG_DATEN` vorher setzen
5. `~/konten-fuer-den-server.json` (7 von 18 Konten, die privaten
   draußen) und `tresor.json` hinüber – **der Schlüssel auf einem
   anderen Weg**
6. Abruf: 30 Minuten, Ruhe `17:10-04:00`
7. Sechs Zugänge

**Zwei Dinge sind gebaut und nie gelaufen:** der Tresor im echten Abruf
und die Abrufschleife. Dieser Tag hat gezeigt, was ein ungeprüfter
Dienst wert ist.

2156 Tests, `lesbarkeit.py` ohne Befund, CI grün.

## Hier war Schluss (Stand 2026-10-02, Freitag) – der Server lief zum ersten Mal

**Der Windows-Dienst ist an diesem Tag zum ersten Mal gestartet worden, und
er hatte seit seinem Einbau am 31.08. nie funktioniert.** Fünf Wochen lang
stand in `windows_dienst.py` »nicht geprüft« – der Satz war richtig, und
niemand hat gefragt, was er wert ist.

Am Ende des Tages lief der ganze Weg: Installation auf einem frischen Windows
Server 2025, Dienst, Anmeldung im Browser, Suche mit sechs Treffern (dieselbe
Zahl wie im Linux-Durchlauf), Anhang, Zugriff vom Arbeitsplatz. Dazwischen
lagen fünf echte Fehler.

### Die zwei, die den 15.10. gekippt hätten

**Erstens: uvicorns Protokoll setzt eine Bildschirmausgabe voraus.** Unter
pywin32 ist `sys.stdout` schlicht `None`; der Vorgabe-Formatter fragt, ob die
Ausgabe ein Terminal ist, und stirbt daran. Im Ereignisprotokoll stand
`ValueError: Unable to configure formatter 'default'` – eine Meldung, die
nicht entfernt nach der Ursache klingt. Der Dienst meldete sich als
*gestartet* und war eine Sekunde später unten; in `services.msc` las sich das
als »lässt sich nicht starten«.

Nachgestellt wurde das **unter Linux**, ohne Windows: Es fehlt nur die
Standardausgabe, und die lässt sich überall wegnehmen. Der Test dazu braucht
kein Windows – das ist der Grund, warum `uvicorn_einstellungen()` eine eigene
Funktion ist.

Behoben mit `log_config=None` **plus** einem Handler ans Ereignisprotokoll.
Nur den Formatter abzuschalten hätte den Dienst zum Laufen gebracht und dabei
jede weitere Meldung verschluckt, auch die über einen belegten Port.

**Zweitens, und das ist der lehrreichere: Der Dienst fand den Suchindex nicht
– und sagte es nicht.** Er läuft als LocalSystem und hat damit ein anderes
`%LOCALAPPDATA%` als der Mensch, der das Archiv angelegt hat. Der Index liegt
außerhalb des Archivs, an einem Ort, der am Benutzer hängt.

**Wie es aussah, ist der ganze Punkt:** Die Anmeldung ging – Zugänge liegen
*im* Archiv, Mails kommen *aus* dem Index. Die Statusseite meldete null Mails
bei 27 im Archiv. Jede Suche blieb leer. Nichts davon sieht nach einer
Störung aus; es sieht aus wie ein Archiv, in dem nichts ist. Mit 70.000
echten Mails hätte das niemand als Fehler erkannt, und die Mitarbeiter hätten
drei Tage lang gesucht, bevor jemand fragt.

Zwei Dinge dagegen, und das zweite wiegt schwerer als das erste:
`MAILBURG_DATEN` legt den Index-Ort für beide fest. **Und die Statusseite
hält jetzt Index und Journal gegeneinander** – ist der Index leer, während im
Journal Einträge stehen, steht das unter »Sorgen«. Der Satz »Das Journal ist
die Wahrheit, der Index ist Beiwerk« steht seit jeher weiter unten in dieser
Datei; hier wird er zum ersten Mal *nachgeprüft* statt behauptet.

### Drei Bedienfallen, alle aus derselben Wurzel

**Der Dienst überstand keinen Neustart.** pywin32 legt Dienste ohne Angabe
als `manual` an – das steht in seiner eigenen Hilfe (`--startup … default =
manual`), und niemand hatte nachgesehen. Er läuft jetzt als `delayed`:
verzögert, weil eine zweite Platte oder eine Freigabe zu Beginn des
Hochfahrens noch nicht da ist.

**Das Einrichtungsfenster ließ den Dienst anlegen, ohne dass die
Einstellungen geschrieben waren.** Er nahm den Wert aus der Registry von
vorgestern, fand dort kein Archiv und starb – mit einem Pfad im
Ereignisprotokoll, den im Fenster niemand mehr sah. **Was *gewählt* ist und
was *gilt*, sind zwei Dinge**, und sie sahen gleich aus.

**Der Knopf »Ereignisprotokoll holen« zeigte Zeitstempel ohne Texte.**
Derselbe Filter von Hand in einer PowerShell zeigte sie vollständig. Woran es
lag, ist nicht geklärt; geklärt ist, welcher Weg nachweislich geht
(`Format-List`), und den nehmen wir. Ein Protokollknopf, der schweigt, ist
schlimmer als keiner – er sieht aus, als hätte er nachgesehen.

### Was an diesem Tag neu gebaut wurde

`mailburg-server-einrichten` (`ui/servereinrichtung.py` plus
`server/einrichtung.py`): eine Prüfliste statt zehn abgetippter
PowerShell-Befehle. **Die Prüfungen liegen im Kern, nicht im Fenster** – sie
handeln fast ausschließlich von Dingen, die nur unter Windows passieren;
lägen sie im Fenster, liefe hier kein einziger Test, und der erste Durchlauf
wäre wieder der am echten Server.

Dafür gibt es eine **enge Ausnahme** von der Schichtenregel »Oberfläche und
Server fassen einander nicht an«, mit Begründung im Test und zwei Wächtern
daneben: dass jede Ausnahme auf eine Datei zeigt, die es noch gibt, und dass
das Fenster ohne starlette und uvicorn aufgeht – es soll ja gerade melden,
dass sie fehlen.

Dazu `werkzeuge/server_einrichten.spec` und `.github/workflows/server-exe.yml`
für eine eigene `MailBurg-Server-Einrichten.exe`, **ohne** Texterkennung: 150
MB für etwas, das ein Einrichtungsprogramm nie aufruft.

### Drei eigene Fehler auf dem Weg dorthin

1. **Ein Wächtertest hielt wieder einen Wortlaut fest.** `assertIn("Nicht
   geprüft", …)` am Modulkopf – und als der Dienst zum ersten Mal lief, wurde
   dieser Test zum Bremsklotz gegen die Korrektur, die er schützen sollte.
   Dritte Instanz derselben Klasse nach dem 07.09. Er prüft jetzt den Sinn.
2. **`lesbarkeit.py` fand im neuen Fenster sofort zwei Befunde** bei allen
   fünf Schriftgrößen: ein `QLabel` mit `setWordWrap` statt eines
   `Fliesstext`, und ein Fenster, das kleiner aufging als sein Inhalt. Beides
   steht seit dem 31.08. in dieser Datei.
3. **`konsolenkodierung()` gibt ein dict zurück, keinen String.** Ich hatte
   `encoding=werkzeuge.konsolenkodierung()` geschrieben. Aufgefallen beim
   Nachsehen, nicht im Betrieb – die Regel »Befehle nachsehen, nicht
   erinnern« hat hier direkt gegriffen.

### Was offen bleibt

**Der Neustart.** Stephan konnte den Server im Tagesbetrieb nicht neu
starten; der Test steht für den 03.10. an. Bis dahin ist `delayed` eine
Einstellung und kein Befund.

**Der Tresor als LocalSystem.** Für den Abruf alle 30 Minuten braucht der
Dienst die Postfach-Passwörter, und er hat kein Benutzerprofil. **Dieselbe
Bauart wie beim Index** – nur ist ein fehlender Index reparierbar und ein
fehlendes Passwort nicht. Das ist der nächste Punkt vor dem 15.10.

2087 Tests, `lesbarkeit.py` ohne Befund, CI grün (Commits `225c9d9`,
`7eb6ee3`, `c9fe4fa`). Die Anleitung für den Umzug liegt als PDF auf Stephans
Arbeitsfläche, Quelle in `../.mailburg-releasetexte/`.

## Hier war Schluss (Stand 2026-10-01, Donnerstag) – zwei Fehler auf Python 3.11

**Der Monatscheck zum Ersten hat keine Sammelfassung gebracht, sondern zwei
echte Fehler – beide nur auf Python 3.11, der ältesten Fassung, die wir
bewerben.** Seit der 1.7.6 waren nur vier Doku-Commits aufgelaufen; eine
Fassung außer der Reihe stand nicht zur Debatte. Der Anstoß kam von der CI.

### Der erste Fehler, und warum ihn ein Monat lang niemand sah

Der wöchentliche Montagslauf war rot. `mailburg/server/seiten.py` baute ein
`placeholder`-Attribut in einem f-string mit Backslash im Ausdrucksteil –
erlaubt erst ab Python 3.12 (PEP 701). Auf 3.11 ist das ein `SyntaxError`,
und das Modul lässt sich nicht einmal importieren: Die Weboberfläche startet
dort gar nicht.

**Der Fehler steckte seit der 1.0.0 drin.** Gesehen hat ihn niemand, weil der
Push-Lauf nur Python 3.13/3.14 fährt und erst der Montagslauf 3.11 mitprüft –
und weil bis dahin niemand den Browser-Zugang unter 3.11 betrieben hat. Die
Lehre ist dieselbe wie beim Zwölf-Stunden-Rot der 1.7.5, eine Stufe weiter:
**Eine Mindestversion, die man zusagt, muss auch im Alltagslauf geprüft
werden – sonst ist die Zusage eine Vermutung.** (Fix: Commit 36b348c.)

### Der zweite Fehler lag hinter dem ersten

Erst als der f-string-Fix den `compileall`-Abbruch beseitigte, lief der
Testlauf auf 3.11 überhaupt durch – und war sofort wieder rot, aus einem
ganz anderen Grund. `extract/message.py` liest Mails mit der strengen Policy
(`email.policy.default`). Die **faltet strukturierte Kopfzeilen erst beim
Zugriff**, nicht beim Einlesen – und auf 3.11 wirft dieses Falten bei einer
ungültigen Message-ID (ab 3.12 bleibt es ein Defect). Der Zugriff lag
**außerhalb** des try/except, das nur `message_from_bytes` absicherte. Die
Ausnahme lief bis in den Importer, der die Mail als »fehlgeschlagen« zählte
und nie aufnahm.

Aufgedeckt hat es die Testhilfe, die die Message-ID aus dem Betreff baut:
`[SPAM] …` wird zu `<[SPAM]-…>`. In echter Post kommen solche krummen Köpfe
über Spam und fehlerhafte Mailprogramme vor – und auf 3.11 wäre jede solche
Mail still liegengeblieben. Genau die teure Sorte: **»fehlgeschlagen« sieht
aus wie ein Befund, ist aber ein Dauerausfall**, denn die Mail wird
vorgemerkt und scheitert beim nächsten Lauf wieder.

Die Kopf-Lesung steht jetzt gebündelt in `_kopf_lesen()`; wirft sie, fällt
`parse()` auf die nachsichtige Auslegung von 1999 zurück und nimmt die Mail
auf – die Message-ID bleibt roh erhalten. (Fix: Commit 6d4687b.)

**Zwei Lehren, beide neu in dieser Sammlung:**

1. **Ein Fehler kann einen zweiten verdecken.** Der `compileall`-Abbruch
   stand *vor* dem Testlauf; solange er rot war, lief kein einziger Test auf
   3.11. Wer beim ersten roten Schritt aufhört, hält das für das ganze
   Problem.
2. **Ein try/except deckt nur, was in seinem Block *ausgeführt* wird.** Bei
   einer lazy auswertenden Bibliothek passiert die Arbeit erst beim Zugriff –
   und der lag hier zwei Funktionsaufrufe später.

Beide Fassungen sind lokal nicht nachstellbar – hier läuft nur Python 3.14,
und das verdeckt genau diese Fehler. Verifiziert wurde über
`gh workflow run Tests --ref main` (Python-Matrix 3.11/3.14), Lauf grün.
Release-Texte und der ausführliche Befund liegen unter
`../.mailburg-releasetexte/`.

## Hier war Schluss (Stand 2026-09-25, Freitag) – 1.7.4 bis 1.7.6

**MailBurg ruht jetzt erst einmal.** Sechs Fassungen in vier Tagen sind viel –
auch für die Anwender. Wer jeden zweiten Tag aktualisiert, findet keine Fehler,
sondern jagt Fassungen hinterher. Ein Stand, der ein paar Wochen steht, zeigt
erst, was im Alltag trägt.

### Wann die nächste Fassung kommt

Stephans Vorgabe vom 25.09.2026:

> Wir sammeln jetzt einfach mal die nächsten Meldungen und bringen dann eine
> neue Version raus, wenn wirklich ein Fehler behoben wird oder nach 4 Wochen.
> […] Mache den Stichtag zum ersten eines Monats.

**Präzisiert am 2026-10-19, und diese Fassung gilt:** Sofort heraus geht
nur, was die **Funktion mit der letzten Fassung nicht mehr
gewährleistet**. Alles andere wird gesammelt und erscheint **am Ersten
des Monats**.

Hier stand vorher »ein Fehler, der Anwender trifft«, und das ist zu
weit – fast jeder Fehler trifft irgendwen. Daran gemessen wären
zwischen dem 09. und 19.10. vier Fassungen herausgegangen, und genau
das widerspricht der Zusage oben.

**Die Frage lautet nicht »ist das schlimm«, sondern: Kann jemand mit
der letzten veröffentlichten Fassung noch das tun, wofür er MailBurg
benutzt?** Danach gingen zu Recht sofort heraus: die 1.8.1 (der Dienst
machte keine Texterkennung, Scans blieben auf jedem Server
unauffindbar), die 1.8.2 (ein Semikolon verschluckte alle
Berichtsempfänger außer dem ersten) und die 1.8.3 (das AppImage fand
keine Zertifikate, also scheiterte jede IMAP-Verbindung).

Gesammelt wird dagegen, was sichtbar ist und sich umgehen lässt – etwa
der Zeitplan-Haken, der nach dem Abwählen wieder erschien: ärgerlich,
aber man sieht es sofort, und das Archiv arbeitet weiter.

Der nächste Termin ist damit der **1. November 2026**; der 1. Oktober liegt
sechs Tage nach der 1.7.6 und wäre keine Sammlung, sondern ein Nachschlag.

**Ein fester Kalendertag statt »vier Wochen später«**, weil ein gleitender
Termin nach zwei Verschiebungen niemand mehr im Kopf hat – und weil Anwender
sich darauf einstellen können. Ein Monat ohne Meldungen heißt: keine Fassung.
Es gibt keinen Grund, eine Nummer zu vergeben, nur weil ein Datum erreicht
ist.

**Und das ist keine interne Notiz mehr.** Stephan hat es den Anwendern am
25.09.2026 so zugesagt:

> Für die Zukunft werde ich nur dann eine neue Version raus bringen, wenn
> tatsächlich Fehler auftauchen. Alle anderen Dinge die kommen werden
> gesammelt und dann gibt es einmal im Monat ein Update. Wenn es denn
> notwendig ist! Dann kommt auch etwas Ruhe in die Sache und Ihr könnt
> MailBurg in Ruhe nutzen & testen.

Wer hier eine Fassung außer der Reihe erwägt, prüft zuerst gegen diesen Satz.
Eine Zusage, die man selbst zuerst bricht, ist danach keine mehr – und in
einem Projekt, dessen Verkaufsargument Verlässlichkeit ist, wiegt das
schwerer als jede einzelne Verbesserung.

**Sammeln hat einen eigenen Wert, und das ist nicht bloß Ruhe.** Michaelas
zwei Fehlerberichte hingen zusammen – dieselbe Ursache, drei Tage
auseinander. Gesehen habe ich das erst, als beide nebeneinander lagen. Wer
jede Meldung sofort einzeln abarbeitet, repariert Symptome und übersieht das
Muster.

Zwischendurch darf weitergebaut werden; es landet nur nicht gleich in einer
Fassung. `main` bleibt dabei jederzeit veröffentlichbar – wer aus dem
Quelltext einrichtet, bekommt ohnehin den aktuellen Stand.

### Drei Fassungen aus zwei Rückmeldungen

**Von Michaela kamen zwei Fehlerberichte, die ich für unabhängig hielt.** Am
Montag konnte sie keine Mail öffnen (Zstandard fehlte), am Mittwoch meldete
MailBurg für alle Postfächer »kein Passwort im Schlüsselbund« (keyring
fehlte). Beide Male habe ich einzeln repariert.

**Die Ursache stand erst im letzten Nebensatz:** *»Ich lade mir immer die
.deb-Datei herunter und installiere sie dann, indem ich darauf klicke.«*
Grafische Paketinstaller ziehen *Recommends* oft nicht mit – und dort standen
beide Pakete.

Vorher hatte ich zweimal geraten: erst `apt autoremove`, dann `dpkg -i`. Beides
hat ihr apt-Protokoll widerlegt. **Die Lösung stimmte jedes Mal, die Begründung
zweimal nicht** – und eine falsche Begründung im Code lenkt die nächste Suche
an den falschen Ort. Sie steht jetzt richtig in `deb_bauen.py`.

Daraus die Regel: **Was MailBurg zum Laufen braucht, gehört unter `Depends`.**
`Recommends` erreicht nur den, der über apt installiert. Ausnahme bleibt Qt –
dort greift stattdessen das `postinst`.

**Von joka63 kam eine Lösung, die besser war als meine beiden.** Der Knopf
*Ausführlich …* im Suchordnerdialog soll nur erscheinen, wenn sich der
Suchausdruck in Maskenfelder umwandeln lässt. Ich hatte vorgeschlagen, den Rest
stehen zu lassen oder zu warnen – beides verlangt, dass der Anwender einen
Sonderfall versteht. **Seine Lösung macht den Sonderfall unmöglich.**

### Vier eigene Fehler, die hierher gehören

1. **Die CI war zwölf Stunden rot, und ich habe es nicht gesehen.** Gepusht,
   »lokal grün« gedacht, weitergemacht – auf demselben Stand ging die 1.7.5
   raus. Steht jetzt als Regel im Gedächtnis: nach dem Push nachsehen, vor
   einem Release Pflicht.
2. **Ein Befehl aus dem Gedächtnis.** `mailburg kettenvermerk --stelle` gibt es
   nicht, die Option heißt `--nummer`. Stephan meldete »Befehl ist durch« – und
   erst der Blick ins Journal zeigte, dass nichts geschrieben worden war.
   **»Durch« heißt, dass die Eingabeaufforderung zurückkam.**
3. **Zweimal hat automatisches Ersetzen Unsinn gebaut:** einmal über veraltete
   Zeilennummern, einmal durch eine verdoppelte `RECOMMENDS`-Definition, bei der
   die zweite die erste überschrieb. Aufgefallen nur, weil ich danach ins
   gebaute Paket geschaut habe statt in den Quelltext.
4. **Release-Notes im Scratchpad.** `/tmp` wird beim Neustart geleert; am
   nächsten Morgen fehlte die Datei. Sie liegen jetzt neben dem Repo unter
   `../.mailburg-releasetexte/`.

### Was dabei gebaut wurde

`mailburg abrufen --alle` (durch jedes bekannte Archiv), `compress.
ensure_readable()` (die Prüfung beim Öffnen, die der Modulkopf seit jeher
behauptete und die es nie gab), `accounts.KeinSchluesselbund` (kein Speicher
ist etwas anderes als kein Passwort), `search.maske.felder()` samt
Rundreisetests in beide Richtungen.

**Der Vorbehalt zu `--alle` ist erledigt:** an drei echten Archiven gelaufen,
dabei kamen 176 Mails nach, von denen niemand wusste, dass sie fehlten.

2032 Tests, alle Pakete gebaut, CI grün.

## Hier war Schluss (Stand 2026-09-22, Dienstag) – 1.7.0 bis 1.7.3

**Der erste Gmail-Durchlauf, und er ging anders aus als geplant.** Vorgesehen
war ein OAuth2-Test über die Google Cloud Console. Gebraucht wurde er nicht:
Bei Google genügt ein App-Passwort, und damit liefen am Ende drei Postfächer
nebeneinander – 812 Mails, Hash-Kette unversehrt.

**Sechs Fehler kamen dabei heraus, und keiner steckte im Abruf.** Das ist der
Satz, der diesen Tag zusammenfasst. Der Abruf tat, was er sollte – zweimal
sogar dann, als wir ihm das Gegenteil unterstellten.

Vier Fassungen sind daraus geworden, und **die letzte kam aus einer Frage
Stephans**: Alle Anwender sollten nach dem Fehler der 1.7.1 einmal vollständig
abrufen – und wer drei Archive hat, hieß das dreimal einen Pfad
zusammensuchen, den man auswendig nicht kennt. Seitdem gibt es
`mailburg abrufen --alle`. **Ein Rat, der zu mühsam zu befolgen ist, wird
nicht befolgt.**

Dabei gilt dieselbe Regel wie beim Abgleich: Ein klemmendes Archiv beendet den
Lauf nicht, und **was übersprungen wurde, wird genannt** – eine abgezogene
Platte sähe sonst aus wie ein Archiv, in dem nichts Neues war.

**Vorbehalt:** Geprüft ist `--alle` gegen erfundene Verzeichnisse, nicht an
einem echten Lauf über mehrere Archive. Derselbe Satz wie bei OAuth2 und
seinerzeit bei JMAP – er gehört stehen gelassen, bis es jemand ausprobiert
hat.

### Die drei falschen Fährten

Alle drei endeten gleich: Die Zahl stimmte, die Deutung nicht.

1. **»Zwei statt drei Mails angekommen.«** Ich sagte eine Zahl voraus (811)
   und lag falsch, weil ich übersah, dass MailBurg **bytegenau** ablegt: Die
   Kopie im Gesendet-Ordner hat andere `Received:`-Zeilen als die beim
   Empfänger. Über Postfachgrenzen hinweg gibt es bei echter Post praktisch
   nie eine Dublette.
2. **»Vielleicht übersieht MailBurg Mails, die nur unter *Alle Nachrichten*
   liegen.«** Plausibel, nicht belegt – und beinahe hätte ich den Ausschluss
   gelockert. Das hätte **jeden Gmail-Fundort verdoppelt**, um ein Problem zu
   lösen, das es nicht gab.
3. **Die wirkliche Ursache** lag in einer Kontoeinstellung: Zwei der drei
   Konten leiten an Proton weiter und löschen danach. MailBurg holte, was da
   war – nichts.

Daraus wurde ein Doku-Punkt, der vorher fehlte: **Eine Weiterleitung mit
Löschen macht das Archiv lückenhaft, und MailBurg kann das nicht bemerken.**
Übrig bleiben die gesendeten Nachrichten, und genau die geben dem Archiv ein
Aussehen von Vollständigkeit. Ein leerer Posteingang sieht eben aus wie ein
aufgeräumter.

### Was die Mehrfachablage an echten Daten macht

Der beste Einzelbefund des Tages, und er ist positiv: 808 eindeutige Mails
auf **1.000 Fundorte**. 189 Nachrichten tragen mehrere Gmail-Etiketten und
liegen trotzdem genau einmal auf der Platte. Kein Fundort ging verloren,
nichts doppelt – geprüft war das bis dahin nur mit erfundenen Daten.

Nebenbei: Zwei Konten desselben Anbieters benennen dieselben Ordner
verschieden (`[Gmail]/` und `[Google Mail]/`). Dass das nicht auffällt, liegt
an der Entscheidung aus dem JMAP-Bau, Ordner über ihre **Rolle** zu beurteilen
und nicht über den Namen. Erste Auszahlung an echten Daten.

### Die sechs Fehler

**Ein Archiv konnte in einem Archiv landen.** Aus zwei für sich harmlosen
Regeln: Wer denselben Ordner ein zweites Mal wählt, findet ihn nicht mehr leer
vor, und daraufhin hängt der Assistent seinen Vorgabenamen an. `sicherung.
packen()` liest mit `rglob("*")` – eine Sicherung des äußeren Archivs enthielte
das innere samt Journal und Hash-Kette.

**Der Assistent vergab jedem Archiv denselben Namen** (»Mailarchiv«, der
Vorgabename des angehängten Ordners). **Der Zuordnungsdialog zeigte nur
Namen** – und entscheidet dabei, ob Geschäftspost im Privatarchiv landet.
**Ein weiterverwendetes Archiv bekam keine Kennung gemerkt**; derselbe Fehler
war am 27.08. schon da und wurde nur im Anlege-Zweig behoben.

**Die Gmail-Anleitung nannte einen Klickpfad, den es nicht mehr gibt.** Google
hat den Punkt umbenannt (*2-Faktor-Authentifizierung*) und die App-Passwörter
**ganz aus dem Menü entfernt** – erreichbar nur noch über
`myaccount.google.com/apppasswords`. Im **Handbuch des Programms** kamen
App-Passwörter bis dahin mit keinem Wort vor, beim häufigsten Grund für eine
gescheiterte Einrichtung.

**Wartende Scans standen nur am Menüeintrag** und als Statustipp – sichtbar,
solange die Maus darüber steht. Sie stehen jetzt in der Abrufmeldung, mit
einem Knopf daneben. Stephans Vorschlag; er wollte ein selbstöffnendes
Fenster, geworden ist eine Frage mit zwei Knöpfen.

### Neu: werkzeuge/schwaerzen.py

Graue, deckende Balken über Mailadressen, Server, Telefonnummern, IBAN sowie
Steuer- und Aktenzeichen in einem Bildschirmfoto. **Balken und kein
Weichzeichner** – weichgezeichnete Schrift lässt sich zurückrechnen, und bei
etwas so Formathaftem wie einer Mailadresse ist das keine Theorie.

Erkannt wird wortweise **und** zeilenweise: Tesseract zerlegt eine Mailadresse
gelegentlich am Punkt, und dann passt auf kein Bruchstück ein Muster.

Am Ende steht nicht »sauber«, sondern wonach gesucht wurde. Im Prüfbild blieb
»Kündigung Müller« stehen. **Ein Schwärzwerkzeug, dem man blind vertraut, ist
gefährlicher als keines** – dieselbe Regel wie bei `lesbarkeit.py`.

### Ein Testfehler, der fast durchgerutscht wäre

Die Abrufmeldung baut jetzt ein eigenes `QMessageBox`, weil sie einen zweiten
Knopf braucht. Die vorhandenen Tests fingen `QMessageBox.information` ab – ohne
Anpassung wäre `exec()` gelaufen. **Ein blockierender Dialog sieht im Testlauf
nicht nach einem Fehler aus, sondern nach einem hängenden Rechner.**

### Der Abgleich steht endlich im Menü – und fand am ersten Tag etwas

`mailburg abgleich` gibt es seit dem 25.08. Er fragt jedes Postfach, was dort
vor einem Stichtag liegt, und hält **jede Nummer** gegen das Archiv. Einen
Monat lang gab es ihn nur auf der Kommandozeile; wer MailBurg über das Fenster
benutzt – fast jeder –, kam nie an ihn heran.

**Er beantwortet die Frage, die `mailburg pruefen` nicht beantworten kann.**
Die Prüfung sagt, ob das Archiv heil ist. Ob darin *alles* liegt, kann sie
nicht wissen: Ein Archiv kann nicht prüfen, was es nie gesehen hat. Genau
diese Lücke hat der Nummernwechsel-Fehler ausgenutzt – zwei Tage lang kam
Post nicht an, während die Prüfung zu Recht »alles in Ordnung« meldete.

Beim ersten Lauf an sechs echten Postfächern kamen drei Dinge heraus:

1. **Proton ist wieder vollständig** (979 bzw. 1.363 Nachrichten) – die
   Gegenprobe zum Fehler des Tages, bestanden.
2. **Ein Fehler im Abgleich selbst:** Zwei Postfächer meldeten
   »0 – vollständig«. Null verglichen, und daneben eine
   Unbedenklichkeitsbescheinigung. Bei den Ordnern darunter stand es von
   Anfang an richtig – wieder zwei Stellen, eine nachgezogen, die andere
   nicht.
3. **Ein Befund, den niemand gesucht hat:** Zwei Postfächer lieferten für
   »älter als 3 Monate« exakt dieselbe Zahl wie für »älter als 6 Monate«
   (754 und 185). Dort war seit spätestens März nichts mehr liegen geblieben.
   Ursache harmlos – eine Weiterleitung mit Löschen –, aber dieselbe
   Beobachtung passt auf einen abgelaufenen Zugang oder einen Abruf, der seit
   Wochen scheitert. **Ein Archiv kann gesund aussehen, während die Zufuhr
   abgerissen ist.** Steht als Aufgabe in der TODO.

**Die eine Regel, die nicht aufgeweicht werden sollte:** Ein einziges stummes
Postfach kippt das Gesamturteil, auch wenn alle übrigen vollständig sind. Wer
aufräumt, weil neun von zehn in Ordnung waren, verliert die Post des zehnten
an beiden Stellen. Ein Befund, der nicht erhoben werden konnte, ist kein guter
Befund. Dafür gibt es einen eigenen Test.

### Eine Korrektur, die selbst falsch war

Ich sagte Stephan, seine Installation laufe noch auf der alten Fassung und das
Gebaute sei »im Repo, aber noch nicht bei dir«. Dann nahm ich das zurück: Die
venv sei ein *editierbarer* Install und zeige direkt auf den Repo-Ordner. Ich
schrieb es in diese Datei und ins Gedächtnis.

**Die Rücknahme war der Fehler.** Stephans Installation ist eine eigene Kopie
unter `~/.local/share/mailburg/venv/lib/python3.14/site-packages/mailburg`.
Aufgeflogen, weil das Über-Fenster hartnäckig 1.7.0 zeigte, während die Datei
im Repo längst 1.7.1 sagte.

**Der Messfehler ist die eigentliche Lehre.** Ich hatte
`python3 -c "import mailburg; print(mailburg.__file__)"` *im
Repo-Verzeichnis* ausgeführt und den Repo-Pfad gesehen. Das aktuelle
Verzeichnis steht in `sys.path` vor site-packages – gemessen wurde die
Arbeitskopie, nicht die Installation. Dieselbe Klasse wie der Installer, der
am 03.09. seinen eigenen Suchpfad prüfte statt den der Anwender-Shell: **Eine
Prüfung, die die fragliche Umgebung nicht nachstellt, misst etwas anderes als
das, was sie zu messen vorgibt.**

Richtig geht es von woanders:

```bash
cd /tmp && ~/.local/share/mailburg/venv/bin/python3 -c \
  "import mailburg, pathlib; print(pathlib.Path(mailburg.__file__).parent, mailburg.__version__)"
```

Praktisch heißt das: **Ein `git push` erreicht Stephan nicht.** Erst
`./install.sh` und ein Neustart tun das. Das Über-Fenster zeigt verlässlich,
was wirklich läuft – es hat diesen Fehler gefunden.

1984 Tests, `lesbarkeit.py` ohne Befund.

## Hier war Schluss (Stand 2026-09-21, Montag) – 1.5.0 bis 1.6.0

**Der Tag vor dem ersten Firmeneinsatz.** Stephans Ansage: »Wir müssen
jetzt noch alle Fehler beseitigen, bevor die ersten Nutzer das Archiv
für Unternehmen nutzen.«

Die Antwort darauf war eine Einordnung, keine Liste: **Das Gefährliche
sind nicht die bekannten Fehler, sondern die Zusagen, die nie jemand an
der Wirklichkeit geprüft hat.** Ein Fehler ist sichtbar; eine nie
erprobte Funktion sieht aus wie eine Funktion.

Drei davon sind seitdem geprüft – Zeitstempel, Verschlüsselung, die
halbe Million –, und **jede einzelne Prüfung hat einen Fehler zutage
gefördert, der nicht in dem lag, was geprüft wurde, sondern daneben.**

### Der schwerste Fund: eine gerissene Hash-Kette

Bei einem Gesundheitscheck nach dem Abruf meldete Stephans
Geschäftsarchiv »Hash-Kette BESCHÄDIGT« – während keine einzige Mail
fehlte, 346 erwartet und 346 vorhanden.

`journal.append()` zählte von dem Stand, den *dieser* Zugriff beim
Öffnen gelesen hatte. Das Hauptfenster stand offen (Stand 487), der
Zeitplan schrieb in einem eigenen Prozess 488–493, danach stufte jemand
im Fenster ein – und das Fenster zählte ab 488 noch einmal.

**Die Sperrdatei greift dabei nicht.** Sie verhindert zwei *schreibend*
geöffnete Archive; das Fenster öffnet lesend und schreibt trotzdem,
sobald jemand einstuft, löscht oder Regeln anwendet.

Geprüft wird jetzt vor jedem Eintrag über Name und Größe der offenen
Datei – ein `stat()`, kostenlos, solange nur einer schreibt. Die
vorhandene Bruchstelle wird nicht geheilt, sondern **vermerkt**
(`mailburg kettenvermerk`): Die Kette umzuschreiben wäre genau das, was
sie verhindern soll. Ein Vermerk erklärt einen Bruch – nie eine
Veränderung; ein falscher Eigenhash bleibt immer eine Beanstandung.

### Was die drei Prüfungen gebracht haben

**Zeitstempel:** Beide hinterlegten Dienste haben geantwortet, der
Stempel ging durch `openssl` mit `Verification: OK`. Der Befund betraf
den Rat, nicht den Code – der Prüfbefehl stand an drei Stellen ohne
`-token_in` und bricht so ab. Ausgeführt hatte ihn nie jemand.

**Verschlüsselung:** Hält, was sie zusagt – auch nachgemessen, dass
weder Suchwort noch Absender noch Betreff im Archivordner oder in der
Sicherung zu finden sind. Der Notschlüssel öffnet das Archiv
tatsächlich. Drei Fehler lagen daneben: Passwortabfragen ohne Terminal
brachen mit einem Traceback ab (von zwölf hatte *eine* die Prüfung),
beim Anlegen wurde die Umgebung nicht gelesen, und `TresorFehler` kam
als Traceback.

**Und dabei fiel auf, dass es den Weg zurück nur im Fenster gab.**
`sicherung.entpacken()` hatte genau einen Aufrufer: `ui/sichern.py`.
Auf einem Server gibt es kein Fenster – und dort wird eine
Wiederherstellung am ehesten gebraucht. Dafür gibt es jetzt
`mailburg wiederherstellen`.

### Die halbe Million – und warum die Frage falsch gestellt war

Gemessen an 500.000 erfundenen und an drei echten Beständen:
**Nicht die Bestandsgröße begrenzt, sondern die Trefferzahl.** Eine
Datumssuche braucht in einem Archiv mit 18.000 Mails genauso lange wie
in einem mit 68.000 – drei Millisekunden.

Hochgerechnet auf eine halbe Million: rund 7 GB Index, gezielte Suchen
bei 1–10 ms, eine breite Freitextsuche bei 200–300 ms.

**Zwei Messfehler auf dem Weg, beide lehrreich.** Der erste
Testdatensatz baute die Mailtexte aus 28 wiederkehrenden Wörtern – ein
»seltenes« Wort kam dadurch in 90 % aller Nachrichten vor, gemessen
wurden 1.072 ms für einen Fall, den es nicht gibt. Und ein Vergleich
zwischen einem kalten und einem warmen Archiv ließ das *größere*
schneller aussehen als das kleinere.

**Die Lehre ist dieselbe wie beim Betrefffilter am 09.09.: Eine Zahl
ist kein Befund.** Ein Testdatensatz, der nicht aussieht wie die
Wirklichkeit, misst sie nicht.

### Drei eigene Fehler, die hierher gehören

Sie sind alle von der Sorte, die dieses Projekt sonst bei anderen
findet:

1. **Ein Wrapper, der sich selbst überschrieb.** `~/.local/bin/mailburg`
   war ein Symlink auf das Ziel, und `cat >` schreibt durch einen
   Symlink hindurch. Der Wrapper rief sich danach endlos selbst auf –
   **eine Endlosschleife sieht aus wie ein langsamer Start.**
2. **Eine Testklasse mit einem vergebenen Namen.** Python nimmt
   stillschweigend die zweite; vier vorhandene Tests waren damit außer
   Betrieb, ohne dass etwas rot wurde.
3. **Dreimal derselbe Pipe-Fehler**: `grep … | head` liefert den
   Rückgabewert von `head`. Einmal im Installer gefunden und behoben,
   zweimal danach selbst gemacht.

### Und ein Kommentar, der das Gegenteil des Codes sagte

`core/oauth2.py` behauptete seit jeher `consumers` – nur private
Konten –, während der Code `common` nahm. Wer dem Kommentar geglaubt
hätte, hätte ausgerechnet den Fall lahmgelegt, für den OAuth2 bei
Microsoft nötig ist: das Geschäftskonto in Exchange Online. Drei Tests
halten die Endpunkte jetzt fest; vorher gab es dazu keinen einzigen.

Beim Richtigstellen habe ich denselben Fehler gemacht: einen Satz
geschrieben, der eine Mandanten-ID verspricht, die es nicht gab. Der
alte Kommentar enthielt exakt dieselbe folgenlose Zusage. Also gebaut.

1974 Tests, beide Umgebungen grün.

## Hier war Schluss (Stand 2026-09-12, Samstag) – 1.4.3 bis 1.4.5

**Zehn von einunddreißig Fenstern waren geprüft.** Das ist der ganze
Tag in einem Satz. Das Werkzeug meldete seit Wochen »nichts
abgeschnitten« – über die zehn, die es kannte.

Aufgefallen ist es durch Stephans Zuruf: »Wir sollten das Tool immer auf
den aktuellen Stand halten!« Ich war gerade dabei, das Hauptfenster
nachzutragen, und hätte danach elf gehabt statt zehn, ohne die Zahl je
zu prüfen.

Jetzt sind alle einunddreißig drin, die Liste ist eine Tabelle, und ein
Test zählt die Fenster der Oberfläche selbst nach. Gefunden hat der erste
vollständige Lauf zwei echte Befunde – beide dieselbe Sorte, beide bei
großer Schrift: geratene Pixelzahlen als Spaltenbreite, »Postfäch…« im
Baum und »Absend…« in der Trefferliste.

**Das Muster des Tages, und es ist nicht neu:** Eine Prüfung, deren
Umfang von Disziplin abhängt, prüft irgendwann etwas anderes als das, was
sie zu prüfen vorgibt – und meldet dabei weiter grün. Dasselbe wie beim
Auffangnetz, das Auskunft erfindet: Das Ergebnis sieht nicht aus wie ein
Fehler, sondern wie ein Ergebnis.

1778 Tests. 1.4.3 ist veröffentlicht, mit `.exe` und `.deb`.

### Und danach die 1.4.4, aus einer Frage

»Warum hat eigentlich die `.exe` keine Versionsnummer?« Antwort: weil in
der geplanten Aufgabe der volle Dateipfad steht – mit der Version im
Namen zeigte sie nach jedem Update ins Leere, und der Abruf hörte
stillschweigend auf.

Beim Nachsehen fiel auf, dass **Verschieben** denselben Schaden
anrichtet. Wer die `.exe` aus dem Download-Ordner an ihren richtigen
Platz legt, stellt den Abruf ab. Unter Linux trifft es den venv-Pfad beim
Python-Sprung. MailBurg prüft das jetzt beim Öffnen und bietet an, es
geradezuziehen.

**Das Muster ist dasselbe wie am Vormittag**, nur von der anderen Seite:
Nicht ein Fehlschlag geht als Ergebnis durch, sondern ein Zustand sieht
funktionierend aus, ohne es zu sein. 1788 Tests.

### Und die 1.4.5, aus der nächsten Frage

»War hier nicht eine Grafik vorher drin?« – zum Infofenster. Es war nie
eine drin; die Historie von `ui/info.py` sagt es. Aber die Frage war
trotzdem ein Fehlerbericht: Das Fenster war 718 px hoch für 225 px Text,
bei 24 pt sogar 2228 px. **Ein halbleeres Fenster liest sich wie ein
kaputtes**, und der Anwender sucht den Fehler dort, wo keiner ist.

Ursache war eine einzige Null. `Fliesstext.sizeHint()` gab `QSize(0, …)`
zurück – für das Layout heißt das »braucht keine Breite«. Es hielt sich
daraufhin für so breit wie die Knopfleiste (102 px) und fragte den Absatz
nach seiner Höhe *für 102 px*: 665 statt 172. Diese Zahl nimmt Qt beim
ersten Anzeigen als Fenstergröße. Die *Mindest*höhe stimmte dabei die
ganze Zeit – nur die Anfangsgröße nicht.

**Zwei Anläufe davor waren Fehlschläge und wurden zurückgenommen**, weil
die Gegenprobe zeigte, dass sie nichts bewirken: erst eine Schwelle in
`minimumSizeHint`, dann dieselbe Änderung in `sizeHint` ohne die Breite.
Eine Änderung, die nichts bewirkt, gehört nicht ins Repository, auch wenn
sie plausibel klingt – sie sieht später aus wie eine Begründung.

Das Prüfwerkzeug misst seitdem beide Richtungen, zu klein *und* zu groß
(`_viel_zu_gross`, Schwelle `LEERRAUM = 2.0`). Damit fand es sofort auch
das Hilfefenster. 1791 Tests.

### Vorher (Stand 2026-09-10, Donnerstag)

**1.4.2 veröffentlicht**, mit `.exe` *und* `.deb` am Release. Erster
Tag im Alltag bei mehreren Anwendern: keine Rückmeldungen. Stephans
Betrefffilter ist auf allen fünfzehn Konten wieder aus – die Rechnungen
sind sicher.

### Die Suche bei 68.000 Mails: gemessen statt vermutet

Der Punkt stand seit Wochen offen; gemessen war bisher an 5.187 Mails.
Jetzt an 68.003 (19,5 GB roh, 954 MB Index):

| | |
|---|---|
| Suche aus dem Fenster | **2 – 61 ms** |
| … bei 39.000 Treffern | 47 ms |
| alle Treffer auf einmal | höchstens 404 ms |

**Der Unterschied liegt im Aufbau, nicht in SQLite.** `ui/modelle.py`
holt einen Block von 200 Treffern und zählt getrennt (`index.count`).
Ein `search()` ohne Deckel dauert 284 ms statt 26 – wer eine
Trefferliste füllt, indem er alles lädt, verschenkt den Faktor zehn.
Das war schon richtig gebaut, bevor jemand es gemessen hat.

**Der Index liegt lokal, das Archiv extern.** Von der USB-Platte wird
erst gelesen, wenn jemand eine Nachricht öffnet – deshalb schlägt sie
auf die Suchzeiten gar nicht durch.

Offen bleibt die halbe Million. Der Index wächst etwa linear (14 KB je
Mail), die Suche muss das nicht.

## Hier war Schluss (Stand 2026-09-09, Mittwochabend) – 1.4.1

**Ab morgen ist MailBurg im Alltag von mehreren Menschen.** Stephan hat
allen gesagt, sie sollen die aktuelle Fassung installieren; danach
kommen nur noch Ideen und Rückmeldungen dazu. Deshalb die 1.4.1 noch am
selben Abend – die 1.4.0 hätte zwei Dinge ausgeliefert, die nicht
stimmten.

### Das Debian-Paket

`werkzeuge/deb_bauen.py`, `.github/workflows/deb.yml`. Ein natives
Paket, 2,2 MB statt 165 – Qt kommt aus der Distribution und bekommt
darüber seine Sicherheitsupdates. Gebraucht wird allein `dpkg-deb`, kein
`fpm`, kein `debhelper`.

**Der Befund, der den Aufbau bestimmt hat:** Der erste Prüflauf lief auf
`ubuntu-latest`, und dort liefert `apt-cache search pyside6` **nichts**.
Ubuntu 24.04 kennt PySide6 nicht als Paket, Debian 13 sehr wohl. Auf dem
falschen System zu prüfen wäre schlimmer als gar nicht zu prüfen: Der
Lauf wäre grün geworden, sobald man die Qt-Prüfung weglässt – und das
Paket auf dem Zielsystem trotzdem ohne Fenster. Der Job läuft deshalb in
einem `debian:trixie`-Container.

**Geprüft wird das Paket, nicht der Bau:** installieren, Archiv anlegen,
Mails einlesen, suchen, Hash-Kette prüfen, Oberfläche laden. Dazu die
Frage, an der eine Paketierung sonst scheitert – findet MailBurg seine
Bilder, wenn sie woanders liegen als im Quellbaum?

**Byte-identisch reproduzierbar** (`SOURCE_DATE_EPOCH` aus dem letzten
Commit, Zeitstempel normalisiert, alles `root/root`). Wer die Datei
lädt, kann sie nachbauen und die Prüfsummen vergleichen.

### Und wieder eine Meldung, die etwas Falsches sagte

`_abruf_fertig` im Hauptfenster meldete »Alle Mails sind im Archiv«,
auch wenn der Betrefffilter Post ferngehalten hatte. Die Bilanz kannte
die Zahl (`Statistik.uebergangen`), das Fenster summierte nur `neu`.

**Derselbe Fehler wie beim doppelt geöffneten Anhang:** zwei Wege, einer
nachgezogen, der andere nicht.

### Der Betrefffilter im Praxistest – Empfehlung umgekehrt

An Stephans 68.000 Mails geprüft, was er künftig träfe: dreißig
Nachrichten, darunter **sieben Rechnungen**, Lastschriftankündigungen
und Auftragsbestätigungen. Kein einziger echter Spam. Sein Anbieter
markiert massenhaft falsch-positiv; verlässlich war allein der Ordner.

Der Filter bleibt, wie er ist – ab Werk aus, und wessen Anbieter
zuverlässig markiert, dem nützt er. Aber Anleitung und Handbuch raten
jetzt, **vorher nachzusehen**, mit genau dieser Liste als Beispiel.

**Die Lehre über die Funktion hinaus:** Gebaut wurde sie, weil die Zahl
263 überzeugend aussah – ohne zu prüfen, *was* darunter ist. Eine Zahl
ist kein Befund.

## Hier war Schluss (Stand 2026-09-09, Mittwoch)

**1.4.0 ist veröffentlicht**, samt `MailBurg.exe`. Und gleich danach kam
der lehrreichste Befund des Tages – aus einem Bildschirmfoto.

### Der Betrefffilter hätte Rechnungen verschluckt

Stephan hatte ihn auf allen fünfzehn Konten eingeschaltet. Der Blick auf
das, was er künftig träfe, ergab dies:

```
[SPAM] Rechnung 13007 / 13150 / 13405 / 13470 / 13479
[SPAM] Abbuchungs-Anzeige KdNr 600101
[SPAM] Lastschriftankündigung
[SPAM] RE: Bestellnr.: 30246, Rechnung Nr. 20423026
[SPAM] VS Sonnenschutz Auftragsbestätigung Nr. 369012
```

**Kein einziger echter Spam unter dreißig.** Sein Anbieter markiert
massenhaft falsch-positiv; die 261 gelöschten lagen im
`Junk-E-Mail`-Ordner, und *das* war das verlässliche Signal – nicht die
Marke im Betreff. Diese dreißig hatte ein Mensch aus dem Junk gefischt
und einsortiert.

**Die Lehre über die Funktion hinaus:** Ich hatte den Filter gebaut,
weil die Zahl 263 überzeugend aussah, ohne zu prüfen, *was* darunter
ist. Eine Zahl ist kein Befund. Der Rat, vor dem Einschalten
nachzusehen, steht jetzt in der Anleitung und im Handbuch – mit genau
dieser Liste als Beispiel.

### Und das Fenster log

`_abruf_fertig` meldete »Alle Mails sind im Archiv«, auch wenn der
Filter Post ferngehalten hatte. Auf der Kommandozeile stand die Zahl –
`Statistik.__str__` nennt sie –, aber das Hauptfenster baut seine
Meldung selbst und summierte nur `neu`.

**Derselbe Fehler wie beim Anhang, der sich zweimal öffnete:** Zwei
Wege, einer wurde nachgezogen, der andere nicht. Und diesmal stand am
Ende eine Zusage, die wörtlich unwahr war – in einem Archivprogramm die
teuerste Sorte Fehler, denn wer sie glaubt, räumt sein Postfach auf.

## Hier war Schluss (Stand 2026-09-07, Montag spätabends)

**Der Abend gehörte einer Meldung, die etwas Falsches behauptete.** Nach
Stephans Manjaro-Update mit über 300 Paketen sagte MailBurg für **alle
sieben** Postfächer: »liegt kein Passwort im Schlüsselbund«.

Sieben Passwörter verschwinden nicht gemeinsam. Was gleichzeitig
passiert, ist etwas anderes – und die Diagnose ging über zwei Stufen,
von denen die erste falsch war.

### Erste Stufe: das Auffangnetz

`accounts.passwort_holen` hatte:

```python
except Exception:  # noqa: BLE001 – ein gesperrter Schlüsselbund wirft
    return None
```

**Der Kommentar benannte den Fehler und lebte damit.** Dritte Instanz
derselben Klasse an einem Tag – nach `APP_ID` im Tresor und dem doppelt
geöffneten Anhang. Die Regel steht jetzt unten bei den Gepflogenheiten.

### Zweite Stufe: es war gar nicht gesperrt

`busctl --user status org.freedesktop.secrets` zeigte: Den Namen hält
**gnome-keyring**, während **ksecretd** und **kwalletd6** danebenlaufen.
Unter Linux beantwortet nur *ein* Dienst die Passwortanfragen; wer
zuerst da ist, gewinnt. Stephans Passwörter liegen im KDE-Tresor,
gefragt wurde der GNOME-Tresor.

**Von außen sieht das aus wie ein leerer Schlüsselbund** – und wer
darauf hereinfällt, trägt sieben Passwörter neu ein, in den falschen
Tresor, und steht beim nächsten Wechsel wieder da.

`accounts.schluesselbund_konkurrenz()` erkennt das jetzt und sagt es,
wenn ein Passwort fehlt. Geprüft wird allein über die laufenden
D-Bus-Namen – **nicht** durch einen Blick in fremde Tresore; zweimal hat
die Freigabe genau das zu Recht verhindert.

**Und seit dem 2026-09-08 merkt sich MailBurg, wo es abgelegt hat**
(`schluesselbund.json`, nur der Name des Dienstes). Damit wird aus der
Vermutung ein Befund: Dass zwei Schlüsselbünde laufen, heißt noch nicht,
dass der falsche antwortet – steht dagegen fest, wer das Passwort
entgegengenommen hat, ist die Sache klar.

**Der Vermerk liegt nicht im Konto**, obwohl das naheläge. Es gibt unter
Linux nur *einen* Dienst für alle Passwörter, und `passwort_setzen` hat
fünf Aufrufer: Läge es dort, müsste jeder von ihnen die Kontenliste
speichern, und der sechste vergäße es.

**Ohne festen Artikel vor den Namen.** »KDE-Brieftasche« ist weiblich,
»GNOME-Schlüsselbund« männlich; ein eingebautes »der« steht bei jedem
zweiten falsch. Erst der Praxislauf zeigte es – im Test stand nur, dass
beide Namen vorkommen.

**Ein Detail, das ein Test gefunden hat:** `busctl` schreibt in leere
Spalten einen Strich. Ein Strich ist eine Zeichenkette und damit wahr,
wenn man nicht hinsieht – ein nur startbarer Dienst galt so als
laufender.

### Was dabei sonst noch auffiel

**Die Ausschlussliste wird beim Anlegen ins Konto kopiert.** Stephans
Konten tragen die Liste von vor Wochen; die drei Namen, die heute
dazukamen, fehlen dort. Für `Junk-E-Mail` folgenlos, weil die neue
Normalisierung Bindestriche ignoriert – für einen Ordner namens
»Spamverdacht« nicht. **Eine kopierte Vorgabe veraltet still**, und was
daraus folgt, steht als Frage in der TODO.

**Bei Arch und Manjaro überlebt eine venv keinen Python-Sprung.**
3.13 → 3.14 hätte MailBurg unbenutzbar gemacht; hier ging es gut, weil
`install.sh` an diesem Tag ohnehin dreimal lief. Auch das steht in der
TODO.

## Hier war Schluss (Stand 2026-09-07, Montagabend)

**1.3.3 ist veröffentlicht**, samt `MailBurg.exe` (165 MB). Der dritte
Release an einem Tag, und alle drei kamen aus dem Betrieb: 1.3.1 aus
einer Rückmeldung zur Server-Variante, 1.3.2 aus zwei Bildschirmfotos,
1.3.3 aus einer Frage nach dem Einlesen.

**Das Firmenarchiv steht bei rund 68.000 Mails und läuft sauber** – der
MailStore-Export von Stephans Firmenpostfach ist durch. Das Vierfache
des bisherigen Alltagsbestands und die erste Zahl in dieser
Größenordnung überhaupt.

### Die Frage, die dabei aufkam

»Werden Mails aus dem Spam-Ordner oder mit [SPAM] im Betreff
rausgefiltert?« Antwort: **beim Abruf ja, beim Einlesen von der Platte
nein.** Die Ausschlussliste hing am *Konto* – IMAP und JMAP kannten sie,
`mailburg importieren` nie. Ein Export bringt aber die Ordnerstruktur
mit, aus der er stammt, samt Papierkorb und Spamverdacht.

Dieselbe Klasse wie so oft in diesen Tagen: **Etwas ist an einer Stelle
gelöst und an der anderen nicht** – und niemand hatte die Frage
gestellt, weil beide Wege bis dahin nie nebeneinander lagen.

**Als Hülle gebaut, nicht fünfmal einzeln.** `local.OhnePapierkorb`
umschließt jede lokale Quelle; `open_path()` hüllt sie ein, sofern nicht
`alles=True`. Damit bekommt es auch die sechste Quelle, die später
dazukommt. Zwei Tests mussten mitziehen, weil `open_path` jetzt eine
Hülle liefert – dafür gibt es `.roh`.

**Zwei Entscheidungen, die nicht ohne Grund aufgemacht werden sollten:**

*Was übergangen wurde, wird genannt* – im Dialog vor dem Start, auf der
Kommandozeile danach. Eine stille Auslassung wäre schlimmer als keine.

*Eine ausdrücklich gewählte Datei wird nicht gefiltert.* Wer im Dialog
»MBOX-Datei …« anklickt und dort »Junk« auswählt, hat entschieden.

**Und ein Fehler, der dabei auffiel und älter ist:** Der Vergleich lief
über `casefold()` allein. Outlook schreibt »Junk-E-Mail«, in der Liste
stand »Junk E-Mail« – der Bindestrich ging daran vorbei, und der Ordner
wurde **auch beim IMAP-Abruf** archiviert. `_vergleichsform()` wirft
jetzt alles weg, was nicht Buchstabe oder Ziffer ist.

**Nicht gebaut: ein Filter auf `[SPAM]` im Betreff.** Der Marker steht
auch auf falsch-positiven Mails, und was einmal nicht archiviert wurde,
fällt erst Jahre später auf. Ein Ordner ist eine Entscheidung des
Anwenders, ein Betreffmarker die Vermutung eines Filters.

## Hier war Schluss (Stand 2026-09-07, Montag) – 1.3.2 ist draußen

**Stephans Regel des Tages, und sie steht ab jetzt in der CI:**

> »Es sollten immer vor der Veröffentlichung einer Version alle Fenster
> auf Lesbarkeit, Text und Felder überprüft werden. Mit jedem dieser
> Fenster machen wir unsere Arbeit beim User kaputt.«

Anlass waren zwei Bildschirmfotos: das Pfadfeld im Einlesedialog 108 px
breit mit »erbird« statt `/home/…/.thunderbird`, und »Noch ke…« im
Rückspieldialog.

### Warum das Prüfwerkzeug geschwiegen hat

**Es maß Eingabefelder gar nicht** – nur Auswahlfelder und Fließtexte.
Vier Fenster waren betroffen, zwei davon hatte niemand gemeldet
(Zeitplan, Einstufungsregeln). Und es lief **nur bei der
Vorgabeschrift**: Die drei Befunde in der Suchmaske treten erst ab 16 pt
auf – also genau bei denen, die die Schrift vergrößert haben, weil sie
sonst schlecht lesen.

**Ein Prüfwerkzeug mit einer Lücke sagt »alles lesbar« und meint »alles,
wonach ich gesucht habe«.** Deshalb prüft `lesbarkeit.py` jetzt
QLineEdit mit, spielt 9/12/16/20/24 pt durch – und läuft in der CI
(3 Sekunden), statt darauf zu warten, dass jemand daran denkt.

### Drei Dinge über Qt, die dabei zu lernen waren

**Der Dialog ist vor seinen Kindern dran.** Qt schickt das Show-Ereignis
erst an das Fenster, dann an den Inhalt – die Größe steht fest, bevor
ein Feld auf seinen Inhalt gewachsen ist. Wer danach eine Mindestbreite
setzt, nimmt sie dem Nachbarn weg: Im Zeitplan verlor der Fließtext eine
Zeile und brach mitten im Satz ab. Ein `QTimer.singleShot(0, …)` landet
hinter allen Show-Ereignissen und sieht das fertige Fenster.

**Ein Rollbereich verschluckt die Breite seines Inhalts.** Nach außen
meldet er nur, dass er rollen kann. Für die Höhe ist das sein Zweck, für
die Breite ein Fehler – **waagerecht gerollt wird nie.** `_dialog_weiten`
unterscheidet das jetzt.

**Ein `QLineEdit` kennt seinen Inhalt nicht.** Seine Mindestgröße ist
eine Konstante; in einer Zeile mit einem Knopf schrumpft es auf 108 px,
egal was drinsteht. Die Breite kommt jetzt aus der Schrift (45 Zeichen
Deckel, sonst sprengt ein langer Pfad das Fenster).

### Und der Anhang, der sich zweimal öffnete

Derselbe Befund wie beim Wappen und beim Archivpasswort, nur andersherum:
**Nicht etwas Neues wurde nicht abgeholt, sondern das Alte blieb
stehen.** Am 03.09. wanderte das Öffnen aus `ui/vorschau.py` nach
`core/rueckgabe.py` – und der alte `QDesktopServices.openUrl`-Aufruf
blieb daneben liegen, wurde bei der Gelegenheit sogar noch um eine
Fehlerbehandlung erweitert.

**Kein Test lief je durch diese Methode.** Geprüft wurde
`anhang_oeffnen` unmittelbar, und dort war alles in Ordnung. Der neue
Test zählt deshalb *beide* Wege zusammen und verlangt genau eins.

Nebenbei: Der `.eml`-Ordner-Import gibt es seit jeher und stand
nirgends – weder im README noch in `docs/oberflaeche.md`, wo der ganze
Dialog *Lokale Mailordner einlesen …* fehlte.

### Altbestand in ein laufendes Konto

Stephan exportiert ein Postfach aus MailStore, das im Archiv
weiterläuft, und fragte, wie die `.eml`-Dateien sauber zugeordnet
werden. Die Antwort ist `--konto` mit demselben Namen – **die Frage
dahinter war, ob das den laufenden Abruf zerschießt.**

Tut es nicht, und das steht jetzt in `tests/test_abruf.py` statt in
einer Zusage: `max_uid()` zählt nur echte Nachrichtennummern,
eingelesene Dateien haben keine. Mitgeprüft: Der Export-Ordner steht
neben `INBOX`, Überschneidungen liegen einmal auf der Platte, der zweite
Fundort steht trotzdem im Journal, zweimal einlesen legt nichts doppelt
an, die Hash-Kette bleibt heil.

**Die Lücke war die Eingabe, nicht der Kern.** Der Kontoname war ein
freies Textfeld – ein »Firma « mit Leerzeichen ergibt einen zweiten
Zweig, der im Baum genauso aussieht wie der erste. Jetzt stehen die
vorhandenen Postfächer zur Auswahl (aus `index.accounts()` **und** der
Kontenliste, denn ein eingerichtetes Postfach kann noch nie abgerufen
worden sein), und ein Name, der einem vorhandenen bis auf Groß- und
Kleinschreibung gleicht, wird gemeldet.

## Hier war Schluss (Stand 2026-09-07, Montag früh)

**1.3.1 ist veröffentlicht**, samt `MailBurg.exe` (165 MB) am Release.
Danach alle fünfzehn Dateien in `docs/` durchgesehen – die Frage war,
wo sonst noch eine Umgebung vorausgesetzt wird, die auf einem Server
fehlt. Zwölf waren in Ordnung, drei nicht:

**»Microsoft-Konten gehen derzeit nicht«** stand seit der 0.10 in
`postfaecher-einrichten.md`. Seit der 1.0 stimmt das nicht mehr – sie
gehen über OAuth2, und drei Absätze weiter unten stand das sogar, als
»seit dem 2026-08-29 vorbereitet«. **Der Anwender liest die Überschrift
und hört auf zu lesen.**

**Ein Wächtertest hielt genau diesen falschen Satz fest:**
`assertIn("gehen derzeit nicht", doku)`. Daraus folgt eine Regel, die
noch nirgends stand: **Ein Wächtertest, der auf einen Wortlaut zeigt,
hält den Wortlaut fest, nicht seinen Sinn** – und wird damit zum
Bremsklotz gegen die Korrektur. Er prüft jetzt, dass der Abschnitt auf
`oauth2.md` verweist und App-Kennwörter ausschließt.

**Und wieder: etwas ist da und wird nirgends abgeholt.** Der Dienst
reicht seit dem 31.08. ein Archivpasswort durch (`dienst.py:67`,
`lesen.py:42`), `/zustand` warnt sogar ausdrücklich, wenn es fehlt – in
`server-einrichten.md` kam verschlüsselt betriebenes Archiv nicht vor.
Jetzt steht dort »Wenn das Archiv verschlüsselt ist«, mit
`mailburg passwort hinterlegen` und `MAILBURG_ARCHIVPASSWORTDATEI`.
`docs/server.md` sagte außerdem noch »vier der fünf Brocken sind
gebaut« – es sind fünf.

Nebenbei: Die Vergleichslinks im CHANGELOG hörten bei 0.12.0 auf, alle
Fassungen ab 1.0.0 waren tote Klammern. Und die Datumsangaben zum
Tresor-Fix heißen jetzt »mindestens Fassung 1.3.1« – **ein Anwender
kennt seine Fassungsnummer, nicht unser Commit-Datum.**

### Zwei Werkzeugpunkte hinterher erledigt

**Die CI sucht jetzt undefinierte Namen.** Der Schritt daneben heißt
»Syntax prüfen« und läuft `compileall` – und findet genau diese Klasse
nicht: Ein Aufruf von etwas, das es nicht gibt, ist syntaktisch
tadellos. Gefiltert auf `undefined name`, weil unbenutzte Importe
Kosmetik sind: **Eine CI, die rot ist, ohne dass etwas kaputt ist,
gewöhnt man sich an.** Beide Richtungen sind nachgestellt.

**`werkzeuge/lesbarkeit.py` zeigt keine echten Postfächer mehr.** Die
Ursache war ein halber Patch: `data_dir()` umgelenkt, `config_dir()`
nicht – und dort liegt die Kontenliste. Beim Bauen fiel ein zweites
Risiko auf: Ein `Kontenliste()` ohne Pfad nähme `config_dir()`; fiele
der Patch weg, überschriebe das Messwerkzeug die echten Postfächer. Das
Ziel wird jetzt übergeben. **Ein Messwerkzeug darf messen, nicht
ändern.**

Der Beleg dafür war nicht der Testlauf, sondern eine Gegenprobe im
Scratchpad: `_befunde` durch einen Spion ersetzt, der jeden Eintrag
jedes Auswahlfelds mitschreibt – 52 Einträge, drei Postfächer, alle auf
`.example`.

## Hier war Schluss (Stand 2026-09-06, Sonntag)

**Das vierte Nutzer-Feedback, und diesmal zur Server-Variante.**
Derselbe Anwender wie beim JMAP- und Restore-Wunsch – **der erste
Mensch außer Stephan, der sich den Dienst überhaupt ansieht.** Sein
Einwand war eine Frage, keine Fehlermeldung, und trotzdem der beste
Befund seit Tagen:

> »Du schreibst *ohne Oberfläche, das sind hundertfünfzig Megabyte Qt
> für ein Fenster, das auf einem Server niemand öffnet*. Dann soll man
> aber die WebUI via Port 8383 auf localhost öffnen. Aber localhost kann
> ich ja gar nicht aufrufen, weil ich an einem headless Server sitze.«

Beide Sätze stehen in derselben Anleitung, keine drei Bildschirmseiten
auseinander. **Die Anleitung war auf Debian durchgespielt worden – von
jemandem, der dabei einen Bildschirm hatte.**

### Der eigentliche Fund liegt tiefer

Der Widerspruch war in zwanzig Minuten behoben (SSH-Tunnel in Abschnitt
4, `curl …/zustand.json` daneben, `ssh -L` in der Startmeldung). Beim
Nachsehen, wo dieselbe Voraussetzung noch klemmt, kam OAuth2 dran: Die
Anmeldung braucht einen Browser auf demselben Rechner. Der einzige Weg
auf einen Server führt über den Tresor.

**Und dort lagen zwei Fehler übereinander:**

`mailburg tresor uebernehmen` nahm nur Passwörter mit, keine Token –
also genau das nicht, was sich auf einem Server nicht nachholen lässt.
Beim Schreiben des ersten Tests dafür fielen zwei weitere auf, beide
seit dem 31.08. drin: **`APP_ID` war in `__main__.py` nirgends
importiert** – ein blankes `except Exception` verschluckte den NameError
bei jedem Konto, der Befehl meldete »0 Passwörter übernommen«, als wäre
der Schlüsselbund leer. Und **`paths` fehlte ebenfalls**, weshalb die
Schlussmeldung danach im Traceback endete.

**Der zweite beweist, dass den Befehl nie jemand ausgeführt hat** – er
kracht laut. Der erste ist trotzdem der lehrreichere, und die Lehre ist
neu in dieser Sammlung: Ein Auffangnetz, das auch Programmierfehler
fängt, macht aus einem Absturz eine falsche Auskunft. »0 übernommen«
sieht aus wie ein Ergebnis; ein Traceback sieht aus wie ein Fehler. Das
`except` ist jetzt auf `keyring.errors.KeyringError` eingeengt.

**`pyflakes mailburg/` hätte das in einer Sekunde gesagt.** Es läuft
nirgends – steht als offener Punkt in der TODO. Nachgesehen: Der
APP_ID-Fehler war der einzige seiner Art, der Rest sind unbenutzte
Importe.

### Was daraus für die Zukunft folgt

**Wer eine Anleitung schreibt, hat die Umgebung im Kopf, in der er sie
geschrieben hat.** Zwei Fälle sind gefunden (Weboberfläche, OAuth2), der
dritte steht als Aufgabe in der TODO. Es ist dieselbe Klasse wie der
fish-Fehler vom 03.09.: eine Voraussetzung, die dort selbstverständlich
ist, wo geprüft wurde – und anderswo nicht gilt.

Nebenbei fiel ein überholter Text auf: Der Hinweis beim Lauschen im Netz
sagte »solange es keine Anmeldung gibt«. Die gibt es seit dem 31.08. Der
Grund, der geblieben ist, wiegt schwerer – HTTP ohne TLS – und steht
jetzt da. Ein Test hält Startmeldung und `/zustand` zusammen, damit die
beiden nicht wieder auseinanderlaufen.

1664 Tests grün, **als 1.3.1 getaggt.** Eine Fassung aus einer einzigen
Rückmeldung – wie die 1.2.0, und aus demselben Grund: Ein Anwender
benutzt das Programm anders, als der es gebaut hat.

**Warum eine eigene Fassung und nicht »kommt mit der nächsten mit«:**
Der Tresor-Fehler trifft jeden, der die Server-Variante aufsetzt, und
sieht dabei nicht nach einem Fehler aus, sondern nach einem leeren
Schlüsselbund. Wer danach sucht, sucht am falschen Ende.

### Beim Abschluss noch: das Messwerkzeug hat gelogen

`werkzeuge/lesbarkeit.py` meldete ein zu schmales Auswahlfeld im
Rückspieldialog. **Nachgemessen war nichts dran:** Das Feld ist beim
Öffnen versteckt und trägt die Breite, die das Layout ihm zugeteilt
hat, während sein Platz vom Pfadfeld belegt war. Beim Einblenden wächst
es auf 691 px und das Fenster von 324 auf 834.

Mein erster Anlauf war ein Fix in `ui/farben.py` samt Test – **beide
habe ich zurückgenommen.** Die Gegenprobe im Scratchpad zeigte, dass Qt
den Dialog von selbst weitet: Der Test wäre auch ohne den Fix grün
gewesen. Ein Test, der nicht rot werden kann, ist keiner, und eine
Änderung ohne belegten Grund ist Ballast.

**Der Fehler lag im Werkzeug**, und er ist die schlimmere Sorte: Ein
Prüfwerkzeug, das etwas meldet, was im Betrieb nicht auftritt, entwertet
seine übrigen Befunde. In CLAUDE.md steht seit dem 31.08. der Satz »was
das Werkzeug findet, ist echt« – der galt nicht mehr. Versteckte Felder
werden jetzt übersprungen und **am Ende des Berichts genannt**: Was ein
Prüfwerkzeug auslässt, muss es sagen, sonst liest sich »nichts
abgeschnitten« wie »alles geprüft«.

Nebenbei aufgefallen und in der TODO: **Das Werkzeug liest die echten
Konten des Rechners.** In der Ausgabe stand eine echte Firmenadresse
samt Mailserver – also genau das, was man in einen Fehlerbericht
kopiert.

## Hier war Schluss (Stand 2026-09-04, Freitagabend)

**1.3.0 ist veröffentlicht**, samt `MailBurg.exe`. Zwei Punkte aus der
TODO abgearbeitet, 1655 Tests grün, `werkzeuge/lesbarkeit.py` ohne
Befund.

Die Fassung bringt vor allem eines: **den Restore.** Damit ist der
Wunsch des dritten Rückmelders vollständig erfüllt – Sicherung und
Rückgabe haben nichts mehr miteinander zu tun.

### Das rote Wappen ist endlich in der Weboberfläche

`server_logo.py` erzeugte es seit dem 31.08., `assets/server/` enthielt
es in allen Größen – **benutzt wurde es an keiner einzigen Stelle.**
Wieder derselbe Befund wie am 03.09.: etwas, das vollständig da ist und
nirgends abgeholt wird.

Drei Dinge, die dabei nicht offensichtlich sind:

**Die Bildersuche liegt jetzt in `mailburg/bilder.py`**, nicht mehr in
`ui/bilder.py`. Der Dienst darf nicht von PySide6 abhängen, das auf
einem Server gar nicht installiert ist. Was zwei Teile brauchen, gehört
keinem von beiden.

**Je Bild eine eigene Route, kein `/{name}`.** Ein Platzhalter dort
verschluckte alles Einteilige – auch `/anmelden`, denn die Bildrouten
stehen vor denen der Weboberfläche. Ein Test hält das fest.

**Die Namen kommen aus `dienst.WAPPEN`, nicht aus der URL.** Ein
Dateiname aus einer Anfrage ist die klassische Stelle für ein `..`.

Nebenbei: Die `.ico` wiegt 370 KB (alle Größen bis 256 Pixel). Verlinkt
sind deshalb die PNG; die `.ico` liegt allein unter `/favicon.ico`.

### Zurückspielen per IMAP – der zweite Teil des Restore-Wunsches

`core/zurueckspielen.py` hat jetzt ein viertes Ziel: `_Postfach`. Damit
ist der Wunsch vom 03.09. vollständig erfüllt – Sicherung und Rückgabe
haben nichts mehr miteinander zu tun.

**Der ganze Aufwand steckt in einer einzigen Eigenschaft des
Protokolls:** `APPEND` legt jedes Mal eine neue Kopie an und vergibt
eine neue UID. Der Server hilft beim Wiedererkennen **nicht**. Deshalb
holt MailBurg vor dem Schreiben alle `Message-ID` des Zielordners – in
*einer* Anfrage je Ordner, nicht in einer je Mail. Bei zehntausend
Nachrichten ist das der Unterschied zwischen einem Durchlauf und
zehntausend Umläufen.

**Die Gegenprobe war nötig.** Alle 52 Tests liefen auf Anhieb grün, und
das ist verdächtig. Setzt man `_vorhandene()` außer Kraft, schlagen
genau die beiden Tests fehl, die das Verdoppeln verhindern sollen – die
Tests prüfen also wirklich etwas. `tests/fake_imap.py` kann dafür seit
heute `CREATE` und `APPEND` und verhält sich dabei wie ein echter
Server.

**Drei Kleinigkeiten, die man leicht rät statt nachzusehen:** Das
Trennzeichen der Ordner kommt aus `LIST` (`/` bei den meisten, `.` bei
Courier und Dovecot); Umlaute gehen durch `utf7_kodieren()`, das
Gegenstück zum Lesen, das es bis heute nicht gab; und `\Deleted` bleibt
beim Übertragen der Marken absichtlich draußen.

**`Hit` trägt jetzt `message_id`.** Ohne sie müsste für die
Duplikatprüfung jede Mail von der Platte gelesen werden, bevor
feststeht, ob sie überhaupt gebraucht wird.

### Und wie man an neue Fassungen kommt, steht jetzt auch da

Stephans Frage nach dem Release: Wie kommt man unter Linux an ein
Update? Die Antwort war `git pull` und `./install.sh` – und **nirgends
aufgeschrieben.** Jetzt in
[docs/erste-schritte.md](docs/erste-schritte.md) als Abschnitt 8, mit
dem Satz, der die eigentliche Sorge beantwortet: Archiv, Kontenliste,
Suchindex und Schlüsselbund bleiben unangetastet.

**Solange es keine Pakete gibt, bleibt das die Hürde vor jeder neuen
Fassung** – fünf bis fünfzehn Minuten, weil die Oberfläche jedes Mal neu
geholt wird. Für Stephan in Ordnung, für einen Anwender nicht. Steht bei
den Paketen in der TODO.

### Was als Nächstes ansteht

Die TODO ist an den zwei Stellen abgehakt, und der veraltete Abschnitt
»Für die 1.2« heißt jetzt »Für eine der nächsten Fassungen« – so
veraltet er nicht wieder.

Oben stehen: das Testpostfach mit 500.000 Mails (Stephans
Entscheidung), die Rückfrage zum PDF-Betrachter, Gmail/OAuth2 – und die
Fenstergrößen am echten Bildschirm, die ohne Stephan nicht zu prüfen
sind.

**Der Vorbehalt, der mit der 1.3.0 dazugekommen ist:** Der Weg ins
Postfach ist gegen `tests/fake_imap.py` geprüft, nicht gegen einen
echten Server. Derselbe Satz wie bei OAuth2 und bei JMAP – hier wiegt er
schwerer, denn zum ersten Mal schreibt MailBurg *viele* Nachrichten in
ein fremdes Postfach. Er steht im Release-Text und gehört stehen
gelassen, bis es jemand ausprobiert hat.

## Hier war Schluss (Stand 2026-09-03, nachts)

**Der Weg aus dem Archiv hinaus, erste Hälfte: auf die Platte.**
`core/zurueckspielen.py`, `ui/zurueckspielen.py`, `mailburg
zurueckspielen`, [docs/zurueckspielen.md](docs/zurueckspielen.md). 1615
Tests grün, `werkzeuge/lesbarkeit.py` ohne Befund. **Noch nicht
veröffentlicht** – die 1.2.1 ist die letzte Fassung draußen.

### Warum die Platte zuerst kam, und nicht IMAP

Der Rückmelder wünschte sich »ein Restore wie in MailStore Home«.
Stephans Frage dazu war berechtigt: Passt das überhaupt zum Konzept?
**Es ist das Konzept** – `core/rueckgabe.py` sagt seit dem 26.08.: »Ein
Archiv, aus dem nichts wieder herauskommt, ist ein Grab.«

Der Unterschied ist die Menge, und dort steckt ein technischer Haken,
der die Reihenfolge bestimmt hat: **`APPEND` legt jedes Mal eine neue
Kopie an.** Wer zweimal in dasselbe Postfach restauriert, hat alles
doppelt, und die neuen UIDs identifizieren nichts. Auf der Platte
schreibt MailBurg die Zieldateien selbst und kann deshalb vorher
nachsehen – der Dateiname enthält den Hash der Nachricht.

**Das ist die Eigenschaft, um die es ging**, und dafür gibt es Tests in
jedem Format: derselbe Lauf zweimal schreibt nichts doppelt, ein
abgebrochener setzt fort, ein zweiter holt Neues nach.

### Drei Entscheidungen, die nicht ohne Grund aufgemacht werden sollten

**MBOX ist als einziges Format nicht bytegenau**, und das steht überall
dabei – im Modulkopf, in der Anleitung, im Dialog, in der Meldung der
Kommandozeile. Eine Zeile, die mit »From « beginnt, muss ein »>«
bekommen, sonst gälte sie als Anfang der nächsten Nachricht. Für ein
Archiv, das Bytegenauigkeit verspricht, ist das eine Aussage, die man
nicht verschweigt.

**Bei MBOX liegt eine Beiakte neben der Datei** (`.mailburg-bestand`).
Im Format ist kein Platz für eine Kennung, und eine hineinzuschreiben
hieße, die Mails zu verändern. Wer die Beiakte löscht, bekommt beim
nächsten Lauf Duplikate – das steht in der Anleitung.

**Eine Mail, die an mehreren Stellen lag, wird einmal geschrieben.** Bei
Gmail und Proton ist Mehrfachablage der Normalfall: Jedes Etikett ist
ein weiterer Fundort. Wer alle schreibt, hat dieselbe Rundmail fünfmal.
Genommen wird der erste Fundort, die Zahl steht im Bericht.

### Neu in `Index`: `fundorte(digest, sicht=…)`

Und **prompt vom Wächtertest gemeldet**, weil sie in
`tests/test_sicht.py` noch nicht eingetragen war. Genau dafür ist er da:
Die Ordnerliste einer sichtbaren Mail verriete sonst, in welchen fremden
Postfächern sie sonst noch liegt.

### So geht es weiter

Der zweite Teil ist **Zurückspielen per IMAP**, und der Kern ist dafür
vorbereitet: Auswahl, Fortschritt, Abbruch, Bericht und Journaleintrag
hängen nicht am Zielformat. **Was fehlt, ist eine Klasse neben
`_Maildir`, `_Mbox` und `_Eml`**, die in ein Postfach schreibt und
vorher einmal nachsieht, was dort liegt (`UID SEARCH HEADER Message-ID`
je Ordner). Die vollständige Liste – Ordner anlegen, Trennzeichen aus
`LIST`, Datum im `APPEND`, Mails ohne `Message-ID` – steht in der
[TODO.md](TODO.md) unter »Zurückspielen per IMAP«.

## Nach der 1.2.0: das dritte Feedback (2026-09-03, spätabends)

**JMAP ist gelaufen – gegen einen echten Server.** Der Anwender, der es
angestoßen hatte, hat ein **Stalwart** aufgesetzt, 5.000 Testmails
hochgeladen und abgerufen: 200 Mails in unter fünf Sekunden. Damit fällt
der Satz »noch nie gegen einen echten Anbieter gelaufen«, der seit der
1.1.0 an sechs Stellen stand (README beide Sprachen, `sources/jmap.py`,
`docs/jmap.md`, `ui/hilfe.py`, `tests/test_jmap.py`, TODO beide
Sprachen).

**Er fällt nicht ganz, und das ist wichtig:** Fastmail bleibt offen.
Dort meldet man sich mit einer Zugriffsmarke an statt mit Benutzername
und Passwort, und die Ordnerrollen kommen von einem fremden Anbieter –
zwei Stellen, an denen Stalwart nichts beweist.

**Der Fehler des Abends steckte in `install.sh`.** »Ich kann es nach der
Installation nicht via Konsole starten, aber das liegt vermutlich an
fish.« Es lag an fish, und der Fehler war unserer, doppelt:

1. Das Skript prüfte **seinen eigenen** Suchpfad, also den von bash.
   Viele Distributionen tragen `~/.local/bin` in `/etc/profile` ein, das
   fish nicht liest – bash findet den Ordner, das Skript schweigt, und
   in der Shell des Anwenders fehlt er trotzdem.
2. Der Hinweis nannte `~/.bashrc`, eine Datei, die weder fish noch zsh
   anfassen. **Ein Hinweis auf die falsche Datei ist schlimmer als
   keiner** – wer die Zeile dort einträgt, sucht danach überall, nur
   nicht mehr im Suchpfad.

Dieselbe Klasse wie die drei Befunde vom Nachmittag: **Eine Prüfung, die
nicht das misst, was sie zu messen vorgibt.** Der Test dazu führt den
Block wirklich aus (`tests/test_install.py`), statt seinen Text zu
lesen – ob eine Fallunterscheidung stimmt, sieht man ihr nicht an.

**Offen und Stephans Entscheidung:** Der Rückmelder bietet ein
Testpostfach mit bis zu 500.000 Mails an. Das beantwortet die
Suchgeschwindigkeit bei einer halben Million, ohne auf MailStore und die
Windows-VM zu warten. Und er wünscht sich **Restore als eigenen
Vorgang** – Massenrückgabe in ein frei gewähltes Ziel, unabhängig von
der Herkunft. Beides steht ausführlich in der TODO.

## Hier war Schluss (Stand 2026-09-03, Donnerstag abends)

**1.2.0 ist getaggt.** Sie besteht fast vollständig aus einer einzigen
Rückmeldung – Fedora Silverblue, MailBurg in einer Toolbox, Umsteiger
von Thunderbird auf Evolution.

### Die Lehre dieses Tages

**Zwei Anwender an zwei Tagen haben mehr gefunden als alles Geplante.**
Und dreimal war der Befund derselbe: Ein Kommentar im Code versprach
etwas, das der Code nicht tat.

- `core/index.py` erklärt seit jeher, dass WAL dafür da ist, »während im
  Hintergrund archiviert wird« zu lesen. Abgeholt hat es niemand – der
  Postfachbaum blieb den ganzen Abruf über leer.
- `paths.geoeffnet_dir()` begründet sorgfältig, warum eine Mail nicht in
  `/tmp` gehört. Der PDF-Anhang derselben Mail ging trotzdem dorthin.
- `erkennung.py` nannte den Schlüssel für den erkannten PDF-Text; der
  Neuaufbau holte ihn nie.

**Wer einen Kommentar schreibt, der eine Zusage macht, schuldet einen
Test dazu.** Sonst ist er eine Behauptung, die mit den Jahren falsch
wird, ohne dass es auffällt.

### Was in der 1.2.0 steckt

**Der Postfachbaum wächst während des Abrufs mit** (`MITWACHSEN`,
3 Sekunden, `_baum_fuellen(auswahl_halten=True)`). Vorher stand
minutenlang »0 Mails im Archiv · noch nicht abgerufen« neben »2800
geholt« – zwei Anzeigen im selben Fenster, die einander widersprachen.

**Anhänge liegen nicht mehr in `/tmp`** (`rueckgabe.anhang_oeffnen`),
sondern im Cache-Ordner mit `0600`, und werden aufgeräumt. Beim
Aufräumen erkennt MailBurg seine eigenen Dateien an den acht
Zufallsziffern im Namen – ein bestehender Test hielt dagegen, als ich
einfach alles löschen wollte.

**Lokale Mailordner einlesen gibt es jetzt im Fenster**
(`ui/einlesen.py`). Die Quellen konnte MailBurg von Anfang an, nur über
die Kommandozeile. **Der Wunsch nach etwas Vorhandenem ist ein Befund
über die Oberfläche, nicht über den Funktionsumfang.**

**Strg+F in der geöffneten Nachricht** (`ui/suchleiste.py`). Beim Bauen
stand dort zuerst `[QKeySequence.Find, QKeySequence("Strg+F")]` –
dieselbe Folge zweimal, also mehrdeutig, also wirkungslos: **genau der
Fehler vom 31.08. bei Strg++**, vier Tage später wiederholt. Und »Strg«
kennt Qt nicht, es heißt »Ctrl«; eine so geschriebene Folge ist leer und
tut nichts, ohne dass Qt meckert. Dafür gibt es jetzt einen
Wächtertest, der die Aktionen des **echten** Fensters durchgeht.

**Evolution** – lokale Ordner (Maildir++, Wurzel ohne `cur/`) und Konten
(`.source`-Dateien, GKeyFile). Zwei Fallstricke: `configparser` macht
Schlüssel klein, Evolution schreibt sie groß (`optionxform = str`); und
im selben Verzeichnis liegen Adressbücher und Kalender.

**Und ein Fehler, der seit der ersten Fassung drinsteckte:** Beim
Einlesen eines Maildirs ging der Lesezustand verloren. Maildir kodiert
ihn hinter `:2,`, Pythons `mailbox.Maildir` schneidet das bei `keys()`
ab – zerlegt wurde trotzdem der Schlüssel, was **immer** leer ergab.
Jede eingelesene Mail landete als ungelesen im Archiv. Gefunden nur,
weil ich für Evolution einen Test schrieb, der den Zustand mitprüft.

### Zwei Stellen, die jetzt allein entscheiden

`sources.quelle_fuer()` (IMAP oder JMAP) und `uebernahme.alle_quellen()`
(Thunderbird oder Evolution). Beide aus demselben Grund: Vorher nannte
jeder Aufrufer das eine Programm beim Namen, und das nächste hätte man
drei- oder fünfmal ergänzen und beim letzten vergessen.

## Hier war Schluss (Stand 2026-09-03, Donnerstag)

**1.1.0 ist getaggt und veröffentlicht.** Sie bringt JMAP, die Struktur
in der Oberfläche und die RFC-3161-Zeitstempel. 1507 Tests grün, ohne
Zusatzpakete 1486 mit 486 übersprungenen.

### JMAP, und warum es für ein Archiv lohnt

`sources/jmap.py`, Anleitung in [docs/jmap.md](docs/jmap.md). Der Gewinn
ist `Email/changes`: **IMAP kann nicht sagen, was sich geändert hat.**
MailBurg baut die Frage über die höchste bekannte Nachrichtennummer je
Ordner nach – eine Näherung, bei der nachträglich einsortierte Mails
durchrutschen. JMAP kennt einen Zustand und beantwortet die Frage in
einer Anfrage.

Drei Festlegungen, die nicht ohne Kenntnis des Grundes aufgemacht
werden sollten:

**Die Rohnachricht kommt über `downloadUrl`, nicht aus dem JSON.** Die
zerlegte Fassung wäre bequemer und für ein Archiv wertlos – die
DKIM-Signatur wäre dahin.

**Ordner werden über ihre Rolle beurteilt, nicht über den Namen.** Ein
Ordner heißt je nach Sprache »Papierkorb«, »Trash« oder »Corbeille«,
seine Rolle heißt überall `trash`. Der Gmail-Fall (`all` enthält alles
doppelt) fällt damit von selbst mit ab.

**Es gibt genau eine Stelle, die entscheidet, wie abgerufen wird:**
`sources.quelle_fuer()`. Vorher erzeugten fünf Stellen eine
IMAP-Verbindung von Hand. Die sechste, die später dazukäme, wüsste von
JMAP nichts – und das merkte der Anwender als das Merkwürdigste, was
ein Programm tun kann: Es funktioniert an vier Stellen und an der
fünften nicht.

**Noch nie gegen einen echten Anbieter gelaufen.** Geprüft ist alles
gegen `tests/fake_jmap.py`, also gegen meine eigenen Annahmen –
derselbe Satz wie bei OAuth2, und er stimmt dort wie hier. Fastmail
bietet ein kostenloses Probekonto; das wäre der Weg.

**Ein Fehler, der dabei auffiel und älter ist als JMAP:** Der
Schlüsselbund-Eintrag heißt `benutzer@server`. Wer sich mit einer
Zugriffsmarke anmeldet, hat keinen Benutzer, und alle Fastmail-Konten
zeigen auf dieselbe Adresse – zwei Konten hätten sich stillschweigend
überschrieben. Jetzt tritt der Kontoname an die Stelle.

### Was das erste Nutzer-Feedback gebracht hat

Vier Punkte aus dem Linux-Guides-Forum, **drei davon echte Fehler.**
Das ist dieselbe Lehre wie am 31.08. mit Stephans Meldungen: Diese
Fehlerklasse findet kein Test, den ich mir ausdenke.

Der vierte war Geschmack und der wichtigste: »Für meinen Geschmack
fehlen da ein paar Rahmen oder farbliche Abhebungen.« Jetzt heben sich
Suchbereich, Postfachbaum, Nachrichtenkopf und Statuszeile ab, und die
Griffe der Teiler sind sichtbar – **vorher wusste niemand, dass sich
die Bereiche verschieben lassen.**

**Alle Farben kommen aus der Systempalette**, ein Wächtertest prüft das
Stylesheet Wert für Wert. Feste Farbwerte säßen im dunklen Thema oder
bei einem Hochkontrast-Thema falsch.

Dabei fiel auf, dass **die Bilder in den Anleitungen ein anderes
MailBurg zeigten als das Programm** – `werkzeuge/screenshots.py` setzte
das Stylesheet gar nicht.

### Zwei Dinge, die Anwender ins Terminal geschickt hätten

**Der Neuaufbau des Index verlor den erkannten PDF-Text.** Der Kommentar
in `erkennung.py` sagte seit jeher, welcher Schlüssel dafür da ist;
abgeholt hat ihn niemand. Nach der 1.0 baute jeder seinen Index neu –
und fand seine Scans nicht mehr, ohne Meldung.

**Eine verwaiste Sperrdatei sperrte dauerhaft aus.** Stephan hat sie an
seinem Geschäftsarchiv getroffen: Vorgang 9814 gab es längst nicht
mehr. MailBurg räumt sie jetzt selbst weg, wenn Rechner und Vorgang das
zulassen – und **wo es nicht sicher ist, fragt es**, statt den Anwender
mit einem Pfad ins Terminal zu schicken. Vier Lagen, nur die letzte
braucht eine Entscheidung.

### Und der Begriff »Server Edition« ist aus der Anwender-Doku raus

Stephans Urteil: Das schreckt ab. Die Anleitungen heißen jetzt »Das
Archiv im Browser«. Im Code bleibt er (Modulname, Windows-Dienst), in
CHANGELOG und TODO auch – das sind Protokolle.

**Dabei fiel auf, dass der Dienst im README gar nicht vorkam.** Gebaut
seit dem 31.08., aber wer nur die Übersicht las, erfuhr nichts davon.
Und das rote Wappen unter `assets/server/` wird **an keiner einzigen
Stelle im Programm benutzt** – seit heute steht es wenigstens über den
beiden Anleitungen. Der Rest steht in der TODO.

## Hier war Schluss (Stand 2026-08-31, Montag abends)

**1.0.0 ist getaggt, 1.0.1 vorbereitet.** Der Tag `v1.0.1` steht auf
GitHub, veröffentlicht ist er noch nicht – das löst auch den Bau der
`MailBurg.exe` aus. Notizen dafür liegen im Sitzungsordner.

### Der Tag in einem Satz

Vormittags Verschlüsselung und Gesprächsverlauf, nachmittags die 1.0,
abends sechs Runden Oberfläche – und die haben mehr gebracht als alles
Geplante zusammen.

### Was Stephans Meldungen zutage gefördert haben

Er hat die 1.0 an seinem echten Archiv gestartet, und **jede einzelne
Meldung war ein echter Fehler.** Das ist die Lehre des Tages: Diese
Fehlerklasse findet kein Test, den ich mir ausdenke, sondern nur
jemand, der das Programm benutzt.

**Das Fenster ging beim Neuaufbau einfach zu.** Während des Aufbaus ist
`archiv` absichtlich `None`; `ui/app.py` las das als »lässt sich nicht
öffnen« und beendete das Programm. Dazu startete der Arbeitsfaden vor
der Ereignisschleife – derselbe Fehler wie am 28.08. beim ersten Abruf,
und die Begründung stand seitdem zwei Zeilen weiter in derselben Datei.

**Strg++ vergrößerte nichts.** `QKeySequence.ZoomIn` *ist* unter Linux
Strg++, und daneben stand dasselbe noch einmal von Hand. Qt hält zwei
gleiche Kürzel für mehrdeutig und löst dann keines aus. Das Menü zeigte
es brav an – deshalb sucht man dort zuletzt.

**Die Schriftgröße wirkte nur auf das Hauptfenster.** Menüs, Dialoge
und das Lesefenster sind in Qt eigene Fenster, keine Kinder. Und Qt
führt neben der Anwendungsschrift eine je Widgetklasse: Breeze setzt
Menüs auf 14 pt, die Anwendung auf 9 – wer beide gleichsetzt, macht die
Menüs beim Vergrößern erst einmal *kleiner*.

**Und viermal Text, der nicht hineinpasste.** Auswahlfelder so breit
wie das Layout statt wie ihr Inhalt; aufgeklappte Listen, die bei
120 px blieben; Dialoggrößen als geratene Zahlen; umbrechende Texte,
die zusammengedrückt wurden, weil Qt nur auf ausdrückliche Ansage nach
der nötigen Höhe fragt (`setHeightForWidth`).

### Zwei Regeln, die daraus folgen

**In der Standardgröße wird nicht gerollt.** Stephans Regel. Der
Rollbereich ist die Rückfalllinie für kleine Bildschirme, nicht der
Normalzustand. Mein erster Anlauf hat das verletzt und es dadurch
*schlimmer* gemacht: Der Dialog ging winzig auf, man sah drei Zeilen.

**Geratene Maße sitzen falsch, sobald jemand die Schrift ändert.** Und
die lässt sich in MailBurg einstellen. Jede feste Pixelzahl in einer
Oberfläche, deren Schrift sich einstellen lässt, ist ein Fehler, der auf
sein Auftreten wartet – im Hauptfenster genauso wie im Dialog. Am
2026-09-12 hing an einer solchen Zahl (`setMinimumWidth(230)`) die
Überschrift des Postfachbaums: ab 20 pt »Postfäch…«.

**Und wer aus der Schrift rechnet, muss beim Schriftwechsel neu
rechnen.** Ein Dialog wird jedes Mal frisch aufgebaut, ein Hauptfenster
nicht – dort läuft die Rechnung genau einmal, beim Start. Wer die Schrift
später vergrößert, behält die Maße der alten Größe. Der Fehler sieht dann
aus wie ein falscher Wert und ist in Wahrheit ein fehlender Aufruf.

### Das Werkzeug dafür

```bash
QT_QPA_PLATFORM=offscreen python3 werkzeuge/lesbarkeit.py
```

Öffnet **jedes Fenster der Oberfläche** – seit dem 2026-09-12 alle statt
zehn –, misst nach, meldet abgeschnittenen Text und Rollbalken, die es nicht
geben dürfte. Bei 9 bis 24 pt ohne Befund.

**Die Zahl steht hier bewusst nicht mehr.** Sie stand als »einunddreißig« da
und wanderte von einem Release-Text in den nächsten, während längst ein
Fenster dazugekommen war. Wie viele es sind, sagt `BAUPLAENE` – und der
Wächtertest hält die Tabelle vollständig. Eine abgeschriebene Zahl tut das
nicht.

Gemessen werden Auswahlfelder, Eingabefelder, umbrechende Texte,
einzeilige Beschriftungen und Spaltenüberschriften. Die letzten beiden
kamen mit dem Hauptfenster dazu: Die Statuszeile fiel bis dahin durch
jedes Raster, weil umbrechende Texte auf die Höhe geprüft wurden und
Eingabefelder auf die Breite – ein einzeiliges `QLabel` ist keins von
beidem.

**Die Liste der Fenster ist eine Tabelle, kein Programm** (`BAUPLAENE`,
`SONDERFAELLE`, `AUSGENOMMEN` in `werkzeuge/lesbarkeit.py`). Ein Test in
`tests/test_vorfuehrarchiv.py` liest die Oberfläche per AST und zählt
nach: Ein neues Fenster ohne Eintrag macht ihn rot, eine Ausnahme ohne
Grund auch, und ein Eintrag auf eine gelöschte Klasse ebenfalls.

Vorher war die Liste von Hand gepflegt, und es kam, wie es kommen musste:
zehn von einunddreißig. **Wer ein Fenster baut, denkt an das Fenster,
nicht an die Liste.** Eine Vollständigkeit, die von Disziplin abhängt,
ist keine.

Drei Fallen beim Bauen an diesem Werkzeug, alle am 2026-09-12 aufgelaufen:

1. **Nicht schätzen, wo Qt Auskunft gibt.** Der erste Lauf meldete
   einundzwanzig Befunde; zwanzig davon waren keine. Die Spaltenköpfe
   wurden gegen `horizontalAdvance(text) + 24` gehalten – eine geratene
   Zugabe für Rand und Sortierpfeil. `sectionSizeHint()` ist dieselbe
   Zahl aus erster Hand. Ein Prüfwerkzeug, das anders rechnet als die
   Oberfläche, meldet seine eigene Rechnung als Fehler.
2. **Ein Messwerkzeug sieht an, es bedient nicht.** `close()` blieb am
   Notschlüsseldialog hängen, der das Schließen mit einer Rückfrage
   beantwortet. `hide()` kann kein Fenster ablehnen.
3. **Dieselbe Regel an allen Stellen.** Versteckte Felder wurden
   übersprungen, versteckte Beschriftungen nicht – dritter Befund, den
   niemand sehen konnte. Eine Regel, die an zwei von drei Stellen gilt,
   ist keine Regel, sondern ein Zufall.

**Aber Vorsicht, und das steht auch in der TODO:** Qt meldet offscreen
»does not support propagateSizeHints«. Fenstergrößen sind dort nicht
verlässlich zu messen. Was das Werkzeug findet, ist echt; was es *nicht*
findet, ist damit nicht erledigt. Der letzte gemeldete Punkt – die
Breite bei fünffach vergrößerter Schrift – konnte deshalb nicht
abschließend geprüft werden.

Dass das Hauptfenster so lange fehlte, hatte genau diesen Grund: Es lässt
sich schlechter bemessen als ein Dialog. Beim ersten Lauf fand es sofort
einen Befund. **Schlecht zu messen ist ein Grund, es zu versuchen.**

### Neu an diesem Abend

`core/der.py` und `core/zeitstempel.py` – **Zeitstempel nach RFC 3161**.
ASN.1 von Hand, weil der Kern ohne Fremdpakete auskommen soll; geprüft
gegen `openssl`, das die Anfragen liest und die Stempel verifiziert. Ein
echter Dienst wurde noch nie gefragt.

## Hier war Schluss (Stand 2026-08-31, Montag)

**Die Fassung steht auf 1.0.0**, der Tag ist noch nicht gesetzt – das
Release macht Stephan, sobald er die `MailBurg.exe` geprüft hat. Sie
entsteht von selbst, sobald ein Release veröffentlicht wird
(`windows-exe.yml` hört auf `release: published`).

Der Tag brachte: die **Server Edition**, den **Gesprächsverlauf** und die
**Archivverschlüsselung**. 1423 Tests mit allen Zusätzen, 1406 ohne.

### Was 1.0 heißt und was nicht

Stephans Entscheidung vom 31.08.: Die Verschlüsselung bleibt drin, aber
als das, was sie ist – **neu und im Alltag nicht erprobt**. Und **macOS
wandert in die 1.1**.

Das Muster dafür gibt es im Projekt längst: OAuth2 steht seit der 0.10
im Release mit dem Satz, dass sich damit an einem echten Konto noch
niemand angemeldet hat. Es blockiert nichts, weil dabeisteht, woran man
ist.

**Bei der Verschlüsselung wiegt das schwerer**, denn der Schaden ist ein
anderer: Bei OAuth2 heißt »geht schief«, dass der Abruf nicht läuft –
auffällig und reparierbar. Hier heißt es, dass das Archiv weg ist.
Deshalb steht der Hinweis nicht im README, wo ihn niemand vor dem Klick
liest, sondern an den vier Stellen, an denen man sich entscheidet:
Assistent, Passwortdialog, `mailburg anlegen`, Handbuch.
`krypto.hinweis_neu()` hält den Wortlaut an einer Stelle, ein Test wacht
darüber, dass er überall ankommt.

**Wer ihn streicht** – also sobald jemand damit im Alltag gearbeitet hat
–, muss den Test in `tests/test_krypto.py` mitziehen. Ein Hinweis, der
stehen bleibt, nachdem er nicht mehr stimmt, ist schlimmer als keiner.

### Die Archivverschlüsselung

`core/krypto.py`, `core/passwort.py`, Anleitung in
[docs/verschluesselung.md](docs/verschluesselung.md). **Gebaut und
getestet, aber im Alltag noch nie benutzt** – das ist der wichtigste
Satz dazu.

Vier Entscheidungen, die nicht ohne Kenntnis des Grundes aufgemacht
werden sollten:

**Zwei Ebenen.** Die Daten hängen an einem zufälligen Archivschlüssel,
der eingewickelt in `archive.json` liegt – einmal mit dem Passwort,
einmal mit dem Notschlüssel. Hinge alles direkt am Passwort, müsste ein
Wechsel 700.000 Dateien neu schreiben.

**Auch die Dateinamen.** Der Klartext-Hash hätte verraten, ob eine
bestimmte Mail im Archiv liegt – berechnen kann ihn jeder, der die Mail
hat.

**Das Journal gehört mit darunter.** In ihm stehen Absender, Betreff,
Postfach und Ordner. Verschlüsselt wird Zeile für Zeile; die Hash-Kette
rechnet weiter über den Klartext und bleibt unverändert prüfbar.

**scrypt, nicht Argon2id** – gegen den ursprünglichen Entwurf in der
TODO. Es steckt in `hashlib`, und ein Archivprogramm sollte in zwanzig
Jahren ohne nachzuinstallierende Pakete an seine Schlüssel kommen.

**Die offene Flanke ist der Suchindex.** Er liegt außerhalb des Archivs
und enthält Betreff, Absender und Volltext im Klartext. Für den Anlass
(Sicherung in der Cloud, verlorene Platte) genügt der Zuschnitt, weil er
nicht mitwandert; auf einem Server hilft nur eine verschlüsselte Platte.
Der Hinweis steht in `krypto.hinweis_suchindex()` und muss in jeder
Anleitung auftauchen, solange das so ist.

### Was dabei an alten Fehlern hochkam

**Ein Stromausfall mitten im Abruf sperrte das Archiv aus.** Der
Docstring von `journal._scan_tail` behauptete seit jeher, eine
angefangene letzte Zeile zu überspringen – der Code tat es nicht. Jetzt
wird sie übersprungen *und aus der Datei entfernt*; ohne das Zweite
klebte der nächste Eintrag an ihr fest.

**Die Kennwerte der Schlüsselableitung** wurden aus dem Modul gelesen,
der Schlüssel aber mit den Vorgabeargumenten erzeugt. Wer `SCRYPT_N`
erhöht hätte, hätte Archive angelegt, die sich mit dem richtigen
Passwort nicht mehr öffnen lassen.

**Und ein Namenskonflikt**, den nur der Durchstich über die echte
Kommandozeile fand: Es gab schon ein `_passwort_erfragen` für
Postfächer, das meines überschrieb. Kein Test der Verschlüsselung hätte
das gefunden, weil keiner durch die Kommandozeile ging – jetzt gibt es
`tests/test_verschluesselung_cli.py`.

**Die CI hatte zweimal recht.** Der erste Job installiert bewusst nichts
außer dem Kern; dort fehlten `cryptography` *und* PySide6. Lokal in der
venv ist alles da, also sah ich nichts. **Nachstellen lässt sich das so:**

```bash
mkdir -p /tmp/blocker && printf 'raise ImportError()\n' > /tmp/blocker/cryptography.py
PYTHONPATH="/tmp/blocker:$PWD" python3 -m unittest discover -s tests
```

**Die Server Edition steht** (`mailburg/server/`), bis auf die
Archivverschlüsselung: Zugänge im Archiv (`core/benutzer.py`), die
Rechteprüfung (`core/sicht.py`), Tresor ohne Schlüsselbund
(`core/tresor.py`), Dienst, Weboberfläche mit Anmeldung, Suche, Lesen,
Anhängen und Suchmaske. Anleitungen: [docs/server.md](docs/server.md)
und [docs/server-einrichten.md](docs/server-einrichten.md).

**Die eine Regel, die dort nicht aufgeweicht werden darf:** Die
Rechteprüfung steht *in* der Abfrage, nicht dahinter. Nachträglich zu
filtern wäre bequemer und falsch – schon die Trefferzahl »191« verriete,
dass es Post gibt, die man nicht sehen darf. Ein Wächtertest
(`tests/test_sicht.py`) schlägt an, wenn eine neue lesende Methode ohne
`sicht=` auskommt; er hat an diesem Tag zweimal zu Recht zugeschlagen.

**Der Gesprächsverlauf** hängt an `References`/`In-Reply-To`, nie am
Betreff. Die Kennungen stehen mal mit spitzen Klammern in der Mail und
mal ohne – wer sie übernimmt, wie sie kommen, baut Verläufe, die nie
zusammenfinden. Sie werden deshalb entklammert abgelegt
(`extract/message.py`, Property `gespraech`).

**Der Preis dafür, und der wichtigste Satz hier:** `SCHEMA_VERSION` ging
von 1 auf 2. **Ein Archiv aus 0.12 lässt sich nicht mehr öffnen, bis
`mailburg neuaufbau` gelaufen ist.** Das ist Absicht – die Spalte leer
nachzurüsten hätte Verläufe erzeugt, die vollständig aussehen und halb
sind. Wer eine Schemaänderung macht, muss dann aber auch alles
mitziehen, was daran hängt; drei Dinge fielen erst beim Nachfassen auf:

- Der Fehler wurde **nirgends gefangen** – die Kommandozeile warf einen
  Traceback, und wer nach einer Aktualisierung sein Archiv nicht mehr
  aufbekommt, denkt an Datenverlust, nicht an einen Index.
- **Die Sperrdatei blieb liegen.** `_acquire_lock()` läuft vor dem
  Öffnen des Index; fliegt der Konstruktor danach, ruft niemand mehr
  `close()`. Aus einem Problem wurden zwei, das zweite ohne Grund.
- **`mailburg neuaufbau` wäre selbst gescheitert** – der Weg aus der
  Meldung lief in denselben Fehler. Dafür gibt es jetzt
  `Archive.open(..., index_verwerfen=True)`.

Alle drei stehen in `tests/test_index_fassung.py`.

**Was noch offen ist:** die Verschlüsselung an einem echten Archiv
erproben (die Liste dazu steht in der TODO), der Suchindex, Outlook-PST,
Pakete für alle drei Systeme, RFC-3161-Zeitstempel und die Frage nach
dem Betreffmuster als Regelfeld. Windows Server und die 700.000 Mails
sind auf **Mitte Oktober 2026** vertagt.

## Hier war Schluss (Stand 2026-08-30, Sonntag)

**0.11.0 ist veröffentlicht**, mit `MailBurg.exe` am Release. Der Tag
brachte zwei Dinge: die Einstufungsregeln und den ersten Durchgang auf
einem richtigen Windows-11-Rechner.

**Die Tests lokal vollständig laufen lassen** – bitte so, nicht mit dem
System-Python:

```bash
PYTHONPATH="$PWD" QT_QPA_PLATFORM=offscreen \
  ~/.local/share/mailburg/venv/bin/python3 tests/lauf.py
```

**Seit dem 2026-10-09 über ``tests/lauf.py``**, nicht mehr über
``unittest discover``: Der Lauf brach sonst *nach* dem letzten Test
ab, sobald es genug Tests waren. Begründung im Modulkopf dort.

Das sind 1087 Tests. Mit `python -m unittest` aus dem Systempfad sind es
1062, und 325 werden **stillschweigend übersprungen** – PySide6 liegt
nur in der venv von `install.sh`. Wer das nicht weiß, prüft einen ganzen
Tag lang an der Oberfläche vorbei und merkt es erst in der CI. Genau das
ist am 30.08. passiert.

**Die Einstufungsregeln** (`core/regeln.py`, `mailburg regeln`, *Post →
Beim Aufnehmen einstufen …*, [docs/regeln.md](docs/regeln.md)). Drei
Festlegungen, die nicht wieder aufgemacht werden sollten, ohne den Grund
zu kennen: Geholt wird alles – die Regel bestimmt nur die Einstufung.
Die erste passende gewinnt. Bestehende Post bleibt unangetastet.

**Windows auf echter Hardware.** Alles lief. Zwei Ergebnisse, die eine VM
nicht liefern konnte:

*Der Start dauert Sekunden, nicht zwanzig.* Fast die ganze Wartezeit in
der VM ging auf die Virtualisierung. Damit ist die einzelne Datei als
Vertriebsform bestätigt.

*Das Startbild ist ausgebaut.* Es erschien auch dort nicht – aber
entfernt wurde es, weil der Anlass weg ist, nicht weil der Fehler
unlösbar wäre. Die Spuren stehen in `werkzeuge/mailburg.spec`.

**Zwei Fehler, die kein Test gefunden hätte**, beide aus einem
Bildschirmfoto von Stephan:

*Die OEM-Codepage.* Fehlermeldungen von `schtasks.exe` kamen als
»enth„lt« statt »enthält« an – Konsolenprogramme unter Windows schreiben
in cp850, Python las cp1252. `werkzeuge.konsolenkodierung()` gibt die
Kodierung jetzt überall an, wo ein fremdes Programm im Textmodus
ausgelesen wird.

*Der Sicherungsdialog überschrieb die eigene Einstellung.* Er las beim
Öffnen nicht zurück, wie oft gesichert wird und wie viele Stände
bleiben. Aus »monatlich mit zwei Ständen« wurde beim nächsten Übernehmen
ein tägliches Überschreiben derselben Datei.

**Die Lehre des Tages steht in der TODO:** Das erste Bildschirmfoto
zeigte einen Fehler, der seit dem Vortag behoben war – die gelaufene
`.exe` war älter als die Korrektur. Wer eine Prüfung ansetzt, baut
vorher neu und notiert sich den Commit.

**Neu und nicht offensichtlich:** `werkzeuge/vorfuehrarchiv.py` legt ein
Archiv mit 27 erfundenen Mails an, das *stehen bleibt* – für
Vorführungen und Videos. `screenshots.py` taugt dafür nicht, es räumt
sein Archiv wieder weg. Ein Test wacht darüber, dass jede Adresse auf
`.example` endet.

**Am späten Abend noch dazugekommen:** der Rückweg »In Mailprogramm
öffnen« – damit stehen alle drei Wege aus dem Archiv. Die Frage war
nicht das Öffnen, sondern die `.eml`, die dabei entsteht: Sie liegt im
Zwischenspeicher des Benutzers mit `0700`/`0600`, nicht in `/tmp`, und
verschwindet beim nächsten Öffnen (nach vier Stunden) oder beim Beenden.

**Und beide Sprachen sind wieder gleichauf.** `TODO.en.md` war seit dem
26.08. stehengeblieben. Stephans Ansage dazu: »alles bitte in Deutsch
und Englisch im Repo auf dem Laufenden halten« – wer die deutsche Datei
ändert, zieht die englische im selben Zug nach. Beide stehen jetzt in
derselben Ordnung, damit ein Abgleich überhaupt möglich bleibt.

**Als Nächstes:** Die Liste *Muss vor dem ersten echten Einsatz
passieren* enthält nur noch eine Frage, und die ist bewusst offen
(Betreffmuster als Regelfeld). Der MailStore-Import mit den 700.000
Mails ist vertagt – Stephan kann das frühestens Ende Oktober 2026
prüfen; er steht deshalb unter »Vertagt« und nicht in der laufenden
Liste.

## Hier war Schluss (Stand 2026-08-29, Samstag)

**OAuth2 ist gebaut** – Ablauf, Bedienung auf beiden Wegen,
[docs/oauth2.md](docs/oauth2.md). PKCE nach RFC 7636, Marken im
Schlüsselbund, Erneuerung mit Vorlauf beim Verbindungsaufbau.

**Was offen bleibt, und das ist der wichtigste Satz hier:** Niemand hat
sich damit bisher bei einem echten Anbieter angemeldet. Geprüft ist der
Ablauf gegen einen nachgebauten Anbieter auf dem eigenen Rechner.
Stephans Konten liegen auf eigenen Servern und bei Proton – ein
Microsoft-Konto zum Testen gibt es nicht. In der Anleitung steht das
ausdrücklich; wer den Text ändert, soll diesen Satz stehen lassen,
solange er stimmt.

Zweite offene Frage: ob Googles Testmodus die Erneuerungs-Token
wirklich nach sieben Tagen verfallen lässt. Falls ja, taugt OAuth2 bei
Gmail nicht für den Zeitplan – die Anleitung rät dort deshalb weiterhin
zum App-Passwort.

**Die Historie ist bereinigt** (2026-08-29). Plattenseriennummer,
Domain, Mailserver, Firmenname und Ordnerpfade sind aus allen 188
Commits verschwunden – geprüft an einem frischen Klon von GitHub. Die
Sicherung des alten Standes liegt außerhalb des Repos unter
`/mnt/…/MailBurg-vor-bereinigung-2026-08-29.bundle`.

Wer künftig etwas hinzufügt: **Keine echten Adressen, Server oder
Pfade.** Für Beispiele gibt es `example.org`, `example.com` und
`example.net` – die sind nach RFC 2606 dafür reserviert. Die
Autorennennung in LICENSE, `pyproject.toml` und `ui/info.py` ist davon
ausgenommen; ein Urheber darf genannt werden.

**Noch offen aus der Verabredung:** Bilder. Stephan will sie zum
Schluss, wenn alles andere sauber ist – die Linux-Screenshots in
`docs/bilder/` sind vom 26.08. und zeigen den Assistenten vor den
Änderungen, für Windows fehlen SmartScreen, Hauptfenster und
Zeitplan-Dialog.

### Was der 28.08. gebracht hat

Der Tag zerfiel in zwei Hälften. Vormittags Windows: die `.exe` fertig
gebaut, in einer VM mit einem echten Postfach durchgespielt und dabei
sechs Fehler gefunden, die unter Linux nie aufgefallen wären – darunter
zwei, die den Zeitplan unbrauchbar gemacht hätten. Nachmittags die
GoBD- und DSGVO-Ecke: Einstufen, Fälligkeitsbericht, Auskunftsexport,
Verfahrensdokumentation.

**Die Lehre des Tages steht in den Prüfschritten des Bau-Workflows.**
Der Fehler, dass die `.exe` ihre eigene Kommandozeile nicht kannte, kam
nur ans Licht, weil ein Prüfschritt hängenblieb: Er wartete auf einen
Klick, den auf einem Bauserver niemand macht. Von Hand hätte ich das
Fenster gesehen und für einen Fehlstart gehalten.

**Und eine zweite:** Ein Test prüft, dass jeder Menüpunkt im Handbuch
erklärt ist. Er hat an diesem Tag dreimal zugeschlagen, jedes Mal zu
Recht. Solche Tests sind mehr wert als zehn, die Rechenwege prüfen.

## Hier war Schluss (Stand 2026-08-26, vormittags)

Der dritte Tag war der erste im echten Betrieb – und dabei ist ein
Dutzend Fehler aufgefallen, die keine Testsuite gefunden hätte. Das ist
die Lehre des Tages: **Diese Oberfläche musste einmal von jemandem
benutzt werden, der sie nicht gebaut hat.**

478 Tests, alles auf GitHub. Zwei Archive laufen produktiv auf der
externen Platte `Linux-Mobil`: ein Geschäftsarchiv (AT) mit sieben
Postfächern samt Proton über die Bridge, und ein Privatarchiv mit 1.557
Mails aus Thunderbirds lokalen Ordnern.

**Die drei lehrreichsten Fehler:**

1. **Ein Lambda an einem Signal aus dem Arbeitsfaden.** Qt kann einem
   Lambda keinen Faden zuordnen und ruft es deshalb sofort auf – im
   Arbeitsfaden. Die Zeilen darunter fassten Widgets an und öffneten
   einen modalen Dialog, der nie gezeichnet wurde, aber jede Eingabe
   schluckte. Für Stephan sah das so aus: Fenster verschiebbar, innen
   tot. Die Regel steht jetzt in `ui/arbeit.py`, ein Test verbietet
   Lambdas an diesen Signalen.
2. **`validatePage` warf sich selbst wieder an.** Sie prüft nebenläufig,
   sagt erst Nein und schickt die Seite weiter, sobald die Antworten da
   sind – was `validatePage` erneut aufrief. Sichtbar als flackernde
   Zustandsspalte; unsichtbar bekam der Mailserver bei jedem Umlauf drei
   frische Anmeldungen.
3. **`saveGeometry()` unter Wayland.** Dort darf ein Fenster seine
   Position nicht kennen; Qt schreibt Platzhalter, und
   `restoreGeometry()` stellt sie treu wieder her. Bei jedem Start
   dasselbe 720×720. Größe wird jetzt als Zahl gespeichert.

**Was als Prüfmuster bleibt:** Zustand, der zu früh gesichert wird, ist
falsch – `saveState()` beim Aufbau hält die Breite eines Fensters fest,
das seine Größe noch nicht hat. Und was der Anwender sieht, muss aus
derselben Quelle stammen wie das, was gilt: Der Postfachbaum addierte
Fundorte, die Statuszeile zählte Mails, und beide behaupteten eine
Gesamtzahl.

**Neu an diesem Tag:** Handbuch mit Kapiteln (`ui/hilfe.py`, ein Test
liest die Menüpunkte aus dem echten Menü), Hintergrundabruf aus der
Oberfläche (`core/zeitplan.py`), der Weg zurück ins Postfach
(`core/rueckgabe.py`, `ui/zurueck.py`), sortierbare Trefferliste,
taggenaue Suche mit `seit:`/`bis:`/`am:`.

**Am Nachmittag kam dazu:** Sicherung als eine Datei samt Zeitplan,
Anleitungen mit erzeugten Bildern (`werkzeuge/screenshots.py`),
Menü »Einstellungen«, Schriftgröße einstellbar, parallele Texterkennung.
Version 0.9.0 ist getaggt.

**GuideOS läuft.** Debian mit Cinnamon, apt-Zweig, gnome-keyring – die
zweite Umgebung, die für 1.0 fehlte. Zwei Befunde von dort: Der
Installer schwieg zehn Minuten, während pip PySide6 holte (`-q`), und
im dunklen Thema sind die Kontraste zu schwach. Ersteres behoben,
Zweites teilweise – die Linkfarbe stimmt jetzt, die Schriftgröße lässt
sich einstellen, der Rest kommt vom System-Thema.

**Offen und als Nächstes dran:**

1. **Dunkles Thema auf kleinen Bildschirmen.** Stephans Urteil: „alles
   relativ dunkel, auf 14 Zoll schlecht lesbar, die Unterschiede
   zwischen Hintergrund, Text, Menüs und Links kaum zu erkennen."
   Schriftgröße und Linkfarbe sind gemacht; die Abgrenzung der Bereiche
   noch nicht.
2. **Messung der parallelen Texterkennung** an 431 echten Dokumenten.
   Erwartet: aus einer Stunde werden fünfzehn Minuten.
3. **700.000 Mails** aus dem MailStore-Archiv der Firma. Gerechnet: 2,5
   bis 4 Stunden Import, ~170 GB. Der unbekannte Teil ist, wie MailStore
   die Daten herausgibt – dort würde es scheitern, nicht bei MailBurg.

## Vom zweiten Tag (Stand 2026-08-25, spätabends)

Der zweite Tag ging fast vollständig in die Oberfläche. Sie steht jetzt:
Einrichtungsassistent, Hauptfenster mit Suche und Vorschau, Startbefehl
`mailburg-gui`, Menüeintrag. 322 Tests, alles auf GitHub.

**Offen und als Nächstes dran:**

1. **Der Absturz bei falschen Passwörtern ist nicht gefunden.** Stephan
   hat absichtlich falsche eingegeben, die Oberfläche verschwand
   kommentarlos. Nachgestellt ließ er sich nicht – der reine Fehlerweg
   läuft sauber durch. Eingebaut ist jetzt ein Ausnahmehaken, der
   Programmfehler anzeigt statt sie zu verschlucken; beim nächsten Mal
   sollte also eine Meldung kommen. **Verdacht:** ein QThread, der
   weggeräumt wird, während er noch läuft – klassischer Qt-Absturz, der
   sich nicht als Python-Ausnahme zeigt. Zu prüfen wäre die
   Läuferverwaltung in `ui/assistent.py`, besonders wenn dieselbe Zeile
   zweimal geprüft wird (Zertifikatsvorschlag).
2. Die Oberfläche ist noch nie im Alltag gelaufen, nur in Durchgängen.
3. `mailburg abgleich` fehlt weiterhin – siehe unten.

**Was Stephan an der Oberfläche wichtig war** (gilt für alles Weitere):
Die Ersteinrichtung ist der Moment, in dem Vertrauen entsteht. Lieber
ausführlich als knapp, Fachjargon vermeiden (»meldet nichts nach Hause«
sagt niemandem etwas), keine Formulierung, die Misstrauen voraussetzt,
und nichts behaupten, was die Oberfläche nicht auch zeigt – ein Text,
der Nextcloud verspricht, während nur ein Pfadfeld dasteht, ist eine
halbe Zusage.

## Vom ersten Tag (Stand 2026-08-25 abends)

Alles Committete läuft, 232 Tests grün, alles auf GitHub. Unterbrochen
mitten in einem Arbeitsgang – **angefangen und nicht zu Ende gebracht:**

- **Doku zu Proton und zur Übernahme fehlt noch.** Der Code steht
  (`konten uebernehmen`, `--proton`, `--bruecke`), aber in
  `docs/postfaecher-einrichten.md` steht nichts davon. Dort gehört hin: die
  Bridge muss laufen, sie erzeugt ein eigenes Passwort (das Proton-Kennwort
  taugt nicht), sie braucht ein bezahltes Abo, und ohne laufende Bridge
  scheitert jeder Abruf. Ebenso ein Absatz zu `konten uebernehmen` samt der
  Begründung, warum Passwörter nicht mit übernommen werden.
- **CHANGELOG.md ist für beides noch nicht nachgezogen** – der Abschnitt
  „Unveröffentlicht" endet beim laufenden Abruf.
- **`docs/postfach-entlasten.md` ist verlinkt, aber existiert nicht.**
  `docs/zeitsteuerung.md` verweist darauf.

**Als Nächstes besprochen, noch nicht angefangen:**

1. **`mailburg abgleich`** – der wichtigste offene Punkt. Er soll belegen,
   dass alle Mails vor einem Stichtag im Archiv sind, *bevor* der Mailclient
   sie auf dem Server wegräumt. Ohne ihn ist das Aufräumen in Thunderbird
   eine Hoffnung. Gedachter Weg: je Ordner `UID SEARCH BEFORE <datum>`, jede
   gefundene UID gegen die Fundorte im Index halten, Bericht ausgeben.
   Danach `docs/postfach-entlasten.md` mit dem ganzen Ablauf.
2. **Erprobung an einem echten Postfach.** Der Abruf ist bisher nur gegen
   `tests/fake_imap.py` gelaufen. Stephan hat Konten bei Proton (Bridge auf
   1143), eines auf 993 und sechs auf 143 – gute Gelegenheit.

**Entschieden und nicht mehr zu diskutieren:** kein Passwort beim
Programmstart. Ohne Archivverschlüsselung wäre es Sicherheitstheater (die
Mails liegen als Dateien im Ordner) und machte den Abruf im Hintergrund
unmöglich. Ein Passwort gehört an die Verschlüsselung, und dann pro Archiv.

**Veröffentlichung: noch nicht.** Das Repo bleibt privat, bis der Abruf an
echten Postfächern gelaufen ist. Der Grund ist nicht die Codequalität,
sondern dass Fehler in einem Archivprogramm unbemerkt und unumkehrbar sind:
Was nicht geholt wurde, fällt erst Jahre später auf. Bisher ist alles nur
gegen `tests/fake_imap.py` gelaufen – also gegen meine eigenen Annahmen.

**Zwei Testumgebungen, die Stephan hat.** Sie sollen Verschiedenes abdecken:

- *Manjaro / KDE Plasma / Wayland* – der Echtbetrieb. Acht Konten in
  Thunderbird (eines über die Proton Bridge auf 1143, eines auf 993, sechs
  auf 143), der große Altbestand, der laufende Abruf. Schlüsselbund ist hier
  **ksecretd**, nicht gnome-keyring.
- *GuideOS (Debian 13) / Cinnamon* – die andere Hälfte: der apt-Zweig von
  `install.sh`, gnome-keyring, und der **manuelle** Weg über
  `konten hinzufuegen` ohne Thunderbird-Übernahme. Den ist noch nie jemand
  gegangen. Mit Evolution als Client käme die Maildir-Quelle an echte Daten.
- *Beide zusammen* – endlich prüfbar, was unter „Noch nicht getestet" steht:
  Sperrdatei bei zwei Rechnern an einem Archiv, Index-Neuaufbau auf dem
  zweiten, Nextcloud mit laufendem Synchronisationsclient.

**Kein macOS-Testgerät vorhanden, Windows ebenfalls nicht bestätigt.** Das
README behauptet „Läuft unter Linux, Windows und macOS". Geprüft ist davon
nur, dass Tests und Einrichtung in der CI durchlaufen – der Betrieb auf keiner
der beiden. Und selbst das stimmte bis zum 26.08.2026 nicht: Unter Windows
scheiterte in Wahrheit *jeder* Test, weil das Journal `fsync` auf einem nur
lesend geöffneten Deskriptor aufrief. Die Läufe waren rot, nur sah es niemand. Vorschlag lag Stephan vor, ist **noch nicht entschieden**: den Satz
auf das herunterziehen, was tatsächlich erprobt ist. Passt zur Haltung des
Projekts, nichts zu behaupten, was nicht belegt ist (siehe RECHTLICHES.md).

## Aufbau

```
mailburg/
├── core/
│   ├── archive.py     hält alles zusammen; Anlegen, Öffnen, Aufnehmen, Löschen, Prüfen
│   ├── journal.py     das Protokoll mit der Hash-Kette – das Herzstück
│   ├── store.py       inhaltsadressierte Ablage der Mails
│   ├── index.py       SQLite mit FTS5, zwei Volltextindizes
│   ├── importer.py    der Archivierungslauf, mit Prozesspool für Anhänge
│   ├── accounts.py    Postfächer und Passwörter (Schlüsselbund)
│   ├── sync.py        UIDVALIDITY und vorgemerkte Nachzügler je Ordner
│   ├── retention.py   Aufbewahrungsfristen DE/AT/CH, rein rechnend
│   ├── compress.py    Zstandard mit Rückfall auf LZMA
│   ├── benutzer.py    Zugänge und Rechte – liegen im Archiv, nicht beim Dienst
│   ├── krypto.py      Schlüssel und Hüllen verschlüsselter Archive
│   ├── passwort.py    woher das Archivpasswort kommt: Umgebung, Tresor, Frage
│   ├── sicht.py       woraus die Rechteprüfung in jeder Abfrage entsteht
│   ├── tresor.py      Passwörter ohne Schlüsselbund, für den Server
│   ├── sprache.py     Zahlen und Datumsangaben für Menschen – deutsch, fest
│   ├── rueckgabe.py   eine Mail zurück: ins Postfach, als Datei, ins Programm
│   ├── zurueckspielen.py  viele auf einmal: Maildir, MBOX, eml oder ins Postfach
│   └── paths.py       Verzeichnisse je Betriebssystem
├── bilder.py          wo die Grafiken liegen - für Fenster und Weboberfläche
├── extract/message.py Mails zerlegen; pdf.py, office.py, text.py für Anhänge
├── search/           query.py (Suchausdruck -> SQL), maske.py (Felder ->
│                      Suchausdruck, gemeinsam für Fenster und Browser)
├── server/            dienst.py, lesen.py, seiten.py, sitzung.py,
│                      einstellungen.py, windows_dienst.py
├── sources/           base.py (Schnittstelle), local.py (Thunderbird/Maildir/MBOX),
│                      imap.py (Postfächer)
├── ui/                die Oberfläche: hauptfenster, assistent, konten,
│                      suchmaske, vorschau, hilfe, zeitplan, sichern,
│                      einstufen, fristen, auskunft, anmelden, zugaenge,
│                      archivpasswort
└── __main__.py        Kommandozeile

install.sh / install.ps1   Einrichtung; laufen in der CI wirklich durch
pyproject.toml             Paket und der Befehl "mailburg"
docs/                      Anleitungen für Anwender
```

## Regeln, die aus Fehlern stammen

**Ein Auffangnetz darf keine Auskunft erfinden.** Wer jeden Fehler in
ein leeres Ergebnis verwandelt, macht aus einer Störung eine falsche
Aussage – und die fällt niemandem auf, weil sie aussieht wie ein
Ergebnis. Am 2026-09-07 dreimal an einem Tag:

- `except Exception` um `keyring.get_password` verwandelte einen
  gesperrten Schlüsselbund in »kein Passwort hinterlegt« (sieben
  Postfächer auf einmal).
- Dasselbe Muster verschluckte in `tresor uebernehmen` einen
  NameError – der Befehl meldete fünf Fassungen lang »0 Passwörter
  übernommen«, als wäre der Schlüsselbund leer.
- Und ein `except Exception` in einem Prüfwerkzeug ließ es melden, was
  im Betrieb gar nicht auftrat.

**Die Faustregel:** Ein Traceback sieht aus wie ein Fehler und wird
gemeldet. »Nichts gefunden« sieht aus wie ein Ergebnis und wird
geglaubt. Deshalb eng fangen (`keyring.errors.KeyringError`,
`OSError`), und wo ein Aufrufer dem Anwender etwas schreibt, den Grund
mitgeben statt ihn wegzuwerfen.

**Wenn eine Änderung die Lage nicht ändert, ist die nächste Handlung
eine Messung – keine zweite Änderung.** Am 2026-10-09 brach die CI
nach dem letzten Test ab, während alle 2395 grün meldeten. Ich habe
fünfmal eine Vermutung gebaut, gepusht und gewartet; zweieinhalb
Stunden, fünfmal rot. Der fünfte Versuch machte es sogar schlimmer.

Dann: zehn Testmethoden, die nichts tun als `assertTrue(True)`, auf
den grünen Stand davor gelegt. **Drei Minuten, und die Lage war
geklärt** – 2383 Tests gingen, 2393 nicht. Es lag nie an meinem Code,
sondern an ihrer Zahl.

**Die Messung war von Anfang an möglich und billiger als jeder
Versuch.** Sie stand nur nicht am Anfang, weil ich eine Erklärung
hatte, die plausibel klang. Das ist die Schwester der Regel oben: Dort
geht eine nicht gefundene Ausgabe als Befund durch, hier eine
plausible Erklärung als Ursache.

**Die Faustregel:** Nach dem *ersten* wirkungslosen Versuch nicht den
zweiten bauen, sondern fragen, welche Messung zwischen den Hypothesen
entscheidet. Taugt keine dazu, ist die Hypothese zu vage, um sie zu
reparieren.

**Eine bestätigte Ursache ist nicht dasselbe wie die einzige.** Am
2026-09-07 fanden wir, warum auf Stephans Rechner der falsche
Schlüsselbund antwortet: eine systemd-Einheit, die das Paket
eingeschaltet mitbringt. Maskiert, neu angemeldet, sieben Passwörter
wieder da – Ursache belegt, Abhilfe geprüft.

**Neun Tage später stand dieselbe Lage wieder da.** Die Maskierung hielt
unverändert; es gab nur einen zweiten Weg zum selben Ziel. Neben systemd
kann auch D-Bus einen Dienst starten, sobald jemand nach seinem Namen
fragt, und dort war gnome-keyring eingetragen
(`/usr/share/dbus-1/services/`). Ausgelöst hat es die Proton Mail
Bridge, die automatisch startet und als erste nach einem Passwort fragt.

Die Suche kostete drei Stunden – und begann an der Stelle, die
nachweislich in Ordnung war, weil unsere eigene Anleitung sie als *die*
Ursache nannte. **Eine halbe Ursache in der Doku ist schlimmer als
keine:** Sie lenkt die nächste Suche an den falschen Ort.

Zwei Einzelheiten, die dabei Zeit gekostet haben und jetzt in
`docs/postfaecher-einrichten.md` stehen: D-Bus liest neue
Aktivierungsdateien erst nach `ReloadConfig`, und bei `Linger=yes`
überlebt der alte Dienst das Abmelden – der Name wird dann nie frei,
und ein Aktivierungseintrag greift nur bei einem freien Namen.

**Eine Auskunft ist erst dann eine, wenn sie dort landet, wo jemand
hinsieht.** Die dritte Seite derselben Sache. Beim Auffangnetz wird eine
Auskunft *erfunden*, beim Zeitplan sieht ein Zustand funktionierend
*aus* – und hier ist die richtige Auskunft vollständig da und wird
nirgends abgeholt.

Am 2026-09-14 in seiner ärgerlichsten Form: Fehlt PySide6, schrieb
MailBurg einen guten, genauen Hinweis auf `stderr` – welches Paket
fehlt, wie es nachzurüsten ist, dass die Kommandozeile auch ohne läuft.
Ein Menüeintrag startet ohne Terminal (`Terminal=false`), also las das
nie jemand. Für den Anwender: **»Wenn ich das Tool starte, passiert gar
nichts.«** Er hat sich dafür entschuldigt.

**Die Faustregel:** Vor jedem `print(…, file=sys.stderr)` in einem Weg,
der grafisch beginnen kann, steht die Frage, wer das lesen soll.
`ui/app.py._sichtbar_melden()` beantwortet sie: Terminal → Zeile,
grafische Sitzung ohne Terminal → Fenster (zenity/kdialog/xmessage/
notify-send, keines davon Pflicht). Und die zweite Linie liegt noch
davor – das `postinst` des Debian-Pakets sagt es schon bei `apt
install`, **bevor** jemand vergeblich klickt.

**Was eingerichtet aussieht, ist damit nicht eingerichtet.** Die
Schwesterregel zur vorigen, von der anderen Seite: Nicht nur ein
Fehlschlag kann als Ergebnis durchgehen – auch ein Zustand kann
funktionierend aussehen, ohne es zu sein. Ein Zeitplan steht in der
Aufgabenplanung, hat seine Uhrzeit, MailBurg meldet »alle 30 Minuten«,
und das Programm, auf das er zeigt, liegt nicht mehr dort. Der Abruf
hört auf, ohne dass irgendwo etwas rot wird.

Am 2026-09-12 aus einer Frage Stephans gefallen (»Warum hat die `.exe`
keine Versionsnummer?«). Antwort: Damit die geplante Aufgabe ein Update
übersteht, denn in ihr steht der volle Dateipfad. Beim Nachsehen fiel
auf, dass schlichtes **Verschieben** der Datei denselben Schaden
anrichtet – und dass MailBurg das nie nachprüfte.

**Die Faustregel:** Wo MailBurg einen Pfad in etwas Fremdes schreibt
(Aufgabenplanung, systemd, Verknüpfungen), muss es ihn auch wieder
nachlesen können. Ein Eintrag, den nur der Schreiber kennt, ist eine
Behauptung über die Vergangenheit. Geprüft wird die echte Eintragung,
nicht die eigene Kopie davon: Wer die eigene Kopie liest, prüft seine
Erinnerung.

**Das Journal ist die Wahrheit, der Index ist Beiwerk.** Jede Information, die
zum Wiederaufbau nötig ist, muss im Journal stehen. Beim ersten Entwurf bekam
ein zweiter *Fundort* derselben Mail keinen Journaleintrag, weil die Datei ja
schon da war – damit ging beim Neuaufbau der zweite Ordner verloren.
Protokolliert wird der Fundort, nicht die Datei.

**Mails werden bytegenau abgelegt.** Keine geglätteten Zeilenenden, keine
reparierten Kopfzeilen. Sonst ist die DKIM-Signatur hinüber und die
Unveränderbarkeit dahin. Das heißt auch: Dieselbe Rundmail an drei Adressen
liegt dreimal auf der Platte, weil sich die `Received:`-Zeilen unterscheiden.
Das ist Absicht.

**Der Index gehört nicht ins Archiv.** SQLite auf einem synchronisierten
Laufwerk geht kaputt. Er liegt unter `paths.index_path()`, benannt nach der
Archivkennung – nicht nach dem Pfad, damit er eine umgehängte externe Platte
überlebt.

**Reihenfolge beim Aufnehmen:** erst `store.put()`, dann Journal, dann Index.
Andersherum entstünde bei einem Absturz ein Eintrag ohne Inhalt – und der sieht
aus wie eine Manipulation.

**Wer `SCHEMA_VERSION` erhöht, sperrt bestehende Archive aus.** Das ist
richtig so, sobald eine neue Spalte für alte Mails leer bliebe: Ein still
halb gefüllter Index sieht vollständig aus und ist es nicht. Aber dann
gehören drei Dinge dazu, und alle drei fehlten beim ersten Anlauf
(2026-08-31, Fassung 2 für den Gesprächsverlauf):

1. **Den Fehler fangen.** `IndexOutdated` ist ein `RuntimeError` und lief
   ungebremst durch bis zum Traceback. Wer nach einer Aktualisierung sein
   Archiv nicht mehr aufbekommt, denkt an den Verlust von zwanzig Jahren
   Post, nicht an ein Verzeichnis, das sich in Minuten neu baut.
2. **Die Sperre freigeben.** `_acquire_lock()` läuft vor dem Öffnen des
   Index; fliegt `Archive.__init__` danach, ruft niemand mehr `close()` –
   es gibt ja kein Objekt. Ohne Aufräumen hätte man zwei Probleme statt
   einem, und das zweite ohne erkennbaren Grund.
3. **Den Ausweg gangbar halten.** `mailburg neuaufbau` öffnet dasselbe
   Archiv und wäre am selben Fehler gescheitert – die Meldung hätte auf
   einen Weg verwiesen, den es nicht gibt. Dafür ist
   `Archive.open(..., index_verwerfen=True)` da.

Steht alles in `tests/test_index_fassung.py`.

**Die CI läuft je Push nur auf Linux.** Seit dem 26.08.2026 ist das
Repository öffentlich, Actions-Minuten kosten dort nichts mehr. Die Regel
bleibt trotzdem – sie stammt aus der Zeit davor und hat einen Grund, der
noch gilt: GitHub rundet *jeden einzelnen Job* auf volle Minuten auf, rechnet macOS zehnfach und
Windows zweifach. Die erste Fassung startete dreizehn Jobs je Push und
verbrauchte an einem einzigen Arbeitstag das Monatskontingent des Kontos
(1.800 von 2.000 Minuten). Deshalb: ein Job je Push, alle Schritte darin
gebündelt, die teuren Systeme montags. Wer hier einen Job hinzufügt, sollte
vorher rechnen – ein zusätzlicher macOS-Job kostet zehn Minuten, auch wenn er
nach neun Sekunden fertig ist.

**Keine AGPL- oder GPL-Abhängigkeiten.** Das Projekt ist MIT und soll als
Binärpaket verteilt werden. Also PySide6 statt PyQt6, pypdf statt PyMuPDF.

**`fsync` nicht pro Eintrag.** Bei hunderttausend Mails am Stück ist das der
Flaschenhals. `journal.flush()` am Ende eines Durchlaufs und vor jedem Siegel.

**Das Postfach wird nur gelesen.** `EXAMINE` statt `SELECT`, `BODY.PEEK[]`
statt `BODY[]`. Beides zusammen sorgt dafür, dass ungelesene Post ungelesen
bleibt. Wer eines davon vergisst, macht aus einem Archivprogramm ein Programm,
das fremde Postfächer verändert.

**Der Höchststand für den nächsten Abruf wird nicht mitgeschrieben.** Er kommt
aus `index.max_uid()`, also aus dem, was *tatsächlich* im Archiv liegt. Eine
mitgeschriebene Zahl wäre nach einem Abbruch mitten im Ordner falsch – sie
stünde auf der zuletzt geholten Mail, nicht auf der zuletzt abgelegten, und
alles dazwischen fehlte dauerhaft. Deshalb steht in `core/sync.py` nur, was
der Index nicht wissen kann: `UIDVALIDITY` und die Nachzügler.

**Eine gescheiterte Mail muss vorgemerkt werden.** Sonst zieht der Höchststand
an ihr vorbei und sie fehlt für immer, ohne Spur. Das ist der Grund, warum
`importieren()` dem Fehler-Rückruf die ganze `RawMessage` gibt und nicht nur
den Ordner – ohne die UID lässt sie sich nicht wieder anfordern.

**`UID n:*` liefert immer mindestens eine UID.** Auch wenn die höchste
vorhandene kleiner als `n` ist; so steht es in RFC 3501. Ohne Nachfiltern holt
jeder Abruf die zuletzt archivierte Mail erneut.

**Gmails »Alle Nachrichten« gehört nicht ins Archiv.** Der Ordner (`\All` nach
RFC 6154) enthält sämtliche Mails ein zweites Mal. Auf der Platte gäbe das
keine doppelte Datei, wohl aber einen zweiten Fundort je Mail im Journal.

## Lizenzen und Recht

Im README und überall sonst gilt: MailBurg **unterstützt** revisionssicheren
Betrieb, es **stellt ihn nicht her**. Keine Software kann GoBD-konform sein –
wer das behauptet, macht sich angreifbar. Die Belege dafür stehen in
[RECHTLICHES.md](RECHTLICHES.md).

## Gepflogenheiten

- Docstrings und Kommentare auf Deutsch, Bezeichner auf Englisch.
- Kommentare erklären das *Warum*, nicht das *Was*.
- Tests mit `unittest` in `tests/`, Methodennamen auf Deutsch.
- Version steht in `mailburg/__init__.py`, sonst nirgends.
- Fristen und Jahreszahlen stehen ausschließlich in `core/retention.py`.

## Noch nicht getestet

- ~~Verhalten bei einem Archiv auf einem Laufwerk, das während des Betriebs
  verschwindet.~~ Am 28.08.2026 nachgestellt: Das Archiv bleibt heil
  (1.000 Mails, Hash-Kette unversehrt), die Meldung war ein nackter
  Traceback und ist behoben.
- Zusammenspiel mit einem laufenden Nextcloud-Client.
- Große Bestände: **Am 2026-09-07 lief der MailStore-Export von Stephans
  Firmenpostfach durch – das Archiv steht bei rund 68.000 Mails, sauber.**
  Das ist das Vierfache des bisherigen Alltagsbestands und die erste Zahl
  in dieser Größenordnung überhaupt (vorher: 5.187 beim Messen, 16.000 im
  Alltag). Offen bleibt die Größenordnung darüber: eine halbe Million.
- **Gmail und Exchange.** Der Abruf gegen echte Server läuft seit dem
  26.08.2026 im Alltag – acht Postfächer, darunter Proton über die Bridge,
  und am 28.08. auch unter Windows. Alle liegen aber bei denselben zwei
  Anbietern. Ungeprüft bleiben die Eigenheiten von Gmail (Etiketten statt
  Ordner), Exchange (eigenwillige LIST-Antworten) und Servern, die bei zu
  vielen UIDs in einer Zeile aussteigen.
- **OAuth2 an einem echten Konto.** Siehe ganz oben: Der Ablauf ist nur
  gegen einen nachgebauten Anbieter geprüft.
