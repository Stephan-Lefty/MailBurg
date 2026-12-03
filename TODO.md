[Deutsch](TODO.md) | [English](TODO.en.md) | [Übersicht](README.md) | [Änderungsprotokoll](CHANGELOG.md) | [Anleitungen](docs/README.md) | [MailBurg Server](docs/mailburg-server.md)

# TODO

Laufende Liste offener Punkte. Oben steht, was noch offen ist. Erledigtes wird
nicht gelöscht, sondern nach unten verschoben – mit dem Datum, an dem es fertig
wurde.

## Offen

### Aus dem Betrieb des Firmenarchivs

Diese Punkte stammen aus dem laufenden Einsatz seit dem 02.10.2026 –
ein Windows Server 2025, 592.000 Mails, sechs Zugänge, Abruf alle
dreißig Minuten. Die ausführliche Fassung steht jeweils in
[CLAUDE.md](CLAUDE.md) unter »Hier war Schluss«.

**Das Muster der meisten:** Sie machen nichts kaputt, sie unterlassen
etwas stillschweigend. Keiner wäre von selbst aufgefallen.

- [ ] **Einer Mail aus dem Dienst-Abruf fehlt der Anhangstext im
  Index.** Die Mail liegt vollständig im Archiv, der PDF-Anhang lässt
  sich öffnen – aber kein Wort daraus ist auffindbar. Gemessen:
  Dasselbe von Hand (`mailburg abrufen`) meldet »Mit Anhangstext: 1
  Mails«; alle vier Werkzeuge stehen im Maschinen-PATH. Verdächtig
  bleibt allein die Dienst-Umgebung (LocalSystem, Prozesspool).

  **Der wichtigste offene Punkt**: Ein Archiv, in dem Scans
  unauffindbar bleiben, erfüllt seinen Zweck nicht – und man sieht es
  ihm nicht an.

- [ ] **Sichern bei laufendem Abruf erzeugt eine widersprüchliche
  Sicherung – und meldet »Kette heil«.** `sicherung.packen()` erstellt
  die Dateiliste am Anfang und packt `meta/` alphabetisch zuletzt.
  Läuft dabei ein Abruf, wandert sein Journaleintrag mit, die Maildatei
  nicht. Nachgewiesen am Objekt: In der Sicherung vom 02.10. fehlen die
  Dateien zu den Einträgen 70763/70764, während das damals offene
  Segment beide enthält.

  Bis zur Behebung: den Dienst vor dem Sichern anhalten.

- [ ] **Die Texterkennung läuft mit der falschen Sprache weiter, statt
  zu warnen.** `winget install` bringt tesseract ohne deutsche
  Sprachdaten; MailBurg meldet dann »Texterkennung: ja« und darunter
  klein »Benutzt wird: eng«. Der Modulkopf von `extract/ocr.py` sagt
  ausdrücklich »Lieber gar nicht erkennen als falsch« – der Code tut
  das Gegenteil. Ohne Nachsehen wären 77.721 deutsche Rechnungen mit
  dem englischen Modell gelesen worden.

- [ ] **Der Neuaufbau verschluckt beschädigte Mails.** Was sich nicht
  zerlegen lässt, fällt aus dem Index und taucht in keiner Meldung auf.

- [ ] **Ein wiederholt gescheiterter Zustandsbericht steht nur im
  Ereignisprotokoll.** Der Bericht war nach der Einrichtung drei Tage
  lang nie angekommen (falsche Absenderadresse, vom Mailserver
  abgelehnt), und niemand hätte es bemerkt – ein ausgefallener Abruf
  hätte in dieser Zeit niemanden erreicht. Gehört auf die Statusseite.

- [ ] **Der Archivinhalt hängt vom Zufall des Abruftakts ab.** Wer eine
  Mail empfängt und löscht, bevor der nächste Lauf kommt, hat sie nie
  im Archiv. Das ist keine Lücke, die sich schließen lässt – aber eine,
  die dastehen muss, sonst liest sich »vollständig« falsch.

- [ ] **Der erste Seitenaufruf am Tag dauert im Browser rund 50
  Sekunden**, jeder weitere antwortet in Sekundenbruchteilen.
  **Vier Erklärungen sind gemessen und widerlegt:** die Trefferzahl
  (läuft über einen Covering-Index), der Virenscanner (Ausnahme sitzt
  richtig), ein großes Schreibprotokoll (es liegt keines dort) und der
  doppelte Sortierschlüssel (0,1 ms mit wie ohne).

  Nächster Schritt: morgens vor dem ersten Zugriff erst das Fenster,
  dann den Browser starten. Beide benutzen denselben Index – der
  Vergleich sagt, ob es an den Daten liegt oder am Dienst.

- [x] **Mails mit Datum in der Zukunft kleben oben in der
  Trefferliste.** Behoben in der 1.9.0 über eine eigene Spalte
  `sortdatum`: das Datum der Mail, höchstens aber der Zeitpunkt ihrer
  Aufnahme. Eine Mail kann kein Datum tragen, das nach ihrer
  Archivierung liegt.

  **Gemessen statt gebaut**, und das hat den naheliegenden Weg
  verworfen: `ORDER BY MIN(date, jetzt)` braucht keine Spalte, macht
  aber jeden Index unbrauchbar – an 600.000 Zeilen 78 ms statt 0,15.
  Mit eigener Spalte und eigenem Index bleibt es bei 0,15 ms, und die
  beiden Spam-Nachrichten rutschen von Rang 1 und 2 auf Rang 12.001.

  Angezeigt bleibt das echte Datum; auffindbar bleiben die Mails auch.

- [x] **Die Statusseite summiert die Mailgrößen über einen vollen
  Tabellenscan.** Behoben in der 1.9.0 durch einen Index auf `size`:
  SQLite liest dann nur noch den schlanken Index statt jeder Zeile mit
  allen Spalten. An 600.000 Zeilen gemessen 19 statt 46 ms – und das
  warm; beim ersten Aufruf am Tag entscheidet, wie viele Bytes von der
  Platte kommen.

- [ ] **`info` rechnet die Plattenbelegung über 590.000
  stat-Aufrufe.** Deshalb braucht der Befehl Minuten, während `pruefen`
  in Sekunden durch ist. Und **`info` deckelt die Kontoliste bei 40
  Zeilen**, ohne zu sagen, dass gekürzt wurde.

- [ ] **Ein Warten auf die Indexsperre sieht aus wie ein Hänger.** Ein
  `abrufen` stand nach der Bilanz still, bei 0,8 Minuten CPU in
  dreißig Minuten – es rechnete nicht, es wartete auf den Dienst, ohne
  eine Zeile Meldung. Strg+C wirkt dabei nicht, weil der Aufruf tief in
  SQLite steckt.

- [ ] **`--ordner` hebt die Ausschlussliste beim Abruf nicht auf.** Wer
  ausdrücklich einen Ordner nennt, hat entschieden – so steht es beim
  Einlesen von der Platte seit dem 07.09. richtig, beim Abruf nicht.
  Zwei Stellen, eine nachgezogen, die andere nicht.

- [ ] **Zeitangaben stehen in UTC statt in Ortszeit.** An mehreren
  Stellen der Ausgabe; in einem Archiv, aus dem Belege kommen, ist eine
  Uhrzeit, die um zwei Stunden danebenliegt, mehr als Kosmetik.

- [ ] **Protokolldateien unter Windows sind wegen der Codepage nicht
  durchsuchbar.** Die Konsole schreibt in der OEM-Codepage,
  `Tee-Object` reicht das durch – aus »Übergangen« wird »▄bergangen«.
  Am 07.10. hat das zu der Fehldiagnose »295.072 Mails sind verloren«
  geführt; die Meldung stand in jedem der achtzehn Läufe da.

- [ ] **Der Stückzahl-Deckel entwertet `--budget` bei der
  Texterkennung.** `BUDGET_DOKUMENTE = 30` deckelt jeden Lauf; die
  Begründung im Kommentar stammt von einer Messung mit siebzehn
  Sekunden je Dokument. Gemessen sind es jetzt 3,9.

- [ ] **Nachts läuft keine Texterkennung, obwohl der Rechner frei
  ist.** Der Dienst ruht von 17:10 bis 4:00, und in dieser Zeit
  passiert nichts – dabei wäre genau dann Platz für die wartenden
  Scans.

- [ ] **Wie viele Scans warten, sieht man nur über einen
  Schreibbefehl.** Es gibt keine lesende Auskunft darüber; wer
  nachsehen will, stößt einen Lauf an.

- [ ] **Doku-Änderungen laufen an der CI vorbei, obwohl Tests die Doku
  prüfen.** `paths-ignore` schließt `**.md` aus – also **jede**
  Markdown-Datei, nicht nur `docs/**`: auch README, CHANGELOG, TODO
  und CLAUDE.md. Begründet war das mit »An Text ändert sich durch
  einen Testlauf nichts«. Elf Testdateien lesen die Doku, und einige
  prüfen genau diese Dateien.

  Nachgemessen am 2026-11-04: Für den Commit, der diese Liste
  fortschrieb, lief kein einziger Test.

- [ ] **Die Importbilanz zählt neue Fundorte nicht.** Eine Mail, die in
  einem zweiten Ordner auftaucht, erscheint in keiner Zahl – obwohl der
  Fundort protokolliert wird.

- [ ] **Der Ladehinweis im Browser sagt »sucht«, auch wenn er
  anmeldet.**

- [ ] **Die Ausschlussliste lässt sich nur auf der Kommandozeile
  ändern.** Wer MailBurg über das Fenster benutzt – fast jeder –, kommt
  nicht an sie heran.

- [ ] **Die AppImage-Tests laufen im Windows-Lauf in einen Fehler
  statt übersprungen zu werden.** Fünf Tests führen das
  AppRun-Shellskript aus; unter Windows endet das in `WinError 193`.
  Ein fehlendes `skipUnless`, kein Programmfehler – aber es trägt zu
  einem Lauf bei, der ohnehin rot ist und deshalb keine Frage mehr
  beantwortet.

- [ ] **Die Testsuite ist unter Windows nicht grün.** Gemessen im
  breiten Lauf: 62 Meldungen `WinError 32`, jedes Mal beim Aufräumen
  eines `TemporaryDirectory` mit noch offener SQLite-Datei. Ein
  Testproblem, kein Programmfehler – aber deshalb blieb der
  `os.kill`-Fehler fünf Wochen unentdeckt.

  Der breite Lauf ist nur von Hand zu bekommen:

  ```bash
  gh workflow run Tests --ref main -f breit=true
  ```

### Aus dem zweiten Betriebstag der 1.9er-Reihe (2026-12-02)

Zwei Fassungen, beide aus Rückmeldungen – **keine davon aus einem
Test.**

- [x] **Das Vorladen des Suchindex wärmte die falsche Abfrage.** Es
  zählte ohne Rechteprüfung; die steht in MailBurg aber *in* der
  Abfrage und hängt an jede Zeile ein `EXISTS` über die Fundorte.
  Ohne Sicht wird diese Tabelle nie gelesen.

  An 595.480 Mails gemessen: 7,7 ms ohne, 318 ms mit Rechteprüfung,
  0,1 ms für die Trefferliste. **Die Liste ist billig, die
  Trefferzahl ist teuer** – sie prüft jede Zeile, während die Liste
  nach fünfzig Treffern aufhört. Auf dem Firmenserver wurden daraus
  90 Sekunden, während das Vorladen 0,4 meldete.

  **Damit ist der Befund vom 04.11. erklärt.** Die vier Erklärungen,
  die ich damals gemessen und widerlegt habe, wurden alle auf der
  Kommandozeile gemessen – wo es keine Benutzer und damit keine
  Rechteprüfung gibt. Vier Wochen lang die falsche Abfrage vermessen.
  *Messen ist nur dann besser als Raten, wenn man das Richtige
  misst.*

- [x] **Ein vorhandenes Archiv bekam »Mailarchiv« angehängt** – aus
  `~/Archiv/E-Mails` wurde `~/Archiv/E-Mails/Mailarchiv`. Gemeldet
  von joka63 aus einer frischen NixOS-Installation.

  **Der schwerere Teil stand nicht in der Meldung:** Dadurch war die
  Weiterverwenden-Frage unerreichbar, obwohl der Assistent sie auf
  seiner ersten Seite zusagt. Wer das nicht bemerkte, legte ein
  zweites, leeres Archiv im vollen an und stand vor einer Oberfläche
  ohne seine Mails.

  Stephans Einschätzung dazu – »ein Fehler, der jedem auf die Füße
  fallen könnte« – war besser als meine: Ich hatte auf die Umwege
  verwiesen und übersehen, wie das Ergebnis beim Anwender aussieht.

### Nur noch die rechte Spalte wechselt (2026-12-03, abends)

- [x] **Jeder Klick lud die ganze Seite neu – das war die Wurzel von
  allem.** Stephan: *»Das sieht dann jedes mal aus wie ein
  Sekundenbruchteil aus- und wieder angeschaltet und das ist nicht
  augenfreundlich und sieht nicht professionell aus!«*

  Maßstab ist MailStore, das die Mitarbeiter parallel nutzen: *»Die
  linke Seite bleibt an der Position stehen … und das Fenster auf
  der rechten Seite ist fix.«* Genau so verhält sich die
  Weboberfläche jetzt: Beim Klick wird nur die `.vorschau`
  ausgetauscht, links wird nichts angefasst.

  **Die Links bleiben echte Links.** Strg-Klick, Mittelklick,
  Umschalt, kein JavaScript, Fehler beim Holen oder eine abgelaufene
  Anmeldung – jedes Mal die volle Seite wie bisher. Abgefangen wird
  nur der schlichte Linksklick.

- [x] **Zwei Folgefehler, beide vorher unsichtbar.** Der Vorschau
  fehlte `position: sticky` (seit es sie gibt), und der Browser
  übertrug ihre Rollposition von der vorigen Mail auf die neue.
  Beides fiel erst auf, als die Liste stehenblieb. *Eine Korrektur,
  die einen Mangel aufdeckt, hat ihn nicht verursacht – aber für den
  Anwender sieht es genauso aus.*

- [x] **Der Testtreiber prüft das Skript durch Ausführen**, 17 Fälle
  mit `node`. Neu geschrieben statt geflickt – und dabei fiel ein
  Fehler im Treiber selbst auf: Einem Attrappen-Element fehlte eine
  Methode, prompt meldete ein Fall 0 statt 1.

### Die Trefferliste sprang beim Öffnen eines Anhangs nach oben (2026-12-03)

- [x] **Dem Anhang-Link fehlte `download`.** Stephan: *»wenn ich dann
  auf die rechte Seite klicke, weil dort eine pdf drin ist, die öffnen
  möchte, dann scrollt die linke Leiste wieder ganz nach oben«* – bei
  595.000 Mails und fünfzig Treffern je Seite sucht man seine Stelle
  danach von Hand wieder.

  Der Browser hielt den Link für eine Navigation: Er verließ die
  Seite, fragte den Anhang ab, bekam `Content-Disposition:
  attachment` und lud doch nur herunter. **Die Reise war umsonst,
  aber die Seite war durch sie hindurch.**

  *Dass es so gemeint war, stand im eigenen Skript:* Es zeigt
  »MailBurg sucht …« bei jedem Klick auf einen eigenen Link, **außer
  bei einem mit `download`**. Die Ausnahme war vorgesehen, die
  Anhänge haben das Attribut nur nie bekommen – weshalb der Hinweis
  dort auch unnötig aufblitzte.

  **An der Funktion ändert sich nichts:** Ein Anhang kommt ohnehin
  immer als Download, der Dienst setzt `attachment` und
  `application/octet-stream`.

- [x] **Und der Klick auf einen Treffer hält jetzt auch die Stelle –
  genau.** Stephans Begründung, warum eine Sprungmarke allein nicht
  reicht: *»Ich suche von einen Kunden eine Mail, finde aber bei der
  Suche 40 Mails, dann möchte ich auf der linken Seite immer sehen in
  welcher Mail ich mich befinde um dann die nächste zu nehmen und so
  chronologisch vorzugehen!«* Wer so arbeitet, braucht die Nachbarn
  in **beide** Richtungen; eine Marke zöge den Treffer nach oben.

  **Zwei Lagen:** ohne JavaScript die Sprungmarke, mit JavaScript die
  genaue Stelle aus `sessionStorage`. Ein Browser ohne Skripte
  verliert die Genauigkeit, nicht die Funktion.

  **Die Begründung hat einen zweiten Mangel mitgefunden:** Wer den
  untersten sichtbaren Treffer anklickt, bekommt ihn mit der genauen
  Stelle zwar zurück – aber halb abgeschnitten, und die Markierung
  sieht man nicht. Das Skript rückt ihn deshalb hinterher ins Bild,
  mit `block: "nearest"`. *Nach dem Was zu fragen hätte »ja, exakt«
  ergeben; nach dem Warum zu fragen hat mehr gefunden.*

  Geprüft wird das Skript durch **Ausführen** (`node`), nicht durch
  Suchen im HTML – `tests/skript_ausfuehren.js`.

- [x] **»Als Datei speichern (.eml)« hatte denselben Mangel**, an
  beiden Stellen, an denen der Knopf steht. **Nicht** dagegen »Im
  Mailprogramm öffnen«: Der liefert absichtlich `inline` aus, damit
  das Betriebssystem die Mail an Outlook oder Thunderbird übergibt –
  ein `download` hätte dort genau den Zweck zerstört. *Eine pauschale
  Korrektur hätte eine Funktion kaputtgemacht, um eine andere zu
  reparieren.*

- [x] **Nur die Weboberfläche ist betroffen.** Stephan: *»Das ist
  aber nur bei der Browser-Lösung so.«* Im Fenster ist die
  Trefferliste ein Qt-Element, das seine Stelle behält. Das ist
  zugleich der Maßstab: Wer beide Fassungen benutzt, erwartet im
  Browser, was er im Fenster kennt.

- [x] **Die Rückfrage hat die Korrektur gerettet.** Stephans erste
  Beschreibung war mehrdeutig; ich habe gesagt, wie ich sie verstehe,
  statt loszubauen. Die Antwort nannte einen anderen Ablauf als den
  angenommenen – beim Raten hätte ich nur die Trefferzeilen angefasst
  und den Anhang-Link übersehen, also genau die Stelle, um die es
  ging.

### Die Trefferliste war nicht mehr sortiert (2026-12-03)

- [x] **Ein Regressionsfehler der 1.9.0, zwei Tage im Betrieb
  unbemerkt.** Stephan: *»Warum sind bei der Suche die Mails nicht
  mehr chronologisch aufgeführt?«* Nachgesehen: von 595.701 Mails
  hatten **221** ein Sortierdatum – genau die, die nach der
  Aktualisierung neu hereinkamen.

  **Die Ursache hängt an einer Eigenheit von Pythons `sqlite3`:** Es
  eröffnet eine Transaktion nur vor `INSERT`, `UPDATE` und `DELETE`,
  nicht vor DDL. Nachgestellt – nach `ALTER TABLE` ist
  `in_transaction` falsch, nach dem `UPDATE` wahr. Die Spalte war also
  festgeschrieben, während das Füllen noch lief; der Dienstneustart am
  01.12. fiel in dieses Fenster und rollte nur das Füllen zurück.

  **Und die Prüfung sah auf die Spalte, nicht auf ihren Inhalt.** Die
  war da, also lief das Füllen nie wieder an. Ein einmaliger Abbruch
  war endgültig – ohne Fehlermeldung, ohne zweite Chance.

  **Behoben über einen Vermerk, der in derselben Transaktion
  entsteht:** Bricht es ab, ist auch die Spalte wieder weg und alles
  läuft erneut. *Der Vermerk, nicht die Spalte, ist das Zeugnis.*

  **Nachgefüllt am selben Abend**, mit angehaltenem Dienst:
  `(595702, 591645) 194 Sekunden`. Das ist die ehrliche Zahl für
  dieselbe Arbeit, die am 01.12. wie ein Hänger aussah – sie ersetzt
  die 0,7 Sekunden aus dem Spielzeugdatensatz. *Die Lehre war nie
  »keine Zahlen nennen«, sondern »keine Zahlen aus Daten, die nicht
  aussehen wie die Wirklichkeit«.*

  **4.057 Mails blieben ohne Sortierdatum**, und das ist richtig: Sie
  tragen keine `Date:`-Kopfzeile. Nebenbei belegen sie am Objekt,
  warum der Vermerk nötig ist – eine Prüfung auf »ist die Spalte
  leer?« fände bei jedem Start 4.057 offene Zeilen und würfe das
  194-Sekunden-`UPDATE` wieder an.

  **Was daraus zu lernen war:** Eine Migration, die Minuten dauert,
  muss den Abbruch als Normalfall einplanen – nicht als Ausnahme.
  Niemand wird minutenlang vor einem scheinbar hängenden Server
  warten, ohne irgendwann Strg-C zu drücken; dass er es tut, ist
  vorhersehbar und gehört in den Entwurf.

  **Und dass die Prüfung diesmal eine Messung war**, keine
  Code-Lektüre. Zwei Zahlen aus der laufenden Datenbank –
  `COUNT(*)` und `COUNT(sortdatum)` – klärten in einem Zug, was aus
  dem Quelltext heraus nicht zu sehen war. Dieselbe Lehre wie am
  02.12., nur einen Tag später angewandt statt vier Wochen.

- [x] **Nebenbefund: Eine gescheiterte Indexprüfung ließ die Datenbank
  offen.** Wirft das Einrichten, gibt es kein Objekt mehr, an dem
  jemand `close()` rufen könnte. Unter Windows ist eine offene
  SQLite-Datei gesperrt – aus dieser Ecke kamen die `WinError 32` beim
  Aufräumen der Testordner.

### Aus dem Einrichten auf dem Firmenserver (2026-12-01)

Die 1.9.0 ging am Vormittag heraus, mittags wurde sie auf dem
Firmenserver eingespielt – und der Nachmittag bestand aus dem, was
dabei schiefging. **Alles behoben in der 1.9.1 am selben Tag.**

- [x] **Die Migration sperrte den Dienst, ohne es zu sagen.** Das
  Nachtragen der Sortierspalte läuft beim ersten Start nach dem
  Update und hält dabei die Datenbank. Bei 7,26 GB dauert das
  Minuten; die Weboberfläche meldete »timed out«, die Zugänge
  »database is locked«, und von außen sah das aus wie ein kaputter
  Server.

  **Die Zahl im CHANGELOG war schuld.** Dort stand »eine knappe
  Sekunde« – gemessen an einer Tabelle mit acht Spalten und 140 MB
  auf lokaler NVMe. *Ein Testdatensatz, der nicht aussieht wie die
  Wirklichkeit, misst sie nicht*, und eine daraus gewonnene Zahl
  weiterzugeben ist schlimmer als keine: Sie verleitet dazu, im
  laufenden Betrieb zu aktualisieren. Entfernt, mit Hinweis
  ersetzt.

- [x] **Eine eingerichtete Einstellung ließ sich im Fenster nicht
  mehr ändern.** Die Prüfliste war als Mängelliste gebaut: kein
  Mangel, kein Knopf. Wer den Abruf einmal eingerichtet hatte, kam
  an den Dialog nicht mehr heran – und dort steckte die neue
  Einstellung der 1.9.0. Geholfen hat ein Registry-Block in
  PowerShell. Stephans Vorgabe: *»Und es muss in der GUI
  erscheinen, nicht über das Terminal!«*

- [x] **Das Vorladen des Suchindex hat eine eigene Zeile.** Vorher
  die dritte Frage im Abruf-Dialog. Es gehört ohnehin nicht dorthin:
  Gelesen wird der Suchindex, und den gibt es auch auf einem Server,
  der seine Post von anderswo bekommt.

- [x] **»Yes« und »No« in einem deutschen Programm.** Die
  Qt-Standardknöpfe werden nur mit geladener Übersetzung deutsch –
  das tat seit dem 30.08. allein `ui/app.py`, während das
  Einrichtungsfenster sich seine eigene `QApplication` baute. Dieselbe
  Klasse wie das Wappen, der doppelt geöffnete Anhang und die
  AppStream-Datei: zwei Wege, einer nachgezogen, der andere nicht.

  Betroffen waren auch die Werkzeuge, und dort war es mehr als
  Kosmetik: `lesbarkeit.py` maß »Cancel« statt »Abbrechen«.

**Offen bleibt die Messung:** Ob die halbe Minute beim ersten
Seitenaufruf am Dateisystem-Cache liegt, sagt die Vorladezeile im
Ereignisprotokoll ab dem 02.12. Die erste Messung (0,4 s) war warm
und damit wertlos.

### Aus dem Durchlauf unter GuideOS (2026-11-25)

MailBurg wird Bestandteil von GuideOS. Zur Probe hat Stephan es in
einer frischen VM aus dem `.deb` installiert, eingerichtet und am Ende
wieder entfernt – **also einmal den ganzen Weg eines Anwenders, der
das Programm nicht kennt.**

**Alle Befunde sind in der 1.9.0 behoben.** Zwei davon fielen erst
beim Aufräumen auf – auf einem Weg, den in diesem Projekt noch nie
jemand gegangen ist. Daraus folgt für künftige Durchläufe: *Das
Deinstallieren gehört zum Test.*

- [x] Ein ausgegrauter Menüeintrag nannte seinen Grund nicht. Drei
  graue Zeilen untereinander im Menü *Post*, zwei völlig verschiedene
  Ursachen (leere Warteschlange / Privatarchiv), und der Grund stand
  nur im Statustipp. Jetzt steht er im Text des Eintrags.
- [x] »Ein Konto namens X gibt es nicht« nannte nicht, welche es gibt.
- [x] Die Kommandozeile konnte die bekannten Archive nicht nennen –
  dafür gibt es jetzt `mailburg archive`.
- [x] Der Nachrüstdialog verlangte `pypdf`, obwohl poppler denselben
  Zweck erfüllt. Aufgefallen durch die Frage des GuideOS-Admins, wofür
  die *Recommends* da seien; `poppler-utils` steht seitdem unter
  `Depends`.

**Offen bleibt der zweite Durchlauf:** Anfang Dezember, nach dem
Release, in einer frischen VM – geprüft wird das `.deb`, nicht der
Quelltext. Die VM ist inzwischen leer.

### Älteres

- [ ] **Der Import nutzt die Kerne nicht aus – gemessen 1,5 von 12.**
  Am 06.10.2026 an einem Windows Server mit zwölf logischen Kernen,
  mitten im Einlesen von 80.000 Mails:

  ```
  Kern 1: 75 %   Kern 2: 44 %   Kern 4: 19 %
  die übrigen neun: 0–6 %       Gesamt: 13 %
  ```

  **Weder Platte noch CPU sind dabei am Anschlag** (`PercentIdleTime`
  der Platte: 64). Es dauert trotzdem – der Lauf hängt an einem Kern.

  Vermutet, **nicht belegt**: `SCHWELLE_PARALLEL` schickt nur Mails ab
  24 KB in den Prozesspool; kurze Geschäftspost erledigt der
  Hauptprozess allein. Dazu kommt, dass Ablage, Journal und Index
  seriell geschrieben werden – der Pool kann noch so schnell liefern,
  wenn der Hauptprozess nicht nachkommt.

  **Vor jeder Änderung messen, woran es wirklich liegt.** Die Schwelle
  zu senken wäre der naheliegende Griff und könnte alles langsamer
  machen: Eine kleine Mail an einen anderen Prozess zu schicken kostet
  mehr, als sie dort zu zerlegen. Das steht so im Modulkopf von
  `core/importer.py` und war schon einmal gemessen.

  Relevant wird es bei großen Beständen: 827.000 Mails auf einem
  Server, der zu neunzig Prozent brachliegt.

- [ ] **Zwei Kontonamen mit demselben Umlaut können verschieden sein.**
  Gemessen am 06.10.2026: »Stephan Rösner« einmal mit 26 und einmal mit
  27 Zeichen, beide am Bildschirm nicht zu unterscheiden. Das »ö« lässt
  sich als ein Zeichen speichern (U+00F6, NFC) oder als »o« plus
  kombinierendes Trema (NFD) – Windows und Qt liefern NFC, macOS-Pfade
  und manche Zwischenablagen NFD.

  Wer einen Namen einmal tippt und einmal aus einem Dokument kopiert,
  bekommt **zwei Postfächer, die gleich heißen**. Der Einlesedialog
  warnt vor »firma« gegen »Firma«, aber nicht vor diesem Fall –
  `casefold()` normalisiert die Kodierung nicht.

  Zu tun: in `_kontowarnung()` (`ui/einlesen.py`) vor dem Vergleich
  `unicodedata.normalize("NFC", …)` anwenden, dazu ein Test. **Nicht**
  die gespeicherten Namen umschreiben – der Kontoname steht im Journal.

  Für den MailStore-Import vom Oktober 2026 folgenlos: Die Namen dort
  sind alle ASCII (»mueller (Mailstore)«, »schmidt«). Es trifft jeden,
  der Klarnamen mit Umlauten vergibt.

- [ ] **Die Testsuite ist unter Windows nicht grün, und das verdeckt
  echte Befunde.** Gemessen am 05.10.2026 im breiten Lauf
  (`workflow_dispatch` mit `breit=true`): 2162 Tests, **38
  Fehlschläge und 39 Fehler**. Davon **62 Meldungen `WinError 32`** –
  „The process cannot access the file because it is being used by
  another process", jedes Mal beim Aufräumen eines
  `TemporaryDirectory`, in dem noch eine SQLite-Datei offen ist.

  **Das ist ein Testproblem, kein Programmfehler**: Windows gibt eine
  offene Datei nicht zum Löschen frei, Linux schon. Ein Test, der ein
  Archiv anlegt und das Verzeichnis wegräumen lässt, ohne vorher
  `close()` zu rufen, läuft hier durch und dort nicht.

  **Warum es trotzdem oben steht:** Ein Lauf, der ohnehin rot ist,
  beantwortet keine Frage mehr. Der echte Windows-Befund vom 05.10.
  (`os.kill` an der Sperrdatei) stand fünf Wochen unentdeckt in
  genau diesem Rauschen. Solange das so bleibt, ist der wöchentliche
  Montagslauf für Windows wertlos.

  Zu tun: die betroffenen Tests durchgehen und das Archiv schließen,
  bevor das Verzeichnis fällt – `addCleanup` in der richtigen
  Reihenfolge. Betroffen sind unter anderem `test_index_fassung`,
  `test_quellen`, `test_zurueckspielen`, `test_regeln`,
  `test_sicherungsort`, `test_zeitplan_zustand`.

  Prüfen lässt sich das nur dort:

  ```
  gh workflow run Tests --ref main -f breit=true
  ```

- [ ] **Der MailStore-Umzug ist eingelesen – jetzt kommt der Nachweis.**
  Am 07.10.2026 stand das Archiv bei **589.058 Mails** (170,4 GB roh,
  106,9 GB auf Platte, Journal 589.696 Einträge). Die siebzehn Läufe
  der Nacht brauchten 5 h 19 min: 451.985 Dateien gelesen, 444.086
  aufgenommen, 7.899 als Dublette erkannt, kein Fehlschlag. Die
  Hash-Kette ist unversehrt.

  **Offen ist die Vollständigkeit, und die ist nicht gemessen.**
  MailStore meldete 827.198 Mails; im Archiv stehen 589.058. Die
  Differenz muss benannt sein, bevor das alte Archiv gelöscht wird:

  - Wie viele EML-Dateien lagen tatsächlich in den Exportordnern?
    `Get-ChildItem … -Recurse -Filter *.eml | Measure-Object` – erst
    diese Zahl sagt, ob MailBurg alles gelesen hat oder MailStore
    weniger herausgegeben hat, als es zählte.
  - **Liegen Exporte außerhalb von `Downloads\admin`?** Die
    Defender-Quarantäne nannte `Downloads\mueller\…`, eingelesen wurde
    aus `Downloads\admin\mueller (MailStore)\…`. Zwei Orte, und nur der
    zweite ist eingelesen.
  - »Übergangen« steht in keinem der siebzehn Läufe. Papierkorb, Spam
    und Entwürfe waren also gar nicht im Export – plausibel, weil
    MailStore sie standardmäßig nicht archiviert, aber ungeprüft.

  **Zwei Mails fehlen, und die Ursache ist nicht geklärt.** Einträge
  70763 und 70764, Postfach `mueller@…`, INBOX, aufgenommen am
  02.10.2026 um 13:59:05 UTC – beide in derselben Sekunde, beide vom
  selben Absender, beide mit Anhang. Der Defender war es nicht (kein
  Ereignis am 02.10.), der Serverumzug vom 05.10. auch nicht, denn die
  Dateien hätten drei Tage vorher längst am Platz gelegen. In der
  INBOX des Postfachs liegen sie nicht mehr.

  **Und erst danach die Exporte auf C: löschen.** Ein Archiv, aus dem
  etwas fehlt, sieht genauso aus wie ein vollständiges.

- [ ] **`info` rechnet die Plattenbelegung über eine halbe Million
  Einzelabfragen.** `store.disk_usage()` summiert `st_size` über
  `rglob("*.eml.*")` – bei 589.058 Mails sind das ebenso viele
  `stat()`-Aufrufe für eine Zeile Anzeige. Gemessen am 07.10.2026 auf
  Windows Server 2025: `mailburg info` lief mehrere Minuten, während
  `mailburg pruefen` das komplette Journal mit 589.696 Einträgen in
  Sekunden durchgeht.

  Die Größe jeder Mail steht im Journal (`size`). Entweder von dort
  nehmen oder die Zeile auf Wunsch weglassen. **Vorher messen, welcher
  Anteil wirklich auf `disk_usage()` entfällt** – `index.statistics()`
  läuft über dieselbe Ausgabe und ist nicht gemessen.

- [ ] **`info` deckelt die Kontoliste bei 40 Zeilen.** Gezeigt werden
  höchstens 40 Konto/Ordner-Paare, darunter »… und N weitere«. Am
  Geschäftsarchiv sind es 1.086 Paare: Die Ausgabe endete mitten im
  zweiten von achtzehn Konten und sagte über sechzehn nichts.

  Gebraucht wird eine Zusammenfassung je Konto – `index.account_totals()`
  gibt es schon – und die Ordnertiefe erst auf Wunsch, etwa
  `info --ordner`. Für das Übernahmeprotokoll war die Kontoliste genau
  die Angabe, die fehlte.

- [ ] **Aus einem Suchordner heraus die Maske vorfüllen.** Von joka63
  gemeldet (22.09.2026): Wer im Dialog *Suchordner bearbeiten* auf
  »Ausführlich suchen« geht, erwartet die Felder gefüllt – gefüllt mit
  dem, was im gespeicherten Suchausdruck steht. Heute stehen sie leer da.

  **Er hat es selbst gebaut und war mit der Lösung unzufrieden:** Sie
  legte die Feldwerte zusätzlich in einem eigenen Wörterbuch ab, also
  doppelt neben dem Ausdruck. Sein Vorschlag stattdessen: die
  **Umkehrfunktion zu `search.maske.ausdruck()`** – Ausdruck hinein,
  Felder heraus. Das ist richtig, und sein Einwand gegen die doppelte
  Ablage auch: Zwei Quellen für dieselbe Sache laufen auseinander.

  **Die Falle steckt woanders, und sie ist die eigentliche Arbeit:** Die
  Umkehrung ist nicht vollständig möglich. Die Maske kennt jedes Feld
  genau einmal, ein Suchausdruck darf dasselbe Wort aber mehrfach
  enthalten (`von:a von:b`), und von Hand geschriebene Ausdrücke können
  Dinge enthalten, für die es kein Feld gibt.

  **Was dann passiert, muss vor dem Bauen entschieden sein.** Wird die
  Maske mit OK geschlossen, schreibt sie den Ausdruck neu – und alles,
  was sie nicht abbilden konnte, wäre stillschweigend weg. An einem
  Suchordner, den jemand sich zurechtgelegt hat, ist das kein
  Schönheitsfehler mehr.

  **Die Lösung kommt von joka63 (23.09.2026) und ist besser als meine
  beiden Vorschläge:** Den Knopf *Ausführlich …* nur anbieten, wenn der
  Ausdruck sich in Felder umwandeln lässt – sonst ausgrauen.

  Meine Vorschläge (Rest im Freitextfeld lassen; oder warnen und nichts
  überschreiben) verlangen beide, dass der Anwender einen Sonderfall
  versteht. **Seine macht den Sonderfall unmöglich:** Wo die Umwandlung
  nicht geht, gibt es den Weg gar nicht.

  Seine Beobachtung dahinter trägt das: *»Ein GUI-Nutzer wird die
  Suchausdrücke in der Regel mit der Maske erstellen. Ein Power-User,
  der eigene Suchausdrücke mit dem Texteditor erstellt, kann dann auch
  auf die Maske verzichten.«* Die Rundreise ist für den Maskenweg
  vollständig – sie ist es nur für von Hand Geschriebenes nicht, und
  dort braucht sie niemand.

  **Ein ausgegrauter Knopf muss sagen, warum.** Sonst hält man ihn für
  kaputt. Dazu gehört ein Tooltip in der Art: »Dieser Suchausdruck
  lässt sich in der Maske nicht abbilden – bearbeiten Sie ihn direkt im
  Feld darüber.«

  Abzusichern mit einer Rundreise in beide Richtungen:
  `felder(ausdruck(x)) == x` für jede Kombination, die die Maske
  erzeugen kann, und `ausdruck(felder(y)) == y` für jeden Ausdruck, den
  `felder()` als umwandelbar meldet. Der zweite Test ist der
  wichtigere: Er ist die Zusage, auf die sich der Knopf verlässt.

- [ ] **Fedora 45 ersetzt den GNOME-Schlüsselbund durch »oo7«.** Von
  joka63 vorgewarnt (22.09.2026), er betreibt MailBurg in einer
  Fedora-Toolbox.

  MailBurg spricht über das Paket `keyring` mit der
  Secret-Service-Schnittstelle auf D-Bus. Solange oo7 dieselbe
  Schnittstelle bedient, ändert sich am Zugriff nichts – **geprüft ist
  das aber nicht.**

  Eine Stelle ist sicher betroffen: `accounts._secretservice_anbieter()`
  erkennt den Dienst am Prozessnamen und kennt nur `ksecret`, `kwallet`
  und `gnome`. oo7 fiele auf das allgemeine »Schlüsselbund« zurück. Das
  ist kein Fehler, macht die Meldung bei zwei laufenden Diensten aber
  weniger hilfreich – und genau die hat am 07.09. und 16.09. Stunden
  gespart.

  Zu klären, sobald jemand Fedora 45 hat: Kommen Passwörter an, die
  unter dem alten Dienst abgelegt wurden? Verhält sich ein gesperrter
  Schlüsselbund gleich? joka63 wäre der naheliegende Tester.

- [ ] **Volltextsuche im Handbuch – und das Handbuch dafür ausbauen.**
  Stephans Wunsch vom 22.09.2026: Im Hilfefenster soll man suchen
  können.

  **Nur im Handbuch, nicht im Repo.** Ein Häkchen »auch in den
  Anleitungen suchen« war zuerst angedacht und wurde am selben Abend
  verworfen: `docs/` ist gar nicht mitinstalliert – `pyproject.toml`
  nimmt nur `mailburg*` mit. Auf dem Entwicklungsrechner liegen die
  Dateien im Repo-Ordner und wären durchsuchbar, bei jedem anderen
  Anwender gäbe es nichts. Genau die Sorte Falle, die an diesem Tag
  schon zweimal zugeschnappt hat: Etwas läuft, weil hier zufällig mehr
  da ist als anderswo.

  Stephans Entscheidung stattdessen: **das Handbuch gezielter ausbauen**
  und von dort für Vertiefungen ins Repository verlinken.

  **Zu bauen ist die Suche über alle Kapitel.** Sie liegen als Text im
  Programm (`hilfe.py`), eine `Suchleiste` gibt es bereits für die
  geöffnete Nachricht – die sucht aber nur im angezeigten Kapitel.
  Gebraucht wird ein Feld über der Kapitelliste, darunter die Treffer
  mit Kapitelnamen und Textausschnitt, ein Klick springt hin. Die
  Fundstelle hervorheben, sonst sucht man im Kapitel weiter.

  **Wo das Handbuch dünn ist**, am 22.09.2026 ausgezählt: **OAuth2 kommt
  genau einmal vor** – ausgerechnet bei dem Thema, an dem
  Microsoft-Nutzer sonst gar nicht weiterkommen, denn dort gibt es
  keinen anderen Weg ins Postfach. Der Zeitplan steht zweimal da. Beides
  hat eine vollständige Anleitung in `docs/`, aber kein eigenes Kapitel.

  **Und Verweise ins Repository gibt es bisher keinen einzigen.** Die
  Adresse steht als `QUELLTEXT_URL` in `mailburg/__init__.py` und gehört
  nicht verstreut hingeschrieben.

- [ ] **Aus dem Handbuch direkt zum Menüpunkt springen.** Stephans
  Wunsch vom 22.09.2026: Wo das Handbuch ein Fenster beschreibt, soll
  man es von dort aus **öffnen** können – nicht erst lesen, schließen
  und suchen.

  Heute steht im Text »*Post → Ist alles im Archiv? …*« als Wegangabe.
  Wer davorsitzt, muss die Hilfe zuklappen und den Weg nachlaufen.

  **Das Muster ist schon da:** Das Handbuch nutzt interne Links für
  Kapitelsprünge (`<a href="#abrufen">`), und `QTextBrowser` meldet
  jeden Klick über `anchorClicked`. Zu bauen wäre ein eigenes Schema –
  etwa `aktion:abgleich` –, das die passende Aktion des Hauptfensters
  auslöst.

  Zwei Dinge sind dabei zu klären, bevor jemand anfängt: Das
  Hilfefenster darf das Hauptfenster **nicht** von sich aus anfassen –
  besser ein Signal, das dort ankommt, wo die Aktionen liegen. Und ein
  Link, dessen Ziel es nicht gibt, muss auffallen: Ein Wächtertest
  sollte jede `aktion:`-Adresse im Handbuch gegen die wirklich
  vorhandenen Aktionen halten. Sonst zeigt er eines Tages ins Leere,
  und es merkt niemand – wie der Menüpunkt, der bis heute ungeprüft im
  Handbuch fehlen konnte.

- [ ] **»Suchsprache …« sagt niemandem etwas.** Der Menüpunkt unter
  *Hilfe* springt ins Kapitel *Suchen* und meint die Syntax der Suche –
  `von:müller`, `betreff:"offene posten"`, `jahr:2025`, `-werbung`.

  **Stephan hat am 22.09.2026 gefragt, was damit gemeint ist** – der
  Autor des Programms. Und auf Nachfrage genauer: *»Suchsprache, da
  verstehe ich Deutsch oder Englisch.«*

  **Der Name führt also nicht nur ins Unklare, sondern auf eine falsche
  Fährte.** Man erwartet eine Spracheinstellung und findet Suchsyntax.
  Das ist schlimmer als ein unverständlicher Name: Bei dem klickt man
  vielleicht aus Neugier, beim irreführenden sucht man die
  Spracheinstellung anderswo weiter – und findet sie nicht, weil es sie
  nicht gibt.

  Der Nachbar im selben Menü heißt »Was das Journal ist …« und erklärt
  sich von selbst. **Stephans Vorschläge, beide besser als
  meine: »Suche in Mails …« oder »Suche im Archiv …«** – unter *Hilfe*
  liest sich beides von selbst als »Hilfe zum Suchen«.

  **Für »im Archiv« spricht mehr:** MailBurg durchsucht nicht nur
  Mailtexte, sondern auch Anhänge bis in eingescannte PDF hinein – »in
  Mails« wäre zu eng und ließe ausgerechnet eine der Stärken aus. Und
  »Archiv« ist der Begriff, den das Programm durchgehend benutzt:
  Titelleiste, Menü *Archiv*, *Archiv prüfen*.

  Mitzuziehen sind die Fehlermeldung bei null Treffern (»F1 erklärt die
  Suchsprache«), `mailburg suchhilfe` auf der Kommandozeile,
  `docs/oberflaeche.md` und das Handbuch selbst – dort heißt das Kapitel
  schlicht »Suchen«, das ist in Ordnung.

- [ ] **Die Sprache wählbar machen – Einrichtung, Programm, Browser.**
  Stephan am 02.10.2026: ob man sie einstellen kann, »bei der
  Einrichtung, Administration, im Programm als Nutzer und im Browser«.
  Heute geht das nirgends. Als Wunsch vorgemerkt, nicht als nächster
  Schritt – er hat ihn selbst »für später« eingeordnet.

  **Stand heute: keine Zeile Übersetzungsgerüst.** Keine `.ts`, keine
  `.po`, kein `gettext`, kein `tr()`. Jeder Text steht fest im Code, und
  `ui/app.py` zwingt sogar Qts eigene Knöpfe auf Deutsch, mit
  Begründung: *»Das Programm ist von Grund auf deutsch, seine Meldungen
  sind es und die Suchsprache auch. Englische Knöpfe daneben wären kein
  Entgegenkommen, sondern ein Bruch.«* Das gilt weiterhin – es ist das
  Argument *für* eine vollständige Übersetzung, nicht gegen eine.

  **Der Umfang, gezählt statt geschätzt** (nur Textstellen mit Umlaut,
  die echte Zahl liegt höher): `ui/` ~1170, `core/` ~870,
  Kommandozeile ~470, `server/` ~260.

  **Der harte Teil sind nicht die Knöpfe, sondern die Suchsprache.**
  `von:`, `betreff:`, `anhang:`, `jahr:` stehen in gespeicherten
  Suchordnern und in jeder Anleitung. Ein englisches `from:` müsste
  **zusätzlich** gelten, niemals ersetzend – sonst bricht jeder
  gespeicherte Suchordner, und zwar still: Der Ausdruck bleibt gültig,
  findet aber nichts mehr. Siehe auch den Punkt zu »Suchsprache …«
  weiter oben, wo Stephan genau diese Doppeldeutigkeit aufgefallen ist.

  **Womit anzufangen wäre: der Weboberfläche.** Sie ist mit Abstand die
  kleinste, in sich abgeschlossen, und dort sitzen die Leute, die nichts
  installiert haben und nichts entscheiden – Mitarbeiter, die suchen und
  lesen. Wer das Archiv betreut, benutzt ohnehin Fenster und
  Kommandozeile.

  **Nicht anfangen ohne Anlass.** Eine halb übersetzte Oberfläche ist
  schlechter als eine konsequent deutsche, und die Anleitungen wären
  weiterhin deutsch. Gebraucht wird ein konkreter Mensch, der kein
  Deutsch kann – dann steht auch fest, welche Sprache zuerst.

- [ ] **Ein Postfach, in dem nichts mehr ankommt, sollte auffallen.**
  Am 2026-09-22 im Abgleich sichtbar geworden: Zwei von sechs
  Postfächern lieferten für »älter als 3 Monate« exakt dieselbe Zahl
  wie für »älter als 6 Monate« – 754 und 185. Dort war seit spätestens
  März keine einzige Nachricht mehr liegen geblieben.

  Die Ursache war harmlos (eine Weiterleitung mit Löschen), aber
  dieselbe Beobachtung passt auf einen abgelaufenen Zugang, ein
  stillgelegtes Konto oder einen Abruf, der seit Wochen scheitert.
  **Und das Archiv sieht dabei kerngesund aus:** Der Bestand ist
  vollständig, die Prüfung meldet »alles in Ordnung«, das Postfach ist
  gut gefüllt. Nur kommt nichts mehr dazu.

  MailBurg kennt das Datum der jüngsten Mail je Postfach; »seit sechs
  Monaten nichts Neues« ist daraus ablesbar. Zu klären wäre, wo es
  hingehört – in die Abrufmeldung, in den Abgleich oder in die
  Postfachliste – und ab wann es auffällig ist. Ein Postfach, das
  bewusst ruht, darf nicht jedes Mal mahnen.

- [ ] **Der Assistent fragt nicht, wie das Archiv heißen soll.** Es gibt
  kein Namensfeld. Der Name entsteht aus dem Ordnernamen – seit dem
  2026-09-22 immerhin aus dem, den der Anwender selbst gewählt hat, und
  nicht mehr aus dem angehängten Vorgabeordner.

  Das ist die halbe Antwort. Stephans Satz dazu am 2026-09-22: *»Wenn
  ich ein neues Archiv anlege, z. B. GmailArchiv, dann will ich auch,
  dass dort die Mails landen.«* Ein eigenes Feld wäre die ganze.

  Dazu gehört: **Umbenennen geht bis heute gar nicht.** Weder ein
  Befehl noch ein Feld. Wer sich beim Anlegen vertippt, lebt damit –
  oder legt das Archiv neu an und spielt zurück.

- [ ] **Der angehängte Unterordner geschieht stillschweigend.** Wer
  einen nicht leeren Ordner wählt, bekommt `…/Mailarchiv` darunter.
  Der Grund ist gut – ohne ihn macht ein Fehlklick das halbe
  Benutzerverzeichnis zum Archiv –, aber der Pfad im Feld ändert sich
  lautlos. Wer gerade tippt, sieht es nicht.

  Am 2026-09-22 war genau das die Ursache dafür, dass zwei Archive
  ineinander landeten. Der zweite Teil ist seitdem abgefangen (ein
  Archiv im Archiv wird abgelehnt), der erste nicht: Es gehört ein
  sichtbarer Hinweis dazu, *bevor* angelegt wird.

- [ ] **Den IMAP-Server aus der Mailadresse vorschlagen.** Wer
  »…@gmail.com« einträgt, muss heute wissen, dass der Server
  `imap.gmail.com` heißt. Am 2026-09-21 an einem echten Versuch
  aufgelaufen: eingetippt war `imap.google.com`, und die Meldung lautete
  »Der Name oder der Dienst ist nicht bekannt«.

  **MailBurg kennt die Anbieter längst** – in `ui/assistent.py._rat()`
  steht eine Liste mit gmail, google, gmx, web.de, outlook und
  office365. Sie greift nur an der falschen Stelle: erst, *nachdem* der
  Server die Anmeldung abgelehnt hat. Kommt gar keine Verbindung
  zustande, nützt sie nichts.

  Zu bauen wäre: Beim Verlassen des Adressfeldes den passenden Server
  und Port eintragen, sofern die Felder noch leer sind. Und bei Gmail
  und Outlook gleich dazusagen, dass ein gewöhnliches Passwort dort
  nicht mehr funktioniert – das ist keine Kleinigkeit, sondern der
  häufigste Grund, warum eine Einrichtung scheitert.

  Für Proton gibt es so eine Erkennung seit jeher (`--proton`).

  **Und derselbe Dialog holt einen vorhandenen Rat nicht ab.** Am
  2026-09-21 im selben Versuch: Mit richtigem Server antwortete Google
  »[ALERT] Application-specific password required« – und im Fenster
  stand nur diese rohe Zeile samt englischem Link.

  Den passenden Satz gibt es: *»Google lässt das Kennwort der
  Weboberfläche für den Zugriff von außen nicht zu. Sie brauchen ein
  eigens erzeugtes App-Passwort …«* Er steht in `assistent._rat()` und
  wird **nur** im Dialog »Anmeldung nicht möglich« verwendet, also beim
  *Abruf*. Beim Eintragen eines Postfachs – wo man zum ersten Mal
  scheitert und am wenigsten weiß – erscheint er nicht.

  Vierte Wiederholung desselben Musters an einem Tag: *Eine Auskunft
  ist erst dann eine, wenn sie dort landet, wo jemand hinsieht.*

  Der Rat selbst ist inzwischen überarbeitet (2026-09-21): Microsoft
  lag mit Gmail in einer Liste und wurde zu einem App-Passwort
  geschickt, das es dort nicht mehr gibt. Das ist behoben – es ändert
  aber nichts daran, dass der Rat an der falschen Stelle steht.

- [ ] **Ein Archiv loswerden geht nur halb.** `mailburg loeschen`
  entfernt Mails *eines Postfachs* aus einem Archiv – ein ganzes Archiv
  wegzuräumen ist damit nicht gemeint, und dafür gibt es keinen Weg.

  Wer den Ordner von Hand löscht, lässt den Suchindex zurück: Er liegt
  bewusst außerhalb, unter `~/.local/share/mailburg/index/<uuid>.db`.
  Zuordnen kann ihn danach niemand mehr – die Kennung steht ja in der
  gelöschten `archive.json`.

  Bei einem Testarchiv sind das Kilobyte. Bei einem gewachsenen Bestand
  waren es in der Messung vom 2026-09-21 **968 MB für 68.000 Mails**.

  Gebraucht würde: ein Befehl, der beides zusammen wegnimmt und vorher
  sagt, was er anfasst. Aufgefallen am 2026-09-21, als ein Testarchiv
  für den OAuth2-Versuch angelegt wurde – mit der ausdrücklichen
  Absicht, es hinterher wieder zu löschen.

  **Und am 2026-09-22 hat Stephans Rückfrage den Punkt eingegrenzt:**
  *»Darf man im Normalfall überhaupt ein Archiv löschen? Privates schon,
  aber geschäftliche ja nicht!«*

  Für ein **Geschäftsarchiv** darf es diesen Befehl deshalb nicht geben,
  solange auch nur eine Aufbewahrungsfrist läuft – und er dürfte auch
  keinen Schalter bekommen, der das übergeht. Einzeln ist das seit
  jeher abgesichert (`_check_retention`); ein Befehl für das *ganze*
  Archiv würde diese Absicherung aushebeln, wenn er den Ordner einfach
  wegräumt.

  Zu bauen wäre er also so: Bei einem Privatarchiv räumt er auf. Bei
  einem Geschäftsarchiv rechnet er zuerst nach, ob noch etwas unter
  Frist steht, und lehnt dann ab – mit der Zahl der betroffenen Mails
  und dem Jahr, ab dem es ginge.

  Am 2026-09-22 haben wir das Testarchiv mit `rm -rf` entfernt. Bei
  einem Privatarchiv ohne Folgen, bei einem Geschäftsarchiv genau der
  Weg, den es nicht geben soll. **Ein Befehl, den es nicht gibt, wird
  durch einen ersetzt, der nichts prüft.**

### Die Hash-Kette kann reißen, ohne dass etwas verloren geht (2026-09-21)

**Gefunden an Stephans echtem Geschäftsarchiv**, bei einem
Gesundheitscheck nach dem Abruf. `mailburg pruefen` meldet:

```
Hash-Kette:  BESCHÄDIGT (2 Fundstellen)
  - Eintrag 488 in 000001.jsonl: Kette gerissen: prev zeigt ins Leere
  - Eintrag 488 in 000001.jsonl: Folgenummer erwartet: 494
Erwartet:    346 Mails laut Journal
Vorhanden:   346 Dateien in der Ablage
```

**Keine Mail fehlt und keine ist verändert** – die Zahlen stimmen. Die
Folgenummern 488 bis 493 stehen zweimal da: einmal am 2026-09-12 um
07:57:39–44 als `add`, dann um 07:58:02 noch einmal als `classify`,
beide beginnend mit demselben `prev`.

- [ ] **Die Ursache: `append()` zählt vom Stand, den *dieser* Prozess
  beim Öffnen gelesen hat.** `journal.append()` nimmt
  `self._last_seq + 1`. Wer das Archiv lange offen hält – das
  Hauptfenster – und danach schreibt, schreibt mit einer Nummer, die
  inzwischen vergeben ist.

  Am 12.09. war genau das die Lage: Das Fenster stand offen (Stand
  487), der Zeitplan rief ab und schrieb 488–493 in einem eigenen
  Prozess, danach stufte jemand im Fenster ein – und das Fenster zählte
  ab 488 weiter.

  **Die Sperrdatei greift hier nicht.** Sie verhindert zwei *schreibend*
  geöffnete Archive; das Fenster öffnet lesend und schreibt trotzdem ins
  Journal, sobald jemand einstuft, löscht oder Regeln anwendet.

  Zu klären, bevor etwas gebaut wird: Ob jeder Schreibvorgang den
  Journalstand neu einliest (kostet bei jedem Eintrag einen Dateizugriff
  – bei hunderttausend Mails am Stück der Flaschenhals, vor dem
  `flush()` ausdrücklich warnt), oder ob nur die *seltenen* Schreiber
  aus dem Fenster das tun. Die Aufnahme läuft ohnehin exklusiv.

- [ ] **Und: Was tun mit der vorhandenen Bruchstelle?** Die Kette
  umzuschreiben wäre genau das, was sie verhindern soll – für ein
  Geschäftsarchiv mit GoBD-Anspruch kommt das nicht in Frage. Denkbar
  ist ein **Vermerk** im Journal, der die Stelle benennt und erklärt,
  und eine Prüfung, die eine so vermerkte Stelle als bekannt ausweist
  statt als Beanstandung. **Stephans Entscheidung.**

  Bis dahin gilt: Das Archiv ist vollständig, die Prüfung meldet es
  trotzdem. Eine Meldung, die stehen bleibt, gewöhnt man sich an – das
  ist der eigentliche Schaden.

### Aus der Rückmeldung vom 2026-09-21

Ein Anwender mit Evolution aus Flatpak, Umsteiger von lokalen Ordnern.
Zwei seiner drei Punkte sind in der 1.5.0 erledigt, einer nicht.

- [x] **Evolution aus Flatpak wird gefunden.** (2026-09-21, in der 1.5.0)
  Der Einlesedialog führte eine eigene Liste neben der des Kerns; drei
  Pfade fehlten darin. Er fragt jetzt den Kern, ein Test hält beide
  zusammen.

- [x] **Suchordner und »Zuletzt gesucht«.** (2026-09-21, in der 1.5.0)
  Der Ersatz für die lokalen Ordner, die beim Umstieg wegfallen.

- [ ] **Postfächer umbenennen.** Sein dritter Punkt, und er hat recht:
  Beim Einlesen wird der Name einmal vergeben, und danach steht er für
  immer. Ein Tippfehler bleibt stehen, ein Name, der nach zwei Jahren
  nicht mehr passt, auch.

  **Warum das nicht in einem Zug mitging:** Der Kontoname hängt an vier
  Stellen – `locations.account` im Suchindex, der Abrufzustand in
  `core/sync.py`, der Schlüsselbund-Eintrag und die Zuordnung zum
  Archiv. Ein Umbenennen muss alle vier zusammen ziehen, sonst entsteht
  genau das, was `konten entfernen` und neu anlegen anrichtet: Der
  Abrufzustand ist weg, und der nächste Lauf geht das ganze Postfach
  noch einmal durch.

  Für **eingelesene** Bestände – also seinen Fall – entfallen
  Schlüsselbund und Abrufzustand. Das wäre der kleinere erste Schritt,
  aber er darf nicht so aussehen, als gälte er auch für IMAP-Konten.

  Vorbild gibt es: `index.ordner_umbenennen()` zieht dasselbe für
  Ordner *innerhalb* eines Kontos, samt Nachziehen im Abrufzustand.

- [x] **Beiträge von außen: `CONTRIBUTING.md`.** (2026-09-21) Derselbe
  Anwender hat gefragt, ob Pull Requests willkommen sind. Sie sind es –
  die Bedingungen stehen jetzt an einer Stelle statt in jeder Antwort
  neu.

  **Mit dem ersten Fork ändert sich außerdem etwas Stilles:** Die
  Historie umzuschreiben ist ab dann nicht mehr folgenlos – ein
  `git filter-repo` zerschießt jeden fremden Klon. Bis zum 2026-08-29
  war das noch ein Werkzeug im Gebrauch. Vor dem nächsten Mal also
  `gh api repos/Stephan-Lefty/MailBurg/forks` prüfen.

### Ab jetzt im Alltag (2026-09-09)

Stephan hat allen Nutzern gesagt, sie sollen die aktuelle Fassung
installieren; danach kommen nur noch Ideen und Rückmeldungen dazu.
**Damit ändert sich der Maßstab:** Was jetzt schiefgeht, trifft nicht
mehr nur den Entwickler.

- [x] **Ein Debian-Paket an jedem Release.** (2026-09-09, in der 1.4.1)
  `sudo apt install ./mailburg_*.deb` – Installieren ist ein Befehl.
  Geprüft wird es vor dem Anhängen auf einem echten Debian 13.

- [x] **Der Betrefffilter ist bei Stephan wieder aus.** (2026-09-10)
  Auf allen fünfzehn Konten. Er hätte die Rechnungen ferngehalten, die
  am 09.09. in der Probe standen; der Ordnerausschluss reicht.

- [x] **Das AppImage ist gebaut.** (2026-09-16) Der Weg für alles, was
  nicht Debian ist – Ubuntu, Mint, Fedora, Arch, openSUSE. Eine Datei,
  ausführbar machen, starten.

  Anlass war die Rückmeldung von der Linux-Mint-Maschine: »Wenn ich das
  Tool starte, passiert gar nichts.« Das `.deb` zieht die Oberfläche aus
  der Distribution, und Ubuntu führt sie nicht. Übrig blieb ein
  `git clone` und eine Viertelstunde Übersetzen – für jemanden, der ein
  Programm nur ausprobieren wollte.

  Gebaut wird in einem **Debian-12-Container**, nicht auf dem
  Ubuntu-Runner: Ein gegen neues glibc gebundenes Programm startet auf
  älteren Systemen gar nicht erst. Debian 12 hat glibc 2.36 und Python
  3.11, also genau die Untergrenze, die MailBurg ohnehin verlangt.

  **Der Dateiname trägt keine Fassungsnummer**, aus demselben Grund wie
  bei der `.exe`: Ihr Pfad steht im Zeitplan. Und `sys.executable` taugt
  dort nicht – ein AppImage hängt sich unter `/tmp/.mount_XXXXXX` ein
  und ist nach dem Beenden weg. `_mailburg_befehl()` nimmt deshalb
  `APPIMAGE` aus der Umgebung, wenn die Datei dort wirklich liegt.

- [ ] **Und das `.dmg` fehlt weiterhin.** Es hängt am selben Punkt wie
  alles für macOS: an einem Gerät zum Prüfen.

- [ ] **Flatpak: offen, aber nicht ohne Weiteres.** Die Sandbox steht
  quer zu dem, was MailBurg tut. Es liest Thunderbird-Profile und
  Evolution-Maildirs im Heimatverzeichnis, legt das Archiv auf eine
  Platte der Wahl, spricht mit dem Schlüsselbund und richtet für den
  regelmäßigen Abruf eine systemd-Einheit ein.

  Um das zu erlauben, müsste man die Sandbox praktisch ganz aufmachen
  (`--filesystem=home` plus Wechselmedien plus Secret Service). **Dann
  ist sie Theater** – dasselbe Argument, das das Startpasswort ohne
  Archivverschlüsselung erledigt hat (2026-08-25).

  Der harte Punkt ist der Zeitplan: Eine systemd-User-Einheit auf dem
  Wirtssystem anzulegen, geht aus einer Flatpak-Sandbox heraus
  vermutlich nicht ohne einen anderen Mechanismus. **Vermutlich –
  belegt ist das nicht.** Wer den Punkt aufgreift, prüft das zuerst,
  statt es zu glauben.

### Zwei Schlüsselbünde auf einem Rechner (2026-09-07)

Nach einem Manjaro-Update mit über 300 Paketen meldete MailBurg für alle
sieben Postfächer »kein Passwort im Schlüsselbund«. Ursache: `gnome-keyring`
hielt `org.freedesktop.secrets`, während `ksecretd` und `kwalletd6`
danebenliefen – die Passwörter liegen im KDE-Tresor, gefragt wurde der
GNOME-Tresor.

- [x] **MailBurg sagt es jetzt selbst.** (2026-09-07)
  `accounts.schluesselbund_konkurrenz()` erkennt die Lage über die
  laufenden D-Bus-Namen und hängt den Hinweis an die Meldung – samt dem
  Satz, auf den es ankommt: Neu eintragen hilft nicht.

- [x] **Und ein gesperrter Schlüsselbund gilt nicht mehr als leerer.**
  (2026-09-07) `passwort_holen(…, streng=True)` wirft statt zu schweigen.

- [x] **Behoben – und die Quelle war nicht die, die es zu sein schien.**
  (2026-09-07) Der Autostart-Eintrag in `~/.config/autostart` war es
  nicht: Nach dem Löschen und einer Neuanmeldung lief `gnome-keyring`
  mit **denselben PIDs** weiter, während `ksecretd` frische bekam.

  Die Quelle war `gnome-keyring-daemon.socket` – eine systemd-Einheit,
  die das Paket ab Werk eingeschaltet mitbringt. Sie startet den Dienst
  bei der ersten Passwortanfrage, noch bevor KDEs Schlüsselbund so weit
  ist. `systemctl --user mask --now` darauf, einmal neu anmelden, alle
  sieben Passwörter wieder da.

  **Die Lehre für die Fehlersuche:** Ein Prozess, dessen PID eine
  Ab- und Anmeldung überlebt, wird nicht von der Sitzung gestartet. Das
  war zu sehen, bevor die erste Vermutung geäußert wurde. Steht jetzt
  in [docs/postfaecher-einrichten.md](docs/postfaecher-einrichten.md).

- [x] **Und neun Tage später war es wieder da – über den zweiten Weg.**
  (2026-09-16) Dieselben sieben Postfächer, dieselbe Meldung. Die
  Maskierung von oben hielt unverändert; sie schließt nur *einen* von
  zwei Wegen.

  Der zweite hat mit systemd nichts zu tun: **D-Bus startet einen Dienst
  selbst**, sobald jemand nach seinem Namen fragt. In
  `/usr/share/dbus-1/services/org.freedesktop.secrets.service` stand
  `gnome-keyring-daemon`. Es genügte, dass irgendein Programm beim
  Anmelden nach einem Passwort fragte – bei Stephan die Proton Mail
  Bridge, die automatisch startet und `secret-service` benutzt.

  Abhilfe ist ein eigener Eintrag unter
  `~/.local/share/dbus-1/services/`, der auf `ksecretd` zeigt. D-Bus
  sucht dort zuerst, und **Systemupdates fassen den Benutzerordner nicht
  an** – anders als die Maskierung, die ein Paket theoretisch wieder
  aufheben kann.

  Zwei Stolpersteine dabei, beide belegt:

  - D-Bus kennt die neue Datei nicht, solange er läuft. `ReloadConfig`
    ist nötig – sonst startet er weiter den alten Dienst, und zwar
    sofort nach jedem Beenden.
  - `Linger=yes` lässt den alten Dienst **das Abmelden überleben**. Der
    Name wird damit nie frei, und ein Aktivierungseintrag greift nur bei
    einem freien Namen. Der erste Reparaturversuch scheiterte genau
    daran: Der Prozess trug nach dem Neuanmelden dieselbe Nummer wie
    zuvor.

  **Die Lehre, und sie ist bitter:** Wir hatten am 07.09. eine Ursache
  gefunden, die Abhilfe geprüft, und sie hielt. Trotzdem war die Sache
  nicht erledigt – es gab einen zweiten Weg zum selben Ziel. *Eine
  bestätigte Ursache ist nicht dasselbe wie die einzige.*

  MailBurgs Meldung nennt jetzt den Befehl, mit dem man nachsieht, wer
  eingetragen ist. Drei Stunden Suche hätten sich damit erübrigt.

- [x] **Eine kopierte Vorgabe veraltet still.** (2026-09-22, in der 1.5.2)
  Entschieden wurde gegen das automatische Ergänzen: Ein gestrichener
  Eintrag ist eine Entscheidung, und sie stillschweigend
  zurückzunehmen hieße, dass danach Post fehlt, ohne dass es jemand
  merkt. MailBurg meldet die Lücke jetzt – im Kontendialog als Knopf,
  auf der Kommandozeile über `mailburg konten ausschluss`.

- [x] **Bei Arch und Manjaro überlebt eine venv keinen Python-Sprung.**
  (2026-09-22, in der 1.5.2) Der Startbefehl ist kein Symlink mehr,
  sondern ein Vorposten, der die Lage prüft, bevor Python startet – und
  einen Satz sagt statt eines Tracebacks, mit »Ihr Archiv ist davon
  nicht betroffen« an erster Stelle.

  **Die stille Hälfte davon war seit dem 2026-09-12 abgedeckt:** Der
  Zeitplan zeigt in dieselbe venv, und wenn sie wegbricht, läuft der
  Abruf nicht mehr. Das merkt MailBurg beim Öffnen und bietet an, es
  geradezuziehen.

### Der große Bestand (2026-09-07)

**Das Firmenarchiv steht bei rund 68.000 Mails und läuft sauber.** Der
MailStore-Export ist durch – das Vierfache des bisherigen
Alltagsbestands und die erste Zahl in dieser Größenordnung.

- [x] **Papierkorb und Spam beim Einlesen übergehen.** (2026-09-07, in der 1.3.3)
  Stephans Frage dazu: »Werden Mails aus dem Spam-Ordner oder mit
  [SPAM] im Betreff rausgefiltert?« Beim Abruf ja, beim Einlesen von der
  Platte nein – die Liste hing am Konto. Jetzt gilt sie für beides,
  abschaltbar mit `--alles`.

- [ ] **Sein Bestand ist damit noch nicht bereinigt.** Die 68.000 sind
  vor dieser Änderung eingelesen worden. Nachsehen mit
  `mailburg suchen ARCHIV "ordner:Spam"` und den Ordnernamen aus dem
  Postfachbaum; herausnehmen ließe sich das mit `mailburg loeschen`.

- [x] **Wie schnell ist die Suche bei 68.000 Mails?** (2026-09-10)
  **2 bis 61 Millisekunden** für eine Suche aus dem Fenster – Treffer
  zählen und erste Seite holen –, auch wenn 39.000 Nachrichten passen.
  Alle Treffer auf einmal: höchstens 0,4 Sekunden. Der Bestand: 19,5 GB
  Rohdaten, 954 MB Suchindex.

  **Das Fenster holt nur einen Block und zählt getrennt.** Genau darauf
  kommt es an: Ein `search()` ohne Deckel dauert 284 ms statt 26 – wer
  die Trefferliste füllt, indem er alles lädt, verschenkt den Faktor
  zehn.

  Offen bleibt die halbe Million. Der Index wächst etwa linear
  (14 KB/Mail), die Suche tut das nicht zwingend.

- [x] **Der Filter auf `[SPAM]` im Betreff ist gebaut** – ab Werk aus.
  (2026-09-11, Fassung 1.4.0) Hier stand »bewusst nicht gebaut«, mit
  guten Gründen: Der Marker steht auch auf falsch-positiven Mails, und
  was einmal nicht archiviert wurde, fällt erst Jahre später auf. Ein
  Ordner ist eine Entscheidung des Anwenders, ein Betreffmarker die
  Vermutung eines Filters.

  Die Gründe gelten weiter – deshalb greift der Filter **nur, wenn der
  Betreff mit der Marke beginnt**, nicht wenn sie irgendwo darin
  vorkommt, und er ist einzuschalten, nicht auszuschalten. Der Schalter
  steht seit 1.4.2 in »Was von selbst laufen soll« und gilt für alle
  Postfächer zugleich.

### Fenster vor jeder Veröffentlichung prüfen (2026-09-07)

Stephans Regel, aus zwei Bildschirmfotos entstanden: »Es sollten immer
vor der Veröffentlichung einer Version alle Fenster auf Lesbarkeit, Text
und Felder überprüft werden. **Mit jedem dieser Fenster machen wir
unsere Arbeit beim User kaputt.**«

- [x] **Die Prüfung läuft jetzt in der CI**, bei 9, 12, 16, 20 und
  24 pt. (2026-09-07) Drei Sekunden Laufzeit. Vorher lief
  `werkzeuge/lesbarkeit.py` von Hand und nur bei der Vorgabeschrift –
  ein Vorsatz hält so lange, bis einmal Eile ist.

- [x] **Und es misst endlich Eingabefelder.** (2026-09-07) Es kannte nur
  Auswahlfelder und Fließtexte. In dieser Lücke saßen vier Fenster, zwei
  davon hatte niemand gemeldet. Die Suchmaske fiel erst ab 16 pt auf.

- [x] **Das Hauptfenster ist jetzt dabei.** (2026-09-12) Geprüft wurden
  die Dialoge und der Assistent; das Fenster, in dem der Anwender die
  meiste Zeit verbringt, prüfte niemand – es lasse sich schlecht
  offscreen bemessen. Der erste Lauf fand sofort einen Befund: Bei 24 pt
  stand im Postfachbaum »Postfäch…« statt »Postfächer«, weil dort eine
  geratene Pixelzahl als Mindestbreite hinterlegt war. Die Breite kommt
  jetzt aus der Schrift – und wird beim Vergrößern neu gerechnet, was
  sie vorher auch dann nicht wurde, wenn jemand die Zahl richtig
  geraten hätte.

  Mitgewachsen ist das Werkzeug um zwei Messungen, die jedem Fenster
  zugutekommen: einzeilige Beschriftungen ohne Umbruch – die Statuszeile
  fiel bis dahin durch jedes Raster, weil umbrechende Texte auf die Höhe
  und Eingabefelder auf die Breite geprüft wurden – und
  Spaltenüberschriften.

  **Schlecht zu messen ist ein Grund, es zu versuchen, kein Grund, es zu
  lassen.** Der einzige Befund saß genau in dem Fenster, das man
  ausgenommen hatte.

- [x] **Und jetzt sind alle Fenster dabei, nicht bloß die bekannten.**
  (2026-09-12) Stephans Zuruf: »Wir sollten das Tool immer auf den
  aktuellen Stand halten!« Nachgezählt: Das Werkzeug kannte **zehn**
  Fenster, die Oberfläche hatte **einunddreißig**. Es meldete »nichts
  abgeschnitten« und meinte damit die zehn.

  Die Liste ist jetzt eine Tabelle im Werkzeug, und ein Test zählt die
  Fensterklassen selbst nach: Ein neues Fenster ohne Eintrag macht ihn
  rot. Ausnahmen brauchen einen Grund, der danebensteht.

  **Eine von Hand gepflegte Liste hält nicht.** Wer ein Fenster baut,
  denkt an das Fenster, nicht an die Liste – und niemand merkt es, weil
  das Werkzeug weiter grün meldet.

- [x] **Und sie misst jetzt beide Richtungen, nicht nur eine.**
  (2026-09-12) Geprüft wurde, ob ein Fenster zu *klein* für seinen Inhalt
  ist – dabei geht Text verloren, und das fällt auf. Zu groß fiel
  niemandem auf, weil nichts fehlt.

  Gemeldet hat es Stephan, und zwar als Frage: »War hier nicht eine
  Grafik vorher drin?« Es war nie eine drin. Das Infofenster war 718 px
  hoch für 225 px Text, bei 24 pt sogar 2228 px – höher als jeder
  Bildschirm. Das Hilfefenster hatte dasselbe in kleinerem Maßstab.

  **Ein halbleeres Fenster liest sich wie ein kaputtes.** Es fehlt
  nichts, es geht nichts verloren – man sucht nur den Fehler an einer
  Stelle, an der keiner ist. »Sieht falsch aus« meldet kein Messwerkzeug
  von selbst; man muss es ihm sagen.

- [x] **Die Trefferliste rollt jetzt waagerecht, wenn der Platz nicht
  reicht.** (2026-09-14) Fünf Spaltenköpfe und der Postfachbaum passen
  bei 24 pt in einem schmalen Fenster nicht mehr nebeneinander; die
  Betreffspalte war die gedehnte und kürzte dann ihre eigene
  Überschrift zu »Betre…«.

  Stephans Entscheidung: »Ich würde das auch waagerecht einrichten, dann
  passt es mit der Schriftgröße dann auch im Notfall.« **In einem Dialog
  wird nicht gerollt – in einer Tabelle mit fünf Spalten schon.** Lesbare
  Überschriften sind mehr wert als ein Fenster ohne Rollbalken.

  Nicht über `setMinimumSectionSize` gelöst: Das gilt für alle Spalten
  zugleich. Nachgemessen hätte das Anhangssymbol bei 9 pt 83 px bekommen
  statt 24, und bei 24 pt wären alle fünf Spalten gleich breit gewesen –
  der Betreff eingeschlossen, also genau die Spalte, der es helfen
  sollte. Stattdessen dehnt `_betreff_dehnen()` die Spalte von Hand, mit
  ihrer Kopfbreite als Untergrenze.

- [ ] **Und die Grenze des Werkzeugs bleibt bestehen:** Offscreen meldet
  Qt »does not support propagateSizeHints«. Was es findet, ist echt; was
  es nicht findet, ist damit nicht erledigt. Am echten Bildschirm
  nachsehen bleibt nötig – siehe den Punkt weiter unten.

### Aus dem vierten Nutzer-Feedback (2026-09-06) – die Server-Variante

Derselbe Anwender, der JMAP angestoßen und den Restore gewünscht hatte.
Diesmal hat er sich die Server-Variante angesehen – **der erste Mensch
außer Stephan, der das tut** – und dabei einen Widerspruch gefunden, der
seit dem 31.08. in der Anleitung stand.

Wörtlich: »Du schreibst ja *ohne Oberfläche, das sind hundertfünfzig
Megabyte Qt für ein Fenster, das auf einem Server niemand öffnet*. Dann
soll man aber die WebUI via Port 8383 auf localhost öffnen. Aber
localhost kann ich ja gar nicht aufrufen, weil ich an einem headless
Server sitze.«

- [x] **Die Anleitung schickte auf einem Server in den Browser.**
  (2026-09-06) Er hat recht, und die Lösung stand in seiner eigenen
  Frage: ein SSH-Tunnel. Abschnitt 4 von
  [docs/server-einrichten.md](docs/server-einrichten.md) heißt jetzt
  »Und wie sieht man ihn dann?« und zeigt beide Wege – den Tunnel für
  die Sicht, `curl …/zustand.json` für die Frage, ob überhaupt etwas
  läuft. In der Wegetabelle steht der Tunnel als fünfte Zeile: für einen
  Menschen allein ist er die ganze Antwort.

  **Und die Startmeldung sagt es jetzt selbst.** Sie nannte
  `http://127.0.0.1:8383/` als »erreichbar« – auf einem Server stimmt
  das und hilft niemandem. Darunter steht nun der fertige `ssh -L`.

- [x] **`mailburg tresor uebernehmen` hat noch nie etwas übernommen.**
  (2026-09-06) Aufgefallen erst beim Schreiben des ersten Tests dafür:
  `APP_ID` war in `__main__.py` nirgends importiert, und ein blankes
  `except Exception` verschluckte den NameError bei *jedem* Konto. Der
  Befehl meldete »0 Passwörter übernommen«, als wäre der Schlüsselbund
  leer.

  **Das traf genau den Weg, den die Server-Anleitung empfiehlt** – und
  es sah nicht nach einem Fehler aus, sondern nach einem leeren
  Schlüsselbund. Ein Auffangnetz, das auch Programmierfehler fängt,
  macht aus einem Absturz eine falsche Auskunft.

  Gleich daneben fehlte `paths`, weshalb die Schlussmeldung danach im
  Traceback endete. **Das beweist, dass den Befehl nie jemand ausgeführt
  hat** – ein Traceback wäre gemeldet worden.

- [x] **Und die OAuth2-Token blieben dabei liegen.** (2026-09-06)
  Übernommen wurden nur Passwörter. Das traf ausgerechnet die Konten,
  die sich auf einem Server nicht nachholen lassen: Eine
  OAuth2-Anmeldung braucht einen Browser auf demselben Rechner. Steht
  jetzt auch in [docs/oauth2.md](docs/oauth2.md) unter »Auf einem Server
  ohne Bildschirm«.

- [x] **Der Warnhinweis beim Lauschen im Netz war überholt.**
  (2026-09-06) »Solange es keine Anmeldung gibt« – die gibt es seit dem
  31.08. Der Grund ist heute ein anderer und wiegt schwerer: Der Dienst
  spricht HTTP, ohne TLS davor geht das Passwort im Klartext übers Netz.
  Ein Test hält beide Texte (Startmeldung und `/zustand`) zusammen.

- [x] **`werkzeuge/lesbarkeit.py` las die echten Konten des Rechners.**
  (2026-09-07) Beim Lauf vom 06.09. stand deshalb eine echte
  Firmenadresse samt Mailserver in der Ausgabe – im Repo landet sie
  nicht, aber die Ausgabe ist genau das, was man in einen Fehlerbericht
  kopiert.

  **Die Ursache war ein halber Patch:** Das Werkzeug lenkte
  `paths.data_dir()` um, aber nicht `config_dir()`, und dort liegt die
  Kontenliste. Jetzt beides, mit drei erfundenen Postfächern auf
  `.example` – eines davon absichtlich mit langer Adresse, sonst
  bewiese die Messung der Auswahlfelder nichts.

  **Und ein Risiko, das erst beim Bauen auffiel:** Ein `Kontenliste()`
  ohne Pfad nähme `config_dir()`. Fiele der Patch je weg, überschriebe
  das Messwerkzeug die echten Postfächer. Das Ziel wird deshalb
  übergeben, und ein Test hält fest, dass daneben nichts entsteht.
  **Ein Messwerkzeug darf messen, nicht ändern.**

- [x] **Und es meldete etwas, das im Betrieb nicht auftritt.**
  (2026-09-06) Ein Auswahlfeld, das beim Öffnen versteckt ist, trägt die
  Breite, die das Layout ihm zugeteilt hat, während sein Platz belegt
  war. Nachgemessen am Rückspieldialog: 324 px Fensterbreite vorher,
  834 px nach dem Einblenden – das Feld passt. **Ein Werkzeug, das
  umsonst suchen lässt, entwertet seine übrigen Befunde.** Versteckte
  Felder werden jetzt übersprungen und am Ende des Berichts genannt,
  damit das Auslassen nicht still geschieht.

- [x] **`pyflakes` gehört in die CI.** (2026-09-07) Steht jetzt als
  Schritt »Undefinierte Namen finden« neben »Syntax prüfen« – und der
  Name des alten Schritts war das eigentliche Ärgernis: `compileall`
  prüft die Syntax, nicht die Namen. **Ein Aufruf von etwas, das es
  nicht gibt, ist syntaktisch tadellos** und fliegt erst zur Laufzeit,
  also in dem Zweig, den keiner ausführt.

  **Gefiltert auf undefinierte Namen.** Unbenutzte Importe meldet
  pyflakes auch; die sind Kosmetik und dürfen keinen Bau anhalten –
  eine CI, die rot ist, ohne dass etwas kaputt ist, gewöhnt man sich
  an. Beide Richtungen sind nachgestellt: Über das heutige Repo läuft
  der Block durch, über eine Datei mit einem erfundenen Namen bricht er
  ab.

- [x] **Die übrigen Anleitungen auf denselben blinden Fleck durchgehen.**
  (2026-09-07) Alle fünfzehn Dateien in `docs/` durchgesehen; zwölf
  waren in Ordnung. **Wer eine Anleitung schreibt, hat die Umgebung im
  Kopf, in der er sie geschrieben hat.** Drei Befunde:

  **»Microsoft-Konten gehen derzeit nicht«** stand seit der 0.10 in
  `postfaecher-einrichten.md` – und stimmte seit der 1.0 nicht mehr. Sie
  gehen, nur eben über OAuth2. Drei Absätze weiter stand das auch, als
  »seit dem 2026-08-29 vorbereitet«. Ein Anwender liest die Überschrift
  und hört auf zu lesen.

  **Ein Wächtertest hielt genau diesen falschen Satz fest**
  (`assertIn("gehen derzeit nicht", doku)`). Er prüft jetzt die Aussage
  statt des Wortlauts – ein Test, der auf einen Satz zeigt, hält den
  Satz fest, nicht seinen Sinn.

  **Der Dienst kann verschlüsselte Archive, die Anleitung sagte es
  nicht.** `dienst.py` reicht seit dem 31.08. ein Archivpasswort durch,
  `/zustand` warnt sogar ausdrücklich, wenn es fehlt – in
  `server-einrichten.md` kam es nicht vor. Wieder derselbe Befund:
  etwas ist vollständig da und wird nirgends abgeholt. Jetzt steht dort
  der Abschnitt »Wenn das Archiv verschlüsselt ist«.

  Nebenbei: Zwei Stellen datierten den Tresor-Fix auf den 06.09. Ein
  Anwender kennt seine Fassungsnummer, nicht unser Commit-Datum – dort
  steht jetzt »mindestens Fassung 1.3.1«.

### Aus dem dritten Nutzer-Feedback (2026-09-03)

Derselbe Anwender, der sich JMAP gewünscht hatte – er hat es an einem
eigens aufgesetzten **Stalwart** ausprobiert, mit 5.000 besorgten
Testmails. Sein Urteil: »JMAP funktioniert einwandfrei und das Teil ist
echt schnell. Für 200 Mails benötige ich weniger als 5 Sekunden.«

- [x] **Nach der Installation ließ sich MailBurg nicht aus der Konsole
  starten.** (2026-09-03) Seine Vermutung – »das liegt vermutlich an
  fish« – stimmte, und der Fehler lag bei uns, gleich doppelt.

  `install.sh` prüfte **seinen eigenen** Suchpfad, also den von bash, in
  dem es läuft. Viele Distributionen tragen `~/.local/bin` in
  `/etc/profile` ein, das fish nicht liest: bash findet den Ordner, das
  Skript schweigt, und in der Shell des Anwenders fehlt er trotzdem.

  Und der Hinweis nannte `~/.bashrc` – eine Datei, die weder fish noch
  zsh anfassen. **Ein Hinweis, der auf die falsche Datei zeigt, ist
  schlimmer als keiner**, denn wer die Zeile dort einträgt, sucht danach
  überall, nur nicht mehr im Suchpfad. Jetzt wird die Anmelde-Shell
  gefragt und die passende Zeile genannt (`fish_add_path`, `~/.zshrc`,
  `~/.bashrc`); vier Tests in `tests/test_install.py` führen den Block
  wirklich aus.

- [x] **Zurückspielen auf die Platte.** (2026-09-03) Der erste Teil
  seines Wunsches: »Ich würde mir ein Restore wünschen, wie in MailStore
  Home. […] Also unabhängige Backups und Restores.«

  *Post → Ins Dateisystem zurückspielen …* und `mailburg
  zurueckspielen`; Kern in `core/zurueckspielen.py`, Dialog in
  `ui/zurueckspielen.py`, Anleitung in
  [docs/zurueckspielen.md](docs/zurueckspielen.md). Drei Formate –
  Maildir (bytegenau, mit Lesezustand), MBOX (Thunderbirds lokale
  Ordner, **nicht** bytegenau wegen der »From «-Maskierung) und einzelne
  `.eml`.

  **Die eine Eigenschaft, um die es ging: Zweimal laufen schreibt nichts
  doppelt.** Der Dateiname enthält den Hash der Nachricht, also erkennt
  ein zweiter Lauf seine eigene Arbeit wieder. Bei MBOX geht das nicht
  über den Namen – dort liegt eine Beiakte daneben, weil im Format kein
  Platz für eine Kennung ist und eine hineinzuschreiben hieße, die Mails
  zu verändern.

- [x] **Zurückspielen per IMAP.** (2026-09-04) Der zweite Teil, und der
  schwierigere.
  Sein zweites Beispiel: »Ich sichere Mails aus einem TB-Profil, spiele
  sie dann aber via IMAP direkt auf einen Server.« Bis dahin ging über
  IMAP nur **eine** markierte Nachricht in den **Posteingang** eines
  gewählten Kontos (`ui/zurueck.py`, `core/rueckgabe.py`); den Weg für
  einzelne Mails gibt es weiterhin, er ist der kürzere.

  **Dass es das geben soll, steht nicht in Frage.** Der Kopf von
  `core/rueckgabe.py` sagt es seit dem 26.08.: »Ein Archiv, aus dem
  nichts wieder herauskommt, ist ein Grab.« Was hier steht, ist die
  Liste dessen, was dazugehört – nicht ein Einwand.

  **Der schwierige Teil: `APPEND` legt jedes Mal eine neue Kopie an.**
  Wer zweimal in dasselbe Postfach restauriert, hat alles doppelt, und
  der Server vergibt neue UIDs, an denen sich nichts wiedererkennen
  lässt. Der einzige belastbare Anker ist die `Message-ID` – die liest
  MailBurg jetzt vor dem Schreiben aus dem Zielordner aus. MailStore
  Home hat dasselbe Problem; dort fällt es nur seltener auf.

  **Umgesetzt ist alles fünf Punkte:**

  1. **Der Abgleich vorweg.** Je Zielordner einmal alle vorhandenen
     `Message-ID` holen – in *einer* Anfrage, nicht in einer je Mail –,
     dann nur schreiben, was fehlt. Mails ohne `Message-ID` werden
     geschrieben und im Bericht gezählt: Ein Duplikat ist besser als eine
     fehlende Mail.
  2. **Ordner anlegen.** `CREATE`, mit dem Trennzeichen aus der
     Ordnerliste des Servers – `/` bei den meisten, `.` bei Courier und
     Dovecot in Maildir++-Aufstellung. Umlaute werden ins abgewandelte
     UTF-7 umgeschrieben; dafür gibt es jetzt `utf7_kodieren()` als
     Gegenstück zum Lesen.
  3. **Das Datum erhalten.** Über `rueckgabe._zeitstempel()`, dieselbe
     Stelle wie bei der Einzelrückgabe. Der Lesezustand kommt mit, nur
     `\Deleted` bleibt draußen.
  4. **Die Ausnahme bleibt eng.** Der Dialog fragt vor dem Schreiben
     nach, mit Anzahl und Zielpostfach im Text; nichts davon läuft im
     Hintergrund oder nach Zeitplan.
  5. **Abbrechen und fortsetzen.** Der Abgleich leistet das von selbst,
     weil er bei jedem Lauf neu gemacht wird.

  **Die Gegenprobe zu den Tests war nötig und hat gehalten:** Setzt man
  den Abgleich außer Kraft, schlagen genau die beiden Tests fehl, die
  das Verdoppeln verhindern sollen. `tests/fake_imap.py` kann dafür seit
  heute `CREATE` und `APPEND` – und verhält sich dabei wie ein echter
  Server, der bei jedem `APPEND` eine neue Kopie anlegt.

- [ ] **Sein Angebot: ein Testpostfach mit bis zu 500.000 Mails.**
  »Falls du ein Postfach für eigene Tests brauchst, sag Bescheid.« Er
  hat ein Stalwart aufgesetzt und 5.000 Testmails aus dem Netz
  hochgeladen – »kann bei Bedarf auf bis zu 500.000 Mails erhöhen«.
  Echte Post ist ausdrücklich keine dabei.

  **Das beantwortet zwei Fragen, die hier seit Wochen offenstehen** –
  ohne auf MailStore und die Windows-VM zu warten (siehe »Vertagt«):
  wie schnell die Suche bei einer halben Million Mails wirklich ist, und
  ob der Abruf über einen so großen Bestand durchhält.

  **Entscheidung liegt bei Stephan.** Zu bedenken: Ein fremder Server
  ist ein Zugang, den jemand anders verwaltet – die Zugangsdaten gehören
  in den Schlüsselbund und nicht ins Repo, und der Bestand belegt
  hochgerechnet rund 9 GB Suchindex plus Ablage.

### Aus dem zweiten Nutzer-Feedback (2026-09-03)

Fedora Silverblue, MailBurg in einer Toolbox, Umsteiger von Thunderbird
auf Evolution. Fünf Punkte, vier davon in der 1.2.0 erledigt.

- [ ] **Der PDF-Betrachter ließe sich einstellen.** Beim Rückmelder
  öffnete ein PDF-Anhang den Browser mit `localhost:8000` – einer
  Adresse, die bei ihm Paperless-ngx belegt. Sein Vorschlag: »Wenn
  MailBurg nicht selber PDF-Dokumente darstellen kann, dann sollte der
  PDF-Viewer konfigurierbar sein.«

  **Die Ursache ist aber eine andere, und das ändert die Frage.** Er
  läuft in einer Toolbox: Die Datei lag im `/tmp` des Containers,
  Firefox läuft außerhalb und sieht sie nicht – also zeigte es die
  letzte Sitzung. Seit der 1.2.0 liegen Anhänge im geschützten
  Cache-Ordner, und wenn das Öffnen scheitert, sagt MailBurg das mitsamt
  Pfad und dem Hinweis auf »Als Datei speichern«.

  **Erst nachfragen, dann bauen.** Ein eigenes Feld für den Betrachter
  wäre eine Einstellung, die auf jedem gewöhnlichen System niemand
  braucht. Ob es nach der 1.2.0 noch nötig ist, weiß nur er.

- [ ] **Gmail über OAuth2 hat er übersprungen** – »wegen der bekannten
  OAuth-Probleme«. Damit ist es der zweite Rückmelder, bei dem Gmail
  offen bleibt. Siehe den Punkt weiter unten.

### Aus dem ersten Nutzer-Feedback (Linux-Guides-Forum, 2026-09-01)

Der erste Rückmelder von außerhalb. Vier Punkte, drei davon sofort
behoben – der vierte ist Geschmack und braucht eine Entscheidung.

- [x] **Der Oberfläche fehlte Struktur.** (2026-09-01) Wörtlich: »Für
  meinen Geschmack fehlen da ein paar Rahmen oder farbliche
  Abhebungen.«

  Vier Bereiche heben sich jetzt ab: der Suchbereich oben, der
  Postfachbaum, der Kopf einer Nachricht und die Statuszeile. Dazu sind
  die Griffe der Teiler sichtbar – vorher wusste niemand, dass sich die
  Bereiche verschieben lassen.

  Alle Farben stammen aus der Systempalette; ein Wächtertest prüft das
  Stylesheet Hexwert für Hexwert. Gemessen: Kante gegen Inhalt 1,98 im
  hellen und 2,59 im dunklen Thema.

  **Dabei fiel auf, dass die Anleitung ein anderes MailBurg zeigte als
  das Programm** – `werkzeuge/screenshots.py` setzte das Stylesheet gar
  nicht.

- [x] **Die DBus-Meldung beim ersten Start.** (2026-09-01)
  `qt.qpa.services: Failed to register with host portal` –
  `setDesktopFileName` ist statisch und stand nach der Erzeugung der
  `QApplication`. Der zweite Registrierungsversuch scheiterte, weil die
  Verbindung schon eine Kennung hatte. Jetzt steht sie davor.

  Harmlos war die Meldung immer; sie stand aber als Erstes im Terminal,
  wenn jemand MailBurg zum ersten Mal startet.

- [x] **Der Knopf zur Ordnerwahl war zu übersehen.** (2026-09-01)
  Heißt jetzt »Ordner auswählen …«, hat ein Ordnersymbol und ist der
  Vorgabeknopf der Seite. Wo das Archiv liegt, ist die wichtigste
  Entscheidung des Assistenten – wer den Knopf nicht findet, nimmt den
  Vorschlag, statt zu wählen.

- [x] **Die Passwortfelder gingen unter.** (2026-09-01) Sie standen weit
  rechts vom Kontonamen, weil sich die Namensspalte dehnte. Jetzt stehen
  sie daneben, mit der Beschriftung »Passwort:« davor.

- [ ] **Gmail-Abruf schlug fehl.** Der Rückmelder schaut selbst nach
  (»das schau ich mir später mal an«), aber es lohnt sich, die Ursache
  zu erfahren: Gmail ist in der Liste unter »Noch nicht getestet« der
  wichtigste offene Punkt, und OAuth2 ist an einem echten Konto nie
  gelaufen. Nachfragen, sobald er sich meldet.

### Beim nächsten Mal zuerst

- [ ] **Die Mindest-Python-Version im Alltagslauf prüfen, nicht nur montags.**
  (aufgekommen am 2026-10-01, mit der 1.7.7) Zwei Fehler steckten auf Python
  3.11 – der beworbenen Untergrenze, auf der auch das AppImage gebaut wird –
  und blieben wochenlang unbemerkt: Der Push-Lauf fährt nur 3.14, die Matrix
  mit 3.11 läuft erst im wöchentlichen Montagslauf. Ein f-string mit Backslash
  (seit der 1.0.0) brach `server/seiten.py` auf 3.11, und dahinter verborgen
  verschluckte die strenge Auslegung in `extract/message.py` Mails mit krummem
  Kopf.

  **Billig abzufangen:** `compileall` auf der Mindestversion kostet Sekunden
  und fängt die Syntaxklasse sofort beim Push. Zu überlegen, ob der ganze
  Testlauf auf 3.11 in den Push-Lauf gehört – gegen die Actions-Minuten
  gerechnet (ein zusätzlicher Linux-Job je Push). Der Montagslauf bleibt die
  breite Absicherung für macOS und Windows.

  Und der Montagslauf hat weiter offene Befunde, die nichts mit 3.11 zu tun
  haben: drei macOS-Testfehler (Symlink `/private/var`, »die Tests schreiben
  ins echte Datenverzeichnis«) und ein Windows-Testfehler in `test_archive.py`
  – beide auf den ohnehin unerprobten Plattformen, kein Anwenderfehler, aber
  irgendwann aufzuräumen.

- [x] **Das rote Wappen in der Weboberfläche.** (2026-09-04, in der 1.3.0)
  `werkzeuge/server_logo.py` erzeugte es, `assets/server/` enthielt es in
  allen Größen samt `.ico` – benutzt wurde es an keiner einzigen Stelle.
  Stephan hat am 2026-09-03 danach gesucht und es nicht gefunden.

  Jetzt steht es in der Kopfzeile jeder Seite und ist das
  Lesezeichensymbol. Die Bildersuche liegt dafür in `mailburg/bilder.py`
  statt in `ui/bilder.py`: Der Dienst darf nicht von PySide6 abhängen,
  das dort gar nicht installiert ist.

  **Zwei Dinge dabei, die nicht offensichtlich sind.** Die Namen kommen
  aus einer festen Tabelle (`dienst.WAPPEN`), nicht aus der URL – ein
  Dateiname aus einer Anfrage ist die klassische Stelle, an der ein `..`
  aus dem Bilderverzeichnis hinausführt. Und je Bild steht eine eigene
  Route da: Ein `/{name}` hätte alles Einteilige verschluckt, auch
  `/anmelden`.

  **Nebenbei gefunden:** Die `.ico` wiegt 370 KB, weil sie alle Größen
  bis 256 Pixel enthält. Als Lesezeichensymbol wäre das das
  Hundertfache des 64er-PNG für dieselbe Briefmarke – verlinkt sind
  deshalb die PNG, und die `.ico` liegt allein unter `/favicon.ico`.

- [ ] **Die Fenstergrößen am echten Bildschirm nachsehen.** Am
  2026-08-31 hat Stephan in sechs Runden gemeldet, dass Text fehlt:
  erst in einem Auswahlfeld, dann in der Höhe, dann in der Breite. Jede
  Runde brachte einen echten Fehler zutage, aber die letzte konnte ich
  nicht mehr abschließend prüfen.

  **Der Grund, und er ist wichtig für den nächsten Anlauf:** Qt meldet
  im Offscreen-Betrieb »does not support propagateSizeHints«.
  Fenstergrößen sind dort nicht verlässlich zu messen – `werkzeuge/
  lesbarkeit.py` sieht sauber aus, und trotzdem kann es am echten
  Bildschirm klemmen. Was das Werkzeug findet, ist echt; was es *nicht*
  findet, ist damit nicht erledigt.

  Zu prüfen, mit vergrößerter Schrift (Strg++ mehrfach):

  1. *Was von selbst laufen soll* – Höhe und Breite, alle vier Absätze
     vollständig, kein Rollbalken bei gewöhnlicher Schrift.
  2. Die anderen acht Fenster, die das Werkzeug kennt.
  3. Die Menüs der Menüleiste beim Aufklappen.

  **Und die Regel dazu, von Stephan:** In der Standardgröße muss immer
  alles ohne Rollen lesbar sein. Der Rollbereich ist die Rückfalllinie
  für kleine Bildschirme, nicht der Normalzustand.

### Für eine der nächsten Fassungen

- [ ] **macOS.** Tests und Einrichtung laufen dort in der CI durch,
  benutzt hat MailBurg dort noch niemand. Für ein Archivprogramm ist das
  zu wenig, um es zu empfehlen: Was beim Aufnehmen schiefgeht, fällt erst
  Jahre später auf. Seit der 1.0 sagt das README das auch so, und die
  Classifier in `pyproject.toml` nennen nur noch Linux und Windows.

  **Was fehlt, ist ein Gerät.** Zu prüfen wären dann: der Schlüsselbund
  (macOS statt gnome-keyring/ksecretd), Apple Mail als Quelle (`.emlx`),
  `launchd` für den Zeitplan – dafür gibt es bisher nur eine
  Beispieldatei in [docs/zeitsteuerung.md](docs/zeitsteuerung.md), nie
  gelaufen –, und ob die Oberfläche dort brauchbar aussieht.

  **Und die Frage nach dem `.dmg`.** Ohne Signatur meldet Gatekeeper das
  Programm als nicht überprüfbar; Anwender müssten es über einen
  versteckten Rechtsklick-Umweg starten. Ein Entwicklerkonto bei Apple
  kostet 99 $ im Jahr – das ist eine Entscheidung, keine technische
  Frage.

- [x] **Die Verschlüsselung erproben.** (2026-09-21) Durchgespielt an
  einem Wegwerf-Archiv, nicht an einem gewachsenen Bestand. Was dabei
  herauskam, steht unter »Was die Erprobung ergeben hat« weiter unten.
  Zu prüfen war, in dieser Reihenfolge:

  1. Ein kleines verschlüsseltes Archiv anlegen, ein paar Mails abrufen,
     schließen, öffnen, suchen, eine Nachricht zurückholen.
  2. **Den Notschlüssel wirklich benutzen** – nicht nur ausdrucken.
     Ein zweiter Weg hinein, den niemand je gegangen ist, ist keiner.
  3. Sichern, die Sicherung in ein neues Archiv einspielen, prüfen.
  4. Das Passwort wechseln und danach beides probieren: neues Passwort
     und Notschlüssel.
  5. Den Zeitplan mit hinterlegtem Passwort über Nacht laufen lassen.
     Das ist der Punkt, an dem ein Fehler am längsten unbemerkt bliebe.

  **Und dann die Frage, ob Stephans zwei laufende Archive umziehen.**
  Nachträglich verschlüsseln geht nicht; der Weg führt über eine
  Sicherung in ein neues Archiv, und dabei beginnt die Hash-Kette von
  vorn. Für das Geschäftsarchiv ist das eine Abwägung, keine
  Selbstverständlichkeit: Der Schnitt in der Nachweiskette will begründet
  sein, und das alte Archiv muss bleiben, solange Fristen laufen.

#### Was die Erprobung ergeben hat (2026-09-21)

**Die Verschlüsselung selbst hielt, was sie zusagt.** Nachgesehen wurde
nicht nur, ob es läuft, sondern ob wirklich nichts im Klartext liegt:
weder das Suchwort noch Absender noch Betreff sind im Archivordner oder
in der gepackten Sicherung zu finden. Der Notschlüssel öffnet das
Archiv tatsächlich – der zweite Weg hinein ist damit zum ersten Mal
gegangen. Nach einem Passwortwechsel gilt das alte nicht mehr, das neue
und der Notschlüssel dagegen schon. Sicherung, Entpacken in ein neues
Archiv und Prüfung der Kette liefen durch.

**Aufgefallen sind drei Fehler, und alle drei liegen daneben, nicht
darin:**

- [x] **Drei Passwortabfragen brachen ohne Terminal mit einem Traceback
  ab** – beim Anlegen, beim Wechseln und beim Hinterlegen im Tresor.
  Von zwölf Abfragen in `__main__` hatte genau eine die `isatty`-Prüfung.
  Jetzt gibt es eine Stelle (`eintippen`), und `main` macht daraus eine
  Meldung mit Ausweg.

- [x] **Beim Anlegen wurde die Umgebung nicht gelesen.** Wer ein
  verschlüsseltes Archiv aus einem Skript einrichten wollte – Server,
  Container –, hatte gar keinen Weg. Beim Öffnen galt die Reihenfolge
  Umgebung → Tresor → fragen seit jeher.

- [x] **`TresorFehler` kam als Traceback.** Die Meldung war gut, sie
  nennt sogar die fehlende Umgebungsvariable – nur sah sie aus wie ein
  Programmfehler. Ausgerechnet auf dem Weg, der für Zeitplan und Server
  gedacht ist.

- [x] **Das Zurückholen einer Sicherung gibt es jetzt auch ohne
  Fenster.** (2026-09-21) `sicherung.entpacken()` und `uebernehmen()`
  hatten genau einen Aufrufer: `ui/sichern.py`. **Auf einem Server gibt
  es kein Fenster** – und dort wird eine Wiederherstellung am ehesten
  gebraucht, nämlich dann, wenn etwas kaputt ist. Dafür gibt es jetzt
  `mailburg wiederherstellen`, mit beiden Wegen: in einen leeren
  Ordner oder mit `--hinein` in ein vorhandenes Archiv.

- [ ] **Offen: Über Nacht gelaufen ist es nicht.** Der Zeitplan mit
  hinterlegtem Passwort wurde von Hand durchgespielt, nicht über Tage.
  Das bleibt der Punkt, an dem ein Fehler am längsten unbemerkt bliebe.

- [ ] **Was der Server nicht kann:** schreiben. Einstufen, Löschen und
  das Zurücklegen ins Postfach bleiben der Kommandozeile und dem Fenster
  vorbehalten. Das ist der Zuschnitt, nicht ein Mangel – die Vorgänge
  schreiben ins Journal, und dort muss vorher geklärt sein, wer sie
  auslösen darf. Steht hier, damit es eine Entscheidung bleibt und nicht
  ein Versehen wird.

- [ ] **Betreffmuster als Regelfeld?** Bewusst weggelassen: Der Betreff
  lässt sich fälschen, er wechselt im Verlauf eines Austauschs, und eine
  Regel auf »Rechnung« träfe auch die Werbemail, die so tut. Ordner und
  Absender sind belastbarer. Sollte jemand danach fragen, wäre es ein
  Zweizeiler in `FELDER` – die Frage ist nicht, ob es geht, sondern ob es
  gut ist.

### Danach

- [ ] **Das Archiv selbst als IMAP-Server anbieten – als abschaltbare
  Erweiterung, nicht im Kern.** MailBurg stellt sein Archiv als nur lesbares
  IMAP-Konto bereit. Dann bindet es jedes Mailprogramm ein – Thunderbird,
  Outlook, Apple Mail, K-9 Mail, FairEmail –, auf jedem Gerät, ohne eine
  Zeile App-Code und ohne Play Console oder App Store. Wer es nicht braucht,
  schaltet es nicht ein und hat auch keinen offenen Port.

  Nebenbei löst das den Rückweg in den Mailclient von selbst: Wer eine
  archivierte Mail beantworten will, tut das im gewohnten Programm.

  **Zur Erreichbarkeit.** Eine Cloud braucht es dafür nicht – wohl aber ein
  Gerät, das läuft. Das ist der eigentliche Punkt. Nextcloud ist der
  *Ablageort der Dateien*; den IMAP-Dienst muss ein laufendes Programm
  anbieten. Liegt das Archiv in der Cloud, der Rechner ist aber aus, gibt es
  kein IMAP. Drei sinnvolle Aufstellungen: im Heimnetz vom eingeschalteten
  PC, von unterwegs per VPN ins Heimnetz, oder dauerhaft von einem NAS
  beziehungsweise Raspberry Pi.

  Günstig dabei: Der nur lesende Zugriff ist schon vorgesehen –
  `Archive.open(pfad, exclusive=False)` umgeht die Sperrdatei. Ein
  IMAP-Dienst auf dem NAS kann das Archiv also ausliefern, während der PC
  gleichzeitig weiter archiviert.

  **Sicherheit ist der springende Punkt.** Ein IMAP-Dienst, der ins offene
  Netz zeigt, ist eine Angriffsfläche vor einem Archiv mit jahrzehntealter
  Post. Standard muss deshalb sein: nur auf `127.0.0.1` lauschen,
  ausdrücklich freizuschalten fürs Heimnetz, und für unterwegs der Verweis
  auf VPN oder Tailscale statt einer Portfreigabe im Router.

- [ ] **Auch den Suchindex verschlüsseln.** Die offene Flanke der
  Archivverschlüsselung: Er liegt außerhalb des Archivs und enthält
  Betreff, Absender und Volltext im Klartext.

  Für den Anlass, um den es ging – Sicherung in der Cloud, verlorene
  Platte –, genügt der jetzige Zuschnitt, denn der Index wandert dort
  nicht mit. Auf einem Server liegt er aber neben dem Archiv, und dort
  hilft nur eine verschlüsselte Platte.

  **Warum es nicht einfach ist:** SQLite mit FTS5 braucht Klartext, um
  zu suchen. SQLCipher wäre der übliche Weg, ist aber ein zu
  kompilierendes Fremdpaket. Alles im Arbeitsspeicher zu halten, scheidet
  aus: 5.187 Mails ergeben 95 MB Index, 700.000 wären rund 13 GB.
  Feldweise zu verschlüsseln macht die Volltextsuche kaputt.

  Solange das offen ist, muss der Hinweis in `krypto.hinweis_suchindex()`
  stehen bleiben und in jeder Anleitung auftauchen. Eine Verschlüsselung
  mit einer Lücke, die niemand nennt, ist schlimmer als keine.

- [ ] **Weitere Mailquellen.** Outlook PST/OST über `libpff`, Apple Mail
  `.emlx`.

- [x] **Pakete: das `.deb` steht.** (2026-09-09) Es hängt an jedem
  Release und wird vor dem Anhängen auf einem Debian-System wirklich
  installiert und benutzt. Offen bleiben AppImage und `.dmg`.

- [ ] **Pakete für alle drei Systeme.** `.deb` und AppImage für Linux,
  PyInstaller mit Inno Setup für Windows, `.app` und `.dmg` für macOS. Für
  macOS ist zu klären, wie mit Gatekeeper umgegangen wird, solange keine
  Signatur vorliegt.

  **Solange es sie nicht gibt, ist Aktualisieren unter Linux
  Handarbeit:** `git pull` und `./install.sh` noch einmal, mit fünf bis
  fünfzehn Minuten Wartezeit für die Oberfläche. Seit dem 2026-09-04
  steht das wenigstens in der Anleitung
  ([docs/erste-schritte.md](docs/erste-schritte.md), Abschnitt 8) statt
  nirgends. Für Stephan ist das in Ordnung – für jemanden, der nur die
  Anleitung liest, ist es die Hürde vor jeder neuen Fassung.

### Offene Fragen

- [ ] **OAuth2 an einem echten Konto.** Geprüft ist der Ablauf nur gegen
  einen nachgebauten Anbieter auf dem eigenen Rechner. Stephans Konten
  liegen auf eigenen Servern und bei Proton – ein Microsoft-Konto zum
  Testen gibt es nicht.

  Zweite offene Frage: ob Googles Testmodus die Erneuerungs-Token
  wirklich nach sieben Tagen verfallen lässt. Falls ja, taugt OAuth2 bei
  Gmail nicht für den Zeitplan – die Anleitung rät dort deshalb weiterhin
  zum App-Passwort.

- [ ] **Wie verhält sich der Nextcloud-Client bei laufender Archivierung?**
  Die Sperrdatei verhindert, dass zwei Rechner gleichzeitig schreiben. Ungeklärt
  ist, was passiert, wenn der Client eine Datei anfasst, während MailBurg sie
  gerade schreibt. Zu prüfen: ob das „erst daneben schreiben, dann umbenennen"
  aus `store.py` dafür schon ausreicht.

- [ ] **Wie schnell ist die Suche bei einer halben Million Mails wirklich?**
  Am 2026-08-25 an 5.187 echten Mails gemessen (1,2 GB aus einem
  Thunderbird-Profil): **9 bis 13 ms** je Anfrage, quer durch Freitext,
  Feldsuche und Anhangstyp. Der Index belegt 95 MB, also 12 % der
  Archivgröße – die Befürchtung, der Dreizeichenindex würde ihn sprengen,
  hat sich nicht bestätigt.

  Hochgerechnet auf 500.000 Mails wären das rund 9 GB Index. Offen bleibt,
  ob die Suchzeit dann noch unter 200 ms liegt; FTS5 sollte das packen,
  gemessen ist es aber nicht.

  **Seit dem 2026-09-03 gibt es einen zweiten Weg dorthin**, und der
  hängt nicht an MailStore: Ein Anwender bietet ein Stalwart-Postfach
  mit bis zu 500.000 Testmails an. Siehe ganz oben unter »Aus dem
  dritten Nutzer-Feedback«.

  **Gemessen am 2026-09-21 – an drei echten Beständen.** Dieselben
  Suchen, dreimal je Archiv, der beste Wert (so fühlt es sich im Alltag
  an; der erste Lauf misst mit, wie viel noch von der Platte kommt):

  | Suche | 350 Mails | 18.481 Mails | 68.763 Mails |
  |---|---|---|---|
  | `rechnung` | 0 ms | **6 ms** / 2.582 | **45 ms** / 39.450 |
  | `betreff:rechnung` | 0 ms | 4 ms / 928 | 33 ms / 16.680 |
  | `hat:anhang typ:pdf` | 0 ms | 5 ms / 1.701 | 20 ms / 38.291 |
  | `jahr:2024` | 0 ms | **3 ms** / 3.106 | **3 ms** / 2.636 |
  | ein Quartal | 0 ms | **1 ms** / 572 | **1 ms** / 751 |
  | `groesse:>5MB` | 0 ms | 6 ms / 275 | 15 ms / 657 |
  | `inhalt:vertrag` | 0 ms | 7 ms / 980 | 12 ms / 5.853 |
  | **Index** | 7 MB | 346 MB | 968 MB |
  | **je Mail** | 19,5 KB | 19,2 KB | 14,4 KB |

  **Die Antwort ist eine andere als erwartet: Nicht die Bestandsgröße
  begrenzt, sondern die Trefferzahl.** Der Beleg steht in zwei Zeilen
  der Tabelle: `jahr:2024` und die Quartalssuche liefern in beiden
  großen Archiven ähnlich viele Treffer und brauchen **genau gleich
  lang** – 3 ms und 1 ms –, obwohl das eine Archiv fast viermal so groß
  ist. Wo die Zeit steigt, steigt sie mit den Treffern, und das
  sublinear: fünfzehnmal so viele Treffer kosten siebenmal so lang.

  **Hochgerechnet auf 500.000 echte Mails** (Faktor 7,3 auf das größte):

  - Index rund **7 GB** – die alte Schätzung von 9 GB war zu hoch, weil
    sie die Grundlast der kleinen Archive mitrechnete. Je größer der
    Bestand, desto weniger Index je Mail.
  - Gezielte Suchen – ein Datum, ein Absender, eine Rechnungsnummer –
    bleiben bei **1 bis 10 ms**. Sie hängen nicht am Bestand.
  - Eine breite Freitextsuche, die ein Drittel des Archivs trifft,
    landet bei **200 bis 300 ms**.

  Die Gegenprobe an 500.000 erfundenen Mails passt in dieselbe Kurve:
  52.704 Treffer in 92 ms.

  **Für ein Archiv ist das die richtige Kurve.** Wer darin sucht, sucht
  etwas Bestimmtes – und genau das kostet nichts. Teuer wird nur, was
  ohnehin niemand liest.

  ---

  **Die synthetische Gegenprobe – an 500.000 erfundenen Mails.** Angelegt in
  28,2 Minuten, 2,1 GB Archiv, 2,1 GB Index. Die Suche, so wie das
  Fenster sie stellt (zählen plus erste Seite):

  | Was jemand sucht | Treffer | Zeit |
  |---|---|---|
  | eine bestimmte Rechnung (Betreff, Wortgruppe) | 0 | **4 ms** |
  | ein Lieferschein | 1.112 | **12 ms** |
  | ein Absender in einem Jahr | 6.588 | **99 ms** |
  | ein Quartal, nach Betreff | 1.296 | **205 ms** |
  | ein ganzes Jahr | 52.704 | **92 ms** |

  Damit ist die Frage beantwortet: **unter 250 ms für alles, was ein
  Mensch tatsächlich sucht.**

  **Zwei Einschränkungen, und beide gehören dazu.** Der Bestand ist
  erfunden, und die erste Messung war deshalb wertlos: Die Mailtexte
  bestanden aus 28 wiederkehrenden Wörtern, weshalb ein »seltenes« Wort
  in 90 % aller Nachrichten vorkam. Gemessen wurden so 1.072 ms – für
  einen Fall, den es nicht gibt. *Eine Zahl ist kein Befund*, und ein
  Testdatensatz, der nicht aussieht wie die Wirklichkeit, misst die
  Wirklichkeit nicht.

  Und die Mails sind klein (4 KB). Ein echter Bestand mit Anhängen
  braucht mehr Platz; über die Suchzeit sagt das wenig, weil der
  Anhangstext ohnehin im Index steht.

- [ ] **Was beim Lasttest nebenbei auffiel: Das Aufnehmen wird
  langsamer.** Von 636 Mails/s bei den ersten Zehntausend auf 294/s am
  Ende – bei gleichbleibender Mailgröße, auf derselben Platte. Für
  einen Erstimport von einer halben Million heißt das eine halbe Stunde
  statt dreizehn Minuten.

  Zu klären wäre, woran es liegt: am wachsenden FTS5-Index, an der
  Hash-Kette, oder an der Ablage mit ihren Unterverzeichnissen. Für den
  Alltag ist es folgenlos – dort kommen Mails einzeln –, für den
  Umstieg einer Firma nicht.

- [ ] **Warum kommt das Startbild nicht in der `.exe` an?** Ausgebaut am
  2026-08-30, weil der Anlass wegfiel – nicht, weil die Frage beantwortet
  wäre. Wer sie wieder aufnimmt, findet die Spuren in
  `werkzeuge/mailburg.spec`: Das Bild war zuletzt einwandfrei, der Bau
  meldete »Building Splash«, und sichtbar wurde trotzdem nur ein leeres
  Fenster.

- [ ] **Marken bleiben eine Momentaufnahme.** Ob eine Mail gelesen oder
  beantwortet war, wird beim Archivieren festgehalten und danach nie wieder
  angefasst. Für ein Archiv ist das vertretbar – die Frage ist, ob jemand
  das anders erwartet.

### Vertagt – zum Test Mitte Oktober 2026

Stephan am 2026-08-31: »Alles was mit Windows Server, den 700.000
Mails zu tun hat, können wir auf Mitte Oktober dann zum Test
verschieben! Das kann ich vorher nicht testen!«

Beides ist gebaut oder vorbereitet – nur eben nie gelaufen. Bis zur
Prüfung steht es hier und nicht in der laufenden Liste.

- [x] **Der Windows-Dienst.** `mailburg/server/windows_dienst.py` über
  pywin32. Am 02.10.2026 auf einem Windows Server 2025 zum ersten Mal
  gelaufen – und sofort gestorben: uvicorns Vorgabe-Protokoll setzt eine
  Standardausgabe voraus, die ein Dienst nicht hat. Behoben, samt
  Umhängen der Meldungen ins Ereignisprotokoll.

  **Offen bleiben zwei Punkte**, und beide treffen uns erst im echten
  Betrieb: ob der Dienst einen Neustart des Servers übersteht, und ob er
  als LocalSystem an den Tresor kommt – er hat kein Benutzerprofil und
  damit kein `%APPDATA%`.

  Zwei Befunde der Recherche, die die Wahl bestimmt haben: Die
  Aufgabenplanung startet ein Programm auch ohne angemeldeten
  Benutzer, hält es aber nicht am Leben – stürzt es ab, bleibt es
  unten. Und NSSM, der verbreitetste Wrapper, hat seit über einem
  Jahrzehnt kein stabiles Release mehr.

  **Beim ersten Einrichten** `mailburg server` von Hand danebenlaufen
  lassen, um die Einstellungen zu prüfen, bevor der Dienst dran ist.

- [ ] **Mails aus MailStore Home holen** – und damit der Lasttest an
  rund 700.000 Mails. Die Windows-VM steht seit dem 2026-08-27;
  MailStore Home läuft darin, kommt aber nicht an das Archiv heran:
  »Invalid crypt key«. Die Ursache ist ungeklärt, versucht wurde es
  bisher einmal, unter Zeitdruck.

  **Das Archiv wird nicht gelöscht, bevor das nicht ernsthaft versucht
  wurde.** Am 2026-08-28 stand die Frage im Raum, es einfach wegzuwerfen –
  in der Annahme, der Inhalt liege ohnehin in MailBurg. Das trifft nicht
  zu: Importiert wurde aus Thunderbird und per IMAP, an MailStore ist
  niemand herangekommen. Was dort liegt, weiß niemand.

  Und es ist nicht wenig: **37 GB, 9.380 Dateien, Geschäftspost von 2010
  bis 2024** unter `/mnt/…/Firma/Mailarchiv`. Damit
  gelten Aufbewahrungsfristen – Handelsbriefe sechs Jahre, buchungs-
  relevante Unterlagen zehn. Alles ab 2016 ist heute noch pflichtig. Ein
  Programm, das beim Einhalten solcher Fristen helfen soll, darf nicht der
  Anlass sein, sie zu verletzen.

  Offene Fragen von damals: Was bietet MailStore Home unter
  »Exportieren« an? Wie viele Mails sind es? An das MailStore-Format
  selbst wird nicht herangegangen – ein Archiv, das Mails aus einem
  nachgebauten Format zieht, kann die Bytegenauigkeit nicht garantieren.

  **Die Reihenfolge ist ohnehin die richtige** (Stephan, 2026-08-26):
  Erst muss sich zeigen, wie stabil MailBurg über Wochen läuft. Ein
  Lasttest an einem Bestand, den man nicht ersetzen kann, beweist wenig,
  solange die Grundlage nicht steht.

### Nicht anfassen

- **Die Zeitpläne stehen so, wie Stephan sie will** (2026-08-26): Abruf
  ins Geschäftsarchiv alle 30 Minuten, ins Privatarchiv einmal täglich,
  Sicherung beider monatlich mit zwei Ständen. Das ist keine
  Fehleinstellung, sondern Absicht – geschäftlich wartet jemand auf
  Antwort, privat eilt nichts.

## Erledigtes

### Oktober und November 2026 – das Firmenarchiv geht in Betrieb

Fünf Wochen in einem Block, weil diese Liste in dieser Zeit nicht
fortgeschrieben wurde. Die ausführliche Fassung steht in
[CLAUDE.md](CLAUDE.md).

- [x] **Das Firmenarchiv läuft auf einem Windows Server.**
  (2026-10-02 bis 2026-10-07) Erst 70.133 Mails, dann der
  MailStore-Bestand: **589.058 Mails, Hash-Kette unversehrt über
  589.710 Einträge.** Jede der 827.199 ausgegebenen Dateien ist
  erklärt, die Rechnung geht ohne Rest auf und ist von zwei Seiten
  gegengeprüft.

  Damit ist der Punkt »700.000 Mails aus MailStore« erledigt, der seit
  dem 26.08. hier stand – samt der Frage, ob die Suche bei einer
  halben Million noch trägt. Sie tut es: Sekundenbruchteile an einem
  Arbeitsplatz im Büro.

- [x] **Der Windows-Dienst funktioniert.** (2026-10-02) Er war seit
  seinem Einbau am 31.08. nie gestartet worden; fünf Wochen stand
  »nicht geprüft« im Quelltext. Der erste Lauf förderte fünf Fehler
  zutage, darunter zwei, die den Einsatz gekippt hätten: uvicorns
  Protokoll setzt eine Bildschirmausgabe voraus, und der Dienst fand
  als LocalSystem den Suchindex nicht – ohne es zu sagen.

- [x] **Der Abruf im Dienst ist nie gelaufen.** (2026-10-06, Fassungen
  1.7.8 und 1.7.9) Zwei Fehler in derselben Funktion, die nie zur
  Ausführung gekommen war. Es gab Tests für alles *um* sie herum, nie
  für den Weg hinein. Und die Schlussmeldung sagte »Nichts Neues in 7
  Postfächern«, während alle sieben gescheitert waren.

- [x] **Der Dienst macht jetzt Texterkennung.** (2026-10-09, Fassung
  1.8.1) `core/erkennung.py` sagt seit jeher »nach jedem Abruf ein
  kleines Zeitbudget«; `ui/arbeit.py` tat das, `server/abruf.py` rief
  es nie auf. Auf einem Server gibt es kein Fenster – dort blieb
  **jeder** eingehende Scan stumm liegen.

- [x] **Ein Semikolon verschluckte alle Berichtsempfänger außer dem
  ersten.** (2026-10-09, Fassung 1.8.2) Und die Probe im
  Einrichtungsfenster meldete trotzdem Erfolg. Bei einem
  Störungsbericht heißt das: Die Vertretung wartet auf eine Warnung,
  die nie kommt.

- [x] **Das AppImage fand keine Zertifikate.** (2026-10-19, Fassung
  1.8.3) Das mitgelieferte OpenSSL kennt nur die Pfade des
  Bausystems; ohne `SSL_CERT_FILE` scheiterte jede TLS-Verbindung.
  Gemeldet von joka63, der es auf NixOS versucht hatte. Der Starter
  sucht die Zertifikate jetzt beim Wirtssystem.

- [x] **`install.sh` erkennt NixOS und sagt, warum es dort nicht
  geht.** (2026-11-01, Fassung 1.8.4) Ein PySide6-Wheel von PyPI
  erwartet Systembibliotheken an festen Orten wie `/usr/lib64`; auf
  NixOS gibt es die nicht. Behoben werden kann das nicht, erklärt
  schon – mit zwei Wegen daneben, denn ein Abbruch ohne Ausweg wäre
  eine Sackgasse. Der Hinweis von joka63 war die nützlichere Antwort
  als jede Fehlermeldung.

- [x] **Der Testlauf stürzte beim Beenden ab, sobald es mehr Tests
  wurden.** (2026-10-09) Signal 11 nach dem letzten Test, während alle
  2395 »OK« meldeten. Fünf Vermutungen gebaut und gepusht, die fünfte
  machte es schlimmer – dann klärten zehn Tests mit `assertTrue(True)`
  die Lage in drei Minuten: Es lag nie am Code, sondern an der Zahl
  der Tests. Behoben mit `tests/lauf.py`, am Symptom und mit acht
  Tests, die über den Läufer wachen.

- [x] **`pruefen` nennt fehlende Mails im Klartext.** (2026-10-07) Bei
  einem Befund ist die erste Frage nicht »wie viele«, sondern
  »welche« – und Postfach, Ordner, Datum, Absender und Betreff stehen
  im Journaleintrag direkt daneben.

- [x] **Die Weboberfläche zeigt die Nachricht neben der
  Trefferliste.** (2026-11-04, Fassung 1.8.5) Gewünscht von einem
  Mitarbeiter, mit MailStore als Vorbild. Ein Drittel Liste, zwei
  Drittel Mail, ohne JavaScript – die Auswahl hängt an der Adresse. Im
  Fenster gibt es dazu einen Umschalter unter *Ansicht*.

  **Am selben Tag am Firmenarchiv gelaufen**, im Browser wie im
  Fenster – der übliche Vorbehalt »nur gegen Testdaten geprüft« gilt
  hier also nicht mehr.

- [x] **Virenscanner-Ausnahmen stehen in den Anleitungen.**
  (2026-10-09)

- [x] **Browser-Screenshots entstehen im Screenshot-Werkzeug.**
  (2026-10-02) `werkzeuge/screenshots_server.py`, mit QtWebEngine
  statt Playwright – kein zweiter Browser-Download für ein paar Bilder.

### Am 2026-09-04

Zwei Punkte von der Liste, dazu die Fassung **1.3.0**.

- [x] **Der Restore ist vollständig.** Viele Nachrichten auf einmal aus
  dem Archiv heraus – als Maildir, MBOX, einzelne `.eml` oder über IMAP
  zurück in ein Postfach. Die Einzelheiten stehen oben unter »Aus dem
  dritten Nutzer-Feedback«; hier nur der Satz, um den es ging:
  **Zweimal zurückspielen schreibt nichts doppelt.**

- [x] **Das rote Wappen steht in der Weboberfläche.** Erzeugt seit dem
  31.08., abgeholt hat es bis heute keine einzige Stelle.

- [x] **Wie man unter Linux aktualisiert, steht jetzt in der
  Anleitung.** `git pull` und `install.sh` noch einmal – und dazu der
  Satz, dass Archiv, Kontenliste, Suchindex und Schlüsselbund dabei
  unangetastet bleiben. Das war nirgends gesagt, und es ist die erste
  Frage, die sich jemand vor einem Update stellt.

### Am 2026-09-01

- [x] **JMAP als zweiter Abrufweg.** (2026-09-01) Von einem Anwender
  gewünscht. `sources/jmap.py`, Anleitung in [docs/jmap.md](docs/jmap.md).

  Der Gewinn ist `Email/changes`: Es beantwortet in einer Anfrage, was
  seit dem letzten Lauf dazugekommen ist. Über IMAP baut MailBurg das
  über die höchste bekannte Nachrichtennummer je Ordner nach – eine
  Näherung, bei der nachträglich einsortierte Mails durchrutschen.

  Ordner werden über ihre Rolle beurteilt, nicht über den Namen; der
  Gmail-Fall (`all` enthält alles doppelt) ist mit abgedeckt. Die
  Nachricht kommt byteweise über die Download-Adresse.

  **Offen war: ein echter Anbieter.** Geprüft war nur gegen
  `tests/fake_jmap.py`. **Erledigt am 2026-09-03** – der Anwender, der
  JMAP gewünscht hatte, hat rund 5.000 Nachrichten aus einem selbst
  betriebenen Stalwart geholt, 200 davon in unter fünf Sekunden.

  Fastmail bleibt offen und ist nicht dasselbe: Dort meldet man sich mit
  einer Zugriffsmarke an statt mit Benutzername und Passwort, und die
  Ordnerrollen kommen von einem fremden Anbieter. Ein kostenloses
  Probekonto gibt es dort.

- [x] **Eine verwaiste Sperre räumt MailBurg selbst weg** (2026-09-01),
  und wo es nicht sicher ist, fragt es. Vier Lagen: keine Sperre,
  verwaist auf diesem Rechner, laufender Vorgang, fremder Rechner – nur
  die letzte braucht eine Entscheidung, und die trifft der Anwender.

- [x] **Der Neuaufbau holt den erkannten PDF-Text zurück.**
  (2026-09-01) Der Kommentar in `erkennung.py` sagte seit jeher,
  welcher Schlüssel dafür da ist; abgeholt hat ihn niemand. Wer den
  Index neu baute, fand seine Scans nicht mehr – ohne Meldung.

### Am 2026-08-31

- [x] **Zeitstempel nach RFC 3161.** (2026-08-31)
  `mailburg siegel ARCHIV --zeitstempel freetsa` holt eine Beglaubigung
  von dritter Seite. Die Hash-Kette beweist die *Reihenfolge* der
  Einträge, nicht den Zeitpunkt – die Uhrzeit darin stammt vom eigenen
  Rechner, und die lässt sich stellen.

  Übertragen wird ein SHA-256, 32 Byte. Der Dienst erfährt, dass jemand
  um 14:03 Uhr *etwas* gestempelt hat. Trotzdem ausdrücklich
  einzuschalten und nirgends voreingestellt: MailBurg verspricht, sich
  nur mit den eingetragenen Mailservern zu verbinden.

  ASN.1 von Hand (`core/der.py`), keine Fremdbibliothek – geprüft
  gegen `openssl`, das die Anfragen liest und die Stempel verifiziert.
  Die Signatur des Dienstes prüft MailBurg nicht selbst; dafür
  schreibt `siegel --ausgeben` Stand und Stempel als Dateien heraus,
  mitsamt dem `openssl ts -verify`, der beides prüft.

  **Erledigt am 2026-09-21:** Beide hinterlegten Dienste wurden
  gefragt und haben geantwortet – FreeTSA und die DFN-Stelle. Der
  Stempel von FreeTSA ging anschließend durch die unabhängige Prüfung:

  ```
  openssl ts -verify -data stand.txt -in stempel.tst -token_in -CAfile cacert.pem
  → Verification: OK
  ```

  Damit ist belegt, dass MailBurgs von Hand gebautes ASN.1 Anfragen
  erzeugt, die ein echter Dienst annimmt, und dass seine Antworten mit
  Standardwerkzeugen prüfbar sind.

  **Ein Befund kam dabei heraus, und er betraf den Rat, nicht den
  Code:** Der Prüfbefehl stand im Modulkopf und in der Fehlermeldung
  verkürzt als `openssl ts -verify` – ohne `-token_in`. So bricht er
  ab, mit einer ASN.1-Meldung, die nach einem kaputten Stempel
  aussieht. Ausgeführt hatte ihn nie jemand. Er steht jetzt an einer
  Stelle (`zeitstempel.openssl_befehl()`), und ein Wächtertest sucht
  im ganzen Repo nach verkürzten Aufrufen.

- [ ] **Was am Zeitstempel weiterhin offen ist.** Der Lauf war eine
  Einzelprobe von Hand. Ungeprüft bleibt: ein Siegel im Alltag über
  Wochen, das Verhalten bei einem Dienst, der zeitweise nicht
  antwortet, und die Frage, ob die abgelegten Stempel nach einem
  Archivumzug noch prüfbar sind. Das Wurzelzertifikat gehört dafür
  neben das Archiv – in der Anleitung steht das, getan hat es noch
  niemand.

- [x] **Die Lesbarkeit der Oberfläche.** (2026-08-31) Aus einer
  Meldung Stephans über ein zu schmales Auswahlfeld wurden sechs
  Runden und vier Fehlerklassen: Auswahlfelder so breit wie das Layout
  statt wie ihr Inhalt; aufgeklappte Listen, die bei 120 px blieben,
  während die Box mitwuchs; Dialoggrößen als geratene Zahlen; und
  umbrechende Texte, die zusammengedrückt wurden, weil Qt nur auf
  ausdrückliche Ansage nach der nötigen Höhe fragt.

  Dazu: Die Schriftgröße wirkte nur auf das Hauptfenster – Menüs,
  Dialoge und das Lesefenster sind eigene Fenster. Und **Strg++ tat
  gar nichts**, weil dasselbe Kürzel zweimal an derselben Aktion hing;
  Qt hält das für mehrdeutig und löst dann keines aus.

  `werkzeuge/lesbarkeit.py` macht die Prüfung wiederholbar.

- [x] **Die Archivverschlüsselung.** (2026-08-31) Der letzte offene
  Brocken der Server Edition. `mailburg anlegen … --verschluesseln` oder
  das Häkchen im Assistenten; verschlüsselt werden Mails und Journal,
  also alles im Archivordner. Anleitung:
  [docs/verschluesselung.md](docs/verschluesselung.md).

  Zwei Ebenen (Archivschlüssel, eingewickelt in Passwort *und*
  Notschlüssel), damit ein Passwortwechsel nicht 700.000 Dateien neu
  schreiben muss. Auch die Dateinamen sind verdeckt – der Klartext-Hash
  hätte verraten, ob eine bestimmte Mail im Archiv liegt.

  scrypt statt Argon2id, gegen den ursprünglichen Entwurf: Es steckt in
  `hashlib`, und ein Archivprogramm sollte in zwanzig Jahren ohne
  nachzuinstallierende Pakete an seine Schlüssel kommen.

  **Der Suchindex bleibt offen** – siehe oben unter »Auch den Suchindex
  verschlüsseln«. Das steht in jeder Anleitung dabei.

  Drei Fehler kamen dabei ans Licht, zwei in altem Code: die Kennwerte
  der Ableitung, die nicht zu dem passten, womit abgeleitet wurde; die
  abgebrochene Journalzeile, die das Archiv aussperrte; und wieder die
  Sperrdatei, die liegenblieb.

- [x] **Der Gesprächsverlauf.** (2026-08-31) Ging eine Sache mehrmals hin
  und her, zeigt MailBurg jetzt den ganzen Austausch: in der Vorschau als
  Zeile (*Gespräch: 7 Nachrichten – erste vom …, letzte vom …*), im
  Browser als anklickbare Liste unter der Nachricht.

  **Über die Kopfzeilen, nicht über den Betreff.** Jede Antwort trägt in
  `References` die Kennungen ihrer Vorgänger; die erste davon ist die
  Wurzel, und alles mit derselben Wurzel gehört zusammen. Der Betreff
  wechselt im Verlauf (»Re:«, »AW:«, »Fwd:«), und zwei Mails mit
  »Rechnung« im Betreff haben meistens nichts miteinander zu tun. Am
  Testarchiv belegt: Von vier Mails mit dem Betreff »Angebot« sind drei
  verkettet – der Verlauf findet genau diese drei.

  Die Kennungen stehen mal mit spitzen Klammern in der Mail und mal ohne.
  Wer sie übernimmt, wie sie kommen, baut Verläufe, die nie
  zusammenfinden; sie werden deshalb einheitlich abgelegt.

  Der Verlauf geht durch dieselbe Rechteprüfung wie die Suche – der Test
  in `tests/test_sicht.py` besteht darauf.

  **Bestehende Archive brauchen einen `mailburg neuaufbau ARCHIV`.** Die
  Angaben stehen in jeder Mail, wurden bis 0.12 aber nicht in den
  Suchindex übernommen (`SCHEMA_VERSION` 1 → 2); ein älteres Archiv
  öffnet sich erst danach. Die Spalte leer nachzurüsten wäre bequemer
  und gefährlicher gewesen – dann sähen Verläufe vollständig aus und
  wären halb. Verloren ist nichts, und der Befehl aus der Meldung kommt
  auch an ein Archiv mit veraltetem Index heran.

- [x] **Das Datum folgt jetzt auch dem Rest: Deutsch.** (2026-08-31)
  `ui/datum.py` fragte `QLocale` und damit die Systemeinstellung,
  während `ui/app.py` Qts eigene Beschriftungen **fest** auf Deutsch
  stellt. Heraus kam »Weiter« neben »8/24/2026«, auf einem Bauserver
  ohne Spracheinstellung »24 08 2026«.

  Stephans Entscheidung: alles auf Deutsch. Die Umrechnung liegt jetzt
  in `core/sprache.py` – damit Fenster und Weboberfläche dieselbe
  benutzen. Auch die Eingabefelder der Suchmaske folgen ihr, denn wer
  dort tippt, tippt in derselben Schreibweise wie in die Suchsprache
  (`seit:01.01.2025`).

  Der Test, der vorher festhielt, dass die Sprache das Format bestimmt,
  hält jetzt das Gegenteil fest.

### Am 2026-08-30

- [x] **Der Rückweg: „In Mailprogramm öffnen".** Damit stehen alle drei
  Wege aus dem Archiv. Rechte Maustaste auf eine Nachricht, und sie geht
  in Thunderbird, Outlook oder Apple Mail auf.

  Noch am selben Abend an Stephans Rechner bestätigt: »funktioniert
  1a«. Damit ist der Weg nicht nur gebaut, sondern gelaufen – unter
  Linux mit Thunderbird. Windows und macOS bleiben ungeprüft; dort
  entscheidet `os.startfile` beziehungsweise `open`, was passiert.

  **Die Frage war nie das Öffnen, sondern die Datei.** Eine `.eml` ist
  die vollständige Nachricht – Text, Anhänge, Adressen. In `/tmp` darf
  auf einem Mehrbenutzersystem jeder mitlesen; sie liegt deshalb im
  Zwischenspeicher des Benutzers, in einem Ordner mit `0700`, und die
  Datei selbst hat `0600`.

  **Verschwinden muss sie auch.** Sofort geht nicht – das Mailprogramm
  liest sie ja noch. Aufgeräumt wird zweimal: beim nächsten Öffnen
  alles, was älter als vier Stunden ist, und beim Beenden von MailBurg
  der ganze Ordner. Was sich nicht löschen lässt, weil Windows es
  festhält, bleibt bis zum nächsten Mal liegen und bricht nichts ab.

- [x] **Ausschlussregeln für private Mails.** Gebaut als
  Einstufungsregeln: `core/regeln.py`, `mailburg regeln`, *Post → Beim
  Aufnehmen einstufen …*, [docs/regeln.md](docs/regeln.md).

  **Anders als hier ursprünglich gedacht.** Der Punkt hieß
  »Ausschluss« – Post von der Archivierung ausnehmen. Mit Stephan am
  2026-08-30 anders entschieden: Geholt wird alles, die Regel bestimmt
  nur die Einstufung. Eine Regel, die schon das Holen verhindert, wirft
  weg, was sie trifft; wer später merkt, dass sie zu weit griff, hat die
  Post verloren, falls sie im Postfach inzwischen gelöscht wurde. Eine
  falsche Einstufung lässt sich zurücknehmen.

  Damit ist der ursprüngliche Zweck erfüllt – private Post unterliegt
  keiner Aufbewahrungsfrist mehr –, der Datenschutzgedanke des alten
  Eintrags aber nur halb: Die Mail *liegt* weiterhin im Geschäftsarchiv.
  Wer sie dort gar nicht haben will, löscht sie; als privat eingestuft
  steht dem keine Frist entgegen.

  Der Hinweis von 2026-08-26 gilt weiter und steht jetzt auch in der
  Anleitung: **Die Trennung an der Quelle ist vorzuziehen.** Getrennte
  Postfächer sind eine Tatsache, eine Regel ist eine Zusicherung, die
  das Programm geben muss. Wer aber ein gemischt genutztes Firmenkonto
  erbt, kann nicht mehr neu strukturieren – für den ist die Regel da.

- [x] **Windows 11 auf echter Hardware geprüft.** Der erste Durchgang
  außerhalb der VM, mit einer frisch gebauten `.exe` aus Commit
  `70403ee`. Zeitplan, Sicherungsdialog und alles Übrige liefen –
  Stephan: »Ansonsten haben alle Dinge funktioniert.«

  Zwei Ergebnisse, die keine VM hätte liefern können:

  **Der Start dauert Sekunden, nicht zwanzig.** In der VM waren es 20–25
  Sekunden; davon ging fast alles auf die Virtualisierung, nicht auf das
  Auspacken der 160 MB. Damit ist auch die Frage erledigt, ob eine
  einzelne Datei der richtige Weg ist – sie ist es.

  **Das Startbild ist ausgebaut.** Es erschien auch auf echter Hardware
  nicht, sondern nur ein leeres Fenster: »es ist genau das selbe Fenster
  was ohne Inhalt aufgeht, wie in der VM«. Zwei echte Fehler waren zuvor
  behoben (16 Bit statt 8, `always_on_top`), das Bild war zuletzt
  einwandfrei – warum die Ressource nicht ankommt, steht jetzt unter den
  offenen Fragen.

  Ausgebaut wurde es trotzdem, und aus einem anderen Grund: Bei einem
  Start von wenigen Sekunden ist der Anlass weg. Ein Bild, das aufblitzt
  und verschwindet, verunsichert mehr als die Wartezeit, gegen die es
  antreten sollte – ein leeres erst recht. Die Begründung steht in
  `werkzeuge/mailburg.spec`, ein Test hält sie fest.

- [x] **Die `.exe` vor dem Prüfen neu bauen.** Am Vormittag lag ein
  Bildschirmfoto vor, das den alten Zeitplanfehler zeigte
  (»unerwarteter Knoten«, `RandomDelay`) – der steckte seit dem Vortag
  nicht mehr im Quelltext. Die gelaufene Datei war älter als die
  Korrektur.

  Das ist der teure Fehler dieser Art: Man prüft eine alte Fassung und
  hält den Befund für aktuell. Wer die nächste Prüfung ansetzt, baut
  vorher neu und schreibt sich den Commit auf, aus dem gebaut wurde.

  Dasselbe Bild brachte allerdings einen echten Fund: Die Meldung stand
  als »enth„lt« da statt »enthält«. Behoben, siehe Änderungsprotokoll.

- [x] **Die Windows-Anleitung ist vollständig.** Das letzte fehlende Bild —
  das Hauptfenster mit dem Beispielarchiv — ist aufgenommen, mit der neuen
  `.exe` aus Commit `b3d1aa5`. Unten steht jetzt „1 Mail im Archiv" statt
  „1 Mails": die Gegenprobe für die Korrektur vom Vortag, an genau der
  Stelle, an der der Fehler aufgefallen war.

- [x] **Die Zahlwörter auf der Kommandozeile.** Zwölf Stellen, darunter
  „Hash-Kette: unversehrt (1 Einträge)" — die stand in keiner Liste.
  Gefunden, indem ein Archiv mit einer einzigen Mail angelegt und jeder
  Befehl einmal aufgerufen wurde.

- [x] **WinError 123 wird erklärt.** Ein Pfad mit unaufgelöster Variable ist
  kein „Platte weg". Die Behandlung stammte vom Windows-Durchgang am 28.08.
  und war nie committet worden.

- [x] **Die englische TODO nachgezogen.** Sie stammte aus der Zeit vor dem
  26.08. und führte Texterkennung und OAuth2 als offen, obwohl es beides
  längst gibt. Wer nur Englisch las, hielt MailBurg für weiter zurück, als
  es ist – die Umkehrung dessen, was `RECHTLICHES.md` verlangt, aber
  falsch ist beides. Bei der Gelegenheit stehen beide Listen wieder in
  derselben Ordnung.

### Am 2026-08-29

- [x] **OAuth2.** Anmeldung ohne App-Passwort nach RFC 7636 (PKCE), Marken
  im Schlüsselbund, Erneuerung mit Vorlauf beim Verbindungsaufbau, auf
  beiden Wegen bedienbar. [docs/oauth2.md](docs/oauth2.md). Was daran
  ungeprüft bleibt, steht oben unter den offenen Fragen.

- [x] **Die Bilder aus der Historie bereinigt.** Auf einer alten Fassung
  von `docs/bilder/automatisierung.png` stand der echte Sicherungspfad –
  mit Stephans Vornamen darin. Die Textbereinigung vom selben Tag hatte sie
  nicht erfasst: `git filter-repo --replace-text` arbeitet auf Text, ein
  PNG ist Binärdatei.

  Alle vierzig Bildfassungen der Historie wurden mit Texterkennung
  geprüft; betroffen war genau eine. Ihr Inhalt ist gegen die saubere
  Fassung getauscht. Nachgeprüft an einem frischen Klon von GitHub: 39
  Bildfassungen, alle sauber – 39 statt 40, weil die getauschte Fassung nun
  mit der bestehenden zusammenfällt. 196 Commits, beide Tags stehen, das
  Release v0.10.0 samt `.exe` ist unversehrt.

  Sicherung: `…/MailBurg-vor-bildbereinigung-2026-08-29.bundle`, ausserhalb des Repos

- [x] **Zehn Fehler aus dem Bilder-Durchgang.** Ausgelöst von einem
  Beispielarchiv mit genau einer Mail darin: „1 Mails im Archiv" in der
  Statuszeile, dieselbe Lücke beim Einstufen, bei den Fristen, beim
  Einlesen einer Sicherung und auf der Abschlussseite des Assistenten;
  dazu „Das Archiv liegt in None", ein Bild, das etwas anderes zeigte als
  seine Bildunterschrift, siebzehn Alternativtexte ohne Inhalt, „? (2)"
  für Mails ohne lesbares Datum und `C:/Users/…` statt `C:\Users\…` unter
  Windows. Alles behoben, mit Tests.

- [x] **Der Sicherungsdialog schlägt einen Ordner vor.** Vorher kam auf
  „Übernehmen" eine Fehlermeldung für ein leeres Feld, das der Dialog
  selbst leer gelassen hatte. Cloud vor externer Platte vor anderem
  Laufwerk; der Benutzerordner nie, und lieber kein Vorschlag als einer
  auf der Platte des Archivs.

- [x] **Das Bild des Zeitplandialogs unter Windows** ist in der Anleitung.

- [x] **Was passiert, wenn jemand einen IMAP-Ordner umbenennt?**
  Nachgestellt und behoben. Die Vermutung stimmte: Der Ordner wurde
  zweimal geführt, jede Mail bekam einen zweiten Fundort, das Journal
  verdoppelte sich. Bei drei Mails waren es sechs Einträge statt drei;
  bei fünftausend entsprechend.

  Erkannt wird es über `UIDVALIDITY` – die bleibt beim Umbenennen
  gleich, so verlangt es RFC 3501. RFC 8474 (`OBJECTID`) wäre der
  sauberere Weg, kennen aber längst nicht alle Server.

  **Nur bei genau einem verschwundenen und genau einem neuen Ordner.**
  Zwei Ordner können dieselbe `UIDVALIDITY` tragen; der Standard
  verlangt Eindeutigkeit nur innerhalb eines Ordners über die Zeit. Im
  Zweifel geschieht nichts – dann wird eben doppelt gelesen, wie bisher.
  Ein falsch zusammengeführter Ordner wäre deutlich schlimmer.

### Am 2026-08-28

- [x] **Die `.exe` für Windows.** Eine einzelne Datei, 152 MB, ohne Python
  und ohne Installation. Gebaut von GitHub selbst, an
  [v0.10.0](https://github.com/Stephan-Lefty/MailBurg/releases/tag/v0.10.0)
  angehängt. Die Texterkennung ist enthalten – poppler, tesseract und die
  deutschen Sprachdaten.

- [x] **In der VM ausprobiert, mit einem echten Postfach.** Einrichtung,
  IMAP-Abruf, Suche, Vorschau, Texterkennung und der regelmäßige Abruf
  über die Windows-Aufgabenplanung. Dabei kamen sechs Fehler ans Licht,
  die unter Linux nie aufgefallen wären – darunter zwei, die den Zeitplan
  unbrauchbar gemacht hätten.

- [x] **Umlaut-Umschreibungen in der Suche.** Die Frage »Lohnt der
  Aufwand?« hat sich beim Nachmessen beantwortet: Es ging nicht nur um
  `mueller`, sondern auch um `strasse` gegen `straße` – und in der Schweiz
  gibt es überhaupt kein ß. Die Suchanfrage fächert jetzt selbst auf.

- [x] **Meldet MailBurg, wenn das Sicherungsziel fehlt?** Nachgestellt: Es
  meldete nichts. MailBurg legte den Ordner mit `mkdir -p` an, schrieb die
  Sicherung hinein und gab 0 zurück. Bei einem Einhängepunkt ohne
  eingehängten Datenträger wäre sie damit auf der Systemplatte gelandet –
  und aufgefallen wäre es erst, wenn man sie braucht.

  MailBurg legt jetzt eine Marke im Zielordner ab und prüft sie. Fehlt
  sie in einem leeren oder fehlenden Ordner, bricht der Zeitplan mit
  Rückgabewert 1 ab, statt an den falschen Ort zu schreiben. Von Hand
  darf weiterhin angelegt werden – wer danebensteht, richtet gerade ein.
  Dazu ein Hinweis, wenn Sicherung und Archiv auf demselben Datenträger
  lägen; das stand bisher nur als Ratschlag im Dialogtext.

  **Zu Stephans Aufbau:** Die Sorge trifft ihn nicht.
  `/mnt/…/Storage-Box/` ist kein Einhängepunkt, sondern ein
  gewöhnlicher Ordner auf dem RAID – dort kann nichts „nicht eingehängt"
  sein. Und die Archive liegen auf der USB-Platte, also auf einem
  anderen Datenträger als die Sicherungen. Fehlt *die* Platte, meldet
  MailBurg „kein Archiv" und bricht ab (Rückgabewert 2).

- [x] **`konten zuordnung` zeigt Archivnamen, keine Kennungen.** Die
  Ausgabe ist zugleich nach Archiven gruppiert – die Frage lautet »was
  landet in meinem Geschäftsarchiv?«, und die beantwortete eine Liste, in
  der jedes Postfach seine Kennung wiederholt, nur mühsam. Namen, die
  MailBurg nicht auflösen kann, bleiben Kennungen: Ein Archiv auf einer
  abgezogenen Platte hat trotzdem Postfächer.

- [x] **Aufbewahrungskategorien: das Einstufen gibt es jetzt.**
  `mailburg einstufen ARCHIV SUCHE KATEGORIE`, mit Journalvorgang
  `classify` und Trockenlauf ohne `--wirklich`. Belegt ist auch die
  Wirkung: Eine Mail von 2019 ist als Buchungsbeleg bis Ende 2027
  gesperrt, als Handelsbrief schon frei.

  **Auch in der Oberfläche:** *Post → Aufbewahrung festlegen …*, mit
  einem Fenster, das vorher sagt, wie viele Mails betroffen sind und wie
  lange sie danach geschützt sind. Nur im Geschäftsarchiv sichtbar.

  Die Frage, ob sich Handelsbrief und Buchungsbeleg automatisch
  unterscheiden lassen, bleibt offen und ist bewusst nicht angefasst: Ein
  Vorschlag, den der Anwender bestätigt, setzt voraus, dass er ihn
  beurteilen kann – und bei einer falschen Automatik merkt es niemand.

- [x] **Fälligkeitsbericht.** `mailburg faellig` und eine Nachfrage in der
  Oberfläche, einmal im Jahr ab dem 1. Mai.

  Der Stichtag geht auf Stephan zurück: »Dann kommt diese Anfrage nur
  einmal im Jahr.« Nicht ab dem 1. Januar, wenn die Fristen ablaufen –
  eine Meldung bei jedem Öffnen wird weggeklickt, ohne gelesen zu
  werden.

  **Auch im Privatarchiv**, ebenfalls seine Anregung, aber mit anderem
  Ton: keine Fristen, nur ein Hinweis auf Post älter als zehn Jahre, und
  ausdrücklich der Satz, dass Alter kein Grund zum Löschen ist.

- [x] **Auskunftsexport nach Art. 15 DSGVO.** `mailburg auskunft` und
  *Archiv → Auskunft nach DSGVO …*. Als ZIP mit den unveränderten `.eml`
  und einem Begleitblatt, nicht als PDF: Eine Mail als PDF zu drucken
  heißt, sie zu verändern.

  Das Begleitblatt nennt ausdrücklich, was MailBurg *nicht* entscheiden
  kann – Daten Dritter in denselben Nachrichten (Art. 15 Abs. 4) und die
  Vollständigkeit bei mehreren Adressen. Der Vorgang steht im Journal,
  wegen der Rechenschaftspflicht aus Art. 5 Abs. 2.

- [x] **Verfahrensdokumentation erzeugen.** `mailburg verfahrensdoku` und
  *Archiv → Verfahrensdokumentation …*. Sieben Abschnitte als Markdown;
  was MailBurg nicht wissen kann, steht als `[BITTE ERGÄNZEN]` da und
  wird beim Speichern gezählt.

  Aufgeführt werden nur die Postfächer *dieses* Archivs. Die Kontenliste
  gilt für das ganze Programm – wer zwei Archive führt, hätte sonst in
  beiden Dokumentationen dieselben Postfächer stehen, und in keiner der
  beiden stünde die Wahrheit.

- [x] **Was passiert bei einem Archiv auf einer Platte, die zwischendurch
  weggeht?** Nachgestellt, indem der Archivordner mitten in einem Import
  von 3.000 Mails weggezogen wurde – für das Programm fast dasselbe wie
  eine abgezogene Platte.

  **Das Archiv bleibt heil.** 1.000 Mails abgelegt, Hash-Kette
  unversehrt, Journal und Ablage stimmen überein. Die Reihenfolge
  Ablage → Journal → Index hält, was sie verspricht. Am ursprünglichen
  Pfad entsteht auch kein Torso.

  **Die Meldung taugte nicht.** Es schlug ein nackter Python-Traceback
  durch – ein Wall aus Zeilen, der die einzige wichtige Frage nicht
  beantwortet: Ist mein Archiv jetzt kaputt? Jetzt steht dort, was
  passiert ist, dass nichts zu Schaden gekommen sein kann und was zu tun
  ist. Rückgabewert 4.

### Am 2026-08-27

- [x] **Windows im Betrieb erprobt.** Der erste echte Lauf überhaupt.
  MailBurg startet, die Oberfläche erscheint, der Assistent läuft durch,
  die Platzanzeige stimmt, und Passwörter landen in der
  Anmeldeinformationsverwaltung. Vier Fehler kamen dabei zutage – der
  Python-Platzhalter in `install.ps1`, eine falsche Fassungsnummer in
  `pyproject.toml`, ein grauer Weiter-Knopf ohne Begründung und ein
  Assistent, der die Postfächer keinem Archiv zuordnete. Alle behoben.

  Damit ist das Windows-Versprechen im README belegt statt behauptet.
  macOS bleibt unerprobt und ohne Aussicht auf ein Testgerät.

- [x] **Dunkles Thema: die Bereiche abgrenzen.** Nachgemessen ergab sich,
  dass es kein Farb-, sondern ein Kantenproblem war: Zwischen
  Fensterhintergrund und Inhaltsbereich liegt ein Kontrastverhältnis von
  1,15, in *jedem* Thema. Gezeichnet werden jetzt Rahmen in der
  Systemfarbe ``Mid`` – für alle Fenster, auch für die Gruppen der
  Ersteinrichtung, die Stephan als das Schlimmste benannt hatte.
  Platzhaltertexte bekommen im Dunkeln 70 Prozent Deckkraft statt Qts 50.

  **Am Gerät noch nicht geprüft**: Stephan sieht es sich später auf dem
  14-Zoll-Laptop an. Ein einheitlicher Grauton für beide Themen wurde
  durchgerechnet und verworfen – er käme auf 3,90 in beide Richtungen,
  während die abgeleitete Lösung im Dunkeln 7,05 erreicht.

- [x] **Scans mit riesigen Seitenmaßen.** Ein Scan aus der
  iPhone-Kamera-App misst 4507 × 6681 Punkte; bei 300 dpi wären das 523
  Megapixel, woran tesseract stumm erstickte. Die Auflösung richtet sich
  jetzt nach der Seitengröße. Passwortgeschützte PDF melden das, statt
  sich als »kein Text erkannt« auszugeben.

- [x] **Dokumente melden, aus denen kaum Text kam.** Erledigt heißt nicht
  gelesen – wer das nicht erfährt, hält sein Archiv später für
  unvollständig.

- [x] **Beim Öffnen steht die jüngste Nachricht oben**, für jedes Archiv
  gleich.

- [x] **Menüpunkt »Hilfe → Info«.** Urheber, Fassung und die beiden Wege
  für Fehlermeldungen.

### Am 2026-08-26

- [x] **Doppelte Anhänge nur einmal erkennen.** Ein Anhang, der an
  mehreren Mails hängt, ging mehrfach durch tesseract. Am
  Geschäftsarchiv gemessen: 222 gelesene Dokumente, aber nur 67
  verschiedene – 70 Prozent der Rechenzeit waren Abschriften. Verglichen
  werden jetzt die Bytes des Anhangs, über Läufe und Archive hinweg;
  `mailburg vorrat` holt das für schon erkannte Bestände nach.

- [x] **Grafische Oberfläche mit PySide6.** Dreispaltig, Suche beim
  Tippen, Vorschau mit Anhangsliste, Doppelklick öffnet die Nachricht in
  einem eigenen Fenster. Dazu Menüs für Archiv, Post, Suchen, Ansicht,
  Einstellungen und Hilfe, ein Handbuch in zehn Kapiteln und
  Schriftgrößen über Strg + / − / 0.

- [x] **Suchmaske nach dem Vorbild von MailStore.** Sie baut einen
  Suchausdruck zusammen und zeigt ihn an – die Maske kann nichts, was die
  Suchsprache nicht kann.

- [x] **Der Rückweg ins Postfach**, zwei von drei Wegen: „Zurücklegen…"
  per IMAP `APPEND` mit dem ursprünglichen Datum, auch in ein anderes
  Postfach als das der Herkunft, und „Als Datei speichern…" als `.eml`.
  Anhänge öffnen per Doppelklick.

- [x] **Bestehende Archive neu indizieren**, an beiden Archiven erprobt.
  Das Programm weist inzwischen von selbst darauf hin, wenn der Index
  leer ist, aber Dateien auf der Platte liegen.

- [x] **Texterkennung aus der Oberfläche.** Parallel über mehrere Kerne,
  Kernzahl wählbar, kleinste Dokumente zuerst, läuft beim Schließen des
  Fensters im Hintergrund weiter.

- [x] **Archivsicherung als eine komprimierte Datei**, mit Zeitplan über
  systemd-Timer, eine Einheit je Archiv.

### Am 2026-08-25

- [x] **Archivformat mit Hash-Kette.**
- [x] **Bytegenaue, inhaltsadressierte Ablage.**
- [x] **Grabsteine und Fristenschutz.**
- [x] **Suchindex mit zweitem Index über Dreizeichengruppen.**
- [x] **Mailparsing, robust gegen kaputte Kopfzeilen und Kodierungen.**
- [x] **Thunderbird-, Maildir- und MBOX-Quellen.**
- [x] **Kommandozeile und 121 Tests.**
- [x] **Rechtslage DE/AT/CH aufgearbeitet.**
- [x] **Suchsprache erweitert:** `datei:*.jpg` mit Platzhaltern über GLOB,
  `archiviert:` für den Zeitpunkt der Aufnahme ins Archiv (aus dem
  Journal, nicht von der Uhr), `groesse:>5MB`, `wichtigkeit:hoch` aus
  allen drei gebräuchlichen Kopfzeilen, sowie `cc:`, `bcc:` und `direkt:`
  über eine eigene Empfängertabelle.
- [x] **IMAP-Abruf mit Kontenverwaltung.** Passwörter im Schlüsselbund,
  inkrementell über `UIDVALIDITY` und den Höchststand aus dem Archiv,
  gescheiterte Mails werden vorgemerkt. `CONDSTORE` blieb außen vor: Es
  hilft nur beim Nachziehen geänderter Marken, und die archivieren wir
  ohnehin nur als Momentaufnahme.
