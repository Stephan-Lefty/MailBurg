[Deutsch](CHANGELOG.md) | [Übersicht](README.md) | [TODO](TODO.md) | [Anleitungen](docs/README.md) | [MailBurg Server](docs/mailburg-server.md)

# Änderungsprotokoll

Alle nennenswerten Änderungen an MailBurg stehen hier.

Das Format folgt [Keep a Changelog](https://keepachangelog.com/de/1.1.0/),
die Versionsnummern folgen [Semantic Versioning](https://semver.org/lang/de/).

## [Unveröffentlicht]

## [1.9.4] – 2026-12-17

### Behoben

- **Die Trefferliste sprang an den Anfang, sobald man einen Anhang
  öffnete.** Stephan am 03.12.2026: *»wenn ich dann auf die rechte
  Seite klicke, weil dort eine pdf drin ist, die öffnen möchte, dann
  scrollt die linke Leiste wieder ganz nach oben«* — bei 595.000
  Mails und fünfzig Treffern je Seite sucht man seine Stelle danach
  von Hand wieder.

  **Dem Anhang-Link fehlte `download`.** Der Browser hielt ihn
  deshalb für eine Navigation: Er verließ die Seite, fragte den
  Anhang ab, bekam vom Server `Content-Disposition: attachment` — und
  lud doch nur herunter. Die Reise war umsonst, aber die Seite war
  durch sie hindurch.

  **An der Funktion ändert sich nichts**, denn ein Anhang kommt
  ohnehin immer als Download; der Dienst setzt `attachment` und
  `application/octet-stream`, damit kein fremdes HTML in seinem
  Kontext läuft. Das Attribut sagt dem Browser nur vorher, was er
  nachher sowieso erfährt.

  *Dass es so gemeint war, stand schon im Skript der Oberfläche:* Es
  zeigt »MailBurg sucht …« bei jedem Klick auf einen eigenen Link,
  **außer bei einem mit `download`**. Für Anhänge blitzte der Hinweis
  also auf, obwohl nichts gesucht wurde — auch das ist jetzt weg.

  Dasselbe galt für **»Als Datei speichern (.eml)«**, an beiden
  Stellen, an denen der Knopf steht. **Nicht** dagegen für »Im
  Mailprogramm öffnen«: Der liefert absichtlich `inline` aus, damit
  das Betriebssystem die Nachricht an Outlook oder Thunderbird
  übergibt. Ein `download` hätte dort genau den Zweck des Knopfes
  zerstört und die Mail stattdessen in den Download-Ordner gelegt.

  **Nur die Weboberfläche ist betroffen.** Die Fassung mit eigenem
  Fenster kennt das Problem nicht: Dort ist die Trefferliste ein
  Qt-Element, das seine Stelle behält — es wird ja keine Seite neu
  geladen.

- **Ein Suchausdruck aus der einfachen Suche überlebt den Umzug in die
  ausführliche.** Wer `"Elementanfrage über HaBeFa"` dort hineinkopierte,
  bekam andere Treffer als in der einfachen Suche: Die Maske setzte noch
  einmal Anführungszeichen darum, und aus der einen Phrase wurden drei
  einzeln mit UND verknüpfte Wörter.

  **Nichts davon stürzte ab** — es kamen Treffer, nur die falschen: 328
  statt 316. Eine Phrase verlangt die Wörter direkt hintereinander und
  kann deshalb nie gleich viele Treffer liefern wie ein einzelnes Wort
  daraus. Dass beide Suchen dieselbe Zahl meldeten, war der Hinweis —
  und er kam von Stephan aus dem Firmenarchiv.

  *In einem Archiv ist eine zu lange Trefferliste genauso unbrauchbar
  wie eine zu kurze, und man sieht ihr nichts an.*

- **Beim Wechsel der Mail wird nur noch die rechte Spalte getauscht.**
  Vorher lud jeder Klick die ganze Seite neu — Werkzeugleiste,
  Suchfeld, fünfzig Trefferzeilen, Vorschau. Stephan: *»Das sieht
  dann jedes mal aus wie ein Sekundenbruchteil aus- und wieder
  angeschaltet und das ist nicht augenfreundlich und sieht nicht
  professionell aus.«*

  Maßstab ist MailStore, das die Mitarbeiter kennen: *»Die linke
  Seite bleibt an der Position stehen … und das Fenster auf der
  rechten Seite ist fix. Deshalb bewegt sich da dann optisch nur im
  rechten Fenster etwas.«* Genau so verhält sich die Weboberfläche
  jetzt auch.

  **Die Links bleiben echte Links.** Ohne JavaScript, mit Strg oder
  Umschalt, mit der mittleren Maustaste oder wenn etwas schiefgeht,
  führt jeder von ihnen zur vollen Seite wie bisher — auch dann,
  wenn die Anmeldung abgelaufen ist. Abgefangen wird nur der
  schlichte Linksklick.

- **Die Vorschau läuft jetzt mit.** Sie beginnt am Seitenanfang und
  ist nur bildschirmhoch; wer weit unten in der Liste eine Mail
  anklickte, sah rechts nichts mehr — die Mail stand weit darüber.

  **Das fehlte ihr, seit es sie gibt.** Nur fiel es nie auf: Die Seite
  sprang bei jedem Klick an den Anfang, und damit war die Vorschau
  immer im Blick. Erst dadurch, dass die Trefferliste ihre Stelle
  hält, wurde der Mangel sichtbar. *Die Postfachspalte links hat ihr
  `sticky` von Anfang an — wieder zwei Stellen, eine nachgezogen, die
  andere nicht.*

- **Und auch der Klick auf einen Treffer hält die Stelle — genau.**
  Er lädt die Seite neu, und eine neue Seite beginnt oben.

  Stephans Begründung, warum eine Sprungmarke allein nicht genügt:
  *»Ich suche von einem Kunden eine Mail, finde aber bei der Suche 40
  Mails, dann möchte ich auf der linken Seite immer sehen in welcher
  Mail ich mich befinde um dann die nächste zu nehmen und so
  chronologisch vorzugehen!«* Wer so arbeitet, braucht die Nachbarn
  in **beide** Richtungen — eine Marke zöge den Treffer nach oben und
  nähme ihm die Mails davor.

  Deshalb zwei Lagen. **Ohne JavaScript** trägt jede Zeile eine
  Sprungmarke, auf die ihr eigener Link zeigt; der Treffer kommt
  wenigstens ins Bild. **Mit JavaScript** wird die Stelle genau
  wiederhergestellt, und falls der gewählte Treffer dabei am Rand
  abgeschnitten wäre, rückt er hinein — aber nur so weit wie nötig.
  Ein Browser ohne Skripte verliert die Genauigkeit, nicht die
  Funktion.

  Geprüft wird das Skript, indem es **ausgeführt** wird, nicht indem
  im HTML nach Text gesucht wird.

- **Die Trefferliste war nicht mehr chronologisch sortiert** – ein
  Regressionsfehler der Fassung 1.9.0.

  Stephan am 03.12.2026: *»Warum sind bei der Suche die Mails nicht
  mehr chronologisch aufgeführt?«* Nachgesehen im Firmenarchiv: Von
  595.701 Mails hatten **221** ein Sortierdatum – genau die, die nach
  der Aktualisierung neu hereinkamen. Der ganze Altbestand stand auf
  NULL, und dann zeigt SQLite die Einfügereihenfolge.

  **Die Ursache ist eine Eigenheit von Pythons `sqlite3`.** Es eröffnet
  eine Transaktion nur vor `INSERT`, `UPDATE` und `DELETE` – nicht vor
  DDL. Nachgestellt: Nach `ALTER TABLE` ist `db.in_transaction` falsch,
  nach dem `UPDATE` wahr. Die neue Spalte ist also schon
  festgeschrieben, während das Füllen noch läuft. Wird der Dienst in
  diesem Fenster gestoppt – und bei einem 7,26-GB-Index ist es
  minutenlang offen –, rollt SQLite **nur das Füllen** zurück. Übrig
  bleibt eine leere Spalte. Genau das geschah am 01.12. auf dem
  Firmenserver, als die Migration wie ein Hänger aussah und der Dienst
  neu gestartet wurde.

  **Und die Prüfung sah genau darauf.** Sie fragte »gibt es die
  Spalte?«; die Antwort war ja, also lief das Füllen nie wieder an.
  Ein einmaliger Abbruch war damit endgültig – ohne Fehlermeldung, ohne
  zweite Chance, nur eine Trefferliste in willkürlicher Ordnung.

  **Erledigt ist eine Nachrüstung jetzt erst, wenn sie vermerkt ist.**
  Spalte anlegen, füllen und vermerken liegen in einer Transaktion:
  Bricht es ab, ist auch die Spalte wieder weg und alles läuft beim
  nächsten Start erneut. Der Vermerk, nicht die Spalte, ist das
  Zeugnis.

  **Wer die 1.9.0 ohne Zwischenfall eingespielt hat, merkt nichts.**
  Dort greift das Nachfüllen dank `WHERE sortdatum IS NULL` auf keine
  einzige Zeile zu und ist sofort fertig, statt eine halbe Million
  Zeilen ein zweites Mal zu schreiben.

  **Wer nachfüllen muss, sollte wissen, wie lange es dauert.** Am
  Firmenarchiv gemessen – 7,26 GB, 595.702 Zeilen, Windows Server
  2025, Dienst angehalten: **194 Sekunden.** 591.645 Mails bekamen
  ein Sortierdatum; 4.057 blieben ohne, weil sie keine
  `Date:`-Kopfzeile tragen. Für die gibt es nichts zu setzen – ein
  erfundenes Datum wäre in einem Archiv eine Verfälschung.

- **Eine gescheiterte Indexprüfung ließ die Datenbank offen.** Wirft
  das Einrichten – bei veraltetem Index, zu altem SQLite oder einer
  abgebrochenen Nachrüstung –, gab es kein Objekt mehr, an dem jemand
  `close()` hätte rufen können. Unter Windows ist eine offene
  SQLite-Datei gesperrt; aus dieser Ecke kamen die `WinError 32` beim
  Aufräumen der Testordner.

## [1.9.3] – 2026-12-02

### Behoben

- **Ein vorhandenes Archiv behält seinen Namen.** Wer beim Einrichten
  den Ordner eines bestehenden Archivs wählte, bekam daraus
  `…/Mailarchiv` – aus `~/Archiv/E-Mails` wurde
  `~/Archiv/E-Mails/Mailarchiv`.

  Die Regel dahinter ist für sich richtig: Ein nicht leerer Ordner
  bekommt einen Unterordner, damit niemand aus Versehen sein ganzes
  Benutzerverzeichnis zum Archiv macht. **Nur ist ein vorhandenes
  Archiv eben auch nicht leer.**

  **Der schwerere Teil war unsichtbar:** Dadurch wurde die Frage
  »Möchten Sie dieses weiterverwenden?« unerreichbar. Sie prüft beim
  Weiterblättern, ob im gewählten Ziel ein Archiv liegt – und das Ziel
  zeigte da längst auf den neuen Unterordner. Der Assistent sagt auf
  seiner ersten Seite zu, ein vorhandenes Archiv zu erkennen und
  weiterzuverwenden; über den Knopf ging genau das nicht. Nur wer den
  Pfad von Hand eintippte, kam durch.

  Gemeldet von joka63 aus einer frischen Installation auf NixOS mit
  bereits vorhandenem Archiv.

## [1.9.2] – 2026-12-02

**Das Vorladen des Suchindex hat nichts bewirkt** – und der Grund
erklärt zugleich eine Frage, die seit dem 04.11.2026 offenstand.

### Behoben

- **Das Vorladen wärmte die falsche Abfrage.** Es rief Trefferzahl
  und Trefferliste *ohne* Rechteprüfung auf. Die steht in MailBurg
  aber **in** der Abfrage und hängt an jede Zeile ein `EXISTS` über
  die Tabelle der Fundorte – ohne Sicht wird diese Tabelle gar nicht
  gelesen.

  An 595.480 Mails gemessen, warm:

  | | |
  |---|---|
  | Trefferzahl ohne Rechteprüfung | 7,7 ms |
  | Trefferzahl mit Rechteprüfung | 318 ms |
  | Trefferliste mit Rechteprüfung | 0,1 ms |

  **Die Liste ist billig, die Trefferzahl ist teuer:** Sie muss für
  jede Mail nachsehen, ob dieser Benutzer sie sehen darf, während die
  Liste nach fünfzig Treffern aufhört. Kalt, mit 596.356 Fundorten in
  einem 7,8-GB-Index, wurden daraus auf dem Firmenserver **90
  Sekunden** – während das Vorladen 0,4 Sekunden meldete und nichts
  bewirkt hatte.

  Vorgeladen wird jetzt je eingerichtetem Zugang einmal, also mit
  genau der Abfrage, die der erste Anwender am Morgen auslöst.

### Damit ist auch der alte Befund erklärt

Warum der erste Seitenaufruf an einem Arbeitstag eine halbe Minute
dauert, war seit dem 04.11. offen; vier Erklärungen waren gemessen
und widerlegt. **Alle vier wurden ohne Rechteprüfung gemessen** – auf
der Kommandozeile, wo es keine Benutzer gibt. Geprüft wurde vier
Wochen lang die falsche Abfrage.

**Nicht gebaut, und zwar nach Messung:** `IN (SELECT …)` statt
`EXISTS` halbiert die Trefferzahl-Dauer, macht die Liste aber von
0,1 auf 178 ms langsamer – der Sortierindex verfällt. Ein
zusätzlicher Index auf Konto und Nachrichtennummer verschlechtert
sogar beides, weil SQLite danach einen schlechteren Plan wählt.

## [1.9.1] – 2026-12-01

**Noch am selben Tag, und der Grund steht in der Liste.** Die 1.9.0
brachte eine Einstellung für Serverbetreiber – den Suchindex morgens
vorladen, damit der Erste im Büro nicht wartet. Beim Einrichten auf
dem Firmenserver zeigte sich: **Sie war im Fenster gar nicht
erreichbar.** Wer den Abruf einmal eingerichtet hatte, kam an den
Dialog nicht mehr heran, in dem sie steckte. Geholfen hat am Ende
ein Registry-Block in PowerShell, und das ist für ein Programm, das
man über ein Fenster einrichtet, keine Antwort.

### Behoben

- **Einstellungen lassen sich im Serverfenster auch dann ändern,
  wenn sie bereits stehen.** Die Prüfliste war als Mängelliste
  gebaut: Jeder Knopf behob einen Mangel, und wo kein Mangel war,
  gab es keinen Knopf. Eine funktionierende Einstellung ist aber
  kein erledigter Mangel, sondern ein Zustand, den man ändern können
  muss.

  Betroffen waren Abruf, Zugänge, Tresor und Archiv. Sie tragen
  jetzt auch bei grünem Haken einen Knopf – beschriftet mit
  *ändern*, nicht mit *einrichten*: Ein »Abruf einrichten …« neben
  einem Haken liest sich wie eine Aufforderung, etwas zu
  wiederholen, das längst getan ist.

- **Das Vorladen des Suchindex hat eine eigene Zeile und einen
  eigenen Knopf.** Bisher war es die dritte Frage im Abruf-Dialog –
  wer es ändern wollte, musste erst Takt und Ruhezeit
  durchbestätigen und es überhaupt dort vermuten. Es gehört ohnehin
  nicht zum Abruf: Gelesen wird der Suchindex, und den gibt es auch
  auf einem Server, der seine Post von anderswo bekommt.

  Steht dort eine Uhrzeit, die der Dienst nicht lesen kann, sagt die
  Zeile das jetzt. Vorher war sie grün, und der Dienst lud nie vor.

- **Die Knöpfe im Server-Einrichtungsfenster sind deutsch.** Dort
  standen »Yes« und »No« unter einer sonst durchweg deutschen Frage.
  Die Standardknöpfe kommen von Qt und werden nur mit geladener
  Übersetzung deutsch – das tat bisher allein das Hauptfenster,
  während das Einrichtungsfenster sich seine eigene Anwendung baute.

  Dasselbe traf die Werkzeuge, und dort war es mehr als Kosmetik:
  Die Lesbarkeitsprüfung maß »Cancel« statt »Abbrechen«, also
  kürzere Beschriftungen, als der Anwender vor sich hat.

- **»0,4 Sekunden« statt »0.4 Sekunden«.** Ein Punkt als
  Dezimaltrennzeichen ist im Deutschen falsch und fällt ausgerechnet
  dort auf, wo sonst jedes Wort stimmt.

### Geändert

- **Aus »vorwärmen« wurde »Suchindex vorladen«.** Beschreibt
  dasselbe, sagt aber, worum es geht.

### Hinweis für Serverbetreiber

Die Migration der 1.9.0 – das Nachtragen der neuen Sortierspalte –
läuft beim ersten Start nach dem Update und **sperrt dabei die
Datenbank**. Bei einem Index von mehreren Gigabyte dauert das
Minuten, in denen die Weboberfläche nicht antwortet und das
Einrichtungsfenster »database is locked« meldet. Das sieht aus wie
ein Ausfall und ist Arbeit.

Im CHANGELOG der 1.9.0 stand dazu »eine knappe Sekunde«. Diese Zahl
war an einer kleinen Testdatenbank gemessen und für ein echtes
Archiv irreführend; sie ist entfernt. **Wer einen Server betreibt,
aktualisiert außerhalb der Arbeitszeit.**

## [1.9.0] – 2026-11-27

**Die Fassung, die aus einem fremden Rechner entstanden ist.** MailBurg
wird Bestandteil von GuideOS. Zur Probe wurde es in einer frischen
virtuellen Maschine aus dem `.deb` installiert, eingerichtet, benutzt
und am Ende wieder entfernt – einmal der ganze Weg eines Anwenders,
der das Programm nicht kennt und nicht danach gesucht hat.

**Keiner der Punkte unten kam aus einem Test.** Zwei fielen erst beim
Deinstallieren auf, also auf einem Weg, den in diesem Projekt noch nie
jemand gegangen ist. Ein weiterer kam aus einer Frage des GuideOS-
Admins – er wollte wissen, wofür die empfohlenen Pakete eigentlich da
seien.

**Sie kommt vier Tage vor dem Sammeltermin, und dafür gibt es einen
Grund.** Seit dem 19.10.2026 gilt: Sofort heraus geht nur, was die
Funktion mit der letzten Fassung nicht mehr gewährleistet; alles
andere wartet auf den Ersten des Monats.

Daran gemessen gehört diese Fassung sofort heraus. Wer MailBurg aus
dem `.deb` der 1.8.5 installiert, bekommt unter Umständen ein
Programm **ohne Fenster** – PySide6 stand unter *Recommends*, und
grafische Paketinstaller übergehen Empfehlungen. Genau das ist am
25.11. auf einem frischen System passiert. Dasselbe gilt für die
Suche in PDF-Anhängen, die die Paketbeschreibung zusagt: Ohne
`poppler-utils` gibt es sie nicht, und das Fehlen sieht nicht nach
einem Fehler aus, sondern nach einem Anhang, in dem eben nichts
steht.

**Dazu kommt der Anlass von außen:** GuideOS nimmt MailBurg in den
nächsten Wochen auf. Was dabei ins System wandert, ist das
veröffentlichte Paket – nicht der Stand im Quelltext. Eine Fassung
mit falschen Abhängigkeiten vier Tage länger stehen zu lassen hieße,
sie genau in dem Augenblick auszuliefern, in dem die ersten Anwender
sie vorfinden, ohne sie gesucht zu haben.

### Hinzugefügt

- **Fehlende Pakete lassen sich per Knopf nachrüsten.** Bisher nannte
  MailBurg einen Befehl zum Abtippen, wenn etwas fehlte – für
  jemanden, der kein Terminal benutzt, war das die Stelle, an der er
  aufgab. Jetzt gibt es dafür ein Fenster, und zwar **überall
  dasselbe**: Es nennt in einem Satz, wofür jedes fehlende Teil
  gebraucht wird, sagt vorher, dass nach dem Passwort gefragt wird,
  zeigt den Befehl, der laufen wird, und lässt abbrechen.

  **Ein sichtbares Terminal, kein verstecktes Nachinstallieren.** Man
  sieht, was geholt wird; geht etwas schief, steht die Ursache da.
  Das Fenster schließt sich von selbst, danach prüft MailBurg am
  Rechner nach und schaltet *Weiter* frei.

  Gefragt wird an zwei Stellen: beim ersten Start im Assistenten –
  bevor etwas eingerichtet wird – und vor einem Durchgang der
  Texterkennung.

  Nicht dabei ist die Oberfläche selbst: Ohne Qt gibt es kein
  Fenster, in dem ein Knopf stehen könnte. Dafür steht sie seit
  dieser Fassung im `Depends` des Debian-Pakets.

- **Der Dienst kann den Suchindex morgens vorwärmen.** Bei großen
  Archiven dauert der erste Seitenaufruf an einem Arbeitstag eine
  halbe Minute, jeder weitere antwortet sofort – gemessen an 592.000
  Mails und einer Indexdatei von 7,26 GB. Wer im Einrichtungsfenster
  beim Abruf-Knopf eine Uhrzeit vor Dienstbeginn einträgt, nimmt dem
  Ersten im Büro das Warten ab.

  **Die gemessene Dauer steht danach im Ereignisprotokoll**, und das
  ist der wichtigere Teil: Ein Vorwärmen allein nähme die Wartezeit
  weg – und mit ihr die einzige Spur zu ihrer Ursache, die bis heute
  offen ist. So steht jeden Tag eine Zahl da, an der sich ablesen
  lässt, ob es schlimmer wird.

  Die Einstellung hängt nicht am Abruf: Sie wirkt auch auf einem
  Server, der seine Post von anderswo bekommt.

- **`mailburg archive` zählt auf, welche Archive MailBurg kennt** –
  mit Namen, Ort und der Angabe, ob sie gerade erreichbar sind. Das
  Fenster führt diese Liste seit jeher im Menü *Zuletzt benutzt*; auf
  der Kommandozeile gab es sie nicht. `mailburg info` verlangt genau
  den Pfad, den man sucht.

  Aufgefallen beim Aufräumen einer Installation. **Auf einem Server
  ist das der einzige Weg überhaupt** – dort gibt es kein Menü.
  Geöffnet wird dabei nichts: Eine Liste darf kein Archiv sperren.

### Geändert

- **Die Oberfläche steht im Debian-Paket jetzt unter `Depends`.** Qt
  war die letzte Ausnahme von der Regel »Was MailBurg zum Laufen
  braucht, gehört unter Depends« – mit einer Begründung, die für sich
  trug: Wer nur die Kommandozeile braucht, soll sich kein Qt
  installieren müssen.

  **Der Anlass für die Umkehr ist GuideOS**, wo MailBurg künftig
  mitgeliefert wird. Wem es mitgeliefert wird, der hat es nicht
  gesucht – und ob der ISO-Bau Empfehlungen mitzieht, entschiede dann
  darüber, ob das Programm ein Fenster hat. Das Fehlen sähe so aus:
  »Wenn ich das Tool starte, passiert gar nichts.« Genau dieser Satz
  kam am 14.09.2026 von einem Anwender, dem das Paket fehlte.

  **Der Preis, und er wurde abgewogen:** Ein Linux-Server bekommt Qt
  mit, ohne es zu brauchen. Und auf Ubuntu und Linux Mint, die
  `python3-pyside6.qtwidgets` nicht führen, schlägt die Installation
  jetzt fehl – vorher blieb sie leise unvollständig. Lieber ein
  lauter Abbruch als ein Programm, das sich nicht öffnen lässt.

- **`poppler-utils` steht jetzt ebenfalls unter `Depends`.** Es
  liefert `pdftotext`, den Weg, auf dem MailBurg den Text aus
  PDF-Anhängen holt – und `pdftoppm` für die Seitenbilder der
  Texterkennung. Die Paketbeschreibung sagt zu, dass die
  Volltextsuche auch Anhänge erfasst; ohne dieses Paket stimmt das
  nicht.

  **Entscheidend ist, wie das Fehlen aussieht:** Die Mail wird
  archiviert, der Anhang lässt sich öffnen, nur findet ihn keine
  Suche. Das sieht nicht nach einem Fehler aus – und es heilt sich
  nicht von selbst: Wer das Paket später nachinstalliert, muss
  `mailburg neuaufbau` laufen lassen, sonst bleibt der Text aller
  bereits aufgenommenen Mails fehlend.

  Angestoßen von der Frage des GuideOS-Admins, wofür die empfohlenen
  Pakete da seien. Dabei zeigte sich, dass poppler in der Liste
  neben tesseract stand – beide als »Texterkennung« einsortiert,
  obwohl poppler den Text aus ganz gewöhnlichen PDF-Anhängen holt,
  lange bevor jemand an einen Scan denkt. `python3-cryptography` und
  `python3-pypdf` bleiben Empfehlungen, und im Paket steht jetzt
  daneben, warum.

- **Ein gesperrter Menüeintrag nennt seinen Grund im Text.** Bisher
  stand er nur im Statustipp – sichtbar, solange die Maus darüber
  verharrt. Im Menü *Post* ergab das drei graue Zeilen
  untereinander: zwei gesperrt, weil das Archiv privat betrieben
  wird, eine, weil es gerade nichts zu tun gab. Zwei Gründe, eine
  Darstellung, keiner sichtbar – zusammen las sich das wie ein
  halbfertiges Programm.

  Jetzt steht hinter dem Namen, woran es liegt: *(nur im
  Geschäftsarchiv)* oder *(keine offen)*. Wird der Eintrag wieder
  nutzbar, verschwindet der Zusatz.

### Behoben

- **Das Debian-Paket legte seine AppStream-Datei am falschen Ort ab.**
  Sie kam nur als Python-Paketdatei mit, unter
  `dist-packages/mailburg/paketdaten/` – und dort sucht keine
  Software-Verwaltung. In GNOME Software, KDE Discover und Cinnamons
  Anwendungsverwaltung gab es MailBurg damit nicht: weder zum
  Nachsehen, was installiert ist, noch zum Entfernen. Jetzt liegt sie
  zusätzlich unter `/usr/share/metainfo/`.

  `install.sh` tat das seit jeher richtig – zwei Installationswege,
  einer nachgezogen, der andere nicht. Aufgefallen, als klar wurde,
  dass MailBurg Bestandteil von GuideOS wird: Dort ist das Paket der
  einzige Weg, und die Anwendungsverwaltung die Stelle, an der man
  ein Programm sucht, das man nicht selbst installiert hat.

  Dazu fehlte in der Datei die Angabe, **welches Paket** zu der
  Anwendung gehört (`<pkgname>`). Ohne sie zeigt die
  Software-Verwaltung MailBurg gar nicht erst unter den
  installierten Programmen an – auch nicht zum Entfernen.

- **»Ein Konto namens X gibt es nicht« nennt jetzt, welche es
  gibt.** Die Kontenliste ist in diesem Augenblick geladen; sie zu
  verschweigen kostete einen zweiten Befehl, den man kennen muss.
  Dazu schreibt `mailburg konten liste` den Namen und seine
  Beschreibung in einer Zeile – welcher Teil der Name ist, sieht man
  ihr nicht an.

  Beim Aufräumen einer Installation führte das zu drei
  Fehlversuchen, einer davon mit der vollständigen Zeile aus der
  Ausgabe des Programms selbst. Stimmt der Name bis auf Groß- und
  Kleinschreibung, wird jetzt genau das gesagt; sonst stehen die
  vorhandenen Namen einzeln untereinander. Gilt an allen Stellen,
  nicht nur beim Entfernen.

- **Der Nachrüstdialog verlangte `pypdf`, obwohl poppler denselben
  Zweck erfüllt.** Zum Text einer PDF gibt es zwei Wege, und
  `pdftotext` ist der bevorzugte. Auf einem Rechner mit poppler und
  ohne pypdf meldete MailBurg trotzdem »Ohne das ist der Text in
  PDF-Anhängen nicht durchsuchbar« – während er es war.

  **Zwei Prüfungen über dieselbe Sache, die sich widersprechen**, zum
  zweiten Mal binnen drei Tagen: Dieselbe Klasse wie bei den
  fehlenden Sprachdaten der Texterkennung. Gefragt wird jetzt
  dieselbe Stelle, die auch das Archivieren fragt.

- **Mails mit gefälschtem Datum kleben nicht mehr oben.** Im
  Firmenarchiv standen zwei Spam-Nachrichten mit den Jahren 2029 und
  2030 dauerhaft über jeder echten Mail – sortiert wurde nach dem
  Datum aus der Nachricht, und eine Plausibilitätsprüfung gab es
  nicht.

  Die Regel dahinter ist einfach: **Eine Mail kann kein Datum tragen,
  das nach ihrer Aufnahme ins Archiv liegt** – sie war ja vorher da.
  Steht dort trotzdem eines, wird für die Reihenfolge der Zeitpunkt
  der Aufnahme genommen. Gemessen an 600.000 Zeilen rutschen die
  beiden damit von Rang 1 und 2 auf Rang 12.001 – also dorthin, wo
  sie hereinkamen.

  **Angezeigt bleibt das echte Datum.** Hier wird ausschließlich
  sortiert; was in der Mail steht, verändert MailBurg nicht. Und sie
  verschwindet nicht: Was im Archiv liegt, muss auffindbar bleiben.

  Bestehende Archive bekommen die Angabe beim ersten Start
  nachgetragen, ohne Neuaufbau. **Wie lange das dauert, hängt am
  Rechner** – bei einem Index von mehreren Gigabyte sind es Minuten,
  und währenddessen antwortet der Dienst nicht. Wer einen Server
  betreibt, aktualisiert deshalb außerhalb der Arbeitszeit.

- **Die Statusseite summiert die Mailgrößen nicht mehr über einen
  vollen Tabellenscan.** Ein eigener Index macht daraus einen Lauf
  über schlanke Einträge statt über jede Zeile mit allen Spalten;
  gemessen an 600.000 Zeilen 19 statt 46 Millisekunden, und das bei
  warmem Zwischenspeicher. Beim ersten Aufruf am Tag entscheidet, wie
  viele Bytes von der Platte kommen – und das sind jetzt ein
  Bruchteil.

- **Die Aufzählung im Nachrüstdialog floss zu einem Absatz
  zusammen**, weil ein `QLabel` Zeilenumbrüche verschluckt, sobald es
  Text als HTML auslegt.

- **Das Terminal des Nachrüstdialogs landete hinter dem Fenster.**
  Die Passwortabfrage stand sichtbar darin – verdeckt von dem
  Fenster, das zum Eingeben auffordert. Wer das nicht bemerkt,
  wartet auf eine Installation, die auf ihn wartet. Es bekommt jetzt
  eine Position daneben mitgegeben; unter Wayland, wo sich kein
  Fenster selbst platzieren darf, nennt der Dialog zusätzlich
  Alt+Tab.

### Geändert

- **Der Dienst sagt jetzt, ob er Anhangstext erzeugt hat.** Bisher
  meldete er nach jedem Abruf nur, wie viele Mails er geholt hat. Ob
  aus deren PDF-Anhängen durchsuchbarer Text wurde, stand nirgends –
  und genau das ist seit dem 09.10.2026 eine offene Frage: Eine Mail
  kam über den Dienst an, liegt vollständig im Archiv, und kein Wort
  aus ihrem Anhang ist auffindbar. Von Hand aufgerufen erzeugt
  derselbe Server sauber Text.

  In der Meldung steht nun »Anhangstext aus N Mails gelesen« – und,
  wenn Post kam, aber kein Text entstand, ausdrücklich »Kein
  Anhangstext erzeugt«. **Die Null gehört hier hin**, obwohl sie es
  sonst nirgends tut: Dieser Zustand sieht aus wie ein Tag ohne
  Anhänge, und genau deshalb hat ihn vier Wochen lang niemand bemerkt.

  Dazu die Zahl der PDF ohne Textebene, die auf die Texterkennung
  warten.

  Das behebt den Fehler nicht, es macht ihn messbar. Der nächste
  Dienst-Abruf beantwortet die Frage selbst, statt dass wir sie
  erraten.

## [1.8.5] – 2026-11-04

**Außer der Reihe, und das gehört dazugesagt.** Seit dem 25.09.2026
gilt: gesammelt wird bis zum Ersten des Monats, sofort heraus geht
nur, was die Funktion mit der letzten Fassung nicht gewährleistet.
Das trifft hier nicht zu – die Vorschau ist eine Erleichterung, kein
Fehler.

Herausgegeben wird sie trotzdem, auf Stephans Entscheidung vom
04.11.2026: Das Firmenarchiv, an dem mehrere Menschen täglich
arbeiten, soll sie haben, und ein Archivserver zieht keine
Zwischenstände – er aktualisiert auf veröffentlichte Fassungen. Lieber
eine Fassung zu viel als ein Server, der an der Regel vorbei
beliefert wird.

### Hinzugefügt

- **Im Browser steht die Nachricht jetzt neben der Trefferliste.** Ein
  Klick auf einen Treffer holt die Mail nach rechts, statt die Liste zu
  verlassen – mit Absender, Empfänger, Datum, den Anhängen zum
  Herunterladen und dem Text. Der Eintrag, der gerade rechts steht, ist
  in der Liste hervorgehoben. So arbeitet man sich durch die Treffer,
  statt nach jeder gelesenen Nachricht zurückzugehen.

  Links ein Drittel, rechts zwei Drittel; auf einem schmalen Bildschirm
  steht die Mail darunter. **Ohne JavaScript**, wie alles dort: Die
  Auswahl hängt an der Adresse, deshalb wirken Zurück-Taste,
  Lesezeichen und ein weitergeschickter Link unverändert. Die eigene
  Seite der Nachricht gibt es weiter, über *Ganze Seite*.

  Angeregt von einem Mitarbeiter, der MailBurg im Browser benutzt, mit
  MailStore als Vorbild.

- **Im Fenster: »Ansicht → Vorschau rechts«.** Wer es so haben will wie
  im Browser, stellt die Vorschau neben die Trefferliste statt darunter.
  Die Vorgabe bleibt unten – die Tabelle dort hat fünf Spalten, und in
  einem Drittel der Fensterbreite bliebe vom Betreff wenig übrig.

### Behoben

- **Eine zugezogene Vorschau ließ sich nicht wieder einblenden.** Der
  Teiler zwischen Trefferliste und Vorschau geht bis auf null, und
  dieser Zustand wurde beim Beenden gespeichert. Zurück kam sie nur
  über *Fenster auf Standard zurücksetzen* – einen Eintrag, auf den
  niemand kommt, der eine verschwundene Vorschau sucht. Jetzt gibt es
  *Ansicht → Vorschau anzeigen*, und der Haken liest den tatsächlichen
  Zustand statt des letzten Anklickens.

- **Ein »&« im Suchausdruck zerlegte die Adresse beim Blättern.** In den
  Blätterlinks stand `html.escape` statt `quote`; aus »Meier & Sohn«
  wurde `q=Meier &amp; Sohn`, und der Browser las das `&` als
  Parametertrenner. Auf Seite 2 kam die Suche als »Meier« an – mit
  anderen Treffern und ohne erkennbaren Grund. Dasselbe galt für `#`
  und `?`.

- **Der Hinweis fehlte, dass eine geänderte Ansicht nicht von selbst
  bleibt.** MailBurg merkt sich beim Schließen nichts – sonst
  überschriebe ein versehentliches Verziehen die Ansicht, die jemand
  sich eingerichtet hat. Im Handbuch stand das, in der Oberfläche
  nicht. Wer die Vorschau umstellt, liest es jetzt in der Statuszeile
  gleich daneben.

  Im Quelltext behauptete eine Stelle außerdem das Gegenteil
  (»gemerkt wird ohnehin beim Schließen«) – ein Satz, der nie gestimmt
  hat und jede Suche an die falsche Stelle geschickt hätte.

- **Zwei Testklassen hießen gleich, und die erste lief nie.** Python
  überschreibt bei gleichem Namen stillschweigend; zwei Tests waren
  damit außer Betrieb, ohne dass etwas rot wurde. Derselbe Fehler steht
  schon unter dem 21.09.2026. Dagegen gibt es jetzt einen Wächter –
  eine Regel, deren Einhaltung von Aufmerksamkeit abhängt, gilt
  irgendwann nicht mehr und meldet dabei weiter grün.

## [1.8.4] – 2026-11-01

### Geändert

- **`install.sh` erkennt NixOS und sagt, warum es dort nicht geht.**
  Das Skript legt eine venv an und holt die Pakete von PyPI. Bei reinen
  Python-Bibliotheken geht das überall; bei solchen mit C-Teil nicht.
  Ein PySide6-Wheel erwartet Systembibliotheken an festen Orten – etwa
  `/usr/lib64/libstdc++.so.6`. Auf NixOS gibt es diesen Ort nicht: Jede
  Bibliothek liegt im Nix-Store, in mehreren Fassungen nebeneinander,
  und auch keine Verweise führen dorthin.

  **Das ist nicht behebbar**, nur erklärbar. Vorher brach das Skript
  irgendwo tief in pip ab, mit einer Meldung über eine fehlende
  Bibliothek – wer die liest, sucht den Fehler bei sich. Jetzt hört es
  vorher auf, nennt den Grund und zwei Wege, die zum Ziel führen: das
  AppImage oder eine Installation ohne Oberfläche.

  Beide READMEs nennen das ebenfalls, im Abschnitt zur Installation.

  Erklärt von **joka63** im Linux-Guides-Forum, der MailBurg für NixOS
  paketiert hat. Geprüft wird der Zweig durch **Ausführen** – ob eine
  Fallunterscheidung in der Shell stimmt, sieht man ihr nicht an.

### Behoben

- **Ein abgewählter Zeitplan war beim nächsten Öffnen wieder
  angekreuzt.** Im Dialog »Was von selbst laufen soll« stand
  `setChecked(stand.laeuft or stand.moeglich)` – und `moeglich` heißt
  lediglich, dass dieses System systemd hat. Der Haken beschrieb damit
  die Maschine statt den Wunsch des Anwenders.

  Wer ihn abwählte, bekam den Timer zwar gelöscht; beim nächsten
  Öffnen saß er wieder da. Für den, der davorsitzt, sieht das aus, als
  sei seine Entscheidung nicht angekommen – und ein Klick auf
  »Übernehmen« legte den Zeitplan wieder an, den er gerade loswerden
  wollte.

  **Der Sicherungsdialog machte es seit dem 30.08.2026 richtig** –
  damals aus genau diesem Anlass behoben und hier nicht nachgezogen.
  Zwei Stellen, eine nachgezogen, die andere nicht. Der neue Test
  prüft deshalb **beide** nebeneinander.

  Gemeldet von **joka63** im Linux-Guides-Forum, Fassung 1.8.2 auf
  Fedora 44.

## [1.8.3] – 2026-10-19

### Behoben

- **Das AppImage fand auf manchen Distributionen keine
  CA-Zertifikate – und damit scheiterte jede IMAP-Verbindung.**
  MailBurg baut TLS über `ssl.create_default_context()` und verlässt
  sich auf die Zertifikatsablage des Systems. Im AppImage steckt aber
  ein mitgeliefertes OpenSSL, dem die Pfade des **Bausystems**
  einkompiliert sind. Wo die Distribution sie woanders ablegt, findet
  es nichts.

  **Das AppImage war dort nicht eingeschränkt, sondern für seinen
  Zweck unbrauchbar** – Mailserver ohne TLS gibt es praktisch nicht
  mehr. `certifi` bringt MailBurg nicht mit, einen Ausweg gab es also
  auch nicht.

  Der Starter sucht die Zertifikate jetzt beim Wirtssystem und setzt
  `SSL_CERT_FILE`, wenn es nicht schon gesetzt ist – zuerst
  `$NIX_SSL_CERT_FILE`, dann die üblichen Orte von Debian, Fedora,
  openSUSE und Alpine. **Eine eigene Angabe bleibt unangetastet:** Wer
  sie setzt, hat einen Grund, etwa ein Firmenzertifikat für einen
  aufbrechenden Proxy.

  Gemeldet von **joka63** im Linux-Guides-Forum, der MailBurg für
  NixOS paketiert hat. Dort gibt es
  `/etc/ssl/certs/ca-certificates.crt` nicht – Fedora und openSUSE
  legen sie ebenfalls anders ab, dort dürfte dasselbe passiert sein,
  es hat nur niemand gemeldet.

  **Geprüft wird durch Ausführen, nicht durch Lesen.** Ob eine
  Fallunterscheidung in `sh` stimmt, sieht man ihr nicht an – dieselbe
  Lehre wie bei `install.sh` am 03.09.2026, wo der Block den Suchpfad
  der *eigenen* Shell prüfte statt den des Anwenders.

## [1.8.2] – 2026-10-09

### Behoben

- **Mehrere Berichtsempfänger: Ein Semikolon verschluckte alle außer
  dem ersten.** Outlook zeigt das Semikolon als Trenner an, das
  Mailformat kennt nur das Komma. Wer `a@example.org; b@example.net`
  eintrug, bekam beim Zerlegen `[('', 'a@example.org'), ('', '')]` –
  die zweite Adresse war weg, **ohne Fehlermeldung**.

  **Bei einem Störungsbericht ist das die teuerste Sorte Fehler.** Die
  Vertretung wartet auf eine Warnung, die nie kommt – und merkt es
  nicht, denn ein ausbleibender Bericht sieht aus wie ein Tag ohne
  Störung.

  **Und die Probe im Einrichtungsfenster bestätigte das sogar.** Sie
  nimmt denselben Weg, der Mailserver nimmt die Nachricht für den
  ersten Empfänger an, nichts wirft – also meldete der Knopf Erfolg.
  Ausgerechnet die Prüfung, die den Fehler aufdecken müsste, verdeckte
  ihn. Sie nennt jetzt die tatsächlichen Empfänger einzeln, nicht mehr
  den Wortlaut des Eingabefelds.

  Das Semikolon wird umgesetzt, aber **nur außerhalb von
  Anführungszeichen**: `"Müller; Hans" <h@example.org>` ist ein
  einziger Empfänger, und den zu zerreißen wäre derselbe Schaden in
  die andere Richtung.

- **Ein Komma zu viel ließ den Bericht an niemanden gehen.** Gemessen
  auf Python 3.14: Bei einem Syntaxfehler verwirft `getaddresses` die
  **ganze** Liste, nicht nur den kaputten Teil – aus
  `'chef@example.org,'` wird `[('', '')]`. Das Eingabefeld sah dabei
  gefüllt aus. Eine Empfängerliste, aus der keine Adresse herauskommt,
  gilt jetzt als nicht eingerichtet; dann sagt die Probe »Noch
  unvollständig«, statt Erfolg für eine Mail ohne Empfänger zu melden.

### Geändert

- **Die Fassungsnummer in der Weboberfläche führt zu den Änderungen.**
  Unten stand »MailBurg 1.8.1« als toter Text – das beantwortet,
  welche Fassung läuft, nicht, was daran anders ist als vorher. Wer
  das wissen wollte, musste das Repository suchen, den
  Änderungen-Teil finden und darin den richtigen Abschnitt.

  Verlinkt ist die Release-Seite **dieser** Fassung, nicht der
  Vergleich zweier Stände: Ein `compare/v1.8.1...v1.8.2` zeigt
  Quelltextzeilen und beantwortet die Frage für niemanden, der dort
  klickt. Und nicht die Übersicht aller Fassungen – dort müsste man
  wieder suchen, und auf einem Server läuft selten die neueste.

- **Der Protokollbefehl in der Serveranleitung filterte an der eigenen
  Falle vorbei.** Dort stand `Get-WinEvent -MaxEvents 50` mit einem
  `Where-Object` dahinter – das holt erst die fünfzig jüngsten
  Ereignisse **aller** Programme und filtert danach. Auf einem Server
  mit lebhaftem Anwendungsprotokoll ist die gesuchte Zeile dann nicht
  mehr dabei, und man schließt, es sei nichts gelaufen. Genau dieser
  Unterschied führte am 07.10.2026 zu dem Fehlschluss, der Defender
  habe zwei Mails verschluckt. Jetzt `-FilterHashtable`, also im
  Protokolldienst selbst gefiltert.

## [1.8.1] – 2026-10-09

### Hinzugefügt

- **Eine Übersicht aller Befehle** – [docs/befehle.md](docs/befehle.md).
  Nach Aufgaben geordnet statt nach dem Alphabet: nachsehen und prüfen,
  Post hereinholen, suchen und herausholen, sichern, pflegen. Dazu die
  drei Befehle, die es allein für die rote Fassung gibt.

  **Mit drei Regeln obenan, die aus Schaden stammen:** vor dem Sichern
  den Abruf anhalten, der Dienst hält den Suchindex, Kontonamen sind
  unveränderlich. Jede hat im Betrieb schon Stunden oder Daten
  gekostet.

  **Ein Wächtertest hält die Übersicht an der Wirklichkeit**
  (`tests/test_befehlsuebersicht.py`): Jeder genannte Befehl und jede
  genannte Option wird gegen `build_parser()` geprüft – also gegen das
  Programm selbst. Eine Übersicht veraltet sonst still, und wer dann
  abtippt, was dort steht, bekommt eine Fehlermeldung statt einer
  Auskunft. Geprüft wird auch, dass keine echten Firmendaten
  hineinrutschen.

  **Die Gegenrichtung prüft er bewusst nicht.** Ein Befehl, der in der
  Übersicht fehlt, ist eine Lücke; einer, den es nicht gibt, ist ein
  Fehler. Nur das Zweite soll einen Testlauf anhalten – sonst stünde
  jedem neuen Unterbefehl eine Doku-Pflicht im Weg, und das endet
  damit, dass jemand den Test entschärft.

### Behoben

- **Die Trefferliste fragte einen geschlossenen Suchindex.** Beim
  Schließen eines Fensters sortiert und blättert Qt noch einmal – und
  `fetchMore` lief dabei in ein `sqlite3.ProgrammingError: Cannot
  operate on a closed database`, geworfen aus einem Python-Override
  heraus, das Qt selbst aufruft.

  **`suchen` hatte die Prüfung von Anfang an**, mit der Begründung im
  Kommentar daneben: »Ein geschlossener Index ist kein Fehler, sondern
  der Normalfall beim Schließen eines Fensters.« `fetchMore` prüfte
  nur auf `None`. Zwei Stellen, eine nachgezogen, die andere nicht –
  dieselbe Klasse wie der doppelt geöffnete Anhang vom 07.09. Beide
  fragen jetzt dieselbe Methode, damit die dritte sie nicht vergessen
  kann.

  **Im Betrieb trifft es den, der das Archiv wechselt**, während die
  Trefferliste gefüllt ist. Im Testlauf trat es 76-mal auf, und am
  Ende zerbrach der Prozess beim Aufräumen daran – einmal mit
  Speicherzugriffsfehler, einmal mit Abbruch. Gemessen: 76 Meldungen
  vorher, keine danach.

  **`canFetchMore` prüft es mit**, nicht nur `fetchMore`. Bliebe das
  Ja stehen, während das Nachholen nichts mehr tut, fragte Qt endlos
  weiter.

- **Der Dienst machte keine Texterkennung – auf einem Server blieb
  jeder neue Scan stumm.** `core/erkennung.py` sagt seit jeher zu:
  »Nach jedem Abruf, also alle halbe Stunde, wird ein kleines
  Zeitbudget abgearbeitet […] neu ankommende Scans sind sofort dran.«
  Die Oberfläche tat das. Der Abruf im Dienst rief die Erkennung nie
  auf – und auf einem Server gibt es keine Oberfläche.

  **Wie es aussah, ist der Punkt:** Die Mail war da, der Anhang auch,
  nur ließ sich nichts darin finden. Das sieht nicht nach einer
  Störung aus, sondern nach einem Dokument, in dem eben kein Text
  steht. Wer eine Rechnungsnummer sucht, die ausschließlich auf dem
  Scan steht, bekommt keinen Treffer und sucht den Fehler bei sich.

  Der Dienst arbeitet jetzt nach jedem Abruf dasselbe Häppchen ab wie
  das Programmfenster – **im selben geöffneten Archiv**, also
  innerhalb derselben Sperre. Eine Erkennung daneben stünde dem Abruf
  im Weg, und dann bliebe Post liegen, um Scans lesbar zu machen: die
  falsche Rangfolge. Die Zahl der gelesenen Dokumente steht in der
  Abrufmeldung, sonst wäre von außen wieder nicht nachprüfbar, ob es
  läuft.

  Fehlt tesseract, wird das **einmal je Dienstlauf** gemeldet statt
  achtundvierzigmal am Tag – und nicht verschwiegen, denn dann bleibt
  jeder Scan dauerhaft unauffindbar.

  **Zwei Wege, einer nachgezogen, der andere nicht** – dieselbe Klasse
  wie der doppelt geöffnete Anhang und die Ausschlussliste beim
  Einlesen. Gefunden hat es am 09.10.2026 eine Frage aus dem Betrieb
  (»läuft die Texterkennung auch automatisch bei neuen Mails?«), kein
  Test. Die zehn neuen in `tests/test_abruf_dienst.py` gehen deshalb
  auch den Weg *hinein*: Ein Durchgang mit echter Kontenliste prüft,
  dass `_einmal` die Erkennung wirklich anstößt – die übrigen wären
  grün geblieben, während sie nie aufgerufen wird.

### Geändert

- **Die Tests laufen über einen eigenen Läufer** – `python3 tests/lauf.py`
  statt `python3 -m unittest discover -s tests`. Das betrifft
  Mitwirkende, nicht Anwender, steht aber hier, weil es jeden trifft,
  der die Suite ausführt.

  **Der Grund:** Der Testlauf brach auf manchen Systemen **nach** dem
  letzten Test mit einem Speicherzugriffsfehler ab, während unittest
  zuvor »OK« gemeldet hatte. Der Absturz liegt im C++-Teil von Qt beim
  Herunterfahren des Interpreters; `python -X faulthandler` meldet
  dort nur noch »Current thread: <no Python frame>«.

  **Es lag nicht an einem bestimmten Test, sondern an ihrer Zahl.**
  Zehn Methoden, die nichts tun als `assertTrue(True)`, reichten zum
  Absturz: 2383 gingen, 2393 nicht. Damit hätte jeder künftige Test
  dieselbe Wirkung gehabt – bei einem Projekt, in dem jede Zusage
  einen Test schuldet, eine Wand und keine Lästigkeit.

  Der Läufer führt die Tests aus, merkt sich das Ergebnis, löscht das
  Wegwerfverzeichnis und beendet den Prozess dann selbst. **Das behebt
  das Symptom, nicht die Ursache**, und genau so steht es im
  Modulkopf. Der Preis gehört dazu: Fehler, die erst beim Aufräumen
  aufträten, fallen nicht mehr auf; wer danach sucht, nimmt weiterhin
  den gewöhnlichen Weg.

  **Acht Tests wachen über den Läufer selbst**, denn einer, der immer
  `0` liefert, wäre schlimmer als jeder Absturz: Die CI wäre grün, und
  kein gescheiterter Test fiele je wieder auf.

- **Vier Lücken in den Anleitungen, alle aus dem Umzug vom 07.10.2026.**

  **Die Vollständigkeitsrechnung fehlte ganz.** Die MailStore-Anleitung
  sagte »mailburg info, mailburg pruefen« – aber nicht, wie man belegt,
  dass jede ausgegebene Datei erklärt ist. Das war am Umzugstag die
  eigentliche Arbeit: Dateien zählen, gelesene und ausgelassene aus dem
  Protokoll holen, die Differenz von zwei Seiten gegenprüfen. Jetzt
  steht die Rechnung dort, mit den echten Zahlen als Beispiel.

  **Das Einleseprotokoll war nicht durchsuchbar.** Die empfohlene
  Protokollierung über `Tee-Object` schreibt in der alten
  Konsolen-Codepage; eine Suche nach »Übergangen« findet dort nichts,
  weil »▄bergangen« dasteht. Das hat eine Stunde gekostet und zu der
  falschen Annahme geführt, 295.072 Mails seien verloren. Die Anleitung
  setzt jetzt vorher `PYTHONIOENCODING`.

  **`winget` installiert tesseract ohne deutsche Sprachdaten.** Das
  Setup hat ein Häkchen bei *German*, aber winget lässt es nie
  erscheinen. Danach meldet MailBurg »Texterkennung: ja« und liest
  deutsche Rechnungen mit dem englischen Modell – schlimmer als keine
  Erkennung, weil die Suche dann Treffer liefert, die keine sind. Der
  Weg zum Nachladen steht jetzt in der Windows-Anleitung, samt dem
  Hinweis, auf die Zeile »Benutzt wird« zu achten.

  **Sichern neben einem laufenden Abruf.** Dazu ein eigener Abschnitt in
  der Sicherungsanleitung – die Ursache der zwei fehlenden Mails, die
  dieser Umzug zutage gefördert hat.

  Dazu: dass der Windows-Dienst nach einem Neustart von selbst wieder
  läuft, und dass er den Suchindex hält – weshalb `neuaufbau` und
  `texterkennung` ohne Meldung warten und wie ein hängender Befehl
  aussehen.

- **`mailburg pruefen` nennt fehlende Mails im Klartext.** Statt einer
  abgeschnittenen Prüfsumme stehen dort jetzt Postfach, Ordner, Datum,
  Absender und Betreff – und der Zeitpunkt, an dem die Mail ins Archiv
  aufgenommen wurde.

  **Der Anlass kommt aus dem Betrieb (07.10.2026).** Nach der Übernahme
  des MailStore-Bestands meldete die Prüfung am Geschäftsarchiv zwei
  Mails ohne Datei – und nannte dazu nur `5286d60406624ea9…`. Alles
  Übrige stand im Journal direkt daneben und wurde nicht ausgegeben;
  herauszubekommen war es nur über ein Python-Schnipsel gegen das
  Journal.

  **Bei geschäftlicher Post ist die erste Frage nicht »wie viele«,
  sondern »welche«.** Davon hängt ab, ob die Mails aus einer Sicherung
  zu holen sind, ob eine Aufbewahrungsfrist betroffen ist und was im
  Übernahmeprotokoll steht. Ausgerechnet das Werkzeug für den
  Schadensfall ließ den Anwender mit zwei Hexzahlen stehen.

  **Datum der Mail und Zeitpunkt der Aufnahme stehen getrennt da**, und
  das ist mehr als Kosmetik: Beide Mails trugen den 02.10. im Kopf, und
  ich hielt das für den Zeitpunkt der Aufnahme. Die naheliegende
  Erklärung – ein Kopiervorgang beim Serverumzug drei Tage später –
  stand und fiel mit diesem Unterschied. Aufgenommen wurden sie am
  02.10., also lange vorher.

  **Im Regelbetrieb kostet das nichts.** Die Angaben werden erst
  geholt, wenn tatsächlich etwas fehlt; sie für alle Einträge
  mitzuführen bräuchte bei 589.000 Mails über hundert Megabyte
  Arbeitsspeicher.

- **Die Postfachspalte im Browser kommt mit vielen Postfächern
  zurecht.** Enden alle Adressen auf dieselbe Domain, lässt die Spalte
  sie weg: Aus `buchhaltung@firma.example` wird `buchhaltung`. Der
  volle Name steht am Element und wird vorgelesen; die Suche zielt
  unverändert auf ihn.

  **Der Anlass kommt aus dem Betrieb (06.10.2026).** Sieben Postfächer
  endeten auf dieselben zweiundzwanzig Zeichen, und jeder Eintrag brach
  darum über zwei Zeilen um – sieben füllten die halbe Seitenhöhe. Mit
  den gut zwanzig, die aus MailStore dazukommen, wäre das unbenutzbar.
  Stephans Vorschlag: *»Wir können ja die Struktur so lassen, aber die
  Anzeige im Browser nach unseren Bedürfnissen anpassen.«* An den Daten
  ändert sich nichts.

  **Gekürzt wird die häufigste Domain, nicht die einzige.** Der erste
  Entwurf verlangte, dass *alle* Adressen gleich enden – Stephans Frage
  dazu war die richtige: *»wenn später roesner@freemail.example dazu kommt«*.
  Dann hätte eine einzige fremde Adresse alle siebenundzwanzig
  Einträge wieder lang gemacht. Jetzt bleibt sie vollständig stehen und
  hebt sich dadurch sogar ab; dasselbe Muster benutzen Mailprogramme
  seit jeher. Was weggelassen wurde, nennt die Spalte.

  **Und nur, wenn es eindeutig bleibt.** Beim Prüfen an echten Daten
  fiel auf: Heißt ein eingelesener Bestand »Buchhaltung«, stünde er
  nach dem Kürzen neben dem laufenden »buchhaltung« – zwei Einträge,
  die sich in einem Großbuchstaben unterscheiden. Dann bleibt die
  Spalte lang. Eine lange Zeile ist besser als eine falsche.

  Sortiert wird jetzt ohne Rücksicht auf Groß- und Kleinschreibung –
  sonst stünden alle Klarnamen oben und alle Adressen unten.

### Neu

- **Mehrere Ordner auf einmal einlesen, unter einem Kontonamen.** Im
  Dialog steht statt des Pfadfelds eine Liste, auf der Kommandozeile
  nimmt `mailburg importieren` beliebig viele Quellen.

  **Der Anlass kommt aus dem Betrieb (06.10.2026).** In MailStore
  liegen zweiunddreißig Archive – siebzehn Postfächer und fünfzehn
  Benutzerarchive –, die zu etwa zwanzig Menschen gehören: eine Person
  hat oft ein altes Postfach, ein neues und ein eigenes Benutzerarchiv.
  Stephans Vorschlag, wörtlich: *»dann könnte ich mehrere Verzeichnisse
  mit eml Dateien einen sinnvollen Namen zuordnen.«*

  Vorher ging das nur als Folge einzelner Läufe mit demselben, von Hand
  getippten Namen – **zweiunddreißig Gelegenheiten, sich zu
  vertippen.** Und ein Tippfehler ist hier nicht reparabel: Der
  Kontoname steht im Journal, und es gibt keinen Befehl, der ihn
  ändert.

  **Jede Quelle behält dabei ihre eigene Ordnerstruktur** – aus dem
  Verzeichnisnamen wird ein Oberordner, der Baum sieht aus wie im
  Programm, aus dem die Post kommt. Auch das ist Stephans Urteil:
  *»eigentlich wäre es sinnvoll, wenn jedes Verzeichnis auch wie in
  MailStore eine eigene Struktur hat.«* Wer sie lieber zusammenlegt,
  schaltet es im Dialog ab oder gibt `--zusammenlegen` mit.

  Das Archiv wird dabei **einmal** geöffnet, nicht je Quelle. Jedes
  Öffnen nimmt die Sperre und liest das Journal; zwischen zwei Läufen
  stünde es außerdem einen Augenblick offen für jeden anderen Vorgang –
  und genau daran ist am 21.09.2026 eine Hash-Kette gerissen.

  Dubletten sortiert niemand vorher aus: Gemessen an drei Exporten mit
  absichtlichen Dreifach-Dubletten – `9 gelesen, 5 neu aufgenommen,
  4 bereits vorhanden`, fünf Mails im Archiv. Der Name einer Mail *ist*
  der Hash ihres Inhalts; eine zweite Kopie kann es nicht geben.

- **Ein Hinweis, wenn die Weboberfläche gerade arbeitet.** Oben in der
  Mitte erscheint »MailBurg sucht …«, sobald eine Suche oder das Öffnen
  einer Nachricht länger als eine halbe Sekunde braucht. Keine Sanduhr,
  kein Balken, nichts, was blinkt – ein Satz, der still dasteht und
  sagt, *was* läuft.

  **Der Anlass war eine Beobachtung, die sich nicht bestätigt hat.** Am
  06.10. dauerte eine Suche auf dem Firmenserver fünf bis sieben
  Sekunden. Gemessen wurde danach der ganze Suchpfad über 70.269 Mails:
  **0,12 Sekunden**, der Hauptverdächtige (das Zählen je Postfach) mit
  0,05 s unschuldig. Die Last kam von außen – MailStore schrieb zur
  selben Zeit 827.199 Mails als einzelne Dateien auf dieselbe Maschine.

  Der Hinweis bleibt trotzdem, und zwar genau deshalb: Solche Last kann
  jederzeit wieder auftreten, und dann soll der Browser nicht tot
  aussehen. Im Normalbetrieb sieht ihn niemand.

  Er trägt `role="status"` – eine Vorlesesoftware liest ihn vor, sobald
  er erscheint, ohne den Leser aus seiner Stelle zu reißen. Ein rein
  sichtbarer Hinweis wäre für einen blinden Anwender keiner. In der
  Hilfe der Weboberfläche steht, was er bedeutet.

### Geändert

- **Die Gesamtzahl im Archiv steht jetzt auch so in der Anleitung.**
  `docs/server.md` sagte weiterhin, »2.431 Mails im Archiv« sei für
  jeden Benutzer eine andere Zahl. Seit dem 06.10. ist sie für alle
  dieselbe – eine Festlegung, nicht ein Versehen. Eine Anleitung, die
  das Gegenteil des Codes sagt, schickt die nächste Suche an den
  falschen Ort.

### Behoben

- **Das Einrichtungsfenster rollte vom ersten Augenblick an.** Es ging
  691 px hoch auf, während der Bildschirm noch 392 px frei hatte – und
  rollte damit genau dort, wo Stephans Regel vom 31.08. das verbietet:
  In der Vorgabegröße wird nicht gerollt.

  Ursache war der Rollbereich, der am selben Tag dazukam. **Eine
  QScrollArea meldet nach außen nur, dass sie rollen *kann*** – nicht,
  wie hoch ihr Inhalt ist. Als Anfangsgröße stand weiter
  `self.sizeHint()`, und das sind 408 px statt 1073. Der Kommentar
  darüber sagte dabei das Richtige (»Die Anfangsgröße kommt aus dem
  Inhalt«); nur der Code tat es nicht.

  Gemeldet hat es `werkzeuge/lesbarkeit.py` in der CI, bei 9, 12 und
  16 pt. **Ich hatte denselben Lauf vorher lokal als »ohne Befund«
  gemeldet und dabei nur die letzten fünf Zeilen seiner Ausgabe
  gelesen** – der Befund stand darüber.

- **Ein Wächtertest hielt zum zweiten Mal einen Wortlaut fest statt
  seinen Sinn.** `test_die_seite_holt_nichts_von_fremden_servern`
  prüfte `assertNotIn("<script", …)` und schlug an, als die
  Warteanzeige dazukam – ein *eingebettetes* Skript holt von fremden
  Servern nichts. Derselbe Test war am 02.10. schon einmal aus genau
  diesem Grund nachgezogen worden (vorher: `assertNotIn("https://")`).
  Gefragt wird jetzt nach `<script src=`.

  Dass die Oberfläche mit genau *einem* Skript auskommt, hält dafür ein
  eigener Test fest. Eine Ausnahme bleibt nur eine, wenn sie gezählt
  wird.

## [1.8.0] – 2026-10-06

Die erste Fassung, die aus dem laufenden Betrieb eines Firmenservers
stammt. Am 5. und 6. Oktober ist ein Geschäftsarchiv mit 70.133 Mails
auf einen Windows Server 2025 gezogen; was dabei fehlte, steht hier.

### Neu

- **Eine Ampel im Einrichtungsfenster.** Ganz oben, vor allem anderen:
  Rot heißt, es fehlt etwas Zwingendes – der Dienst läuft nicht oder
  liefert nichts aus. Gelb heißt, es läuft, aber etwas gehört
  nachgezogen. Grün heißt grün. Daneben ein Knopf, der zur **ersten**
  offenen Sache führt.

  **Siebzehn Zeilen beantworten nicht die Frage, mit der man dieses
  Fenster öffnet.** Ein Verwalter will wissen, ob er handeln muss, und
  zwar bevor er die Liste durchgeht.

  Unklares macht dabei nicht gelb: »Noch nicht nachgesehen« beim Update
  ist eine offene Frage, keine Störung. Wer daraus Gelb machte, hätte
  eine Ampel, die nie grün wird – und damit keine.

- **Ein Tagesbericht per Mail, und eine Störungsmeldung sofort.**

  **Warum ein Archivdienst eine Mail schreibt, obwohl er sonst nur
  liest:** Ein Dienst, der still arbeitet, ist von einem Dienst, der
  still *nicht* arbeitet, nicht zu unterscheiden. Am 06.10. scheiterte
  der Abruf tagelang in seiner ersten Zeile; die Meldung stand im
  Ereignisprotokoll, wo man nur nachsieht, wenn man schon etwas ahnt.

  Der Bericht nennt, wie viele Mails seit dem letzten Mal dazukamen,
  und ob das Archiv in Ordnung ist – **geprüft, nicht behauptet**. Der
  Befund steht im Betreff, nicht im Text: Wer dreißig Tagesmails im
  Postfach hat, liest keine davon, aber einen Betreff, der sich ändert,
  sieht er.

  Einstellbar sind Empfänger, Uhrzeit und Takt (täglich, alle 7, 14
  oder 30 Tage) sowie der Postausgangsserver – **ausdrücklich ein
  eigenes Postfach**, nicht eines der archivierten; sonst landet jeder
  Bericht beim nächsten Abruf wieder im Archiv. Das Versandpasswort
  liegt im Tresor, nicht in der Registry.

  **Eine Störung wartet nicht auf die Uhrzeit.** Sie wiederholt sich
  nicht, solange sie dieselbe bleibt – sonst legt der Empfänger nach
  dem dritten Mal eine Regel an und bekommt auch die vierte nicht mehr,
  die etwas anderes sagt. Dafür kommt eine Entwarnung, sobald es wieder
  läuft.

  **Und das Ausbleiben ist selbst eine Nachricht.** Das steht in jeder
  Mail.

- **Ein Wartungskasten im Einrichtungsfenster**, das jetzt »einrichten
  und warten« heißt. Drei Werkzeuge, für die es bisher nur die
  Kommandozeile gab – auf einem Server also nichts:

  *Archiv prüfen* hält die Hash-Kette gegen die Ablage. *Tresor prüfen*
  beide Richtungen: Postfächer ohne Anmeldung (der Dienst holt dort
  nichts und meldet es nicht als Fehler) und Einträge ohne Postfach
  (fremde Passwörter auf einem gemeinsamen Rechner). *Mails einlesen*
  übernimmt Post aus Dateien.

  **Der Text zählt dabei mehr als der Knopf.** Eine beschädigte
  Hash-Kette sieht ein Verwalter höchstens einmal – dann muss dastehen,
  dass die Mails davon nicht betroffen sind, dass die Lückenlosigkeit
  beanstandet ist, und was zu tun ist.

- **Mails einlesen hält den Dienst an** – und lässt ihn stehen. Zwei
  Vorgänge, die gleichzeitig ins selbe Archiv schreiben, reißen die
  Hash-Kette; das ist am 21.09. passiert. Ihn hinterher von selbst
  wieder zu starten wäre bequem und falsch: Ein großer Einlesevorgang
  läuft über Stunden, und wer ihn abends anstößt, will morgens selbst
  entscheiden, wann wieder Betrieb ist.

  Lässt er sich nicht anhalten, wird gar nicht eingelesen.

- **`mailburg tresor entfernen`** nimmt einen Eintrag heraus. Ein
  Tresor vom Arbeitsplatz bringt *alle* dortigen Anmeldungen mit; die
  Kontenliste lässt sich filtern, der Tresor nicht, denn er kennt keine
  Archive. Jeder Eintrag ist einzeln verschlüsselt – herausnehmen lässt
  die übrigen lesbar und braucht keinen neuen Hauptschlüssel. Stimmt
  eine der genannten Kennungen nicht, wird **keine** entfernt.

- **`mailburg zugaenge ARCHIV anzeigename NAME "Vor Nachname"`** ändert
  den Klarnamen. Bisher ging das nur im Einrichtungsfenster – also an
  dem Ort, den es auf einem Server gerade nicht gibt.

## [1.7.9] – 2026-10-06

### Behoben (der Dienst holte immer noch keine Post)

- **Hinter dem Fehler der 1.7.8 steckte ein zweiter.** Der Abruf im
  Dienst rief `quelle_fuer(konto)` auf – ohne Passwort, ohne
  Höchststand, ohne Abrufzustand:

  ```
  quelle_fuer() missing 1 required positional argument: 'passwort'
  ```

  Alle sieben Postfächer wurden übersprungen. Dass der Aufruf auch kein
  `konto=` an `importieren` übergeben darf, wäre die nächste Ausnahme
  gewesen – diese Zeile ist nie zur Ausführung gekommen, seit es sie
  gibt.

  **Höchststand und Abrufzustand sind dabei nicht Beiwerk.** Ohne sie
  holte jeder Lauf das ganze Postfach erneut, alle dreißig Minuten.
  Und ohne Vormerken gescheiterter Mails zöge der Höchststand an ihnen
  vorbei: Sie fehlten dann für immer, ohne Spur.

- **»Nichts Neues in 7 Postfächern«, obwohl keines gefragt wurde.** Die
  Schlussmeldung zählte alle versuchten Postfächer als geprüft, auch
  die übersprungenen. Das ist die teuerste Sorte Auskunft: Sie
  beruhigt, stimmt nicht, und wer sie liest, sucht die ausbleibende
  Post anderswo. Übersprungene werden jetzt getrennt gezählt und
  genannt.

- **Fehlt das Passwort, sagt die Meldung, was zu tun ist.** Ein Dienst
  kann nicht nachfragen; dort muss ein Mensch etwas hinterlegen. Also
  steht `mailburg tresor uebernehmen` in der Meldung statt derselben
  Zeile wie bei einem Netzfehler.

- **Ein laufender Abruf endet jetzt beim Anhalten des Dienstes.** Sonst
  wartet Windows auf einen Vorgang, der noch zehntausend Mails vor sich
  hat, und bricht ihn nach dreißig Sekunden hart ab.

## [1.7.8] – 2026-10-06

### Neu

- **Ein Fenster, das den Serverdienst einrichtet.** Bis hierher ging das
  nur über die Kommandozeile: zehn Schritte, acht davon ein abgetippter
  PowerShell-Befehl aus einer Anleitung. Startete der Dienst danach
  nicht, stand der Grund in einem Windows-Ereignisprotokoll, das man mit
  einem weiteren Befehl durchsucht – man musste nur wissen, dass es das
  gibt.

  Das Fenster zeigt stattdessen eine Prüfliste: Betriebssystem, Python,
  Pakete, Rechte, Archiv, Zugänge, Dienst, Weboberfläche. Wo etwas
  fehlt, steht der Knopf daneben, der es behebt. Und es holt die
  Meldungen des Dienstes aus dem Ereignisprotokoll gleich mit.

  Zu erreichen über `mailburg-server-einrichten`, unter Windows als
  eigene Datei `MailBurg-Server-Einrichten.exe`. Dieselbe Liste gibt es
  als Text (`--pruefen`) – für Skripte und für Fehlerberichte.

  **Ohne Texterkennung gepackt.** poppler und tesseract wären 150 MB für
  etwas, das ein Einrichtungsprogramm nie aufruft.

- **Ein Ort für den Suchindex, den sich Dienst und Mensch teilen können**
  (`MAILBURG_DATEN`). Dazu zwei Verknüpfungen auf dem Schreibtisch aller
  Benutzer – eine für die Weboberfläche, eine für das Einrichtungsfenster.

- **`mailburg tresor pruefen` hält den Tresor gegen die Postfächer.**
  Bisher beantwortete der Befehl nur die halbe Frage: ob sich öffnen
  lässt, was da liegt. Jetzt auch die, auf die es ankommt – ob für jedes
  eingerichtete Postfach eine Anmeldung dabei ist, und ob Einträge
  mitgekommen sind, zu denen hier kein Postfach gehört.

  Auf einem Arbeitsplatz fragt MailBurg nach, wenn ein Passwort fehlt.
  Ein Dienst kann das nicht; er überspringt das Postfach und läuft
  weiter. Ein Archiv, das nichts mehr dazubekommt, sieht aber aus wie
  eines, in dem gerade nichts ankam – der Unterschied zeigt sich erst
  nach Wochen.

- **Bilder der Weboberfläche in der Anleitung** – Anmeldung,
  Trefferliste, geöffnete Nachricht, Einstellungen, Hilfe und die dunkle
  Darstellung. Sie entstehen wie die Fensterbilder aus erfundener Post
  (`werkzeuge/screenshots_server.py`), gerendert ohne Bildschirm, und
  laufen durch dieselbe Texterkennung, die nach echten Daten sucht.

- **Eine Weiche am Kopf der Startseite.** Blau oder rot – wer die eine
  Fassung benutzt, soll nicht durch die Anleitungen der anderen müssen.

### Neu (aus dem ersten Serverumzug)

- **`mailburg tresor entfernen`** nimmt einen Eintrag aus dem Tresor.
  Den Weg gab es bisher nicht: `loeschen()` stand im Kern, aber keine
  Kommandozeile führte dorthin.

  **Warum das beim Umzug fehlt.** Ein Tresor vom Arbeitsplatz bringt
  *alle* dortigen Anmeldungen mit – die Kontenliste lässt sich vorher
  filtern, der Tresor nicht, denn er kennt keine Archive. Am
  06.10.2026 lagen dadurch achtzehn Anmeldungen auf einem Firmenserver
  mit fünf fremden Zugängen. Geholfen hat ein Einzeiler über die
  JSON-Datei – das sollte ein Archivprogramm niemandem zumuten.

  Jeder Eintrag ist einzeln verschlüsselt: Herausnehmen lässt die
  übrigen lesbar und braucht keinen neuen Hauptschlüssel. Mehrere
  Kennungen auf einmal gehen; stimmt eine davon nicht, wird **keine**
  entfernt.

- **`mailburg zugaenge ARCHIV anzeigename NAME "Vor Nachname"`** ändert
  den Klarnamen. Bisher ging das nur im Einrichtungsfenster – also an
  dem Ort, den es auf einem Server gerade nicht gibt. Aufgefallen beim
  Anlegen der ersten fünf Zugänge, als die Vornamen nicht zur Hand
  waren.

### Geändert

- **Die Postfachspalte im Browser ist zuschiebbar – und zugeschoben die
  Vorgabe.** Der Knopf *Postfächer* neben der Trefferzahl schiebt sie
  auf und wieder zu; der Zustand bleibt gespeichert, auch über das
  Abmelden hinaus.

  **Der Anlass kommt aus dem ersten echten Betrieb** (06.10.2026): In
  der Firma wird über *alle* Postfächer gesucht, und wer gezielt in
  einem sucht, nimmt die ausführliche Suche. Dafür dauerhaft ein
  Fünftel der Breite auszugeben, ist der falsche Tausch – auf einem
  5:4-Bildschirm umso mehr.

- **`mailburg tresor schluessel --datei` legt den Hauptschlüssel selbst
  ab.** Der bisherige Rat lautete `install -m 600 /dev/null
  /etc/mailburg/schluessel` und danach `echo '…' > …`. Das ging an drei
  Stellen schief: Das Verzeichnis gibt es nicht, `/etc` gehört root –
  auf einem Arbeitsplatz also der falsche Ort –, und unter Windows
  ergibt der ganze Rat keinen Sinn.

  **Das Schwerste stand in der zweiten Zeile.** Danach steht der
  Hauptschlüssel im Klartext in `~/.bash_history`, in einer Datei, die
  mitgesichert wird und neben der die Tresordatei nichts mehr schützt.

  Jetzt schreibt MailBurg die Datei selbst, legt den Ordner an, setzt
  die Rechte und nennt die Umgebungsvariable – unter Windows mit `setx`,
  sonst mit `export`. Einen vorhandenen Schlüssel überschreibt er nicht.
  Ohne `--datei` schlägt der Befehl einen Ort neben der Tresordatei vor
  statt `/etc`.

  In `docs/server-einrichten.md` stand derselbe Schritt als
  `mailburg tresor schluessel | tail -n +3 | head -1 | sudo tee …` –
  ein Befehl, der daran hängt, in welcher Zeile der Schlüssel steht.
  Auch der ist ersetzt.

- **`mailburg neuaufbau` bündelt die Meldungen aus den PDF-Anhängen.**
  Wird der Text über `pypdf` geholt – auf einem Windows Server der
  Normalfall, weil poppler dort fehlt –, meldet es jedes PDF ohne
  Schlusszeile einzeln. Gemessen: 15 Zeilen bei 15 Mails. Über 70.000
  wären es 70.000, und dazwischen ginge unter, was wirklich gemeldet
  werden wollte.

  Jetzt steht am Ende eine Zusammenfassung – was wie oft vorkam, mit dem
  Zusatz, dass die betroffenen Mails archiviert sind und gefunden werden;
  nur der Text aus diesen Anhängen fehlt im Index. Gezählt, nicht
  unterdrückt.

### Behoben (der Dienst holte keine Post)

- **Der Abruf im Dienst ist nie gelaufen – seit es ihn gibt.** In
  `server/abruf.py` stand `for k in Kontenliste()`, und `Kontenliste`
  ist kein Behälter, sondern hat einen (`.konten`). Das wirft in der
  **ersten Zeile** jedes Durchgangs:

  ```
  MailBurg-Abruf: Abruf fehlgeschlagen: 'Kontenliste' object is not iterable
  ```

  **Wie es aussah, ist das Eigentliche.** Der Fehler landet im weiten
  `except` der Abrufschleife – das dort mit gutem Grund steht, damit
  ein Fehler den Faden nicht beendet – und von dort ins
  Ereignisprotokoll. Der Dienst lief weiter, die Statusseite meldete
  `"abruf":"alle 30 Minuten"`, und das Archiv bekam nichts dazu.
  Niemand hätte das als Störung erkannt; aufgefallen ist es am ersten
  Tag im echten Betrieb, und auch das nur nebenbei beim Blick ins
  Protokoll aus einem anderen Anlass.

  **Warum kein Test das gefunden hat:** Es gab welche für Takt, Pause,
  ein klemmendes Postfach und dafür, dass die Schleife einen Fehler
  überlebt – also für alles *um* `_einmal` herum, nie für den Weg
  hinein. Jetzt läuft ein Test mit einer echten Kontenliste durch
  genau diese Zeile, und ohne den Fix fällt er mit derselben Meldung
  um.

### Behoben (Weboberfläche)

- **Auf einem 5:4-Bildschirm lagen die Postfächer quer über der
  Trefferliste.** Die Trefferzahlen standen mitten in den Betreffzeilen,
  beides unlesbar. Aufgefallen am 06.10.2026 am ersten Arbeitstag mit
  echten Daten.

  Ursache: Ein Grid-Feld wird nie schmaler als sein längstes
  unteilbares Wort, und `buchhaltung@beispielfirma.example` ist für
  einen Browser ein Wort. Die Spalte war auf 15 rem gedeckelt, der
  Inhalt brauchte mehr – also lief er in die Nachbarspalte. Die
  Gegenmaßnahme (`min-width: 0`) stand für die Trefferspalte seit jeher
  im Stylesheet, für die Postfachspalte nicht. **Zwei Stellen, eine
  nachgezogen, die andere nicht** – in diesem Projekt kein neues
  Muster.

  Der Postfachname steht jetzt in einem eigenen Element und bricht dort
  um, wo es keine Trennstelle gibt; die Zahl daneben bleibt ganz.

### Behoben (Serverbetrieb unter Windows)

Aus dem ersten vollständigen Durchlauf auf einem Windows Server 2025 am
02.10.2026. Alle drei hätten den Umzug des Firmenarchivs getroffen.

- **Der Dienst fand den Suchindex nicht – und sagte es nicht.** Er läuft
  als `LocalSystem` und hat damit ein anderes Benutzerprofil als der
  Mensch, der das Archiv angelegt hat. Der Index liegt außerhalb des
  Archivs, in einem Ordner, der am Benutzer hängt.

  **Das Tückische ist, wie es aussah:** Die Anmeldung ging – Zugänge
  liegen im Archiv. Die Statusseite meldete null Mails. Jede Suche blieb
  leer. Nichts davon sieht nach einer Störung aus; es sieht aus wie ein
  Archiv, in dem nichts ist. Mit 70.000 echten Mails hätte das niemand
  als Fehler erkannt.

  Jetzt gibt es `MAILBURG_DATEN` für einen gemeinsamen Ort – **und die
  Statusseite hält Index und Journal gegeneinander.** Ist der Index leer,
  während im Journal Einträge stehen, steht das unter »Sorgen«, samt dem
  Weg hinaus. »Das Journal ist die Wahrheit, der Index ist Beiwerk« stand
  seit jeher im Entwurf; hier wird es zum ersten Mal nachgeprüft.

- **Der Dienst überstand keinen Neustart des Servers.** pywin32 legt
  Dienste ohne ausdrückliche Angabe als »manuell« an – das steht in seiner
  eigenen Hilfe, und niemand hatte hingesehen. Der Dienst lief, bis der
  Server das nächste Mal hochfuhr, und danach nie wieder. Er wird jetzt
  als »automatisch (verzögert)« eingerichtet: verzögert, weil eine zweite
  Platte oder eine Freigabe zu Beginn des Hochfahrens noch nicht da ist.
  Die Prüfliste zeigt den Starttyp und bietet an, ihn geradezuziehen.

- **Im Einrichtungsfenster ließ sich der Dienst anlegen, ohne dass die
  Einstellungen geschrieben waren.** Er nahm dann den Wert, der noch von
  vorher in der Registry stand, fand dort kein Archiv und starb – mit
  einem Pfad im Ereignisprotokoll, den im Fenster niemand mehr sah. Die
  Liste prüft jetzt, ob das Gewählte und das Geltende übereinstimmen, und
  nach dem Einrichten werden die Werte von selbst nachgezogen.

- **Der Knopf »Ereignisprotokoll holen« zeigte Zeitstempel ohne Texte.**
  Ein Protokollknopf, der schweigt, ist schlimmer als keiner: Er sieht
  aus, als hätte er nachgesehen.

### Geändert (Anleitungen)

- **Beim Umzug eines Archivs muss der erkannte Text aus Scans
  mitkopiert werden** – das stand nirgends. »Der Suchindex kommt nicht
  mit, er wird neu gebaut« ist richtig und verschweigt den
  Unterschied: Text aus einem *eingescannten* PDF entsteht nicht beim
  Indexbauen, sondern durch Texterkennung. Er liegt in einem
  Nebenspeicher daneben, genau damit er einen Neuaufbau überlebt – und
  `neuaufbau` holt ihn dort nur **ab**.

  Fehlt der Speicher, fehlt der Text, und **nichts sieht nach einem
  Fehler aus**: Die Mails sind alle da, mit Anhang; nur wer nach einer
  Rechnungsnummer sucht, die ausschließlich im Scan steht, bekommt
  keinen Treffer. Nachzuerkennen braucht tesseract, das auf einem
  Server meist fehlt.

  Aufgefallen beim ersten echten Umzug am 05.10.2026: Archiv und
  Sicherungsdatei gingen mit, der Ordner `ocr` nicht. Betroffen waren
  1844 Dokumente.

  **Die Indexgröße taugt dafür nicht als Anhaltspunkt** – und das war
  zuerst die Begründung: 665 MB auf dem Server gegen 954 MB auf dem
  Arbeitsplatz. Gemessen war aber mitten im Lauf; fertig waren es
  1,07 GB. Ob der erkannte Text fehlt, sagt nur, ob der Ordner da ist.

### Behoben

- **Unter Windows hat MailBurg eine verwaiste Sperrdatei nie
  weggeräumt** – gebaut war das am 21.09.2026 für genau den Fall, der
  Stephan am 01.09. aus seinem Geschäftsarchiv aussperrte. Fünf Wochen
  lang stand die Funktion da und wirkte dort nicht.

  Die Prüfung, ob der Vorgang hinter der Sperre noch läuft, ging über
  `os.kill(pid, 0)` – unter Unix der vorgesehene Weg, der nur
  anklopft und nichts sendet. **Unter Windows ist derselbe Aufruf kein
  Anklopfen.** Pythons `os.kill` fängt dort genau zwei Werte ab,
  `CTRL_C_EVENT` und `CTRL_BREAK_EVENT`; jeder andere führt laut
  Dokumentation zu `TerminateProcess`. Und `CTRL_C_EVENT` ist
  ausgerechnet **0** – der Aufruf landet also bei
  `GenerateConsoleCtrlEvent`, einem Strg+C an eine ganze
  Konsolengruppe.

  Die Folge war in jeder Lesart falsch: Entweder galt jede Sperre als
  von einem laufenden Vorgang gehalten, auch eine Stunden alte, oder es
  kam nie eine Antwort. Statt »die Datei kann gelöscht werden« stand
  dort »Läuft dort noch MailBurg, bitte dort erst schließen« – auf
  demselben Rechner, dessen Vorgang längst tot war.

  Jetzt über `OpenProcess` und `WaitForSingleObject`. **Nicht aus einem
  Fehlerbericht, sondern aus dem wöchentlichen Windows-Lauf** – der
  einzige, der diese Zeile je ausgeführt hat. Hier steht es, weil es
  sonst niemand gemerkt hätte, bis es jemanden trifft.

  Nebenbei: `True` zählte als Prozessnummer, weil `bool` in Python ein
  `int` ist. Prozess 1 gibt es immer – damit hätte eine kaputte
  Sperrdatei dauerhaft ausgesperrt.

- **Die Bündelung der PDF-Meldungen bündelte fast nichts.** Gebaut war
  sie dafür, aus hunderten Zeilen eine zu machen; beim ersten Lauf an
  70.000 echten Mails lief die Flut unverändert durch. Gezählt wurde
  die **fertige** Meldung, und pypdf setzt in nahezu jede Zahlen oder
  ganze Datenstrukturen ein – im schlimmsten Fall das vollständige
  Schriftverzeichnis einer PDF-Seite, über tausend Zeichen. Damit war
  jede Meldung ihr eigener Eintrag. Zusammengefasst wurde nur, was
  ohnehin wortgleich war (`EOF marker not found`), also gerade das
  Harmlose.

  Gezählt wird jetzt der **Wortlaut** vor dem Einsetzen; die
  Platzhalter werden durch ein Auslassungszeichen ersetzt. Dazu eine
  Längengrenze je Meldung – ein Bericht, der unlesbar ist, erklärt
  nichts.

  **Die Lehre ist nicht neu, nur neu angewandt:** Eine Prüfung, die die
  fragliche Umgebung nicht nachstellt, misst etwas anderes. Die Tests
  dazu schickten wortgleiche Meldungen, weil ich sie mir so gedacht
  hatte – echte pypdf-Meldungen sehen anders aus. Jetzt stehen beide
  Arten im Test.

- **Fehlt `fonttools`, sagt MailBurg jetzt, dass es fehlt** – mit dem
  Befehl daneben. Ohne das Paket kommt pypdf an die Zeichentabelle
  eingebetteter Schriften nicht heran, und das trifft gewöhnliche
  Geschäftspost: Rechnungen aus Warenwirtschaften bringen ihre
  Hausschrift mit. Bisher stand davon nur eine Meldung je Schrift und
  Datei auf dem Bildschirm, in der Sprache von pypdf, ohne Folgerung.
  **Ein Hinweis ohne Handlung ist keiner.**

- **Jeder Rat zum Nachrüsten eines Pakets nannte einen Befehl, der nirgends
  läuft.** An zwölf Stellen stand `pip install "mailburg[…]"` – in fünf
  Anleitungen, vor allem aber in sechs Meldungen des Programms selbst. Wer
  darauf stieß, hatte bereits ein Problem (ein fehlendes Paket) und bekam
  dazu einen Befehl, der mit *No matching distribution found* abbricht:
  **MailBurg wird nicht über PyPI verteilt**, sondern über `git clone`, das
  Debian-Paket, das AppImage und die `.exe`.

  Genannt wird jetzt überall das **Fremdpaket** mit seinem eigenen Namen –
  `pip install keyring`, `pip install cryptography`, `pip install pywin32`,
  `pip install PySide6-Essentials` – und in den Anleitungen der Weg über das
  geladene Verzeichnis (`pip install ".[…]"`). Betroffen waren die Meldungen
  bei fehlendem Schlüsselbund, fehlender Verschlüsselung, fehlendem Tresor,
  fehlender Oberfläche, beim Start des Dienstes und beim Windows-Dienst.

  Aufgefallen beim ersten Einrichtungsversuch auf einem Windows Server. Die
  Lehre stand schon im Code: `compress.py` nennt seit dem 22.09.2026 richtig
  `zstandard` statt MailBurg. An den übrigen Stellen war sie nur zur Hälfte
  angekommen – der apt-Zweig stimmte, der pip-Zweig nicht.

- **Die Windows-Anleitung ließ drei Schritte aus.** Sie begann mit `pip
  install` ohne vorheriges `git clone`, verschwieg die Nachregistrierung von
  pywin32 und den Umstand, dass `setx` erst in neu geöffneten Fenstern wirkt.

- **Fehlte dem Dienst ein Paket, stürzte er mit einem Traceback ab – nach
  seiner eigenen Startmeldung.** `mailburg server` hatte für diesen Fall
  einen Hinweis, der sagt, was nachzurüsten ist. **Er war unerreichbar.**
  Geprüft wurde, ob sich das Dienstmodul laden lässt; das gelingt immer, denn
  es holt `starlette` und `uvicorn` absichtlich erst beim Starten – damit die
  Kommandozeile ohne sie läuft.

  Die Folge: Auf dem Bildschirm stand zuerst »MailBurg Server 1.7.7 –
  erreichbar unter http://…«, danach ein Traceback. Das liest sich, als wäre
  ein laufender Dienst abgestürzt, und schickt die Suche zum Dienst statt zu
  `pip`. Jetzt werden die Pakete **vor** der Startmeldung nachgesehen und
  beim Namen genannt: »Für den Dienst fehlen starlette und uvicorn.«

  Aufgefallen beim Durchspielen des Windows-Probelaufs, genau an dem Schritt,
  an dem der Dienst zum ersten Mal von Hand startet. Dieselbe Klasse wie der
  Python-3.11-Fehler vom Vortag: **Ein `try/except` deckt nur, was in seinem
  Block ausgeführt wird** – bei einem verzögerten Import passiert die Arbeit
  erst zwei Funktionsaufrufe später.

- **Der Windows-Dienst startete überhaupt nicht.** Er meldete sich im
  Ereignisprotokoll als gestartet und war eine Sekunde später wieder unten;
  in `services.msc` las sich das als »lässt sich nicht starten«. Im Protokoll
  stand `ValueError: Unable to configure formatter 'default'` – eine Meldung,
  die nicht entfernt nach der Ursache klingt.

  Die Ursache: **Ein Dienst hat keine Standardausgabe.** uvicorns
  Vorgabe-Protokoll baut einen Formatter, der fragt, ob die Ausgabe ein
  Terminal ist; unter pywin32 ist sie schlicht nicht vorhanden. Damit war der
  Windows-Dienst seit seinem Einbau am 31.08.2026 nie lauffähig – gemerkt hat
  es niemand, weil ihn bis zum 02.10. niemand gestartet hat.

  Behoben, und zwar vollständig: Zusätzlich hängen uvicorns Meldungen jetzt
  am Ereignisprotokoll. Nur den Formatter abzuschalten hätte den Dienst zum
  Laufen gebracht und dabei jede weitere Meldung verschluckt – auch die über
  einen belegten Port. **Ein Fehler, den niemand lesen kann, ist keiner, der
  gemeldet wurde.**

  Der Test dazu braucht kein Windows: Es fehlt nur die Standardausgabe, und
  die lässt sich überall wegnehmen.

## [1.7.7] – 2026-10-01

### Behoben

- **Die Weboberfläche lief auf Python 3.11 nicht an.** Ein Platzhalter in
  der Browser-Suchmaske war so geschrieben, dass Python 3.11 die Datei nicht
  einlesen konnte – ein Sprachdetail, das erst Python 3.12 erlaubt. Auf 3.12
  und neuer (etwa im Debian-Paket oder unter Windows) war nie etwas kaputt.

  Betroffen war allein »Das Archiv im Browser« unter Python 3.11, etwa auf
  Debian 12 aus dem Quelltext; dort brach der Dienst beim Start mit einem
  Syntaxfehler ab. Der Fehler steckte still seit der 1.0.0.

- **Eine Mail mit krummem Kopf blieb auf Python 3.11 aus dem Archiv.** Beim
  Abruf verschluckte sich die strenge Auslegung der Kopfzeilen an einer
  ungültigen Message-ID (oder einer kaputten *References*-Zeile), wie sie in
  Spam und von fehlerhaften Mailprogrammen vorkommt. Auf Python 3.11 warf das
  eine Ausnahme; die Mail wurde als »fehlgeschlagen« gezählt und bei jedem
  Lauf erneut übergangen – still, denn ihr Rumpf war tadellos.

  MailBurg fällt jetzt auf die nachsichtige Auslegung zurück, wenn sich der
  Kopf streng nicht lesen lässt, und nimmt die Mail auf. Auf Python 3.12 und
  neuer trat der Fehler nie auf.

## [1.7.6] – 2026-09-25

### Behoben

- **`python3-zstandard` ist jetzt erforderlich, nicht bloß empfohlen** –
  die dritte Stufe in drei Tagen, und die ersten beiden reichten nicht.

  Am 22.09. stand es noch unter *Suggests*, dann unter *Recommends*. Der
  Grund, warum auch das zu wenig war, kam aus einer beiläufigen Bemerkung
  derselben Anwenderin: **Sie richtet MailBurg ein, indem sie die
  heruntergeladene Datei anklickt.** Das ist der normale Weg für jeden,
  der nicht am Terminal arbeitet – und grafische Paketinstaller ziehen
  Empfehlungen oft nicht mit.

  Damit hängt auch ihr erster Fehlerbericht daran: Sie konnte keine
  einzige Mail öffnen, weil das Paket zum Auspacken fehlte. Zwei
  Meldungen, eine Ursache – und ich habe sie einzeln behandelt, ohne das
  Gemeinsame zu sehen.

## [1.7.5] – 2026-09-23

### Behoben

- **»Kein Schlüsselbund« ist etwas anderes als »kein Passwort«.** Fehlt
  auf einem Rechner der Schlüsselbund – oder das Paket dafür –, meldete
  MailBurg für jedes Postfach »liegt kein Passwort im Schlüsselbund«.
  Das nennt einen Grund, den es nicht gibt: Es gab keinen Speicher, in
  dem etwas hätte liegen können.

  Von einer Anwenderin gemeldet (23.09.2026), die daraufhin ihre
  Passwörter neu eingegeben hätte – in einen Speicher, den es auf ihrem
  Rechner nicht mehr gab. Der wahre Grund stand die ganze Zeit in
  `schluesselbund_lage()`; `passwort_holen()` warf ihn weg, zwei Zeilen
  unter einem Docstring, der genau davor warnt.

- **`python3-keyring` ist jetzt erforderlich, nicht bloß empfohlen.**
  Bei derselben Anwenderin fehlte es – und zwar von Anfang an: Ihr
  apt-Protokoll zeigt kein einziges »Remove«, das Paket kam bei der
  Einrichtung nie mit. Der wahrscheinlichste Weg dorthin ist `dpkg -i`
  statt `apt install ./datei.deb`; dpkg zieht nichts nach.

  Als Abhängigkeit wird ein solches Fehlen wenigstens **sichtbar** –
  dpkg meldet es, `apt install -f` holt es nach. Eine fehlende
  Empfehlung verschwindet lautlos.

  Ohne Schlüsselbund ist MailBurg im Alltag unbenutzbar: Jedes Passwort
  wird bei jedem Abruf neu erfragt, und ein Abruf im Hintergrund läuft
  gar nicht. Der Einwand, ein Server brauche das nicht, wiegt weniger –
  dort gibt es den Tresor, und das Paket ist klein.

- **Die IMAP-Quelle spekuliert nicht mehr über den Grund.** »Für 'X'
  liegt kein Passwort vor. Es steht weder im Schlüsselbund noch wurde
  eines angegeben« – diese Stelle bekommt eine leere Zeichenkette und
  kann nicht wissen, warum. Bei einem Lauf ohne Schlüsselbund stand
  darüber richtig »das Paket keyring fehlt«, und direkt darunter
  widersprach diese Meldung.

- **Die Meldung zum fehlenden `keyring` nannte nur den pip-Weg.** Wer
  das Debian-Paket benutzt, hat kein pip und braucht
  `python3-keyring` – derselbe Fehler wie am Vortag bei Zstandard.

### Hinzugefügt

- **Die Maske zeigt jetzt, was im Suchordner steht.** Wer im Dialog
  *Suchordner bearbeiten* auf *Ausführlich …* geht, findet die Felder
  gefüllt. Bisher landete davon nur ein einzelnes Wort im Begriffsfeld –
  und auch das nur, wenn es weder Leerzeichen noch Doppelpunkt enthielt.

  Von joka63 gemeldet, der es zuerst selbst gebaut hatte: Er legte die
  Feldwerte zusätzlich ab, also doppelt neben dem Ausdruck, und war
  damit unzufrieden. Zu Recht – zwei Quellen für dieselbe Sache laufen
  auseinander. Stattdessen gibt es jetzt `search.maske.felder()`, die
  Umkehrung zu `ausdruck()`.

  **Und der Knopf erscheint nur, wo er zurückführt.** Auch das kommt von
  joka63 und ist besser als alles, was ich vorgeschlagen hatte. Die
  Maske schreibt zurück: Was sie nicht darstellen kann, wäre nach einem
  OK still weg. Man könnte das erklären – besser ist, es unmöglich zu
  machen. Wo die Umwandlung nicht gelingt, ist der Knopf ausgegraut und
  sagt im Tooltip, warum.

  Das betrifft Ausdrücke, die niemals aus der Maske kamen: zwei freie
  Wörter (`rechnung müller` sind zwei Bedingungen, die Maske hat ein
  Feld), dasselbe Wort zweimal (`von:a von:b`), oder etwas, für das es
  kein Feld gibt (`ist:ungelesen`). Wer so etwas von Hand schreibt,
  braucht die Maske ohnehin nicht.

  Abgesichert ist das mit der Rundreise in beide Richtungen – vor allem
  mit `ausdruck(felder(y)) == y`. Das ist die Zusage, auf die sich der
  Knopf verlässt: Meldet er »geht«, darf nichts verlorengehen.

## [1.7.4] – 2026-09-22

### Behoben

- **Ohne das Paket »zstandard« ließ sich keine einzige Nachricht
  öffnen** – und die Meldung schickte in die Irre. Von einer Anwenderin
  gemeldet (22.09.2026): Debian-Paket eingerichtet, Mail angeklickt,
  Traceback.

  Drei Fehler wirkten zusammen, und jeder für sich wäre harmlos
  gewesen:

  **`python3-zstandard` stand unter *Suggests*** – das installiert apt
  nicht mit. Begründet war das mit »packt nur besser«. Das stimmt beim
  *Schreiben*; beim **Lesen** ist es Voraussetzung. Wer ein Archiv hat,
  in dem `.zst`-Dateien liegen, kommt ohne dieses Paket an keine
  Nachricht mehr heran. Es steht jetzt unter *Recommends*.

  **Die Meldung nannte den falschen Paketnamen.** »zstandard« heißt es
  bei pip; unter Debian heißt dasselbe `python3-zstandard`, und
  `apt install zstandard` findet nichts. Die Anwenderin installierte
  daraufhin `zstd` – das Kommandozeilenwerkzeug – und schrieb: »Python
  ist aktuell und Zstandard auch.« Beides stimmte. Die Meldung nennt
  jetzt den Namen, der zur Installationsart passt.

  **Und die Prüfung beim Öffnen gab es nie.** Der Modulkopf von
  `core/compress.py` beschrieb seit jeher eine Funktion
  `ensure_readable()`, die beim Öffnen sicherstellt, dass sich das
  Archiv lesen lässt. **Sie war nirgends implementiert.** Deshalb kam
  der Fehler nicht beim Öffnen mit einer Erklärung, sondern beim ersten
  Klick als Traceback. Jetzt gibt es sie, und `Archive.open()` ruft sie
  auf.

  Vierte Fundstelle desselben Musters an einem Tag: ein Kommentar, der
  eine Zusage macht, die der Code nicht einlöst.

## [1.7.3] – 2026-09-22

### Hinzugefügt

- **`mailburg abrufen --alle`** läuft nacheinander durch jedes Archiv,
  das MailBurg auf diesem Rechner schon einmal geöffnet hat. Einen Pfad
  muss man dafür nicht heraussuchen.

  Entstanden aus einer Frage: Nach dem Fehler der 1.7.1 sollten alle
  Anwender einmal vollständig abrufen – und wer drei Archive hat, hieß
  das dreimal einen Pfad zusammensuchen, den man auswendig nicht kennt.
  Jetzt genügt:

  ```bash
  mailburg abrufen --alle --voll
  ```

  **Ein klemmendes Archiv beendet den Lauf nicht.** Eine abgezogene
  Platte, ein laufendes Hauptfenster mit Sperre, ein falsches Passwort:
  Jedes davon betrifft ein Archiv, nicht die übrigen. Und was
  übersprungen wurde, **wird am Ende genannt** – eine abgezogene Platte
  sähe sonst aus wie ein Archiv, in dem nichts Neues war.

## [1.7.2] – 2026-09-22

### Hinzugefügt

- **»Ist alles im Archiv?« steht jetzt im Menü** – unter *Post*, gleich
  bei den anderen Wegen hinein und hinaus.

  Den Abgleich gibt es seit dem 25.08.2026. Er fragt jedes Postfach,
  welche Nachrichten dort älter als ein Stichtag sind, und hält **jede
  einzelne** gegen das Archiv. Einen Monat lang gab es ihn nur auf der
  Kommandozeile – für alle, die MailBurg über das Fenster benutzen, also
  fast alle, existierte er damit nicht.

  **Er beantwortet die Frage, die `mailburg pruefen` nicht beantworten
  kann.** Die Prüfung sagt, ob das Archiv heil ist. Ob darin *alles*
  liegt, kann sie nicht wissen – ein Archiv kann nicht prüfen, was es
  nie gesehen hat.

  Der Anlass, es nachzuholen, war der Fehler vom selben Tag: Zwei Tage
  lang kam Post nicht an, das Archiv war dabei kerngesund, und die
  Prüfung meldete zu Recht »alles in Ordnung«. Gefunden hat es ein
  Mensch, dem auffiel, dass im Postfach etwas lag, was im Archiv fehlte.
  **Genau diese Beobachtung macht der Abgleich von selbst.**

  Ein einziges stummes Postfach kippt dabei das Urteil – auch wenn alle
  übrigen vollständig sind. Wer aufräumt, weil neun von zehn in Ordnung
  waren, verliert die Post des zehnten an beiden Stellen.

  Zwei Fehler im neuen Fenster fanden die Werkzeuge, bevor es jemand
  gesehen hat: ein zu schmaler Spaltenkopf bei 24 pt und ein doppelt
  vergebener Name, der das halbe Layout verschluckte.

### Behoben

- **»0 geprüft« ist kein »vollständig«.** Beim ersten echten Einsatz an
  sechs Postfächern meldeten zwei davon »0 – vollständig«: Null
  verglichen, und daneben eine Unbedenklichkeitsbescheinigung. Wo nichts
  war, wurde nichts verglichen – das ist die Abwesenheit eines Befunds,
  nicht einer.

  Bei den Ordnern darunter stand es von Anfang an richtig (»nichts so
  altes vorhanden«). Zwei Stellen, eine nachgezogen, die andere nicht.
  Dieselbe Frage eine Ebene höher gleich mit: Wären alle Postfächer
  leer, stünde dort »Alle 0 Nachrichten sind im Archiv, Sie können sie
  gefahrlos aufräumen lassen«.

### Geändert

- **Die Warnung vor Weiterleitungen war zu absolut.** Sie behauptete,
  durch ein weiterleitendes Postfach fielen die Mails »nur hindurch« und
  es sei nichts mehr da. Der Abgleich zeigte am selben Tag die andere
  Hälfte: In zwei solchen Postfächern lagen 754 und 185 ältere
  Nachrichten, alle vollständig archiviert.

  Eine Weiterleitung wirkt nur auf das, was **nach** ihrer Einrichtung
  eintrifft. Der Altbestand bleibt liegen – und genau deshalb sieht ein
  solches Postfach gut gefüllt aus, während seit Monaten nichts Neues
  dazukommt. Die Warnung bleibt richtig, ihre Begründung war es nicht.

## [1.7.1] – 2026-09-22

### Behoben

- **Nach einem Serverwechsel der Nachrichtennummern kam Post lautlos
  nicht mehr an.** Der schwerste Fehler dieser Fassung, gefunden an
  einem echten Proton-Konto.

  Vergibt ein Server neue UIDs – bei der Proton Mail Bridge nach jedem
  Neuaufbau –, meldet er das über `UIDVALIDITY`. MailBurg erkannte das
  auch und wollte den Ordner vollständig neu lesen. **Es merkte sich
  den neuen Wert aber sofort, bevor feststand, ob dieser Vollabruf
  gelingt.**

  Scheiterte der Lauf danach – ein abgelehntes Passwort genügt –, stand
  der neue Wert schon in der Datei. Beim nächsten Mal war er gleich dem
  gespeicherten, der Vollabruf unterblieb, und weil der Höchststand aus
  dem Index kommt und hoch geblieben war, lag **jede neue Mail
  darunter**. Sie wurde nie angefordert.

  Genau so lief es bei Stephan: Bridge neu eingerichtet, Abruf scheitert
  am alten Bridge-Passwort, Passwort repariert – und ab da meldete
  MailBurg brav »nichts Neues«, während im Postfach zwei Tage Post lag.

  Feststellen und Festschreiben sind jetzt getrennt: `ordner_fertig()`
  läuft erst, wenn der Ordner wirklich durch ist. Bricht der Abruf ab,
  bleibt die alte Kennzahl stehen und der nächste Lauf holt alles.
  **Diese Reihenfolge kostet im schlechtesten Fall einen zweiten
  Vollabruf. Die andere kostet Post.**

  **Und dazu die zweite Hälfte**, die beinahe liegen geblieben wäre:
  Nach einem Wechsel stehen im Index beide Nummerierungen nebeneinander
  – die alte mit den höheren Zahlen –, und `index.max_uid()` nimmt das
  Maximum über alle. Ein Vollabruf holt die Post zwar einmal herein,
  *der Lauf danach wäre wieder blind gewesen*.

  MailBurg prüft deshalb jetzt auf den Widerspruch selbst: **Der Server
  kann nicht weniger haben, als wir zu haben glauben.** Kennt er nur
  Nummern bis 3, während im Archiv 5000 steht, wird der Ordner neu
  gelesen – und es wird gesagt, warum. Das greift auch dort, wo ein
  Server den Wechsel gar nicht meldet: nach einem Umzug, nach einer
  Wiederherstellung aus einer Sicherung. `UIDVALIDITY` ist eine Zusage
  des Servers; diese Prüfung ist eine Beobachtung.

- **Ohne Terminal nannte jede Passwortabfrage denselben Ausweg** –
  `MAILBURG_ARCHIVPASSWORTDATEI` –, auch wenn nach dem Passwort eines
  *Postfachs* gefragt wurde. Für Postfächer gibt es diese Variable
  nicht; wer dem Rat folgte, setzte sie und stand genauso da.

  Aufgefallen beim Versuch, die Proton-Anmeldung zu prüfen: Der
  Prüfbefehl schien ein Archivpasswort zu verlangen, obwohl er gar kein
  Archiv öffnet. Die Meldung log über ihren eigenen Anlass – und
  verdeckte, dass in Wahrheit ein Postfachpasswort fehlte.

- **Eine Mail ohne Datum ließ sich aus einem Geschäftsarchiv löschen.**
  Ohne Datum lässt sich keine Aufbewahrungsfrist rechnen – und die
  Prüfung ging in diesem Fall mit einem schlichten `return` durch, statt
  zu bremsen. Dasselbe bei einem unlesbaren Datum.

  Das widersprach dem eigenen Aufbau: `Category.UNBESTIMMT` wird
  ausdrücklich »wie aufbewahrungspflichtig behandelt«. Beim Datum galt
  das Gegenteil, und es fiel niemandem auf, weil ein gelungenes Löschen
  aussieht wie ein Ergebnis.

- **`override_retention` ist entfallen.** Der Parameter hebelte die
  Fristprüfung aus, begründet mit dem Löschverlangen nach Art. 17 DSGVO.
  Die Begründung war zu weit gefasst: **Art. 17 Abs. 3 nimmt aus, was
  zur Erfüllung einer rechtlichen Aufbewahrungspflicht nötig ist.**
  Solange die Frist läuft, wird nicht gelöscht, sondern die Verarbeitung
  eingeschränkt.

  Benutzt hat ihn im Programm ohnehin niemand – er war ein offenes Tor
  für den Nächsten, der eine Löschfunktion baut. Ein Wächtertest hält
  es jetzt zu, über den Syntaxbaum statt über eine Textsuche.

  Der Ausweg für eine Mail, die gar nicht geschäftlich ist, heißt
  weiterhin: als **privat** einstufen. Dieser Vorgang hängt in der
  Hash-Kette und ist damit belegbar – ein stiller Schalter wäre das
  nicht gewesen.

- **Die Fehlermeldung versprach einen Weg, den es nicht gibt.** »Löschen
  ist erst danach zulässig – oder ausdrücklich unter Angabe eines
  Grundes«: Diesen Weg gab es im Programm nirgends. Sie nennt jetzt den,
  den es gibt.

## [1.7.0] – 2026-09-22

**Der erste Durchlauf mit einem echten Google-Konto.** Bis zum
22.09.2026 hatte niemand MailBurg an einem Gmail-Postfach eingerichtet –
weder Stephan noch ich. Am Ende liefen drei davon nebeneinander, 812
Mails, Hash-Kette unversehrt.

Auf dem Weg dorthin kamen sechs Fehler heraus, und **keiner davon steckte
im Abruf**. Der tat, was er sollte – zweimal sogar dann, als wir ihm das
Gegenteil unterstellten.

### Behoben

- **Die Anleitung für Gmail führte ins Leere.** Sie nannte den Pfad
  *Sicherheit → Bestätigung in zwei Schritten → App-Passwörter*. Google
  hat den Punkt umbenannt (*2-Faktor-Authentifizierung*) und die
  App-Passwörter **ganz aus dem Menü genommen** – auch von der Seite zur
  Zwei-Faktor-Anmeldung. Erreichbar sind sie nur noch über die Adresse
  `myaccount.google.com/apppasswords`.

  Der ganze Ablauf steht jetzt Schritt für Schritt in
  [postfaecher-einrichten.md](docs/postfaecher-einrichten.md) – und
  **erstmals auch im Handbuch des Programms**, wo App-Passwörter bis
  dahin mit keinem Wort vorkamen. Das ist der häufigste Grund, warum
  eine Einrichtung scheitert, und wer im Programm auf *Hilfe* ging, fand
  dazu nichts.

- **Ein Archiv konnte in einem Archiv landen.** Aus zwei für sich
  harmlosen Regeln: Wer denselben Ordner ein zweites Mal wählt, findet
  ihn nicht mehr leer vor – dort liegt ja das Archiv vom ersten Mal –,
  und daraufhin hängt der Assistent seinen Vorgabenamen an. So entstanden
  bei Stephan zwei Archive im Abstand von sieben Minuten, das zweite im
  ersten.

  Harmlos ist das nicht: `sicherung.packen()` liest den Archivordner mit
  `rglob("*")`. Eine Sicherung des äußeren Archivs enthielte das innere
  samt dessen Journal und Hash-Kette. Der Assistent prüft jetzt bis zur
  Wurzel hinauf und lehnt ab.

- **Der Assistent vergab jedem Archiv denselben Namen.** Wer *Gmail-Test*
  wählte, bekam ein Archiv namens *Mailarchiv* – den Vorgabenamen des
  angehängten Unterordners. Der Name kommt jetzt aus dem Ordner, den der
  Anwender selbst gewählt hat.

- **Der Zuordnungsdialog zeigte nur Namen.** Er entscheidet darüber, ob
  Geschäftspost im Privatarchiv landet, und warnt davor in drei Zeilen –
  zeigte aber zwei Archive namens »Mailarchiv« nebeneinander, ohne
  Unterscheidungsmerkmal. Jetzt steht der Pfad unter jedem Namen.

- **Ein weiterverwendetes Archiv bekam keine Kennung gemerkt.** Damit
  lief die Zuordnung am Ende des Assistenten ins Leere, und der Anwender
  stand nach der vollständigen Einrichtung vor »Diesem Archiv ist kein
  Postfach zugeordnet«. Derselbe Fehler war am 27.08. schon einmal da und
  wurde nur im Anlege-Zweig behoben; dieser hier blieb liegen.

- **Eine Weiterleitung mit Löschen macht das Archiv lückenhaft** – und
  MailBurg kann das nicht bemerken. Steht jetzt in der Anleitung und im
  Handbuch.

  Aufgefallen bei zwei Testmails an drei eigene Gmail-Konten: Im Archiv
  kamen sie nur zweimal statt dreimal an. Der Abruf war korrekt – zwei
  der Konten leiteten an ein anderes Postfach weiter und löschten
  danach. Übrig blieben die gesendeten Nachrichten.

  Das ist das Tückische: Das Archiv füllt sich, die Prüfung meldet
  »alles in Ordnung«, die Zahlen sehen plausibel aus. Ein leerer
  Posteingang sieht eben genauso aus wie ein aufgeräumter.

### Hinzugefügt

- **Wartende Scans stehen jetzt in der Abrufmeldung**, mit einem Knopf
  *Jetzt lesen …* daneben. Bisher stand ihre Zahl allein am Menüeintrag
  *Eingescannte PDF lesen … (9)* und als Statustipp in der Fußzeile –
  sichtbar also, solange das Menü offen ist und die Maus darüber steht.

  »Alle Mails sind im Archiv« stimmt buchstäblich und sagt trotzdem zu
  wenig: Ein eingescanntes PDF ist für die Suche ein weißes Blatt. Wer
  die Zahl nie sah, suchte Monate später vergeblich nach einer Rechnung.
  Dieselbe Klasse wie der Betrefffilter am 09.09.

  Von Stephan vorgeschlagen. Er wollte, dass sich das Erkennungsfenster
  von selbst öffnet; geworden ist es eine Frage mit zwei Knöpfen – ein
  Fenster, das sich ungefragt aufschiebt, unterbricht auch den, der
  gerade etwas anderes vorhat.

- **`werkzeuge/schwaerzen.py`** – legt graue, deckende Balken über
  Mailadressen, Mailserver, Telefonnummern, IBAN sowie Steuer- und
  Aktenzeichen in einem Bildschirmfoto. Für Fehlerberichte und
  Anleitungen.

  Balken und kein Weichzeichner: Weichgezeichnete Schrift lässt sich
  zurückrechnen, und bei etwas so Formathaftem wie einer Mailadresse ist
  das keine Theorie.

  Das Werkzeug meldet am Ende **nicht** »sauber«, sondern wonach es
  gesucht hat. Ein Name im Betreff passt auf kein Muster – im Prüfbild
  blieb »Kündigung Müller« stehen. Ein Schwärzwerkzeug, dem man blind
  vertraut, ist gefährlicher als keines.

## [1.6.0] – 2026-09-21

**Die Fassung vor dem ersten Firmeneinsatz.** Stephans Ansage dazu war
knapp: »Wir müssen jetzt noch alle Fehler beseitigen, bevor die ersten
Nutzer das Archiv für Unternehmen nutzen.«

Herausgekommen ist mehr, als die Frage erwarten ließ – und das
Gefährlichere waren nicht die bekannten Fehler, sondern die Zusagen,
die nie jemand an der Wirklichkeit geprüft hatte. Drei davon sind
seitdem geprüft.

### Behoben

- **Zwei gleichzeitige Zugriffe konnten die Hash-Kette zerreißen.** Der
  schwerste Fehler dieser Fassung, und gefunden wurde er bei einem
  Gesundheitscheck an einem echten Geschäftsarchiv.

  `journal.append()` zählte von dem Stand, den *dieser* Zugriff beim
  Öffnen gelesen hatte. Wer das Archiv lange offen hält – das
  Hauptfenster – bekam nicht mit, dass nebenher ein Abruf schrieb. Am
  12.09. schrieb der Zeitplan um 07:57 die Nummern 488 bis 493; eine
  halbe Minute später stufte jemand im offenen Fenster sechs Mails ein,
  und das Fenster zählte ab 488 noch einmal.

  **Die Kette war damit gerissen, ohne dass eine einzige Mail
  fehlte** – für ein Geschäftsarchiv der teuerste Fehler, den es gibt:
  Das Programm, das die Unveränderbarkeit belegen soll, sagt selbst
  aus, sein Protokoll sei kaputt.

  Die Sperrdatei half dabei nicht; sie verhindert zwei *schreibend*
  geöffnete Archive, und das Fenster öffnet lesend. `append()` sieht
  jetzt vor jedem Eintrag nach, ob die offene Datei noch so aussieht
  wie beim letzten Blick – Name und Größe, ein `stat()`. Schreibt nur
  dieser Zugriff, wird nie nachgelesen: Der Preis bleibt bei null, wo
  sonst der Flaschenhals läge.

- **Drei Passwortabfragen brachen ohne Terminal mit einem Traceback
  ab** – beim Anlegen eines verschlüsselten Archivs, beim
  Passwortwechsel und beim Hinterlegen im Tresor. Von zwölf Abfragen
  hatte genau eine die nötige Prüfung, nämlich die beim Öffnen.

  Wer ein Archiv aus einem Skript einrichtet – beim Aufsetzen eines
  Servers, in einem Container –, trifft das zuerst. Und dort sieht ein
  Traceback aus wie ein Fehler im Programm, nicht wie eine fehlende
  Eingabemöglichkeit.

- **Beim Anlegen wurde die Umgebung nicht gelesen.** Ein
  verschlüsseltes Archiv ließ sich damit überhaupt nicht automatisiert
  einrichten. Beim *Öffnen* galt die Reihenfolge Umgebung → Tresor →
  fragen seit jeher.

- **`mailburg pruefen` stürzte bei einem unvollständigen Eintrag ab.**
  Ausgerechnet das Werkzeug, das Beschädigungen finden soll, lieferte
  bei einer bestimmten Beschädigung einen Traceback statt eines
  Befunds.

- **`install.sh` brach ohne Terminal still ab** und sah dabei aus wie
  ein Erfolg. Nachgetragen: Dieser Punkt kam mit der 1.5.2.

- **Microsoft-Konten bekamen einen Rat, der ins Leere führt.** Gefunden
  beim ersten Anmeldeversuch an einem echten Konto – dem Test, der bis
  dahin nie jemand gemacht hatte.

  Der Hinweis nach einer abgelehnten Anmeldung lautete: »Sie brauchen
  ein eigens erzeugtes App-Passwort aus den Sicherheitseinstellungen
  Ihres Kontos.« Für Gmail stimmt das. Outlook und Microsoft 365 lagen
  aber in derselben Liste – und **dort gibt es keine App-Passwörter
  mehr**. Wer dem Rat folgte, suchte in den Sicherheitseinstellungen
  nach etwas, das Microsoft abgeschafft hat, und bekam keinen Hinweis
  auf den einzigen Weg, der bleibt: OAuth2.

  Bemerkenswert daran: Die IMAP-Quelle wusste es längst. Sie nimmt
  Microsoft mit `_ist_microsoft()` ausdrücklich aus und schreibt den
  richtigen Text. Nur die Oberfläche hatte eine eigene, ältere Liste –
  und die kannte den Unterschied nicht. Jetzt fragt auch sie
  `_ist_microsoft()`; zwei Listen über denselben Sachverhalt laufen
  irgendwann auseinander, und diese hier hatten es schon.

  Derselbe Fehler stand an drei weiteren Stellen: im Einrichtungstext
  des Assistenten, in beiden READMEs und in einer Randbemerkung zur
  Übernahme aus Thunderbird. Der Test, der den Rat prüfte, fragte
  ausschließlich Gmail ab – deshalb fiel es nie auf. Er prüft jetzt
  beide.

  Bei Google ist zusätzlich ergänzt, dass es OAuth2 überhaupt gibt: Der
  Rat nannte allein das App-Passwort und verschwieg den zweiten Weg,
  obwohl MailBurg ihn gebaut hat.

### Hinzugefügt

- **`mailburg wiederherstellen` – der Weg zurück ohne Fenster.**
  Sichern konnte die Kommandozeile von Anfang an; zurückholen ging nur
  im Fenster. **Auf einem Server gibt es keines** – und dort wird eine
  Wiederherstellung am ehesten gebraucht, nämlich dann, wenn etwas
  kaputt ist.

  Zwei Wege, und der Unterschied ist wesentlich: in einen leeren Ordner
  entsteht das Archiv neu, mit seiner eigenen Hash-Kette. Mit
  `--hinein` wandern nur die Nachrichten in ein vorhandenes Archiv;
  beide Ketten bleiben heil, und Doppelte erkennt das Archiv selbst.

- **`mailburg kettenvermerk` – eine bekannte Bruchstelle erklären.**
  Die Kette umzuschreiben kommt nicht in Frage; das ist genau das, was
  sie verhindern soll. Der Vermerk hängt sich hinten an, benennt die
  Stelle und hängt selbst in der Kette – mit Zeitpunkt und Urheber.

  Die Prüfung nennt die Stelle danach weiter, aber als *vermerkt* statt
  als Beanstandung. **Ein Befund, der ungeklärt stehen bleibt, wird nach
  der dritten Prüfung überlesen** – und dann meldet auch der nächste,
  echte nichts mehr.

  Eine Ausnahme gibt es: Passt der Inhalt eines Eintrags nicht mehr zu
  seinem Fingerabdruck, lässt sich das *nicht* vermerken. Ein Bruch in
  der Reihenfolge kann ein Betriebsunfall sein; ein veränderter Inhalt
  ist keiner.

- **OAuth2: `--mandant` für Firmen.** Manche Organisationen erlauben
  nur Anmeldungen über ihren eigenen Mandanten; dann scheitert der
  übliche Weg mit einer Meldung, die nach einem Fehler in MailBurg
  aussieht.

  Dabei kam ein alter Widerspruch heraus: Der Kommentar über den
  Microsoft-Anbieter sagte seit jeher `consumers` – also nur private
  Konten –, während der Code `common` nahm. Hätte jemand dem Kommentar
  geglaubt, liefe ausgerechnet der Fall nicht mehr, für den OAuth2 bei
  Microsoft überhaupt nötig ist: das Geschäftskonto in Exchange Online.

### Geprüft – erstmals an der Wirklichkeit

- **Die Zeitstempel laufen gegen echte Dienste.** Seit dem 31.08. stand
  im Code: »Ein echter Dienst wurde noch nie gefragt.« Jetzt gefragt,
  und beide hinterlegten haben geantwortet. Der Stempel ging durch die
  unabhängige Prüfung mit `Verification: OK`.

  Der Befund betraf nicht den Code, sondern den Rat: Der Prüfbefehl
  stand an drei Stellen verkürzt ohne `-token_in`. So bricht er ab, mit
  einer Meldung, die nach einem kaputten Stempel aussieht. Ausgeführt
  hatte ihn nie jemand.

- **Die Verschlüsselung ist durchgespielt.** Nicht nur, ob sie läuft,
  sondern ob wirklich nichts im Klartext liegt: weder Suchwort noch
  Absender noch Betreff sind im Archivordner oder in der gepackten
  Sicherung zu finden. **Der Notschlüssel öffnet das Archiv
  tatsächlich** – der zweite Weg hinein ist damit zum ersten Mal
  gegangen.

- **Die Suche ist an einer halben Million gemessen** – und an drei
  echten Beständen daneben. Die Antwort fiel anders aus als die Frage:
  **Nicht die Bestandsgröße begrenzt, sondern die Trefferzahl.** Eine
  Datumssuche braucht in einem Archiv mit 18.000 Mails genauso lange
  wie in einem mit 68.000: drei Millisekunden.

  Hochgerechnet auf eine halbe Million: rund 7 GB Index, gezielte
  Suchen bei 1 bis 10 ms, eine breite Freitextsuche bei 200 bis 300 ms.
  **Für ein Archiv ist das die richtige Kurve** – wer darin sucht, sucht
  etwas Bestimmtes, und genau das kostet nichts.

## [1.5.2] – 2026-09-22

Zwei Punkte, die seit dem 07.09.2026 auf der Liste standen. Beide sind
von derselben Art: **Etwas geht kaputt, und niemand erfährt davon.**

### Behoben

- **Ein Python-Sprung machte MailBurg unbenutzbar – mit einem
  Traceback als einziger Auskunft.**

  Arch, Manjaro und Verwandte tauschen Python mitunter gegen eine neue
  Hauptfassung aus und entfernen die alte. MailBurgs eigene Umgebung
  sucht ihre Bestandteile dann unter einer Fassung, die es nicht mehr
  gibt. Der Symlink auf `python3` bleibt dabei gültig – MailBurg
  startet also, findet sich selbst nicht und endet in einem
  `ModuleNotFoundError`.

  **Auf einem Archivprogramm liest sich ein Traceback wie
  Datenverlust.** Er ist keiner: Das Archiv liegt außerhalb dieser
  Umgebung, ebenso die Postfächer, der Suchindex und die Passwörter.
  Genau das steht jetzt als Erstes in der Meldung, zusammen mit dem
  einen Befehl, der es wieder einrichtet.

  Der Startbefehl ist dafür kein Symlink mehr, sondern ein kleiner
  Vorposten, der die Lage prüft, **bevor Python überhaupt startet**:
  Das genaue Python steht in `pyvenv.cfg`, und ob es die Datei noch
  gibt, sagt das Dateisystem. Wer aus dem Menü startet, bekommt ein
  Fenster statt einer Zeile, die niemand sieht – dieselbe Lehre wie in
  der 1.4.6.

  Wer über die Paketverwaltung installiert hat – `.deb` oder AppImage –,
  war davon nie betroffen.

  *Beim Bauen ging genau das schief, wogegen es schützt:* Das Ziel war
  ein Symlink auf das Programm, das der Vorposten aufruft, und `cat >`
  schreibt durch einen Symlink hindurch. Der Wrapper rief damit sich
  selbst auf und lief endlos – **eine Endlosschleife sieht aus wie ein
  langsamer Start.** Dagegen steht jetzt ein `rm -f` und ein Test mit
  Zeitgrenze: Ein Test, der hängt, blockiert die CI, statt sie rot zu
  machen.

- **Eine kopierte Vorgabe veraltet still.** Papierkorb, Spamverdacht
  und Entwürfe kommen nicht ins Archiv – welche Namen dazuzählen, steht
  bei jedem Postfach einzeln und wird beim Einrichten aus der Vorgabe
  kopiert. Kommt später ein Name dazu, erreicht er bestehende
  Postfächer nie.

  Am 07.09.2026 aufgefallen: Ein Bestand trug die Liste von Wochen
  zuvor, während drei Namen dazugekommen waren.

  **Ergänzt wird trotzdem nichts von selbst**, und das ist die
  eigentliche Entscheidung dieser Fassung. Wer einen Namen aus seiner
  Liste genommen hat – etwa weil sein Ordner »Werbung« Newsletter
  enthält, die er behalten will –, soll ihn nicht stillschweigend
  zurückbekommen. Danach fehlte Post im Archiv, ohne dass es jemand
  merkt. **In einem Archivprogramm ist das die teuerste Richtung:** Zu
  viel zu archivieren lässt sich nachbessern, was nie geholt wurde,
  fällt erst Jahre später auf.

  MailBurg sagt es deshalb nur. In *Einstellungen → Postfächer
  verwalten …* erscheint dann der Knopf *Ausschlussliste auffrischen …*,
  der die Namen nennt und nachfragt; auf der Kommandozeile zeigt
  `mailburg konten ausschluss`, was fehlt, und `--nachziehen` trägt es
  ein. Eigene Einträge bleiben dabei erhalten und behalten ihre
  Reihenfolge.

  Bereits archivierte Post bleibt, wo sie ist – die Liste wirkt beim
  nächsten Abruf, nicht rückwirkend.

## [1.5.1] – 2026-09-21

Eine Fassung, die nichts Neues kann und trotzdem gebraucht wurde:
**Drei Störungen, die binnen zweier Wochen echte Anwender getroffen
haben, standen im Handbuch nicht.** Beschrieben waren alle drei – aber
nur in `docs/`, und dorthin sieht niemand, der gerade im Programm
feststeckt. Er drückt F1.

### Hinzugefügt

- **Das Kapitel *Tipps* kennt jetzt die Ausfälle aus dem Betrieb.**

  *Der selbsttätige Abruf kann aufhören, ohne dass es auffällt.* Wer
  die `MailBurg.exe` oder das AppImage nach dem Einrichten verschiebt,
  stellt den Abruf ab – der Zeitplan trägt den vollen Pfad. Zu sehen
  ist davon nichts: Der Eintrag steht weiter da, das Fenster meldet
  weiter »alle 30 Minuten«, und es kommt trotzdem keine Post.

  *Wenn plötzlich alle Passwörter weg zu sein scheinen.* Unter Linux
  beantwortet nur **ein** Dienst die Passwortanfragen, und wer zuerst
  startet, gewinnt. Sind zwei installiert, kann nach einem Systemupdate
  der falsche antworten – das sieht aus wie ein leerer Schlüsselbund.
  Mit dem Rat, der am meisten kostet, wenn er fehlt: **die Passwörter
  dann nicht einfach neu einzutragen.** Sie lägen danach im falschen
  Tresor, und beim nächsten Wechsel stünde man wieder da.

  *Proton Mail: nach jeder Neuanmeldung der Bridge.* Sie erzeugt jedes
  Mal ein neues Passwort, zu ändern in zwei Programmen – und mit dem
  Abruf ist zu warten, bis die Bridge ihren Bestand geladen hat. Sonst
  sieht es aus, als wäre Post verschwunden.

  Drei Tests halten die Hinweise fest, damit sie beim nächsten Umbau
  des Kapitels nicht unbemerkt herausfallen.

- **Die Suchordner stehen jetzt dort, wo sie jemand sucht** – am Ende
  von *Suchen, die sich lohnen*. Genau die Beispielzeilen darüber sind
  die, die man behalten will.

### Behoben

- **Die Projektseite nannte Fassung 1.4.8**, während 1.5.0
  veröffentlicht war. Die erste Zahl, die ein Besucher liest, und kein
  Test hat sie gemeldet – weil es keinen gab.

  Eine Fassungsnummer in der Doku veraltet lautlos: Sie sieht auch dann
  richtig aus, wenn sie falsch ist. Der neue Wächter **hält keinen
  Wortlaut fest, sondern erzwingt einen** – er wird rot, *bis* die Doku
  nachgezogen ist. Das ist der Unterschied zu dem Test, der am
  2026-09-07 den Satz »Microsoft-Konten gehen derzeit nicht«
  konservierte.

- **Die Übersichtsgrafik nannte weder Suchordner noch Evolution.**
  Letzteres, obwohl MailBurg dessen lokale Ordner seit der 1.2.0 liest.
  Die Bildbeschreibung ist mitgezogen – für einen Screenreader ist sie
  das Bild.

- **`install.sh` brach ohne Terminal still ab.** Nachgetragen: Dieser
  Punkt steht in der 1.5.0 und ist dort ausführlich beschrieben; er
  betrifft nur die Einrichtung aus dem Quelltext.

- **Das Bilderwerkzeug schrieb in die echten Einstellungen.** Bisher
  folgenlos – seit der 1.5.0 nicht mehr: Das Skript sucht mehrmals, und
  die Suche merkt sich das. Der nächste Bilderlauf hätte »rechnung« in
  die Liste *Zuletzt gesucht* des Entwicklers geschrieben und zwei
  Suchordner in seinen Baum. Dieselbe Vorkehrung wie in
  `werkzeuge/lesbarkeit.py` seit dem 2026-09-06, und derselbe Satz
  gilt: **Ein Werkzeug, das Bilder macht, darf am Rechner nichts
  ändern.**

  Anwender sind davon nicht betroffen; das Skript läuft nur im
  Quelltextbaum.

## [1.5.0] – 2026-09-21

Eine Fassung aus **einer einzigen Rückmeldung** – und wie die drei
davor hat sie mehr gefunden als alles Geplante. Ein Anwender nutzt
Evolution aus Flatpak, vermisste beim Umstieg eine Ordnungsebene, die
er vorher hatte – und hatte sich den Ersatz dafür schon selbst gebaut,
bevor er fragte.

### Hinzugefügt

- **Suchordner: eine Suche mit Namen.** Was Sie immer wieder suchen,
  bekommt einen Namen und steht danach links im Baum unter den
  Postfächern. *Suchen → Diese Suche als Suchordner sichern …*, ändern
  und entfernen über die rechte Maustaste. Auf der Kommandozeile
  dasselbe: `mailburg suchordner`.

  **Der Anlass, im Wortlaut des Rückmelders:** »In Thunderbird und
  Evolution hatte ich bis jetzt *Lokale Ordner* zum Archivieren von
  Mails genutzt und so die Postfächer meiner Mail-Provider aufgeräumt.
  Beim Import lokaler Ordner nach MailBurg ordne ich die wieder den
  Postfächern zu, weil ja MailBurg dann die Archivierung erledigt.
  Daher bräuchte ich einen Ersatz für die lokalen Ordner in Form von
  Suchordnern.«

  Das ist kein Geschmacksurteil, sondern ein Befund: Wer seine Post
  MailBurg überlässt, gibt eine Ordnung auf, die er sich über Jahre
  aufgebaut hat. Ohne Ersatz ist der Umstieg ein Verlust.

  **Ein Suchordner enthält keine Post.** Er verschiebt nichts und
  kopiert nichts – er zeigt, was gerade auf ihn passt. Daraus folgt der
  eigentliche Unterschied zum lokalen Ordner: Er ist immer aktuell. Was
  morgen ankommt und dazugehört, steht darin, ohne dass jemand
  einsortiert. Und dieselbe Nachricht kann in drei Suchordnern
  auftauchen, ohne dreimal zu existieren.

  Umgekehrt lässt sich eine Nachricht nicht *hineinlegen*. Nicht die
  Post wird bewegt, sondern die Frage gestellt. Einen Suchordner zu
  entfernen ändert deshalb an Ihrer Post nichts – das steht auch in der
  Rückfrage, bevor er verschwindet.

  **Gebaut hat sich das fast von selbst**, und das ist die interessante
  Hälfte: Jeder Eintrag im Postfachbaum trug längst einen Suchausdruck
  (`konto:… ordner:…`), und ein Klick setzte ihn ins Suchfeld. Ein
  Suchordner setzt sich daneben, mit einem frei gewählten Ausdruck
  statt einem gebauten. Die Suchmaske sagt seit jeher von sich, sie
  könne nichts, was die Suchsprache nicht kann – genau das zahlt sich
  hier aus.

  **Der Ausdruck wird beim Anlegen geprüft**, und der Dialog zeigt
  vorher, wie viele Nachrichten gerade darauf passen. Ein Suchordner,
  der erst beim Anklicken »Der Suchausdruck stimmt nicht« meldet, wäre
  schlimmer als keiner: Angelegt hat man ihn vor Wochen, und woran es
  lag, weiß dann niemand mehr. Null Treffer verhindern nichts – aber sie
  stehen da, denn häufiger als der Lieferant ohne Rechnung ist der
  Buchstabendreher.

  **Suchordner liegen neben dem Archiv, nicht darin.** Sie sind keine
  Post und gehören nicht in die Hash-Kette, deren Zweck es ist,
  unverändert zu bleiben. Der Preis steht in der Anleitung: Ein Archiv
  an einem zweiten Rechner bringt seine Suchordner nicht mit.

- **»Zuletzt gesucht« im Menü Suchen** – die letzten zehn Suchen, die
  etwas gefunden haben.

  **Das Problem daran ist nicht die Wiederholung, sondern das Tippen.**
  MailBurg sucht schon während der Eingabe; wer `rechnung telekom`
  eintippt, löst dabei fünfzehn Suchen aus. Eine Liste, die jede davon
  aufnimmt, ist nach einem Wort voll. Von einer Tippfolge bleibt deshalb
  nur ihr längster Stand.

  **Die Liste ist eine Spur, und das steht dabei.** Wonach jemand
  gesucht hat, liegt im Klartext neben dem Archiv – auch dann, wenn das
  Archiv verschlüsselt ist, denn sie gehört zur Oberfläche und nicht zum
  Bestand. In einem Suchausdruck kann ein Name stehen, eine Adresse,
  eine Diagnose. Deshalb steht am Ende derselben Liste *Liste leeren*,
  und ein Test prüft nach, dass danach auch wirklich nichts mehr in der
  Datei steht. Ein Leeren, das nur die Anzeige räumt, wäre eine falsche
  Zusage.

### Behoben

- **Der Einlesedialog fand Evolution nicht, wenn es aus Flatpak kam.**
  Gemeldet mitsamt dem Pfad:
  `~/.var/app/org.gnome.Evolution/data/evolution/mail/local`.

  Der Grund war kein vergessener Pfad, sondern **eine zweite Liste**.
  Der Dialog führte seine eigene, und sie war eine andere als die, nach
  der MailBurg sonst sucht. Thunderbird stand darin mit seinem
  Flatpak-Ordner, Evolution nur mit dem klassischen.

  Die Gegenprobe zeigte, dass **drei** Pfade fehlten, nicht einer:
  Evolutions Flatpak-Ordner, Thunderbirds Snap-Ordner und
  `~/.mozilla-thunderbird`. Alle drei kannte der Kern seit jeher.

  **Zwei Listen über dieselbe Sache laufen auseinander**, und zwar immer
  zu Lasten der zweiten – wer einen Pfad ergänzt, tut das dort, wo er
  gerade arbeitet. Die Oberfläche fragt jetzt den Kern, und ein Test
  hält beide zusammen: Was der Kern kennt, muss der Dialog anbieten.

  Zwei Kleinigkeiten fielen dabei mit an: Vorgeschlagen wird jetzt der
  erste Ort, **mit dem MailBurg etwas anfangen kann** – wer von einer
  klassischen Installation auf Flatpak wechselt, lässt ein leeres
  Verzeichnis zurück, und genau das stand sonst im Feld. Und wer
  dieselbe Anwendung auf beiden Wegen installiert hat, sieht den vollen
  Pfad hinter dem Namen; »Auch gefunden: Evolution« beantwortet nichts,
  wenn es zwei davon gibt.

- **`install.sh` brach ohne Terminal still ab.** Gefunden beim
  Aktualisieren von Stephans eigenem Rechner auf diese Fassung.

  Läuft das Skript ohne angeschlossene Tastatur – aus einem anderen
  Skript heraus, über SSH mit Umleitung, in einem Container –, bekommt
  die Frage nach den Systempaketen sofort ein Dateiende. `read` liefert
  dann 1, und unter `set -euo pipefail` endet das Skript auf der Stelle.

  **Es sah dabei aus wie ein Erfolg.** Die Ausgabe hörte mitten im
  Absatz auf, es gab keine Fehlermeldung, und MailBurg war hinterher
  nicht aktualisiert. Einen Rückgabewert 1 gab es zwar – nur lief das
  Skript durch ein `| tail`, und eine Pipe liefert den Wert ihres
  *letzten* Glieds. Aufgefallen ist es allein daran, dass hinterher die
  Fassungsnummer nachgesehen wurde.

  Ohne Terminal werden die Systempakete jetzt übersprungen – **aber
  laut**, mit dem Befehl zum Nachrüsten. Sie stillschweigend zu
  übergehen wäre derselbe Fehler noch einmal; sie automatisch zu
  installieren keine Abhilfe, denn `sudo` fragte dann seinerseits nach
  einem Passwort und hinge genauso.

  Dieselbe Klasse wie die 1.4.4 und die 1.4.6: **Ein Abbruch, der
  aussieht wie ein Ende, ist teurer als ein Absturz.**

## [1.4.8] – 2026-09-16

Aus einem Nachmittag Fehlersuche an Stephans Rechner: ein fehlender
Befehl, zwei halbe Wahrheiten in der Anleitung – und eine Ursache, die
wir vor neun Tagen schon einmal *behoben* hatten.

### Hinzugefügt

- **`mailburg konten passwort NAME`** – das Passwort eines vorhandenen
  Postfachs neu setzen, ohne es zu entfernen und neu anzulegen. Das
  Postfach bleibt sonst unangetastet, **insbesondere sein Abrufzustand**;
  beim Neuanlegen ginge der verloren, und der nächste Lauf ginge das
  ganze Postfach noch einmal durch.

  Gebraucht wird das regelmäßig: **Die Proton Mail Bridge erzeugt bei
  jeder Neuanmeldung ein neues Passwort.** Im Fenster gab es den Weg
  längst (*Postfächer verwalten → Passwort ändern …*), auf der
  Kommandozeile nicht.

  Das neue Passwort wird gleich ausprobiert, nicht nur abgelegt – sonst
  fiele ein Tippfehler erst beim nächtlichen Abruf auf, und dorthin
  sieht niemand.

### Geändert

- **Proton steht jetzt in der Anleitung.** Bisher verwies
  [erste-schritte.md](docs/erste-schritte.md) auf einen Abschnitt, den es
  nicht gab. Dort steht nun, dass es ohne die Bridge gar nicht geht, wie
  das Konto eingetragen wird (`--proton` setzt Server, Port und
  Verschlüsselung selbst) – und was nach einer Neuanmeldung der Bridge zu
  tun ist: neues Passwort im Mailprogramm *und* in MailBurg, und mit dem
  Abruf warten, bis die Bridge ihren Bestand geladen hat.

- **Die Schlüsselbund-Meldung nennt jetzt den Weg**, nicht nur die
  Diagnose: welcher Dienst für `org.freedesktop.secrets` eingetragen ist
  und wo das zu ändern steht. Und die Anleitung nennt **beide** Ursachen
  – die systemd-Einheit *und* die D-Bus-Aktivierung. Bisher stand dort
  nur die erste; die zweite kostete am 16.09.2026 drei Stunden Suche an
  einer Stelle, die nachweislich in Ordnung war.

## [1.4.7] – 2026-09-16

Für alle, die kein Debian betreiben: **ein AppImage.** Und ein Befund,
der beim Bauen herauskam und weit darüber hinausreicht.

### Hinzugefügt

- **Ein AppImage, an jeder Veröffentlichung.** Eine Datei, ausführbar
  machen, starten – kein Python, keine Paketverwaltung.

  ```bash
  chmod +x MailBurg-x86_64.AppImage
  ./MailBurg-x86_64.AppImage
  ```

  Damit gibt es für Ubuntu 24.04, Linux Mint 22, Fedora, Arch und
  openSUSE einen Weg, der so kurz ist wie der unter Windows.

  Der Anlass steht in der 1.4.6 darunter: Auf einer Linux-Mint-Maschine
  startete MailBurg und tat nichts, weil die Oberfläche in den
  Paketquellen fehlt. Übrig blieb bis heute ein `git clone` und eine
  Viertelstunde Übersetzen – für jemanden, der ein Programm nur
  ausprobieren wollte.

  **Der Dateiname trägt keine Fassungsnummer**, aus demselben Grund wie
  bei der `MailBurg.exe`: Der Pfad der Datei steht im Zeitplan für den
  regelmäßigen Abruf. Legen Sie das AppImage deshalb an einen festen
  Platz, bevor Sie den Abruf einrichten, und ersetzen Sie später einfach
  die Datei.

  **Was es kostet:** Das AppImage bringt Qt mit, rund 200 MB, und
  bekommt dessen Sicherheitsupdates nicht über die Distribution, sondern
  erst mit der nächsten Fassung von MailBurg. Wer Debian 13 oder GuideOS
  betreibt, ist mit dem `.deb` weiterhin besser bedient – das steht auch
  so in der Anleitung.

  **Und wo es nicht läuft:** auf Ubuntu 22.04, Linux Mint 21 und
  Debian 12. Diesen Systemen fehlen die Bibliotheken, an denen es hängt –
  und ein SQLite, das MailBurgs Suchindex anlegen kann. Siehe unten.

- **MailBurg sagt jetzt, wenn das SQLite des Systems zu alt ist**, statt
  mit einem Traceback abzubrechen.

  Gefunden beim ersten AppImage-Bau: In einem Debian-12-Container brach
  das Anlegen eines Archivs ab mit »error in tokenizer constructor« und
  sieben Zeilen Aufrufliste darüber. Wer das liest, weiß nicht, was
  seinem System fehlt.

  **Das betrifft nicht nur das AppImage.** Wer MailBurg auf einer
  älteren Distribution aus dem Quelltext einrichtet, wäre bisher beim
  ersten Archiv genauso abgestürzt. Die Anforderung stand nirgends und
  wurde nirgends geprüft.

  Nachgemessen statt geraten:

  | System | SQLite | Suchindex möglich |
  |---|---|---|
  | Ubuntu 22.04, Mint 21 | 3.37 | nein |
  | Debian 12 | 3.40 | nein |
  | Ubuntu 24.04, Mint 22 | 3.45 | ja |
  | Debian 13, GuideOS | 3.46 | ja |
  | Fedora, Arch | 3.51 / 3.53 | ja |

  Geprüft wird dabei die **Fähigkeit, nicht die Versionsnummer**: MailBurg
  legt eine Probetabelle im Arbeitsspeicher an und sieht nach, ob es
  geht. Distributionen portieren Änderungen zurück – eine Prüfung auf die
  Nummer wäre im Zweifel falsch, und zwar in beide Richtungen.

## [1.4.6] – 2026-09-14

### Behoben

- **MailBurg startete und tat nichts** – auf jeder Distribution, die
  PySide6 nicht als Paket führt. Ubuntu und Linux Mint tun das nicht.

  Die Installation lief durch, die Verknüpfung war da, der Menüeintrag
  auch. Beim Klick passierte nichts. MailBurg hatte die richtige
  Auskunft parat – welches Paket fehlt und wie es nachzurüsten ist –,
  schrieb sie aber nur auf die Fehlerausgabe. Ein Menüeintrag startet
  ohne Terminal; die Zeile fiel also ins Nichts.

  **Jetzt kommt ein Fenster.** MailBurg nimmt dafür, was auf dem System
  da ist (`zenity`, `kdialog`, `xmessage` oder `notify-send`) und
  verlangt keines davon. Wer aus einem Terminal startet, sieht wie bisher
  nur die Zeile – dort hat er sie ja gelesen.

  Gemeldet von einem Anwender auf Linux Mint, der sich dafür
  entschuldigt hat: »Meist liegt es ja an dem Honk vor dem Monitor.« Es
  lag am Programm. **Ein Programm, das startet und nichts tut, hat keinen
  Fehler des Anwenders aufgedeckt, sondern einen eigenen.**

- **Das `.deb` sagt es jetzt schon beim Installieren.** Fehlt die
  Oberfläche, steht der Hinweis am Ende von `apt install` – bevor jemand
  zum ersten Mal vergeblich klickt. Die Installation bricht deswegen
  nicht ab: Die Kommandozeile läuft auch ohne Qt, und auf einem Server
  ist genau das gewollt.

- **Der Hinweis nennt Linux Mint beim Namen**, nicht nur Ubuntu. Wer
  nicht gemeint ist, fühlt sich nicht angesprochen.

### Geändert

- **Die Betreffspalte bleibt lesbar, notfalls rollt die Liste.** Bei
  großer Schrift in einem schmalen Fenster stand über der Spalte
  »Betre…«, weil sie sich als gedehnte Spalte mit dem begnügte, was übrig
  blieb. Jetzt behält sie mindestens die Breite ihrer Überschrift; reicht
  der Platz dann nicht, bekommt die Trefferliste einen waagerechten
  Rollbalken.

  In einem **Dialog** wird nach wie vor nicht gerollt – dort muss alles
  hineinpassen. In einer **Tabelle** mit fünf Spalten ist Rollen der
  übliche Weg, und lesbare Überschriften sind mehr wert als ein Fenster
  ohne Rollbalken.

## [1.4.5] – 2026-09-12

Aus einer Frage entstanden, die keine Fehlermeldung sein sollte: **»War
hier nicht eine Grafik vorher drin?«** Es war nie eine drin. Der Text
stand nur mitten in einer großen leeren Fläche – und das sieht aus, als
wäre etwas nicht geladen worden.

### Behoben

- **Zwei Fenster gingen viel höher auf, als ihr Inhalt braucht.** Das
  Fenster *Über MailBurg* war 718 px hoch für 225 px Text; bei
  eingestellter großer Schrift wären es 2228 px gewesen – höher als
  jeder Bildschirm. Die *Hilfe* hatte dasselbe in kleinerem Maßstab.

  Dahinter stand eine einzige Null. Ein umbrechender Absatz meldete dem
  Layout, er brauche keine Breite. Das Layout hielt sich daraufhin für so
  breit wie die Knopfleiste darunter – 102 px – und fragte den Absatz
  nach seiner Höhe *für 102 px*. Die Antwort war das Dreifache des
  Richtigen, und genau diese Zahl nimmt Qt beim ersten Anzeigen als
  Fenstergröße.

  **Ein halbleeres Fenster liest sich wie ein kaputtes.** Es fehlt nichts,
  es geht nichts verloren – man sucht nur den Fehler an einer Stelle, an
  der keiner ist.

### Geändert

- **Die Lesbarkeitsprüfung misst jetzt auch die Gegenrichtung.** Bisher
  prüfte sie, ob ein Fenster zu *klein* für seinen Inhalt ist – dabei
  geht Text verloren, und das fällt auf. Zu groß fiel niemandem auf, weil
  nichts fehlt: Es sieht bloß falsch aus, und »sieht falsch aus« meldet
  kein Messwerkzeug von selbst. Gefunden hat sie damit sofort beide
  Fenster oben.

## [1.4.4] – 2026-09-12

Eine Fassung für einen Ausfall, den man nicht sieht: **Der selbsttätige
Abruf kann aufhören zu laufen, ohne dass irgendwo etwas darauf
hinweist.** Dazu genügt es, die `MailBurg.exe` an einen anderen Platz zu
legen.

### Hinzugefügt

- **MailBurg merkt, wenn der selbsttätige Abruf ins Leere zeigt**, und
  bietet an, ihn geradezuziehen. Der Abstand bleibt dabei, wie er war.

  In den Zeitplan schreibt MailBurg beim Einrichten den **vollen Pfad**
  des Programms. Wer die `MailBurg.exe` danach aus dem Download-Ordner an
  ihren richtigen Platz legt – also das Vernünftige tut –, hat damit den
  Abruf abgestellt. Unter Linux trifft es den Pfad in die virtuelle
  Umgebung, sobald die Distribution Python anhebt.

  **Zu sehen war davon nichts.** Der Zeitplan stand weiter in der
  Aufgabenplanung, das Fenster meldete weiter »alle 30 Minuten«, und es
  kam trotzdem keine Post. Aufgefallen wäre es erst beim Suchen einer
  Mail, die nie angekommen ist – und dann wüsste niemand, seit wann.

  Gefragt wird beim Öffnen des Archivs. Wer »Später« wählt, sieht den
  Hinweis in der Statuszeile; weggeklickt ist nicht erledigt, denn der
  Abruf läuft ja weiterhin nicht.

- **Die Anleitungen sagen es jetzt vorher.** In der Windows-Anleitung
  steht der Hinweis **vor** dem Einrichten: erst die `.exe` an ihren
  endgültigen Platz, dann den Abruf anschalten. Die Zeitsteuerung nennt
  denselben Fall für Linux – und dass das `.deb`-Paket ihn nicht hat,
  weil es nach `/usr/bin/mailburg` installiert.

## [1.4.3] – 2026-09-12

Eine Fassung, die von außen fast gleich aussieht und innen eine Lücke
schließt: **Von einunddreißig Fenstern wurden zehn auf Lesbarkeit
geprüft.** Die anderen einundzwanzig sah niemand nach – und das Werkzeug
meldete trotzdem »nichts abgeschnitten«.

### Behoben

- **Zwei Spaltenüberschriften waren bei großer Schrift abgeschnitten.**
  Über dem Postfachbaum stand ab etwa 20 pt »Postfäch…« statt
  »Postfächer«, in der Trefferliste »Absend…« statt »Absender«. Damit
  weiß niemand mehr, wonach dort sortiert wird.

  Dahinter standen zwei geratene Pixelzahlen – bei der Vorgabeschrift
  passend, darüber nicht. Beide Breiten kommen jetzt aus der Schrift,
  und die des Baums wird auch dann neu gerechnet, wenn der Anwender die
  Schrift im laufenden Fenster vergrößert. Das war vorher selbst dann
  nicht der Fall, wenn die Zahl richtig geraten war.

  Es trifft ausgerechnet die, die große Schrift brauchen, um überhaupt
  lesen zu können.

### Geändert

- **Die Lesbarkeitsprüfung sieht sich jetzt jedes Fenster an** – alle
  einunddreißig statt zehn, in fünf Schriftgrößen von 9 bis 24 pt. Dazu
  gehören das Hauptfenster, das Lesefenster, die Hilfe, die
  Postfachverwaltung, die Fristen, die Auskunft nach DSGVO und alles
  Übrige.

  Die Liste der zu prüfenden Fenster steht jetzt als Tabelle im Werkzeug,
  und **ein Test zählt die Fenster der Oberfläche selbst nach**: Wer ein
  neues Fenster baut und es nicht einträgt, bekommt einen roten Test.
  Ausnahmen sind erlaubt, aber nur mit einem Grund, der danebensteht.

  Vorher war die Liste von Hand gepflegt. Das hält nicht: Wer ein Fenster
  baut, denkt an das Fenster, nicht an die Liste.

- **Zwei Messungen kamen dazu**, die jedem Fenster zugutekommen:
  einzeilige Beschriftungen ohne Umbruch – darunter die Statuszeile, die
  bis dahin durch jedes Raster fiel, weil umbrechende Texte auf die Höhe
  geprüft werden und Eingabefelder auf die Breite – und
  Spaltenüberschriften.

- **In der Anleitung steht der `.deb`-Befehl jetzt mit Stern**
  (`mailburg_*_all.deb`) statt mit einer Versionsnummer. So stimmt er
  auch nach der nächsten Veröffentlichung noch.

## [1.4.2] – 2026-09-09

Die Fassung für den Start in den Alltag: ein Debian-Paket, damit
Installieren ein Befehl ist – und drei Korrekturen an Stellen, an denen
MailBurg etwas behauptete oder riet, das nicht stimmte.

> Die 1.4.1 trägt zwar einen Tag, wurde aber nie veröffentlicht: Bevor
> es so weit war, kam der Schalter im Fenster dazu, und der gehört in
> die Fassung, die die Anwender bekommen.

### Hinzugefügt

- **Der Betrefffilter lässt sich im Fenster schalten**, für alle
  Postfächer auf einmal: *Einstellungen → Was von selbst laufen soll …*.
  Dort steht er, weil er bei jedem Abruf wirkt – auch bei dem, der von
  selbst läuft. Bisher ging es nur je Postfach auf der Kommandozeile;
  bei fünfzehn Konten war das eine Schleife in der Shell.

  **Teilweise eingeschaltet ist ein eigener Zustand.** Wer den Filter
  auf zwölf von fünfzehn Postfächern hat, sieht einen Strich statt eines
  Hakens – und wer ihn so stehen lässt, ändert nichts daran. Ein leeres
  Kästchen hätte behauptet, er sei überall aus.

  Daneben führt ein Verweis ins Handbuch. Die Entscheidung braucht mehr
  Text, als in ein Fenster passt: Ein Spamfilter irrt, und was nie
  archiviert wurde, fällt erst Jahre später auf.

### Behoben

- **Der Hinweis auf fehlendes Qt nannte den falschen Weg.** Wer MailBurg
  aus dem Debian-Paket betreibt, las `pip install` – und tut damit
  entweder nichts oder bringt seine Systempakete durcheinander. Jetzt
  steht dort `apt install python3-pyside6.qtwidgets`, samt dem Hinweis,
  dass Ubuntu PySide6 gar nicht führt.

  Derselbe Fehler wie am 03.09., als der Suchpfad-Hinweis auf
  `~/.bashrc` zeigte, während der Anwender fish benutzte: **Ein Hinweis
  auf den falschen Weg ist schlimmer als keiner.**

### Weiter hinzugefügt

- **Ein Debian-Paket hängt jetzt an jedem Release**, neben der
  `MailBurg.exe`:

  ```
  sudo apt install ./mailburg_1.4.1_all.deb
  ```

  **Ein natives Paket, keine gepackte Datei.** Unter Windows liefert
  MailBurg eine einzelne `.exe` mit allem darin – dort gibt es keine
  Paketverwaltung, die Qt beistellen könnte. Unter Debian gibt es sie,
  und ein Paket mit eigenem Qt bekäme dessen Sicherheitsupdates nie.
  Deshalb kommen Oberfläche, Schlüsselbund und PDF-Werkzeuge aus der
  Distribution.

  Der Kern hängt weiterhin an nichts außer Python: Wer nur die
  Kommandozeile braucht – etwa auf einem Server –, kann die Empfehlungen
  abwählen.

  **Der Bau ist nicht der Beweis, die Probe ist es.** Der Workflow
  installiert das gebaute Paket auf einem Debian-System, legt ein Archiv
  an, liest Mails ein, sucht darin und prüft die Hash-Kette. Ein Paket,
  das sich bauen, aber nicht benutzen lässt, wäre schlimmer als keines.

  Zwei Bauläufe aus demselben Stand ergeben dieselbe Datei, Byte für
  Byte – wer sie herunterlädt, kann sie selbst nachbauen und die
  Prüfsummen vergleichen.

### Behoben

- **Das Fenster behauptete »Alle Mails sind im Archiv«, auch wenn der
  Betrefffilter Post ferngehalten hatte.** Auf der Kommandozeile stand
  die Zahl, im Fenster verschwand sie – in einem Archivprogramm ist die
  falsche Entwarnung der teuerste Fehler, und hier war sie sogar
  wörtlich unwahr. Der Satz heißt jetzt »Alles Abgerufene ist im
  Archiv« und nennt die übergangenen Nachrichten, samt dem Hinweis,
  dass echte Post darunter sein kann.

### Geändert

- **Die Anleitung rät, vor dem Einschalten des Betrefffilters
  nachzusehen.** In dem Archiv, an dem er entstand, sah die Probe so
  aus: sieben Rechnungen, Lastschriftankündigungen,
  Auftragsbestätigungen – und kein einziger echter Spam. Bei diesem
  Anbieter war die Marke im Betreff wertlos; verlässlich war allein der
  Ordner, in den er einsortierte.

  ```
  mailburg suchen ~/Archiv 'betreff:"[SPAM]"'
  ```

  zeigt es vorher. Stehen dort Rechnungen, gehört der Filter aus.

## [1.4.0] – 2026-09-09

Die Fassung, die aus einem einzigen Arbeitstag am echten Bestand
entstanden ist: 68.000 Mails eingelesen, und jede Frage, die dabei
aufkam, hat etwas ans Licht gebracht.

### Hinzugefügt

- **Post mit Spam-Marke im Betreff lässt sich fernhalten.** Manche
  Server sortieren Spamverdacht nicht in einen Ordner, sondern setzen
  dem Betreff eine Marke voran – solche Post landet im Posteingang, und
  kein Ordnerausschluss hält sie auf. `mailburg konten spamfilter NAME
  --ein` schaltet es je Postfach ein.

  **Nur wenn der Betreff mit der Marke beginnt**, und das ist die
  Entscheidung, auf die es ankommt. Sie stammt aus einem echten
  Bestand: Von 312 Nachrichten mit `[SPAM]` im Betreff trugen 8 die
  Marke mittendrin – und diese 8 waren Kundenkorrespondenz
  (»AW: [SPAM] Ihr Auftrag Nr. 22761 – Fragen zu Ihrer Bestellung«).
  Jemand hatte auf eine markierte Mail geantwortet, und die Marke
  wanderte in den Betreff der Antwort. Wer solche Post fernhält,
  verliert eine Bestellung.

  **Von Haus aus aus.** Ein Spamfilter irrt, und was nie archiviert
  wurde, fällt erst Jahre später auf – wenn überhaupt. Diese
  Entscheidung trifft der Anwender für sein Archiv, nicht das Programm
  für ihn. Was übergangen wurde, zählt die Bilanz jedes Laufs
  gesondert; stillschweigend verschwindet nichts.

### Behoben

- **Ein gesperrter Schlüsselbund galt als leerer.** In
  `accounts.passwort_holen` fing ein `except Exception` jeden Fehler ab
  und gab `None` zurück – der Kommentar daneben benannte den Fall sogar
  (»ein gesperrter Schlüsselbund wirft«) und lebte damit. Nach einem
  Systemupdate meldete MailBurg daraufhin für **alle sieben** Postfächer
  »liegt kein Passwort im Schlüsselbund«.

  Der Unterschied entscheidet, was der Anwender tut: Bei »nichts
  hinterlegt« tippt er sieben Passwörter neu ein, bei »Schlüsselbund
  gesperrt« entsperrt er einmal. `passwort_holen(…, streng=True)` wirft
  jetzt `SchluesselbundZu`; Fenster und Kommandozeile fragen so und
  melden den Unterschied – die Kommandozeile fragt insbesondere nicht
  mehr nach einem Passwort, das längst hinterlegt ist.

### Hinzugefügt

- **MailBurg merkt sich, wo es das Passwort abgelegt hat**, und nennt
  den Wechsel beim Namen: »Abgelegt wurde Ihr Passwort seinerzeit hier:
  KDE-Brieftasche. Heute beantwortet ein anderer Schlüsselbund die
  Anfragen: GNOME-Schlüsselbund.«

  **Das ist der Befund statt der Vermutung.** Dass zwei Schlüsselbünde
  laufen, heißt noch nicht, dass der falsche antwortet – steht dagegen
  fest, wer das Passwort entgegengenommen hat, ist die Sache klar. Der
  Vermerk liegt in `schluesselbund.json` neben der Kontenliste; er
  entsteht beim Speichern eines Passworts und enthält nur den Namen des
  Dienstes.

- **MailBurg erkennt zwei Schlüsselbünde nebeneinander.** Unter Linux
  beantwortet nur *ein* Dienst die Passwortanfragen (`org.freedesktop.secrets`);
  wer zuerst da ist, gewinnt. Läuft daneben ein zweiter, liegen die
  Passwörter womöglich dort – und der antwortende ist schlicht leer.

  Genau das ist am 07.09.2026 auf einem Arbeitsrechner passiert: Nach
  einem Systemupdate hielt `gnome-keyring` den Namen, während `ksecretd`
  und `kwalletd6` danebenliefen. Von außen sah es aus wie ein leerer
  Schlüsselbund. Wer darauf hereinfällt, trägt seine Passwörter neu ein
  – in den falschen Tresor.

  Fehlt ein Passwort und laufen zwei Schlüsselbünde, sagt MailBurg das
  jetzt dazu, samt dem Satz, auf den es ankommt: **Neu eintragen hilft
  nicht.**

## [1.3.3] – 2026-09-07

Aus einer einzigen Frage, gestellt nach 68.000 eingelesenen Mails:
»Werden Mails aus dem Spam-Ordner oder mit [SPAM] im Betreff
rausgefiltert?«

### Geändert

- **Beim Einlesen von der Platte bleiben Papierkorb, Spamverdacht und
  Entwürfe jetzt draußen** – wie beim Abruf aus einem Postfach. Die
  Ausschlussliste hing bisher am Konto und galt deshalb nur für IMAP und
  JMAP; von der Platte kam alles herein. Ein Export aus einem anderen
  Archivprogramm bringt aber die Ordnerstruktur mit, aus der er stammt,
  samt Papierkorb.

  **Was übergangen wurde, steht danach da** – im Dialog schon vor dem
  Start, auf der Kommandozeile am Ende des Laufs. Eine stille Auslassung
  wäre schlimmer als keine: Wer später eine Mail sucht, die nie
  angekommen ist, hält sein Archiv für unvollständig, ohne je zu
  erfahren, dass es eine Entscheidung war.

  Abschaltbar mit `--alles` beziehungsweise dem Häkchen im Dialog. Für
  ein Geschäftsarchiv kann das richtig sein: Wer belegen muss, was ihn
  erreicht hat, will auch den Spamordner. Und wer mit *MBOX-Datei …*
  ausdrücklich eine einzelne Datei auswählt, bekommt sie ungefiltert –
  eine ausdrückliche Wahl schlägt den Ausschluss.

- **Der Ordnervergleich sieht über Bindestriche und Leerzeichen hinweg.**
  Outlook schreibt »Junk-E-Mail«, Exchange »Junk E-Mail« – in der Liste
  stand nur die zweite Schreibweise, und genau daran ging der Abruf
  vorbei. Dazu neu: »Gelöschte Objekte« und »Unerwünschte E-Mail«. Ein
  Ordner, der nur so *ähnlich* heißt, bleibt drin: »Werbung 2024« ist
  ein eigener Name.

## [1.3.2] – 2026-09-07

Eine Fassung über die Oberfläche – aus zwei Bildschirmfotos und einer
Regel, die daraus folgt: **Vor jeder Veröffentlichung gehören alle
Fenster geprüft.** Sie steht ab sofort in der CI und nicht auf einer
Merkliste.

### Behoben

- **Ein Anhang öffnete sich zweimal.** `rueckgabe.anhang_oeffnen` legt
  die Datei nicht nur ab, es übergibt sie auch dem System – und die
  Oberfläche rief danach trotzdem noch `QDesktopServices.openUrl`.
  Entstanden beim Umzug am 03.09.: Das Öffnen wanderte in den Kern,
  **der alte Aufruf blieb stehen**. Kein Test lief je durch diese
  Methode; geprüft wurde die Kernfunktion direkt, und dort war alles in
  Ordnung.

- **Eingabefelder zeigten ihren Inhalt nicht.** In einer Zeile mit
  einem Knopf daneben schrumpft ein Textfeld bis zur Unkenntlichkeit:
  Das Pfadfeld beim Einlesen war 108 px breit und zeigte »erbird« statt
  `/home/…/.thunderbird`, im Rückspieldialog stand »Noch ke…«. Betroffen
  waren vier Fenster. Sie bekommen ihre Breite jetzt aus der
  eingestellten Schrift, gedeckelt bei 45 Zeichen – **und das Fenster
  wächst mit, statt dem Nachbarn den Platz zu nehmen.**

- **Fenster mit Rollbereich blieben zu schmal.** Ein Rollbereich meldet
  nach außen nur, dass er rollen kann; die Breite seines Inhalts
  verschluckt er. Für die Höhe ist das richtig – **waagerecht gerollt
  wird nie.**

### Geändert

- **»Microsoft-Konten gehen derzeit nicht« stimmte seit der 1.0 nicht
  mehr.** Sie gehen über OAuth2 – drei Absätze weiter unten stand das
  auch, als »vorbereitet«. Wer die Überschrift liest, hört dort auf.
  `docs/postfaecher-einrichten.md` sagt jetzt, was gilt: kein Passwort
  und kein App-Kennwort, dafür OAuth2 mit eigener Anwendungskennung –
  und der geprüfte Umweg über Thunderbird, solange sich damit an einem
  echten Microsoft-Konto noch niemand angemeldet hat.

- **Der Dienst kann verschlüsselte Archive; die Anleitung sagte es
  nicht.** [docs/server-einrichten.md](docs/server-einrichten.md) hat
  jetzt den Abschnitt »Wenn das Archiv verschlüsselt ist« mit
  `mailburg passwort hinterlegen` und
  `MAILBURG_ARCHIVPASSWORTDATEI`. Ohne hinterlegtes Passwort läuft der
  Dienst und liefert nichts aus – auf einem Server sitzt niemand, den
  er fragen könnte.

- **Die Vergleichslinks in diesem Protokoll hörten bei 0.12.0 auf.**
  Alle Fassungen ab 1.0.0 waren tote Klammern.

- **`werkzeuge/lesbarkeit.py` zeigt keine echten Postfächer mehr.** Es
  lenkte `data_dir()` um, aber nicht `config_dir()` – und dort liegt
  die Kontenliste, weshalb echte Adressen samt Mailserver im Bericht
  standen. Jetzt laufen drei erfundene Postfächer auf `.example` mit,
  und das Ziel der Datei wird übergeben statt erfragt: Ein
  Messwerkzeug darf messen, nicht ändern.

### Hinzugefügt

- **Die CI prüft jedes Fenster auf Lesbarkeit** – bei 9, 12, 16, 20 und
  24 pt, also über die ganze Spanne, die sich in den Einstellungen
  einstellen lässt. Vorher lief `werkzeuge/lesbarkeit.py` von Hand und
  nur bei der Vorgabeschrift; die drei Befunde in der Suchmaske traten
  erst ab 16 pt auf. Stephans Regel dazu: Vor jeder Veröffentlichung
  gehören alle Fenster geprüft – **und das gehört in die Maschine, nicht
  auf eine Merkliste.** Drei Sekunden Laufzeit.

- **Das Werkzeug misst jetzt auch Eingabefelder.** Es kannte nur
  Auswahlfelder und Fließtexte – und genau in dieser Lücke saßen die
  gemeldeten Fenster. Ein Prüfwerkzeug mit einer Lücke sagt »alles
  lesbar« und meint »alles, wonach ich gesucht habe«.

- **Der Kontoname beim Einlesen steht zur Auswahl**, statt abgetippt zu
  werden. Wer alte Post zu einem Postfach einliest, das weiterläuft,
  muss dessen Namen genau treffen – ein »Firma « mit Leerzeichen oder
  ein kleingeschriebenes »firma« ergäbe stillschweigend einen zweiten
  Zweig im Postfachbaum, der genauso aussieht. Angeboten werden die
  Postfächer, die es im Archiv schon gibt; frei eintippen geht
  weiterhin, und bei einem fast gleichen Namen warnt der Dialog.

  **Der laufende Abruf gerät dabei nicht aus dem Tritt**, und das ist
  jetzt in Tests festgehalten statt bloß zugesagt: Die Hochwassermarke
  kommt aus den Nachrichtennummern des Servers, eingelesene Dateien
  haben keine.

- **Der `.eml`-Import steht endlich in der Anleitung.** Ein Ordner
  voller einzelner Mails – auch verschachtelt, `.emlx` von Apple Mail
  eingeschlossen – lässt sich seit jeher einlesen. Im README stand es
  nicht, in [docs/oberflaeche.md](docs/oberflaeche.md) war der ganze
  Dialog *Lokale Mailordner einlesen …* nicht beschrieben.

- **Die CI sucht undefinierte Namen** (`pyflakes`, gefiltert auf genau
  diese Klasse). Der Schritt daneben hieß »Syntax prüfen« und lief
  `compileall` – das findet einen Aufruf von etwas, das es nicht gibt,
  gerade nicht: Er ist syntaktisch tadellos und fliegt erst zur
  Laufzeit. Genau so blieb der Fehler in `mailburg tresor uebernehmen`
  fünf Fassungen lang unentdeckt.

## [1.3.1] – 2026-09-06

Eine Fassung aus einer einzigen Rückmeldung – der ersten zur
Server-Variante. Sie brachte einen Widerspruch in der Anleitung ans
Licht und, beim Nachsehen, drei Fehler im Weg auf einen Server.

### Behoben

- **`mailburg tresor uebernehmen` hat noch nie ein Passwort übernommen.**
  In `__main__.py` war `APP_ID` nirgends importiert; ein blankes
  `except Exception` verschluckte den daraus folgenden NameError bei
  jedem einzelnen Konto. Der Befehl meldete »0 Passwörter übernommen«,
  als wäre der Schlüsselbund leer – und traf damit genau den Weg, den
  die Server-Anleitung für den Umzug auf einen Server empfiehlt. Gleich
  daneben fehlte `paths`, weshalb die Schlussmeldung danach im Traceback
  endete. Einen Test dafür gab es bis heute nicht.

- **Die OAuth2-Anmeldungen kommen beim Übernehmen mit.** Vorher blieben
  sie auf dem Arbeitsplatz liegen. Das traf ausgerechnet die Konten, die
  sich auf einem Server nicht nachholen lassen: Eine OAuth2-Anmeldung
  braucht einen Browser auf demselben Rechner.

- **Der Warnhinweis beim Lauschen über den eigenen Rechner hinaus war
  überholt.** Er nannte die fehlende Anmeldung – die gibt es seit dem
  31.08. Genannt wird jetzt der Grund, der geblieben ist: Der Dienst
  spricht HTTP, ohne TLS davor gehen Anmeldename und Passwort im
  Klartext über das Netz.

### Geändert

- **Die Startmeldung von `mailburg server` zeigt den Weg zum Fenster.**
  Sie nannte `http://127.0.0.1:8383/` als erreichbar – auf einem Server
  ohne Bildschirm stimmt das und hilft niemandem. Darunter steht jetzt
  der fertige `ssh -L`-Befehl für den eigenen Rechner.

- **[docs/server-einrichten.md](docs/server-einrichten.md) setzt keinen
  Browser mehr auf dem Server voraus.** Neuer Abschnitt »Und wie sieht
  man ihn dann?« mit dem SSH-Tunnel und `curl …/zustand.json`; der
  Tunnel steht zusätzlich als eigener Weg in der Übersicht, wie der
  Dienst erreichbar wird. Aus einer Rückmeldung vom 06.09.2026.

- **[docs/oauth2.md](docs/oauth2.md) sagt, wie ein Server an eine
  OAuth2-Anmeldung kommt** – nämlich nicht selbst, sondern über den
  Arbeitsplatz und den Tresor.

- **`werkzeuge/lesbarkeit.py` misst keine versteckten Auswahlfelder
  mehr.** Sie tragen die Breite, die das Layout ihnen zugeteilt hat,
  während ihr Platz belegt war – beim Einblenden wachsen sie auf ihren
  Inhalt und das Fenster mit. Gemeldet wurde also etwas, das im Betrieb
  nicht auftritt, und das entwertet die übrigen Befunde. Was das
  Werkzeug auslässt, steht jetzt am Ende des Berichts.

## [1.3.0] – 2026-09-04

### Hinzugefügt

- **Zurückspielen jetzt auch über IMAP, direkt in ein Postfach** – im
  Dialog als viertes Format, auf der Kommandozeile mit
  `--format postfach`. Damit ist der Wunsch vom 03.09. vollständig
  erfüllt: »Also unabhängige Backups und Restores.« Sicherung und
  Rückgabe haben nichts mehr miteinander zu tun – aus einem
  Thunderbird-Profil eingelesene Post kann auf einen Server, vom Server
  geholte in ein anderes Postfach.

  **Der Server hilft beim Wiedererkennen nicht**, und das ist der ganze
  Aufwand an dieser Stelle: `APPEND` legt jedes Mal eine neue Kopie an
  und vergibt eine neue UID. MailBurg holt deshalb vor dem Schreiben die
  `Message-ID` aller Nachrichten, die im Zielordner schon liegen – in
  **einer** Anfrage je Ordner, nicht in einer je Mail. Erkannt wird auch
  Post, die jemand anders dort abgelegt hat.

  Nachrichten **ohne** `Message-ID` lassen sich so nicht wiedererkennen.
  Sie werden geschrieben und im Bericht gezählt: Ein Doppelgänger ist
  weniger schlimm als eine fehlende Nachricht.

  Weiteres: Ordner werden angelegt, das Trennzeichen des Servers kommt
  aus seiner eigenen Ordnerliste (`/` bei den meisten, `.` bei Courier
  und Dovecot in Maildir++-Aufstellung), Umlaute werden in das
  abgewandelte UTF-7 umgeschrieben, das IMAP dafür vorsieht – dafür gibt
  es jetzt `utf7_kodieren()` als Gegenstück zum Lesen. Der Lesezustand
  kommt mit, nur `\Deleted` bleibt draußen: Eine Nachricht, die im alten
  Postfach zum Löschen vorgemerkt war, soll im neuen nicht als halb
  gelöscht ankommen.

  **Vor dem Start wird bestätigt.** Auf der Platte ließe sich ein
  Fehlgriff wegwerfen, im Postfach eines Kollegen nicht.

- **Das rote Wappen steht jetzt in der Weboberfläche** – in der Kopfzeile
  jeder Seite und als Lesezeichensymbol im Browser.

  `werkzeuge/server_logo.py` erzeugt es seit dem 31.08., `assets/server/`
  enthält es in allen Größen samt `.ico` – **benutzt wurde es an keiner
  einzigen Stelle.** Stephan hat am 03.09. danach gesucht und es nicht
  gefunden. Dieselbe Klasse wie die drei Befunde vom selben Tag: etwas,
  das vollständig da ist und nirgends abgeholt wird.

  Die Bildersuche liegt dafür jetzt in `mailburg/bilder.py` statt in
  `mailburg/ui/bilder.py`: Der Dienst darf nicht von PySide6 abhängen,
  das auf einem Server gar nicht installiert ist. Was zwei Teile
  brauchen, gehört keinem von beiden.

  Nebenbei aufgefallen: Die `.ico` wiegt 370 KB, weil sie alle Größen bis
  256 Pixel enthält – als Lesezeichensymbol das Hundertfache des
  64er-PNG für dieselbe Briefmarke. Verlinkt sind deshalb die PNG; die
  `.ico` liegt allein unter `/favicon.ico`, für Programme, die dort
  blind nachfragen.

- **Viele Nachrichten auf einmal aus dem Archiv auf die Platte
  zurückspielen** – *Post → Ins Dateisystem zurückspielen …* und
  `mailburg zurueckspielen`. Anleitung:
  [docs/zurueckspielen.md](docs/zurueckspielen.md).

  Gewünscht am 03.09.2026 von dem Anwender, der auch JMAP angestoßen
  hat: »Ich würde mir ein Restore wünschen, wie in MailStore Home. […]
  Also unabhängige Backups und Restores.« Einzelne Nachrichten gingen
  längst zurück – ins Mailprogramm, in ein beliebiges Postfach, als
  Datei. Was fehlte, war die Menge.

  **Drei Formate, und die Wahl ist keine Geschmacksfrage.** *Maildir*
  ist bytegenau und bringt den Lesezustand mit – das Format für alles,
  was wieder ein Postfach werden soll. *MBOX* ist das Format von
  Thunderbirds lokalen Ordnern und **als einziges nicht bytegenau**: Eine
  Zeile, die mit »From « beginnt, bekommt ein »>« davor, sonst gälte sie
  als Anfang der nächsten Nachricht. *.eml* ist eine Datei je Mail zum
  Hineinziehen in ein beliebiges Programm.

  **Zweimal zurückspielen ändert nichts.** MailBurg erkennt im
  Zielordner wieder, was von ihm stammt – der Dateiname enthält den Hash
  der Nachricht. Ein abgebrochener Lauf lässt sich deshalb einfach
  wiederholen, und ein zweiter holt nach, was dazugekommen ist.

  **Das ist der Grund, warum dieser Weg vor dem über IMAP kam.** Dort
  legt der Server bei jedem `APPEND` eine neue Kopie an, und die neuen
  UIDs identifizieren nichts. Wiedererkennen ginge nur über die
  `Message-ID`, und die müsste MailBurg vor dem Schreiben aus dem Ziel
  auslesen – bei zehntausend Mails ein eigener Durchlauf.

  Weiteres, das nicht offensichtlich ist: Eine Mail, die an mehreren
  Stellen lag, wird trotzdem nur einmal geschrieben – bei Gmail und
  Proton ist Mehrfachablage der Normalfall, und wer alle Fundorte
  schreibt, hat dieselbe Rundmail fünfmal. Eine kaputte Nachricht
  beendet den Lauf nicht, sondern kommt in den Bericht. Und der Vorgang
  steht im Journal, mit Ziel, Format und Anzahl: Aus dem Archiv sind
  Daten herausgegangen.

## [1.2.1] – 2026-09-03

### Behoben

- **`install.sh` gab einen Hinweis, der bei fish und zsh ins Leere ging.**
  Gemeldet von dem Anwender, der auch JMAP angestoßen hat: »Ich habe noch
  das Problem, dass ich es nach der Installation nicht via Konsole starten
  kann, aber das liegt vermutlich an fish.«

  Es lag an fish, und der Fehler war unserer, gleich doppelt. Erstens
  prüfte das Skript **seinen eigenen** Suchpfad – den von bash, in dem es
  läuft. Viele Distributionen tragen `~/.local/bin` in `/etc/profile` ein,
  das fish gar nicht liest: bash findet den Ordner, das Skript schweigt,
  und in der Shell des Anwenders fehlt er trotzdem.

  Zweitens nannte der Hinweis `~/.bashrc` – eine Datei, die weder fish
  noch zsh anfassen. **Ein Hinweis, der auf die falsche Datei zeigt, ist
  schlimmer als keiner:** Wer die Zeile dort einträgt, sucht den Fehler
  danach überall, nur nicht mehr im Suchpfad.

  Jetzt wird die Anmelde-Shell gefragt und die passende Zeile genannt –
  `fish_add_path`, `~/.zshrc` oder `~/.bashrc` –, dazu der Satz, dass der
  Start aus dem Anwendungsmenü davon unberührt bleibt: Der Menüeintrag
  nennt den vollen Pfad. Vier Tests führen den Block wirklich aus.

### Geändert

- **JMAP ist zum ersten Mal gegen einen echten Server gelaufen.** Am
  03.09.2026 hat ein Anwender rund 5.000 Nachrichten aus einem selbst
  betriebenen **Stalwart** geholt – »JMAP funktioniert einwandfrei und das
  Teil ist echt schnell. Für 200 Mails benötige ich weniger als 5
  Sekunden.«

  Damit fällt der Vorbehalt, der seit der 1.1.0 in README, Handbuch,
  Anleitung und Quelltext stand. **Er fällt aber nicht ganz:** Bei
  Fastmail hat es weiterhin niemand ausprobiert, und dort ist zweierlei
  anders – die Anmeldung mit einer Zugriffsmarke statt mit Benutzername
  und Passwort, und die Ordnerrollen kommen von einem fremden Anbieter.

## [1.2.0] – 2026-09-03

### Hinzugefügt

- **Lokale Mailordner lassen sich jetzt aus dem Fenster einlesen**
  (*Post → Lokale Mailordner einlesen …*). Thunderbird-Profile, Maildir,
  MBOX und Verzeichnisse voller `.eml` konnte MailBurg von Anfang an –
  aber nur über `mailburg importieren` im Terminal.

  Ein Anwender hat sich am 01.09. genau das gewünscht, was längst da
  war. **Das ist ein Befund über die Oberfläche, nicht über den
  Funktionsumfang:** Eine Funktion, die niemand findet, gibt es für den
  Anwender nicht. Im Post-Menü standen an der Stelle zwei Trennlinien
  hintereinander – die Lücke, in der der Punkt fehlte.

  Der Dialog schlägt vor, was er auf dem Rechner findet, und zeigt vor
  dem Start, was er im gewählten Ordner erkannt hat, mitsamt den
  Ordnernamen. Wer »Maildir« nicht kennt, kann einem Pfadfeld sonst
  nicht ansehen, ob er das Richtige gewählt hat.

- **Konten lassen sich aus Evolution übernehmen**, nicht mehr nur aus
  Thunderbird. Von demselben Anwender gewünscht, der unter GNOME
  umgestiegen ist: »Wünschenswert für die Zukunft wäre also auch ein
  Import der Konten aus Evolution.«

  Evolution legt jedes Konto als eigene `.source`-Datei unter
  `~/.config/evolution/sources` ab. Gelesen werden Server, Port,
  Benutzername und Verschlüsselungsart – **Passwörter ausdrücklich
  nicht**, aus demselben Grund wie bei Thunderbird.

  Neu ist dabei `uebernahme.alle_quellen()`: **eine Stelle, die weiß,
  welche Mailprogramme in Frage kommen.** Vorher nannte jeder Aufrufer
  Thunderbird beim Namen – die Kommandozeile, der Assistent, der
  Kontendialog. Evolution hinzuzufügen hieße sonst, dieselbe Ergänzung
  dreimal zu machen und beim vierten Aufrufer zu vergessen.

- **In einer geöffneten Nachricht lässt sich suchen** (*Strg+F*).
  Ebenfalls von einem Anwender gewünscht: »Leider wird innerhalb des
  Fensters keine Suchfunktion angeboten, so dass die Suche innerhalb
  einer einzelnen langen Mail nach einem Stichwort innerhalb des Tools
  nicht möglich ist.«

  Ein blinder Fleck: MailBurg sucht sehr gut *über* Mails – Volltext,
  zwei Indizes, Anhänge bis in eingescannte PDF hinein – und hörte in
  der einzelnen Mail auf. Wer einen Newsletter mit zweihundert Zeilen
  öffnet, weil die Volltextsuche ihn gefunden hat, stand dann davor.

  Während des Tippens springt MailBurg zur ersten Stelle und nennt die
  Zahl der Treffer; `F3` und `Umschalt+F3` gehen weiter und zurück, am
  Ende beginnt es von vorn. Groß- und Kleinschreibung zählt zunächst
  nicht. **Bewusst keine zweite Suchsprache** – kein `von:`, kein
  `jahr:`. Wer eine Stelle in einem Text sucht, erwartet Strg+F und
  nichts weiter.

- **Evolutions lokale Ordner werden erkannt.** Sie liegen nach
  Maildir++ unter `~/.local/share/evolution/mail/local`: Die Wurzel
  enthält kein `cur/`, sondern Unterverzeichnisse `.Inbox`, `.Sent`.
  Wer sie auswählte, bekam die Meldung, das sei kein Maildir – obwohl
  genau das darin lag. Der führende Punkt fällt weg, die weiteren
  werden zu Unterordnern: `.Projekte.2025` wird zu `Projekte/2025`.

### Behoben

- **Beim Einlesen eines Maildirs ging der Lesezustand verloren.** Ein
  Fehler, der seit der ersten Fassung darin steckte: Maildir kodiert
  den Zustand im Dateinamen hinter `:2,` – Pythons `mailbox.Maildir`
  schneidet diesen Teil bei `keys()` aber ab. Zerlegt wurde trotzdem
  der Schlüssel, und das ergab **immer** einen leeren Zustand. Jede
  eingelesene Mail landete als ungelesen im Archiv, auch die vor Jahren
  beantwortete.

  Gefunden nur, weil für Evolution ein Test geschrieben wurde, der den
  Zustand mitprüft.

- **Der Postfachbaum wächst während des Abrufs mit.** Er wurde bisher
  erst aufgebaut, wenn der Abruf fertig war. Bei 6.000 Mails hieß das:
  minutenlang ein leerer Baum und »0 Mails im Archiv · noch nicht
  abgerufen«, während unten links »2800 geholt, 2791 neu« stand – zwei
  Anzeigen im selben Fenster, die einander widersprachen.

  Der Rückmelder dazu: »Während des Abrufs war ich mir nicht sicher, ob
  das Tool wirklich etwas Sinnvolles macht.« Dabei sagt der Kommentar in
  `core/index.py` seit jeher, wofür der WAL-Modus da ist.

- **Geöffnete Anhänge landeten in `/tmp` und blieben dort liegen.** Für
  die vollständige Mail daneben war seit jeher begründet, warum sie dort
  nicht hingehört – auf einem Mehrbenutzersystem darf dort jeder
  mitlesen. Für den PDF-Anhang derselben Mail galt dieselbe Begründung,
  nur wandte sie niemand an. Ein Anhang aus einem Geschäftsarchiv ist
  eine Rechnung, ein Vertrag, ein Arztbericht.

  Sie liegen jetzt im geschützten Cache-Ordner mit `0600` und
  verschwinden nach vier Stunden, spätestens beim Beenden.

- **Ließ sich ein Anhang nicht öffnen, passierte stillschweigend
  nichts.** Der Rückgabewert von `openUrl()` wurde nie angesehen. Ein
  Anwender klickte in einem Container ohne PDF-Betrachter auf ein PDF
  und bekam einen Browser mit einer fremden Seite; dass MailBurg dazu
  schwieg, machte aus einer erklärbaren Lage ein Rätsel.

## [1.1.0] – 2026-09-03

### Hinzugefügt

- **JMAP als zweiter Abrufweg** ([RFC 8620](https://www.rfc-editor.org/rfc/rfc8620)
  und [RFC 8621](https://www.rfc-editor.org/rfc/rfc8621)), von einem Anwender
  gewünscht. Anleitung: [docs/jmap.md](docs/jmap.md).

  **Warum das für ein Archiv lohnt.** IMAP kann nicht sagen, was sich
  geändert hat – MailBurg baut die Frage über die höchste bekannte
  Nachrichtennummer je Ordner nach, und das ist eine Näherung: Nachträglich
  einsortierte Mails rutschen durch, nach einem Serverumzug beginnt die
  Zählung von vorn. JMAP kennt einen *Stand* und beantwortet in einer
  Anfrage, was seither dazugekommen ist.

  Nachgemessen am nachgebauten Server: Der zweite Lauf lädt genau die neuen
  Nachrichten und rührt die vorhandenen nicht an. Kennt der Server den Stand
  nicht mehr – Änderungslisten werden nicht ewig aufbewahrt –, fällt der
  Abruf auf den vollständigen Weg zurück, statt stillschweigend nichts mehr
  zu holen.

  **Die Nachricht kommt über die Download-Adresse**, nicht aus dem JSON:
  byteweise so, wie sie ankam, mit prüfbarer DKIM-Signatur. Die zerlegte
  Fassung wäre bequemer und für ein Archiv wertlos.

  **Ordner werden über ihre Rolle beurteilt**, nicht über den Namen. Ein
  Ordner heißt je nach Sprache »Papierkorb«, »Trash« oder »Corbeille«; seine
  Rolle heißt überall `trash`. Der Gmail-Fall ist mit abgedeckt: Ein Ordner
  mit der Rolle `all` enthält sämtliche Mails ein zweites Mal.

  Einzurichten im Fenster über *Abrufweg* im Postfachdialog oder mit
  `mailburg konten hinzufuegen … --jmap`. Der Weg steht am einzelnen
  Postfach – ein Fastmail-Konto über JMAP und die übrigen weiter über IMAP
  ist ausdrücklich vorgesehen.

  **Wer es benutzen kann:** Fastmail, Stalwart, Cyrus ab 3.6, Apache James.
  Nicht Gmail, Outlook, GMX, Web.de oder Proton. Das ist heute die
  Einschränkung – JMAP ist die bessere Technik und die seltenere.

  **Noch nie gegen einen echten Anbieter gelaufen.** Geprüft ist alles gegen
  `tests/fake_jmap.py`, also gegen die Annahmen des Programms. Derselbe Satz
  steht bei OAuth2, und er stimmt dort wie hier.

- **Zeitstempel nach RFC 3161.** Ein Siegel kann jetzt zusätzlich ein
  Datum von dritter Seite tragen: Ein Zeitstempeldienst bestätigt, dass
  der Zustand des Archivs zu einem bestimmten Zeitpunkt schon so war.
  Bisher stand nur die Uhr des eigenen Rechners dahinter, und die lässt
  sich stellen.

  ASN.1 und DER sind von Hand kodiert (`core/der.py`), damit der Kern
  ohne Fremdpakete auskommt – ein Archivprogramm soll in zwanzig Jahren
  noch an seine eigenen Daten kommen. Geprüft gegen `openssl ts`, das
  die erzeugten Anfragen liest und die Stempel mit »Verification: OK«
  bestätigt. **Ein echter Dienst wurde noch nie gefragt.**

- **Der Abschnitt über das Archiv im Browser steht jetzt auch im
  README.** Gebaut ist der Dienst seit dem 31.08., aber wer nur die
  Übersicht las, erfuhr nichts davon.

### Behoben

- **Der Neuaufbau des Suchindex verlor den erkannten Text aus
  eingescannten PDF.** Der Kommentar in `erkennung.py` sagte seit jeher,
  welcher Schlüssel dafür gedacht ist; abgeholt hat ihn niemand. Wer
  seinen Index neu baute – nach der 1.0 also jeder –, fand seine Scans
  nicht mehr, und es sagte ihm nichts.

- **Eine verwaiste Sperrdatei sperrte das Archiv dauerhaft aus.** Nach
  einem Absturz blieb sie liegen und nannte einen Vorgang, den es nicht
  mehr gab. MailBurg räumt sie jetzt selbst weg, wenn sie von diesem
  Rechner stammt und der Vorgang tot ist. Stammt sie von einem anderen
  Rechner, lässt sich das nicht entscheiden – dann **fragt MailBurg und
  der Anwender entscheidet**, statt ihn ins Terminal zu schicken.

- **Die DBus-Meldung beim ersten Start.**
  `qt.qpa.services: Failed to register with host portal` –
  `setDesktopFileName` ist statisch und stand nach der Erzeugung der
  `QApplication`. Harmlos war die Meldung immer; sie stand aber als
  Erstes im Terminal, wenn jemand MailBurg zum ersten Mal startet.

- **Zwei JMAP-Konten beim selben Anbieter überschrieben sich im
  Schlüsselbund.** Der Eintrag heißt `benutzer@server`; bei einer
  Zugriffsmarke gibt es keinen Benutzer, und alle Fastmail-Konten zeigen
  auf dieselbe Adresse. Jetzt tritt der Kontoname an die Stelle des
  fehlenden Benutzernamens.

### Geändert

- **Eine Stelle entscheidet, wie abgerufen wird.** Fünf Stellen im Programm
  erzeugten eine IMAP-Verbindung von Hand – aus dem Fenster, aus dem
  Zeitplan, über `mailburg abrufen`, beim Prüfen und beim Abgleich. Die
  sechste, die später dazukäme, wüsste von JMAP nichts, und der Anwender
  merkte das als das Merkwürdigste, was ein Programm tun kann: Es
  funktioniert an vier Stellen und an der fünften nicht.

### Oberfläche

Vier Punkte aus der ersten Rückmeldung von außerhalb – jemand, der
MailBurg nicht gebaut hat, hat es benutzt. Drei davon waren echte
Fehler.

- **Die Bereiche heben sich jetzt voneinander ab.** Wörtlich bemängelt:
  »Für meinen Geschmack fehlen da ein paar Rahmen oder farbliche
  Abhebungen.« Suchbereich, Postfachbaum, Kopf einer Nachricht und
  Statuszeile sind abgesetzt, und die Griffe der Teiler sind sichtbar –
  vorher wusste niemand, dass sich die Bereiche verschieben lassen.

  **Alle Farben stammen aus der Systempalette.** Feste Farbwerte säßen
  im dunklen Thema oder bei einem Hochkontrast-Thema falsch; ein
  Wächtertest prüft das Stylesheet Wert für Wert.

- **Der Knopf zur Ordnerwahl war zu übersehen.** Er heißt jetzt »Ordner
  auswählen …«, trägt ein Symbol und ist der Vorgabeknopf der Seite. Wo
  das Archiv liegt, ist die wichtigste Entscheidung des Assistenten –
  wer den Knopf nicht findet, nimmt den Vorschlag, statt zu wählen.

- **Die Passwortfelder gingen unter.** Sie standen weit rechts vom
  Kontonamen, weil sich die Namensspalte dehnte.

- **In der Standardgröße wird nicht mehr gerollt.** Sechs Runden
  Meldungen an einem Abend, jede ein echter Fehler: Auswahlfelder so
  breit wie das Layout statt wie ihr Inhalt, aufgeklappte Listen, die
  bei 120 px blieben, Dialoggrößen als geratene Zahlen, und umbrechende
  Texte, die zusammengedrückt wurden. Geratene Maße sitzen falsch,
  sobald jemand die Schrift ändert – und die lässt sich in MailBurg
  einstellen.

- **Strg++ vergrößerte nichts.** `QKeySequence.ZoomIn` *ist* unter Linux
  Strg++, und daneben stand dasselbe noch einmal von Hand. Qt hält zwei
  gleiche Kürzel für mehrdeutig und löst dann keines aus. Das Menü
  zeigte es brav an – deshalb sucht man dort zuletzt.

- **Die Schriftgröße wirkte nur auf das Hauptfenster.** Menüs, Dialoge
  und das Lesefenster sind in Qt eigene Fenster, keine Kinder.

- **Die Bilder in den Anleitungen zeigten ein anderes MailBurg als das
  Programm** – das Werkzeug, das sie erzeugt, setzte das Stylesheet gar
  nicht.

## [1.0.1] – 2026-08-31

### Behoben

- **Beim Start ging das Fenster zu, statt den Suchindex zu bauen.** Wer
  ein Archiv aus einer älteren Fassung öffnete, bekam die Frage »Jetzt
  aufbauen?« – und nach dem Klick auf *Ja* verschwand MailBurg
  kommentarlos. Kein Aufbau, keine Meldung.

  Zwei Ursachen. Während des Aufbaus ist absichtlich kein Archiv offen:
  Das eigene Handle muss weg, weil der Aufbau selbst in den Index
  schreibt. `ui/app.py` las das als »Archiv lässt sich nicht öffnen« und
  beendete das Programm. Und der Arbeitsfaden startete aus dem
  Konstruktor heraus, also bevor Qts Ereignisschleife lief – ein
  QThread liefert seine Signale dann an niemanden.

  Der zweite Punkt ist derselbe Fehler wie am 2026-08-28 beim ersten
  Abruf, und die Begründung stand seitdem zwei Zeilen weiter in
  derselben Datei.

  **Betroffen war genau der Weg, den nach einer Aktualisierung jeder
  geht.** Kein Test hatte ihn je genommen; geprüft war nur der Kern.
  Jetzt halten ihn drei Tests fest, darunter einer, der die Bedingung in
  `ui/app.py` selbst prüft – ein Test am Fenster allein hätte den Fehler
  nicht gefunden, denn das Fenster verhielt sich richtig. Geschlossen
  wurde es woanders.

- **Ein gescheiterter Indexaufbau meldete »Abruf gescheitert«.** Er lief
  in den Fehlerweg des Postabrufs: Der schaltete den Abrufknopf wieder
  ein und nannte einen Vorgang, der gar nicht lief. Jetzt sagt die
  Meldung, was ist – und dass die Mails davon unberührt sind.

## [1.0.0] – 2026-08-31

**Die erste Fassung, die sich fertig nennt.** Nicht, weil nichts mehr
fehlte – die Liste in [TODO.md](TODO.md) ist lang genug –, sondern weil
das, was da ist, im Alltag getragen hat: Ein Jahr Post durch die
Werkstatt, zwei laufende Archive, über 16.000 Mails unter Linux und der
durchgespielte Betrieb unter Windows.

**Was ausdrücklich noch nicht erprobt ist**, steht dort, wo man sich
dafür entscheidet, und nicht im Kleingedruckten: die Archivverschlüsselung
(neu in dieser Fassung), OAuth2 an echten Konten, der Windows-Dienst und
der Betrieb unter macOS. Für die drei Letzteren gilt dasselbe wie seit
jeher – MailBurg behauptet nichts, was niemand nachgeprüft hat.

### Hinzugefügt

- **Die Archivverschlüsselung.** Ein Archiv lässt sich mit einem Passwort
  anlegen — im Assistenten unter *Schutz*, auf der Kommandozeile mit
  `mailburg anlegen … --verschluesseln`. Verschlüsselt werden die Mails und
  das Journal, also alles, was im Archivordner liegt und was in eine
  Sicherung wandert. Anleitung:
  [docs/verschluesselung.md](docs/verschluesselung.md).

  **Auch die Dateinamen.** Sie waren der SHA-256 der Mail, und den kann
  jeder ausrechnen, der die Mail selbst hat: Der Inhalt wäre verschlüsselt
  und die Frage »liegt diese Nachricht im Archiv?« trotzdem beantwortet.
  Jetzt steht dort ein HMAC darüber.

  **Zwei Ebenen, damit ein Passwortwechsel möglich bleibt.** Die Daten
  hängen an einem zufälligen Archivschlüssel, der eingewickelt in
  `archive.json` liegt — einmal mit dem Passwort, einmal mit einem
  Notschlüssel. Hinge die Verschlüsselung direkt am Passwort, müsste ein
  Wechsel 700.000 Dateien neu schreiben, mitten darin ein Archiv, das halb
  dem alten und halb dem neuen Passwort gehört. So sind es ein paar hundert
  Byte, und `mailburg passwort aendern` ist in einem Augenblick durch.

  **Der Notschlüssel ist kein Beiwerk.** Ein Langzeitarchiv überlebt das
  Gedächtnis seines Besitzers — wer nach sieben Jahren eine Rechnung
  braucht, hat das Passwort von damals womöglich nicht mehr. 32 Zeichen zum
  Ausdrucken, ohne `I`, `O`, `0` und `1`: Die sind auf Papier nicht sicher
  zu unterscheiden. Er erscheint genau einmal.

  **Das Journal gehört mit darunter**, Zeile für Zeile. In ihm stehen
  Absender, Betreff, Postfach und Ordner jeder Mail; ein verschlüsseltes
  `mail/` neben einem lesbaren `meta/` wäre ein verschlossener Schrank mit
  einem Inhaltsverzeichnis an der Tür. Die Hash-Kette rechnet weiter über
  den Klartext und bleibt unverändert prüfbar.

  **scrypt statt Argon2id**, gegen den ursprünglichen Entwurf: scrypt steckt
  in `hashlib`. Ein Archivprogramm, das seine Daten in zwanzig Jahren noch
  aufbekommen soll, sollte für die Schlüsselableitung nichts brauchen, was
  man erst installieren muss.

  **Was nicht geschützt ist, steht überall dabei:** der Suchindex. Er liegt
  außerhalb des Archivs und enthält Betreff, Absender und Text im Klartext —
  anders könnte er nicht suchen. Für den Anlass, um den es geht (Sicherung
  in der Cloud, verlorene Platte, weitergegebener Ordner), genügt das, denn
  der Index wandert dort nicht mit. Wer den ganzen Rechner absichern will,
  verschlüsselt die Platte.

  Für Zeitplan und Dienst lässt sich das Passwort hinterlegen
  (`mailburg passwort hinterlegen`). Ein Abruf, der nachts um drei auf eine
  Eingabe wartet, ist der gefährlichste Fehlerfall des Programms: kein
  Krachen, nur Stille, bis Wochen später auffällt, dass nichts mehr
  archiviert wurde. Was das an Schutz kostet, steht in der Anleitung.

  **Nachträglich verschlüsseln geht nicht.** Der Umstieg führt über eine
  Sicherung in ein neues Archiv.

- **Die Server Edition.** Ein Archiv, auf das mehrere Menschen aus dem
  Firmennetz und über das Internet zugreifen — im Browser, lesend. Bis zu
  50 Zugänge, bis zu 60 Postfächer.

  **Die Zugänge liegen im Archiv, nicht neben dem Dienst.** Wer das Archiv
  sichert, sichert die Rechte mit; wer es auf einen anderen Server umzieht,
  nimmt sie mit. Andersherum wäre nach jedem Umzug offen, wer was sehen
  darf — und im Zweifel sieht dann jeder alles.

  **Die Rechteprüfung steht in der Abfrage, nicht dahinter.** Jede Suche
  bekommt eine SQL-Bedingung mitgegeben, die auf die erlaubten Postfächer
  einschränkt. Nachträglich filtern wäre der bequemere Weg und der falsche:
  Trefferzahlen, Statistiken und Postfachlisten entstünden dann aus dem
  ganzen Archiv, und schon die Zahl »191 Treffer« verriete, dass es Post
  gibt, die man nicht sehen darf. Ein Test wacht darüber, dass keine neue
  lesende Methode ohne Sicht auskommt.

  Dazu: Zugänge auf der Kommandozeile und in einem eigenen Fenster,
  Passwörter ohne Schlüsselbund (verschlüsselter Tresor, Hauptschlüssel per
  `LoadCredential=` oder Umgebung), systemd-Dienst, Windows-Dienst
  (geschrieben, noch nicht gelaufen), Anmeldung mit Sperre nach zu vielen
  Fehlversuchen, dieselbe ausführliche Suchmaske wie im Fenster, Anhänge
  einzeln herunterladbar, und eine Leiste, die zeigt, über welche
  Postfächer man überhaupt suchen kann.

  Alles davon steht in `docs/server.md` und `docs/server-einrichten.md`,
  samt der Frage, wie man von außerhalb herankommt — mit Vor- und
  Nachteilen der Wege, nicht nur mit einer Empfehlung.

- **Der Gesprächsverlauf.** Ging eine Sache mehrmals hin und her, zeigt
  MailBurg jetzt den ganzen Austausch: in der Vorschau als Zeile
  (*Gespräch: 7 Nachrichten – erste vom …, letzte vom …*), im Browser als
  anklickbare Liste unter der Nachricht.

  **Zusammengehalten über die Kopfzeilen, nicht über den Betreff.** Jede
  Antwort trägt in `References` die Kennungen ihrer Vorgänger; die erste
  davon ist die Wurzel des Gesprächs, und alles mit derselben Wurzel gehört
  zusammen. Der Betreff taugt dafür nicht — er wechselt im Verlauf (»Re:«,
  »AW:«, »Fwd:«), und zwei Mails mit »Rechnung« im Betreff haben meistens
  nichts miteinander zu tun. Am Testarchiv belegt: Von vier Mails mit dem
  Betreff »Angebot« sind drei verkettet; der Verlauf findet genau diese
  drei und lässt die vierte in Ruhe.

  Die Kennungen stehen mal mit spitzen Klammern in der Mail und mal ohne.
  Wer sie so übernimmt, wie sie kommen, baut Verläufe, die nie
  zusammenfinden — sie werden deshalb einheitlich abgelegt.

  **Ein Verlauf ist nie garantiert vollständig.** Was nie ins Archiv kam,
  fehlt auch hier, und wer über den Server nur einen Teil der Postfächer
  sehen darf, sieht auch nur die Teile daraus. Beides steht dabei, im
  Browser wie im Handbuch: Aus »da steht nichts« darf niemand auf »da war
  nichts« schließen.

  **Bestehende Archive brauchen einen `mailburg neuaufbau ARCHIV` — und
  öffnen sich vorher nicht.** Die Angaben stehen in jeder Mail, wurden bis
  0.12 aber nicht in den Suchindex übernommen.

  Die Spalte einfach leer nachzurüsten wäre der bequeme Weg gewesen und der
  gefährlichere: MailBurg zeigte dann Verläufe an, die nur aus den seither
  archivierten Mails bestehen — vollständig aussehend, tatsächlich halb.
  Lieber einmal deutlich im Weg stehen als dauerhaft still danebenliegen.

  Verloren ist nichts. Die Mails liegen bytegenau samt allen Kopfzeilen im
  Archiv; der Index ergibt sich daraus und sonst nirgendwoher. Die Meldung
  sagt das und nennt den Befehl, das Fenster bietet den Neuaufbau gleich an,
  und der Befehl selbst kommt auch dann noch an das Archiv heran, wenn sein
  Index veraltet ist — sonst verwiese die Meldung auf einen Weg, der am
  selben Fehler scheitert.

### Behoben

- **Ein Stromausfall mitten im Abruf sperrte das Archiv aus.** Bricht das
  Schreiben mitten in einer Journalzeile ab, bleibt eine halbe Zeile stehen.
  Der Docstring von `_scan_tail` behauptete seit jeher, die zu überspringen —
  der Code tat es nicht: `json.loads` warf, und das Archiv war überhaupt
  nicht mehr zu öffnen.

  Jetzt wird sie übersprungen *und aus der offenen Datei entfernt*. Ohne das
  Zweite wäre die Nachsicht eine Falle: Eine abgebrochene Zeile endet nicht
  auf einem Zeilenumbruch, der nächste Eintrag klebte an ihr fest, und aus
  einem verlorenen würden zwei — der zweite einer, den MailBurg für
  geschrieben hält.

  Die Nachsicht gilt nur der letzten Zeile. Eine kaputte mittendrin kann kein
  Absturz verursacht haben; dort soll es krachen.

- **Ein beschädigtes Journal warf einen Traceback.** Wer sein Archiv nicht
  mehr aufbekommt, denkt an Datenverlust und braucht als Erstes einen Satz
  dazu, wo seine Mails geblieben sind. Es gibt jetzt eine Meldung, die das
  sagt und den Weg über die Sicherung nennt.

- **Die Sperrdatei blieb liegen, wenn das Journal beim Öffnen scheiterte.**
  Derselbe Fehler wie tags zuvor beim Index, an derselben Stelle: Ein
  `__init__`, das fliegt, hinterlässt kein Objekt, und niemand ruft mehr
  `close()`. Aus einem Problem wurden zwei, das zweite ohne erkennbaren
  Grund. Der Bereich umfasst jetzt beides.

### Geändert

- **Ein Datum sieht überall gleich aus: deutsch.** Bisher kam das Format
  aus den Systemeinstellungen, während das übrige Programm fest deutsch
  spricht — heraus kam »Weiter« neben »8/24/2026«, auf einem Bauserver ohne
  Spracheinstellung »24 08 2026«. Die Umrechnung liegt jetzt an einer
  einzigen Stelle (`core/sprache.py`), die Fenster und Browser gemeinsam
  benutzen.

## [0.12.0] – 2026-08-31

### Hinzugefügt

- **Ein eigenes Wappen für die Server Edition.** Dieselbe Burg in Rot, mit
  dem Wort SERVER über dem „urg" von Burg — kantenbündig mit ihm und nicht
  höher als das „B", so dass beide zusammen einen Block ergeben.

  Wer ein Bild sieht, soll auf einen Blick wissen, ob er den Arbeitsplatz
  oder den Server vor sich hat, und trotzdem dieselbe Burg erkennen.
  Erzeugt wird es aus der Desktop-Fassung durch `werkzeuge/server_logo.py`,
  nicht daneben gezeichnet: Zwei getrennt gepflegte Zeichnungen liefen
  auseinander, sobald jemand am Original etwas verschiebt.

  Die Leitfarbe ist das `ROT` der Palette, kein eigener Ton. Zwei Rot, die
  sich um Nuancen unterscheiden, wären schlimmer als eines. Das hat einen
  Preis: In der Weboberfläche steht die Marke dann in derselben Farbe wie
  Fehlermeldungen — die müssen dort über die Form kenntlich sein, nicht
  über die Farbe allein.

- **„In Mailprogramm öffnen".** Der dritte und kürzeste Weg aus dem
  Archiv, neben dem Zurücklegen ins Postfach und dem Speichern als Datei:
  Rechte Maustaste auf eine Nachricht, und sie geht in Thunderbird,
  Outlook oder Apple Mail auf. Verändert wird dabei nichts.

  Der heikle Teil ist nicht das Öffnen, sondern die Datei, die dafür
  entsteht. Eine `.eml` ist die vollständige Nachricht — Text, Anhänge,
  Adressen. Im allgemeinen Temp-Verzeichnis dürfte auf einem gemeinsam
  genutzten Rechner jeder mitlesen; sie liegt deshalb im Zwischenspeicher
  des Benutzerkontos, in einem Ordner, der nur ihm gehört.

  Und sie verschwindet wieder: was älter als vier Stunden ist beim
  nächsten Öffnen, der ganze Ordner beim Beenden von MailBurg. Sofort
  löschen ginge nicht — das Mailprogramm liest die Datei ja noch.

## [0.11.0] – 2026-08-30

### Hinzugefügt

- **Regeln, die eingehende Post von selbst einstufen.** Wer geschäftlich
  archiviert, bekommt private Post mit ins Archiv — den Verein, die
  Familie, den Handwerker für die eigene Wohnung. Sie unterliegt dort
  Aufbewahrungsfristen von sechs bis zehn Jahren, die für sie gar nicht
  gelten; umgekehrt verlangt die DSGVO, personenbezogene Daten zu löschen,
  sobald der Zweck entfällt.

  Eine Regel schaut auf Ordner, Absender oder Empfänger und bestimmt die
  Einstufung. Als Muster dienen `*` und `?`, nicht reguläre Ausdrücke:
  `*@verein.example` versteht jeder, und ein verunglückter regulärer
  Ausdruck kann alles treffen, ohne dass man es ihm ansieht.

  Drei Festlegungen bestimmen den Entwurf:

  **Beim Einstufen, nicht beim Abruf.** Geholt wird alles. Eine Regel, die
  schon das Holen verhindert, wirft weg, was sie trifft — und wer später
  merkt, dass sie zu weit griff, hat die Post verloren, falls sie im
  Postfach inzwischen gelöscht wurde. Eine falsche Einstufung lässt sich
  zurücknehmen.

  **Die erste passende gewinnt.** Nicht die schärfste, nicht die zuletzt
  angelegte. Das ist die einzige Regelung, die sich ohne Nachdenken
  vorhersagen lässt; wer eine Ausnahme braucht, schiebt sie nach oben.

  **Bestehende Post bleibt unangetastet.** Eine später angelegte Regel
  überfährt keine Einstufung, die jemand von Hand vorgenommen hat — sonst
  wöge eine bewusste Entscheidung weniger als ein Suchmuster. Wer
  nachstufen will, verlangt es ausdrücklich.

  Jede Anwendung steht im Journal, mit der Regel als Urheber statt eines
  Menschen. Jede Änderung an den Regeln ebenfalls: Welche Regel wann galt,
  gehört zur Verfahrensdokumentation.

  In der Oberfläche unter *Post → Beim Aufnehmen einstufen …*, auf der
  Kommandozeile als `mailburg regeln`. Erklärt in
  [docs/regeln.md](docs/regeln.md).

### Entfernt

- **Das Startbild der Windows-Fassung.** Es sollte die Stille beim Start
  überbrücken: Die `.exe` ist eine einzige Datei, Windows packt sie bei
  jedem Start aus, und in einer virtuellen Maschine dauerte das 20–25
  Sekunden ohne jedes Lebenszeichen.

  Auf echter Hardware startet MailBurg in wenigen Sekunden. Damit ist der
  Anlass weg — ein Bild, das aufblitzt und wieder verschwindet,
  verunsichert mehr als die Wartezeit, gegen die es antreten sollte.

  Dass es zuletzt ohnehin nur ein leeres Fenster zeigte, gab den Anstoß,
  war aber nicht der Grund. Wer es wieder aufgreift, findet die Spuren in
  `werkzeuge/mailburg.spec`.

### Behoben

- **Fehlermeldungen aus der Windows-Aufgabenplanung kamen mit zerlegten
  Umlauten an.** Zu sehen war: „Die Aufgaben-XML enth„lt einen
  unerwarteten Knoten." Der Satz stimmte, nur gelesen war er falsch.

  Konsolenprogramme unter Windows schreiben in der OEM-Codepage, in
  Deutschland cp850; dort ist „ä" das Byte 0x84. Python dekodiert ohne
  weitere Angabe jedoch in der ANSI-Codepage cp1252, und dort steht
  dasselbe Byte für ein Anführungszeichen.

  Betroffen war jede Meldung, die `schtasks.exe` zurückgibt — also
  ausgerechnet die Sätze, die jemand lesen soll, wenn etwas schiefging.
  Wo MailBurg ein fremdes Programm im Textmodus ausliest, gibt es die
  Kodierung jetzt ausdrücklich an. Und einen Notausgang für unerwartete
  Bytes: Ohne ihn wirft ein einzelnes davon einen Programmabbruch mitten
  im Einrichten eines Zeitplans, statt eine Meldung anzuzeigen.

- **Der Sicherungsdialog überschrieb stillschweigend die eigene
  Einstellung.** Er las zurück, *ob* gesichert wird und *wohin* — nicht
  aber, wie oft und wie viele Stände. Beim Öffnen stand deshalb immer
  „täglich" und „immer dieselbe Datei ersetzen" da, unabhängig davon, was
  tatsächlich eingerichtet war.

  Wer darin etwas anderes änderte — den Zielordner etwa — und auf
  Übernehmen ging, schrieb den Zeitplan mit diesen Vorgaben neu. Aus
  „monatlich mit zwei Ständen" wurde ein tägliches Überschreiben
  derselben Datei: aus zwei Sicherungsständen einer, ohne Meldung, ohne
  Nachfrage. Aufgefallen wäre das erst, wenn jemand eine Sicherung
  gebraucht hätte, die es nicht mehr gibt.

  Gelesen wird jetzt beides, unter Linux aus `OnCalendar` und der
  Befehlszeile des Dienstes, unter Windows aus der Aufgabe. Steht dort
  eine Zahl, die der Dialog nicht anbietet — von Hand eingetragen —,
  kommt sie zur Auswahl hinzu, statt auf die Vorgabe zu fallen.

- **Auf einem Bild in der Anleitung stand der Sicherungsordner des
  Entwicklers** — mitsamt seinem Namen darin. Das Bilderwerkzeug setzt
  jedem Fenster erfundene Daten vor, aber der Zeitplandialog fragt das
  Betriebssystem, was eingerichtet ist. Er bekommt jetzt ebenfalls einen
  erfundenen Zustand.

  Die eingebaute Selbstkontrolle hatte es nicht gefunden: Sie suchte nach
  Namen großer Mailanbieter, nicht nach Pfaden. Sie kennt jetzt auch den
  Namen dessen, der die Bilder gerade erzeugt — ermittelt beim Lauf, damit
  er nicht im Repo stehen muss, um aus dem Repo herausgehalten zu werden.
  Und sie liest jetzt auch `.webp`; die von Hand aufgenommenen
  Windows-Bilder waren ihr bis dahin entgangen.

- **Windows zeigte Pfade in einer Schreibweise, die es selbst nirgends
  verwendet.** Wer im Sicherungsdialog über „Auswählen …" einen Ordner
  heraussuchte, bekam `C:/Users/…` zu sehen statt `C:\Users\…` — Qt gibt
  Pfade immer mit Schrägstrich zurück. In den übrigen Auswahlfeldern fiel
  es nicht auf, weil der Pfad dort erst durch `pathlib.Path` geht, dessen
  `str()` von sich aus die Trennzeichen des laufenden Systems setzt. Auf
  die Funktion hatte es keine Auswirkung; es ging allein darum, was
  dastand.

- **»1 Mails im Archiv«** stand in der Statuszeile, sobald genau eine Mail
  darin lag — bei einem frisch angelegten Archiv also immer, an der
  Stelle, an der ein neuer Anwender zum ersten Mal nachsieht. Dieselbe
  Fallunterscheidung fehlte beim Einstufen („1 Mails werden geändert. Sie
  sind dann acht Jahre geschützt"), bei den Fristen, beim Einlesen einer
  Sicherung und auf der Abschlussseite des Assistenten („1 Postfächer sind
  eingerichtet"). Die Zahlwörter liegen jetzt an einer Stelle, die auch die
  Kommandozeile benutzt.

- **»Das Archiv liegt in None«** auf der letzten Seite des Assistenten. Der
  Pfad darf leer sein; ein durchgereichtes Python-`None` durfte trotzdem
  nicht auf dem Bildschirm landen. Auf demselben Bild stand außerdem
  „0 Postfächer sind eingerichtet“, obwohl der Schritt davor drei zeigte —
  das Bilderwerkzeug rief die Seiten einzeln auf, statt sie der Reihe nach
  zu durchlaufen.

- **Ein Bild in der Windows-Anleitung zeigte etwas anderes als seine
  Beschreibung** — angekündigt war die Abschlussseite des Assistenten, zu
  sehen war der Willkommensbildschirm. Beim Aufnehmen war dasselbe Fenster
  zweimal gespeichert worden.

### Geändert

- **Der Sicherungsdialog schlägt jetzt einen Ordner vor.** Wer das Häkchen
  bei der regelmäßigen Sicherung setzte und auf „Übernehmen" ging, bekam
  „Bitte einen Ordner für die Sicherungen wählen" — eine Fehlermeldung für
  einen leeren Zustand, den der Dialog selbst hergestellt hatte.

  Vorgeschlagen wird zuerst ein Cloud-Ordner, dann eine externe Platte,
  dann ein anderes Laufwerk. Der Benutzerordner nie: Er liegt auf derselben
  Platte wie in aller Regel das Archiv. Findet sich gar nichts auf einer
  anderen Platte, bleibt das Feld leer — eine Sicherung neben dem Original
  geht mit ihm zusammen verloren, und ein Vorschlag, der dem
  fettgedruckten Rat direkt darunter widerspricht, wäre schlimmer als
  nichts. Eine bereits getroffene Wahl wird nie überschrieben.

- **Die Doku nannte Abrufabstände, die es nicht gibt.** In
  `zeitsteuerung.md` stand „Wählbar sind 10, 30, 60 oder 90 Minuten", in der
  Übersichtsgrafik „alle 10–90 Minuten". Tatsächlich stehen in der
  Oberfläche alle 15 Minuten, alle 30 Minuten, stündlich, alle 4 Stunden und
  einmal am Tag zur Wahl — weder 10 noch 90 kamen je vor. Die Angaben
  stammten aus einem früheren Entwurf. Ein Test vergleicht die Doku jetzt
  mit der tatsächlichen Liste.

- **»? (2)« im Fristendialog** stand für Mails, deren Datum sich nicht lesen
  ließ — wer es sah, wusste nicht, ob das Programm etwas nicht konnte oder ob
  es ein Jahr gibt, das so heißt. Jetzt steht dort „ohne Datum", am Ende der
  Aufzählung statt alphabetisch zwischen den Jahren.

- **Die Bilder in der Anleitung haben Beschreibungen bekommen.** Vorher
  stand als Alternativtext meist nur eine Überschrift — „Willkommen“,
  „Fertig“, „Handbuch“. Ein Vorleseprogramm gab damit nichts von dem
  wieder, was auf dem Bild steht. Ein Test achtet jetzt darauf, und
  gleichzeitig darauf, dass kein eingebundenes Bild fehlt und keines
  unbenutzt herumliegt.

- **Das im Dialog eingetippte Passwort ging verloren** — und daraus wurde
  eine Sackgasse. In der Postfachliste blieb das Feld leer; beim
  Weitergehen kam „Für dieses Postfach fehlt noch das Passwort" mit den
  Knöpfen *Erneut versuchen* und *Dieses Postfach auslassen*. Wer
  auslassen wählte, bekam „Kein Postfach gewählt" und kam ebenfalls nicht
  weiter; wer ankreuzte, landete wieder bei der Passwortfrage.

  Ursache war eine Methode, die die angelegte Zeile nicht zurückgab —
  der Aufrufer hatte damit nichts, wohin er das Passwort hätte schreiben
  können.

- **»Ohne Prüfung übernehmen« stand schon vor dem Verbindungstest da.**
  Solange „Übernehmen" ausgegraut ist, war er der einzige anklickbare Weg
  nach vorn — und damit lag der ungeprüfte Weg näher als der geprüfte. Er
  erscheint jetzt erst nach einem gescheiterten Versuch; wer den Test
  nicht bestehen kann, sieht vorher, woran es liegt.

- **Ein Archiv ohne Postfach ließ sich nicht anlegen.** Der Assistent
  bestand auf mindestens einem und begründete das mit „Ohne Postfach gibt
  es nichts zu archivieren". Das stimmt nicht: Wer ein Archiv anlegt, um
  ein Thunderbird-Profil oder eine Sicherung hineinzulesen, braucht
  keins. Jetzt fragt MailBurg statt zu verbieten — mit „Nein" als
  Vorgabe, damit niemand versehentlich durchrutscht.

- **Ein umbenannter IMAP-Ordner wurde zweimal geführt.** Wird aus
  „Kunden" ein „Kunden 2025", war der Höchststand für den neuen Namen
  null: Der ganze Ordner wurde erneut durchlaufen, jede Mail bekam einen
  zweiten Fundort, und im Ordnerbaum stand der alte Name als Geist
  weiter. Verloren ging dabei nichts — die Ablage ist inhaltsadressiert,
  doppelt lag keine einzige Datei —, aber das Journal wuchs ohne Not: bei
  einem Ordner mit fünftausend Mails um fünftausend Einträge.

  Erkannt wird es an der `UIDVALIDITY`, die beim Umbenennen gleich
  bleibt. Nur bei genau einem verschwundenen und genau einem neuen
  Ordner — zwei Ordner können dieselbe Kennzahl tragen, und ein falsch
  zusammengeführter Ordner wäre schlimmer als ein doppelt gelesener.

### Hinzugefügt

- **Anmeldung per OAuth2.** Microsoft nimmt seit dem 16. September 2024
  (private Konten) beziehungsweise 1. Oktober 2022 (Exchange Online) kein
  Passwort mehr an — auch kein App-Kennwort. Ohne OAuth2 ließen sich diese
  Postfächer überhaupt nicht abrufen.

  Über `mailburg konten anmelden` oder den Knopf **Anmelden …** in der
  Postfachverwaltung. Der Browser öffnet sich, danach erneuert MailBurg
  den Zugriff selbsttätig — auch beim Abruf im Hintergrund.

  **MailBurg bringt keine eigene Anwendungskennung mit.** Google verlangt
  für den vollen Postfachzugriff ein jährlich zu wiederholendes
  Sicherheitsaudit durch ein zugelassenes Labor; für ein quelloffenes
  Programm ohne Einnahmen ist das nicht tragbar. Sie registrieren deshalb
  eine Anwendung auf Ihren Namen — bei Microsoft kostenlos und in fünf
  Minuten. Die Anleitung dazu ist [docs/oauth2.md](docs/oauth2.md).

  Öffentlicher Client mit PKCE, kein Geheimnis: Ein Programm auf fremden
  Rechnern kann nichts geheim halten. Die Marken liegen im Schlüsselbund,
  nie in einer Datei — ein Erneuerungs-Token ist auf Monate hinaus ein
  Vollzugang zum Postfach.

  **Ungeprüft an einem echten Konto.** Der Ablauf ist gegen einen
  nachgebauten Anbieter durchgespielt, PKCE gegen RFC 7636 gegengerechnet
  — aber niemand hat sich damit bisher bei Microsoft oder Google
  angemeldet. Wer der erste ist: Rückmeldung erwünscht.


- **Entwurf einer Verfahrensdokumentation nach GoBD.** Über *Archiv →
  Verfahrensdokumentation …* oder `mailburg verfahrensdoku`. MailBurg
  füllt, was es selbst weiß — Fassung, Ablageort, Verfahren, Postfächer,
  Zeitpläne, Bestandszahlen. Alles Organisatorische bleibt als sichtbare
  Lücke stehen, mit `[BITTE ERGÄNZEN]` ausgezeichnet.

  Das ist Absicht: Eine Dokumentation, die vollständig aussieht und es
  nicht ist, wäre schlimmer als gar keine — sie fällt erst in der Prüfung
  auf, und dann ist keine Zeit mehr. Im Text steht deshalb auch, was
  MailBurg *nicht* leistet: dass keine Software GoBD-konform sein kann
  und dass die Hash-Kette neu berechenbar ist, wer Zugriff auf das
  Archiv hat.

- **Auskunft nach Art. 15 DSGVO.** Fragt jemand, was über ihn gespeichert
  ist, stellt MailBurg alle Nachrichten zusammen, in denen er vorkommt,
  und packt sie als ZIP — mit einem Begleitblatt, das Herkunft, Zeitraum
  und Verarbeitungszweck nennt. Über *Archiv → Auskunft nach DSGVO …*
  oder `mailburg auskunft`.

  **Herausgegeben wird von einem Menschen.** Zwei Dinge kann kein
  Programm entscheiden, und beide stehen deshalb im Begleitblatt: In
  denselben Nachrichten stehen oft Daten Dritter — Adressen im
  Verteiler, Namen im Text, Unterschriften in Anhängen —, und nach
  Art. 15 Abs. 4 darf die Kopie deren Rechte nicht beeinträchtigen. Und
  gesucht wird nach genau einer Adresse; wer unter mehreren schreibt,
  taucht nur unter der gesuchten auf.

  Kein PDF, sondern `.eml`: Eine Mail als PDF zu drucken heißt, sie zu
  verändern — Anhänge fallen weg, Kopfzeilen verschwinden. Der Vorgang
  wird im Journal vermerkt, weil Art. 5 Abs. 2 verlangt, dass der
  Verantwortliche die Einhaltung nachweisen kann.

- **Einmal im Jahr fragt MailBurg nach abgelaufenen Fristen.** Ab dem
  1. Mai, und nur einmal je Kalenderjahr. Nicht ab dem 1. Januar, wenn
  die Fristen ablaufen: Eine Meldung, die bei jedem Öffnen erscheint,
  wird nach der dritten Wiederholung weggeklickt, ohne gelesen zu werden
  — und dann auch beim vierten Mal, wenn es darauf ankäme. Im Januar
  steckt man ohnehin im Jahresabschluss, und ob eine Betriebsprüfung den
  Ablauf hemmt, weiß man im Frühjahr eher.

  **Auch im Privatarchiv, dort aber mit anderem Ton.** Es gibt keine
  Fristen, also zeigt MailBurg nur, was älter als zehn Jahre ist, und
  sagt ausdrücklich dazu, dass Alter kein Grund zum Löschen ist. Bei
  privater Post sagt das Datum wenig darüber, was einem wichtig ist —
  eine Nachricht von jemandem, den es nicht mehr gibt, wiegt schwerer
  als die von gestern.

  Zehn Jahre und nicht sechs: Sechs ist die Handelsbrieffrist und hat in
  einem Privatarchiv nichts zu suchen. Post von vor sechs Jahren ist oft
  noch in Gebrauch — Versicherungspolicen, Garantien, Kaufbelege.

  Dazu `mailburg faellig` für dieselbe Auskunft auf der Kommandozeile.
  Gelöscht wird in keinem Fall etwas von selbst.

- **Aufbewahrung festlegen, aus der Trefferliste heraus.** *Post →
  Aufbewahrung festlegen …* ordnet die gerade gefundenen Mails ein. Das
  Fenster zeigt vorher, wie viele betroffen sind und was die Wahl
  bedeutet — „8 Jahre lang vor dem Löschen geschützt" statt bloß
  „Buchungsbeleg". Nur im Geschäftsarchiv; ein Privatarchiv kennt keine
  Fristen, und ein Menüpunkt, der dort nichts bewirkt, wäre eine
  Einladung, sich über etwas Gedanken zu machen, das keine Rolle spielt.

- **`mailburg einstufen` ordnet Mails aufbewahrungsrechtlich ein.** Das
  Rechenwerk stand seit dem 25. August und war getestet — aber es gab
  keinen Weg, einer Mail eine Kategorie *zuzuweisen*. Der Index hatte die
  Spalte, die Suche kannte `kategorie:`, die Löschsperre fragte sie ab,
  und niemand konnte sie setzen.

  Eingestuft wird über einen Suchausdruck, nicht Mail für Mail: Wer ein
  Archiv einordnet, hat hunderte Belege vor sich. „Alles von der
  Steuerkanzlei ist Buchungsbeleg" ist eine Regel, die sich schreiben
  lässt. Ohne `--wirklich` wird nur gezeigt, was geschähe — eine
  Einstufung verlängert Fristen und lässt sich nicht formlos zurücknehmen.

  Jeder Vorgang wandert als `classify` ins Journal, mit vorheriger und
  neuer Kategorie: Für ein Geschäftsarchiv ist „wer hat wann was wozu
  erklärt" Teil der Verfahrensdokumentation.

  Die Wirkung ist belegt: Eine Mail von Anfang 2019 in einem deutschen
  Geschäftsarchiv ist als Buchungsbeleg bis Ende 2027 gesperrt, als
  Handelsbrief bereits frei, als privat jederzeit löschbar.

### Geändert

- **Menüpunkte, die nur zu einer Archivart passen, sind ausgegraut statt
  ausgeblendet.** Ein verschwundener Eintrag lässt niemanden wissen, dass
  es die Funktion gibt — wer sie einmal braucht, sucht sie im falschen
  Programm. Ein grauer Eintrag zeigt sie und sagt im Statustext, warum er
  hier nicht gilt.

- **`[oberflaeche]` bringt jetzt den Schlüsselbund mit.** Wer nur die
  Oberfläche installierte, bekam ein Programm, das Postfächer einrichten
  und abrufen kann, aber kein Passwort behält — `keyring` steckte allein
  im Zusatz `imap`. Ein Assistent, der nach Passwörtern fragt und sie dann
  vergisst, ist schlimmer als einer, der gar nicht erst fragt.

  Die Meldung dazu unterscheidet nun auch die beiden Ursachen: fehlendes
  Paket oder fehlender Speicher auf diesem System. »Auf diesem Rechner ist
  kein Schlüsselbund erreichbar« war im ersten Fall falsch — der Rechner
  hat einen, MailBurg wurde nur ohne den passenden Zusatz installiert.

- **Die Zusätze stehen jetzt in der Anleitung.** Weder `[oberflaeche]` noch
  `[imap]` wurden irgendwo erwähnt; wer nicht `install.sh` benutzte, kam
  von selbst nicht darauf.

- **`mailburg konten zuordnung` zeigt Archivnamen statt Kennungen** und
  gruppiert nach Archiv. Vorher stand je Postfach eine Zeile mit
  `c89fdf58-7ec8-4804-af89-915b71440b7b` – für einen Menschen keine
  Information. Die Frage lautet »was landet in meinem Geschäftsarchiv?«,
  und genau diese Zuordnung entscheidet über zehnjährige
  Aufbewahrungsfristen.

### Behoben

- **Eine Sicherung an den falschen Ort blieb unbemerkt.** Schreibt der
  Zeitplan nach `/mnt/…/Storage-Box/` und ist das ein Einhängepunkt ohne
  eingehängten Datenträger, dann existiert der Ordner trotzdem – leer, auf
  der Systemplatte. MailBurg legte den Rest mit `mkdir -p` an, packte
  hinein und meldete Erfolg. Aufgefallen wäre das erst, wenn man die
  Sicherung braucht; bis dahin läuft der Zeitplan Monat für Monat.

  MailBurg legt jetzt eine Marke (`.mailburg-sicherungsziel`) im
  Zielordner ab. Fehlt sie in einem leeren oder fehlenden Ordner, bricht
  der Zeitplan ab, statt ins Leere zu schreiben – mit Rückgabewert 1,
  damit systemd und die Aufgabenplanung den Fehlschlag zeigen. Von Hand
  gestartet darf weiterhin angelegt werden: Wer danebensteht, richtet
  gerade ein. Ordner mit vorhandenen Sicherungen werden nicht abgewiesen,
  sondern nachträglich ausgezeichnet.

- **Eine verschwundene Platte endete in einem Python-Traceback.** Wird
  eine externe Platte abgezogen, während MailBurg schreibt, sah der
  Anwender einen Wall aus Zeilen — ohne Antwort auf die einzige wichtige
  Frage: Ist mein Archiv jetzt kaputt?

  Es ist nicht kaputt, und das steht jetzt dort. Nachgestellt wurde es
  mit einem Import von 3.000 Mails, mitten im Lauf unterbrochen: 1.000
  Mails abgelegt, Hash-Kette unversehrt, Journal und Ablage stimmen
  überein. Die Reihenfolge Ablage → Journal → Index hält.

- **»Nicht auf dieselbe Platte wie das Archiv« war nur ein Ratschlag.**
  Der Satz stand im Einrichtungsfenster, geprüft wurde er nie. Jetzt sagt
  MailBurg es, wenn Sicherung und Archiv auf demselben Datenträger lägen.
  Kein Abbruch – es gibt Aufbauten, in denen das gewollt ist.

## [0.10.0] – 2026-08-28

### Hinzugefügt

- **Die Suche kennt jetzt deutsche Schreibweisen.** »Bahnhofstrasse« findet
  »Bahnhofstraße«, »mueller« findet »Müller«. Bisher nicht: Der Index legt
  Wörter zwar ohne Umlautpunkte ab, weshalb »muller« schon immer »Müller« fand
  – aber das **ß** blieb stehen, und die Umschreibung mit e war ihm fremd.

  In der Schweiz gibt es überhaupt kein ß, dort schreibt jeder »ss«. Bei einem
  Programm, das Aufbewahrungsfristen für DE, AT *und* CH kennt, ist das keine
  Kleinigkeit.

  Lösen lässt sich das nicht im Index – SQLite kann es nicht. Die Suchanfrage
  fächert deshalb selbst auf: aus `strasse` wird `strasse OR straße`. Dass
  dabei auch Unsinn entsteht (aus »Steuer« wird »Steür«), schadet nicht: Solche
  Varianten finden schlicht nichts.

  Groß- und Kleinschreibung war und ist der Suche gleichgültig, auch bei
  Umlauten.

- **Der regelmäßige Abruf lässt sich jetzt auch unter Windows einstellen.**
  Bisher stand dort ein grauer Kasten: „Unter Windows richtet MailBurg den
  regelmäßigen Abruf noch nicht selbst ein." Wer die Windows-Fassung benutzt,
  musste also täglich von Hand abrufen – und ein Archiv, das man von Hand
  füttern muss, wird nach zwei Wochen nicht mehr gefüttert. Dann fehlt Post,
  und gemerkt hat es niemand.

  MailBurg legt nun eine Aufgabe im Ordner „MailBurg" der
  Windows-Aufgabenplanung an, je Archiv eine eigene. Ohne Verwaltungsrechte,
  sichtbar und löschbar wie jede andere Aufgabe. Dasselbe gilt für die
  regelmäßige Sicherung.

  Der Umweg über eine XML-Beschreibung statt über die Schalter von `schtasks`
  hat einen Grund: Nur so lässt sich `StartWhenAvailable` setzen – das
  Gegenstück zu systemds `Persistent=true`. Ohne das fällt eine tägliche
  Sicherung schlicht aus, wenn der Rechner zur fraglichen Zeit ausgeschaltet
  war, und zwar stillschweigend.


- **Die Farbpalette steht jetzt geschrieben** – in `assets/farben.md` zum
  Nachlesen und in `mailburg/farben.py` als Werte, samt Kontrastrechnung nach
  WCAG 2.1. `tests/test_farben.py` prüft die Paarungen, die tatsächlich
  vorkommen. Beide Dateien sind zum Kopieren in andere Projekte gedacht; diese
  Palette gilt seit dem 2026-08-28 für alle.
- **`GRAU_LEISE` (`#667080`)** für zurückgenommenen Text auf hellem Grund.
  `GRAU_MITTE` (`#97a1ad`) taugt nur auf dunklem – siehe oben.


- **Hilfe → Info** nennt Urheber, Fassung und die Wege für
  Fehlermeldungen.
- **Dokumente mit auffällig wenig Text** werden nach der Erkennung
  benannt. Erledigt heißt nicht gelesen.
- **`texterkennung --nochmal`** versucht aufgegebene Dokumente erneut –
  nötig, wenn die Erkennung selbst besser geworden ist.
- **Beim Öffnen eines Archivs** steht die jüngste Nachricht oben.



- **`mailburg konten zuordnen` und `mailburg konten zuordnung`** –
  Postfächer einem Archiv zuweisen und die Zuordnung ansehen.
- **`mailburg loeschen`** nimmt Mails eines Postfachs wieder aus dem
  Archiv. Der Trockenlauf ist die Voreinstellung, und entfernt wird nur,
  was ausschließlich an diesem Postfach hängt.

- **Derselbe Anhang wurde mehrfach durch die Texterkennung geschickt.**
  Ein Vertrag, der weitergeleitet und mehrfach beantwortet wurde, hängt
  an vielen Mails – aber es ist ein einziges Dokument. Am Geschäftsarchiv
  gemessen: 222 gelesene Dokumente mit 986 Seiten, davon 153 Dokumente
  mit 691 Seiten Abschriften. Siebzig Prozent der Rechenzeit. Verglichen
  werden jetzt die Bytes des Anhangs, und zwar über Läufe und Archive
  hinweg; in den Suchindex kommt der Text trotzdem für jede Mail einzeln.

- **Im Fortschrittsfenster fehlte Text.** Ein umbrechendes Etikett meldet
  Qt eine Höhe, die für eine angenommene Breite gilt, nicht für die
  tatsächliche. Sobald der Fortschrittsbalken Platz verlangte, nahm sich
  das Layout ihn beim Absatz darüber – der Text war nicht abgeschnitten,
  sondern weg.


- **`mailburg vorrat`** macht schon erkannten Text für künftige Läufe
  nutzbar. Für Bestände, die vor der Dublettenprüfung erkannt wurden:
  Der Text ist da, aber unter dem Schlüssel der Mail statt dem des
  Dokuments. Erkannt wird nichts neu.

### Geändert

- **Der Erkennungsdialog verspricht keine Dauer mehr.** Die Angabe war
  aus zwölf Sekunden je Dokument hochgerechnet; die Rechenzeit hängt aber
  an der Seitenzahl, und die sieht man einem PDF von außen nicht an. Eine
  Schätzung, die um ein Vielfaches danebenliegt, legt nahe, es laufe
  etwas falsch, sobald es länger dauert.

### Behoben

- **Bei jedem Aufruf eines Hilfsprogramms blitzte unter Windows ein
  Konsolenfenster auf.** `pdftoppm`, `pdftotext` und `tesseract` sind
  Konsolenprogramme; startet eine Anwendung mit Fenster sie, öffnet Windows
  jedes Mal eine Konsole. Bei der Texterkennung geschieht das mehrfach je
  Seite – über die Dauer eines Laufs dutzende Fenster, die sich vor alles
  andere schieben. Wer das sieht, hält das Programm für kaputt.

- **Die gepackte `MailBurg.exe` kannte ihre eigene Kommandozeile nicht.** Jedes
  Argument wurde als Archivpfad gedeutet: `MailBurg.exe abrufen --leise
  C:\Archiv` öffnete ein Fenster mit dem Archiv »abrufen«, fand keines und
  blieb mit einem Fehlerdialog stehen. Das traf auch den eingerichteten
  Zeitplan — er hätte alle 30 Minuten ein Fenster geöffnet, statt Post zu
  holen.

- **Der erste Abruf lief nach der Einrichtung nicht an.** Auf der
  Abschlussseite steht „Jetzt den ersten Abruf starten", angekreuzt. Man
  klickt Fertig, das Hauptfenster geht auf – und das Archiv bleibt leer. Erst
  F5 holte die Post.

  `main()` rief den Assistenten zwar auf, fragte sein `soll_abrufen` aber nie
  ab. Über *Archiv → Neues Archiv* hat es die ganze Zeit funktioniert; nur der
  Weg beim allerersten Start – der einzige, den ein neuer Anwender überhaupt
  geht – war der ungeprüfte.

- **In der Postfachliste des Assistenten schwebte die Beschreibung in der
  Mitte.** Ohne Dehnung am Ende verteilt Qt den freien Platz gleichmäßig auf
  alle Zeilen; bei einem einzigen Postfach stand der Name oben und seine
  Serveradresse eine Handbreit darunter.

- **Serverfehler standen in der Sprache des Betriebssystems.** Wer sich im
  Servernamen vertippte, bekam „[Errno -2] Name or service not known" zu
  lesen. Vier Fälle decken fast alles ab, was beim Einrichten schiefgeht –
  Name falsch, Port falsch, Server antwortet nicht, Passwort stimmt nicht –,
  und jeder bekommt jetzt einen Satz, der sagt, wo man nachsehen muss. Die
  ursprüngliche Meldung bleibt sichtbar.

- **Die Beschriftungen in der Übersichtsgrafik waren zu blass zum Lesen.**
  `assets/uebersicht.svg` setzte neun Textstellen bei 11,5 bis 13 Pixeln in
  `#97a1ad` auf weißen Grund – das sind 2,6 Kontrast, verlangt sind 4,5. Die
  Kastenrahmen lagen mit demselben Wert unter den 3,0, die WCAG für grafische
  Elemente fordert. Text steht jetzt in `#667080` (5,0), Rahmen in `#7f8a99`
  (3,5).

  Aufgefallen ist das nicht beim Hinsehen. Solche Werte sieht man einem
  Farbton nicht an – sie kamen ans Licht, als die Palette in ein anderes
  Projekt übernommen und dort erstmals nachgerechnet wurde.


- **Scans mit riesigen Seitenmaßen blieben stumm.** Eine Seite aus der
  iPhone-Kamera-App misst 4507 × 6681 Punkte statt 595 × 842 – bei 300
  dpi wären das 523 Megapixel, woran tesseract erstickt, ohne einen
  Fehler zu melden. Die Auflösung richtet sich jetzt nach der
  Seitengröße; für A4 und A3 ändert sich nichts.
- **Passwortgeschützte PDF** gaben sich als »kein Text erkannt« aus. Ein
  Dokument, das nach einem Kennwort verlangt, ist nicht kaputt – es ist
  zu, und der Unterschied gehört in die Meldung.
- **Im dunklen Thema verschwammen die Bereiche.** Zwischen
  Fensterhintergrund und Inhaltsbereich liegt ein Kontrastverhältnis
  von 1,15 – kein Farbproblem, sondern eine fehlende Kante. Gezeichnet
  werden jetzt Rahmen in der Systemfarbe, für alle Fenster.
  Platzhaltertexte werden im Dunkeln aufgehellt.


- **Postfächer wurden in jedes Archiv geholt.** Die Kontenliste galt für
  das ganze Programm, das Archiv aber nicht: Jedes »Abrufen« holte alle
  eingerichteten Postfächer in das gerade geöffnete Archiv. Wer
  geschäftlich und privat trennt, bekam in beiden denselben Bestand. An
  einem echten Aufbau aufgefallen: Von 9.866 Mails in einem
  Geschäftsarchiv gehörten 176 dorthin – die übrigen waren private Post
  und lagen damit unter zehnjährigen Aufbewahrungsfristen.

  Ein Konto führt jetzt die Kennungen der Archive, in die es gehört.
  Eine leere Liste heißt »noch nicht zugeordnet«, nicht »überall«: Nach
  dem Update ruft zunächst nichts mehr ab, und beide Wege sagen deutlich,
  warum.

- **Ein Abruf-Zeitplan für alle Archive.** Derselbe Denkfehler, an
  derselben Stelle übersehen – für die Sicherung gab es längst eine
  Einheit je Archiv. Das Einrichten des zweiten Zeitplans überschrieb
  den ersten; danach wurde nur noch ein Archiv beliefert.

## [0.9.0] – 2026-08-26

Vollständig und im Alltag erprobt – aber auf genau einem System.

Der dritte Tag war der erste im echten Betrieb, und dabei kam ein
Dutzend Fehler zutage, die keine Testsuite gefunden hätte: ein
eingefrorenes Fenster, eine Prüfschleife, die den Mailserver mit
Anmeldungen überzog, eine Fenstergeometrie, die unter Wayland nie
gespeichert wurde, zwei Zahlen für dieselbe Sache. Alle brauchten einen
Menschen, der das Programm benutzt.

Deshalb 0.9.0 und nicht 1.0.0. Eine 1.0 ist ein Versprechen – *das ist
fertig, darauf kannst du bauen* –, und bei einem Archivprogramm wiegt
das schwerer als anderswo: Was nicht geholt wurde, fällt erst Jahre
später auf. Die 1.0 wartet, bis MailBurg auf einem Rechner läuft, den
nicht sein Autor eingerichtet hat.

**Erprobt an:** zwei Archiven mit zusammen 19.154 Mails, sieben
IMAP-Postfächern samt Proton Bridge, 12.436 Mails aus einer
Thunderbird-Sicherung, 310 Seiten Texterkennung, zwei Sicherungen à
2,3 und 1,8 GB samt geprüfter Rückholung.

- **Grafische Oberfläche.** Einrichtungsassistent, Hauptfenster mit
  Postfachbaum, Trefferliste und Vorschau, Suchmaske (Strg+F). Startbefehl
  `mailburg-gui`, Menüeintrag unter Büroprogrammen.
- **`mailburg abgleich`** belegt vor dem Aufräumen im Mailprogramm, dass alles
  vor einem Stichtag im Archiv liegt. Im Zweifel kein grünes Licht: Bei
  geändertem `UIDVALIDITY` oder einem Fehler bleibt der Befund offen.
- **Abruf im Hintergrund aus der Oberfläche.** Ankreuzfeld und Abstand von
  15 Minuten bis täglich, in der Abschlussseite und unter „Post → Abruf im
  Hintergrund …". MailBurg muss dafür weder geöffnet bleiben noch in den
  Autostart; nötig ist nur die Anmeldung, weil daran der Schlüsselbund hängt.
- **Bestand und letzter Abruf** stehen dauerhaft in der Statuszeile. Vermerkt
  wird erst ein durchgelaufener Abruf – ein Lauf, der an einem stummen Server
  scheitert, darf das Archiv nicht als aktuell ausweisen.
- **Taggenaue Suche** mit `seit:`, `bis:` und `am:`, wahlweise `26.08.2026`
  oder `2026-08-26`. Schrägstriche werden abgelehnt: `08/09/2026` ist hier der
  8. September und in den USA der 9. August, und diesen Irrtum bemerkt bei
  einer Suche im eigenen Archiv niemand.
- **Texterkennung für eingescannte PDF** über pdftoppm und tesseract, in
  Häppchen nach jedem Abruf statt in einem nächtlichen Lauf – nicht jeder lässt
  den Rechner über Nacht an.
- **Vorschlag statt Ausnahme bei Zertifikatsfehlern.** Läuft der Mailserver
  unter dem Namen eines Massenhosters, sieht MailBurg nach, für welchen Namen
  das Zertifikat gilt, und bietet ihn an. Danach ist die Verbindung vollständig
  geprüft – statt einer Ausnahme, die für immer bestehen bliebe.
- **Fenstergröße und Aufteilung** werden gemerkt, „Ansicht → Fenster auf
  Standard zurücksetzen" holt die Vorgabe zurück.

### Neu

- **Handbuch mit Kapiteln** (F1) statt zweier Meldungsfenster. Jeder Menüpunkt
  ist mit dem Wortlaut erklärt, mit dem er im Menü steht; ein Test liest die
  Punkte aus dem echten Menü, damit Programm und Handbuch nicht auseinander
  laufen.
- **Der Weg zurück.** Doppelklick auf eine Nachricht öffnet sie in einem
  eigenen Fenster. Über die rechte Maustaste lässt sie sich in den Posteingang
  eines frei gewählten Postfachs zurücklegen – auch in ein anderes als das
  ursprüngliche, denn das gibt es vielleicht nicht mehr – oder als
  `.eml`-Datei speichern. Zurückgelegt wird bytegenau, mit dem
  ursprünglichen Versanddatum und als ungelesen, damit die Nachricht im
  Mailprogramm auffindbar ist.
- **Sortierbare Trefferliste.** Klick auf den Spaltenkopf sortiert, nochmal
  klicken dreht um – sortiert wird im Index, nicht in der geladenen Liste.
  Ein ⇅ zeigt, welche Spalten sich sortieren lassen.
- **Postfächer lassen sich anordnen**, mit der Maus oder über Strg+Auf/Ab.
- **Bestand und letzter Abruf** stehen dauerhaft in der Statuszeile.
- **Kalender für den Zeitraum** in der erweiterten Suche.
- **[Postfach entlasten](docs/postfach-entlasten.md)** – die Anleitung zum
  eigentlichen Zweck: nachweisen, dass alles im Archiv ist, und erst dann beim
  Anbieter aufräumen lassen.


- **IMAP-Abruf.** Mails werden direkt aus dem Postfach geholt, für beliebig
  viele Konten. Das Postfach bleibt dabei unangetastet: Ordner werden nur
  lesend geöffnet (`EXAMINE`) und Mails mit `BODY.PEEK[]` geholt, damit
  ungelesene Post ungelesen bleibt.
- **Inkrementeller Abruf.** Nach dem ersten Lauf wird nur noch geholt, was
  dazugekommen ist. Der Höchststand wird nicht mitgeschrieben, sondern aus dem
  Archiv abgelesen – so ist ein Abbruch mitten im Ordner folgenlos. Ändert der
  Server seinen `UIDVALIDITY`-Wert, wird der Ordner vollständig neu gelesen.
- **Vormerkung gescheiterter Mails.** Eine Nachricht, an der sich MailBurg
  verschluckt, wird notiert und beim nächsten Lauf erneut angefordert. Ohne das
  zöge der Höchststand an ihr vorbei und sie fehlte für immer im Archiv, ohne
  dass es jemand bemerkte.
- **Kontenverwaltung** mit `konten liste`, `konten hinzufuegen`,
  `konten entfernen` und `konten pruefen`. Passwörter liegen im Schlüsselbund
  des Betriebssystems, nie in einer Konfigurationsdatei; in der Kontenliste
  steht nur, wo ein Postfach liegt und wie es heißt.
- **Ordnernamen im abgewandelten UTF-7** nach RFC 3501 werden aufgelöst, sodass
  aus `Entw&APw-rfe` wieder „Entwürfe" wird. Fremde Trennzeichen werden auf `/`
  vereinheitlicht.
- **Sonderordner bleiben draußen.** Papierkorb, Spamverdacht und Entwürfe nach
  Namen und nach den Merkmalen aus RFC 6154. Bei Gmail auch »Alle Nachrichten«,
  das sonst jede Mail ein zweites Mal ins Journal brächte.
- **Befehl `abrufen`**, geeignet für die Zeitsteuerung, mit `--konto`,
  `--ordner` und `--voll`.
- **64 weitere Tests**, darunter ein nachgebildeter IMAP-Server. Geprüft wird
  auch die Eigenheit aus RFC 3501, dass `UID n:*` immer mindestens die höchste
  UID liefert – wer das übersieht, holt bei jedem Lauf dieselbe Mail erneut.

- **Einrichtung mit einem Aufruf.** `install.sh` für Linux und macOS,
  `install.ps1` für Windows. Beide legen eine eigene Python-Umgebung im
  Benutzerverzeichnis an, richten den Befehl `mailburg` ein und brauchen keine
  Administratorrechte. `--zeitsteuerung` richtet den nächtlichen Abruf ein
  (systemd-Timer beziehungsweise Aufgabenplanung), `--entfernen` baut alles
  wieder ab – das Archiv bleibt dabei unangetastet.
- **`pyproject.toml`**, damit `pip install .` funktioniert und der Befehl
  `mailburg` entsteht. Der Kern bleibt ohne Fremdpakete; `keyring`, `pypdf` und
  `zstandard` sind Kür und einzeln zuschaltbar.
- **[docs/](docs/README.md)** mit Anleitungen zu Postfächern (samt
  App-Passwörtern der großen Anbieter), Zeitsteuerung auf allen drei Systemen
  und MailBurg unter Windows.
- **Die Einrichtung läuft in der CI wirklich durch**, auf Linux, Windows und
  macOS: einrichten, Archiv anlegen, wieder abbauen – und die Prüfung, dass das
  Abbauen das Archiv verschont.

### Geändert

- **Datumsangaben folgen der Systemsprache** statt dem Speicherformat. Die
  Trefferliste zeigte `2026-08-26`, die Vorschau darunter `25.08.2026`.
  Jahreszahlen bleiben dabei vierstellig – in einem Archiv stünden Post von
  1998 und Post von 2098 sonst beide als „98" da.
- **Die Postfachliste zeigt die Mailadresse** statt des frei gewählten Namens,
  samt Gesamtzahl je Postfach.
- **Übergangene Postfächer werden nicht mehr aufgezählt.** Der Hinweis nannte
  Mailadressen – eine Zeile, die man versehentlich mit einem Bildschirmfoto
  weitergibt, und was das Mailprogramm kennt, gehört nicht zwangsläufig hierher.

- `importieren()` übergibt dem Fehler-Rückruf jetzt die ganze Nachricht statt
  nur ihren Ordner. Der IMAP-Abruf braucht die UID, um die gescheiterte Mail
  vormerken zu können.

### Behoben

- **Mails, die nur als HTML vorliegen, wurden zur Textwurst.** Bei Proton ist
  das der Regelfall. Die Umwandlung nach Text fasste allen Leerraum zu
  Leerzeichen zusammen, Zeilenumbrüche eingeschlossen – richtig für den
  Suchindex, falsch für die Anzeige. Wirkt ohne Neuimport, weil die Vorschau
  die Nachricht ohnehin frisch aus den Rohdaten zerlegt.

- **Die Postfachliste addierte Fundorte statt Mails.** Bei Proton trägt jede
  Nachricht neben ihrem Ordner noch Etiketten, und jedes Etikett ist ein
  weiterer Fundort. Der Baum meldete 2.877, die Statuszeile 2.078 – eine der
  beiden Zahlen gab es nicht.

- **Die Spalten der Trefferliste standen nach dem Start zusammengedrängt.**
  Wiederhergestellt wurde ein gespeicherter Zustand, der auch die damalige
  Breite der Tabelle festhält; angewandt auf ein Fenster, das seine Größe
  noch nicht hat, ergibt das die Breiten von damals.

- **`archiviert:` nahm nur die ISO-Schreibweise**, obwohl Datumsangaben sonst
  der Systemsprache folgen.

- **Die Oberfläche fror bei der Einrichtung ein.** Die Anmeldeprobe lief
  richtig im Hintergrund, ihre Antwort wurde aber über ein Lambda
  entgegengenommen. Einem Lambda kann Qt keinen Faden zuordnen und ruft es
  deshalb sofort auf – im Arbeitsfaden. Die Zeilen darunter fassten Widgets an
  und öffneten Dialoge. Für den Anwender ließ sich das Fenster noch verschieben
  (das macht der Fenstermanager), aber innen ging nichts mehr: Ein modaler
  Dialog, im falschen Faden entstanden, schluckte jede Eingabe, ohne je
  sichtbar zu werden.

- **Die Kontenseite prüfte endlos im Kreis.** `validatePage` prüft nebenläufig,
  sagt deshalb erst Nein und schickt die Seite selbst weiter, sobald alle
  Antworten da sind – was `validatePage` erneut aufrief. Prüfen,
  weiterschicken, prüfen. Sichtbar als flackernde Zustandsspalte; unsichtbar
  bekam der Mailserver bei jedem Umlauf neue Anmeldungen.

- **Gescheiterte Verbindungen blieben offen.** Schlug die Anmeldung fehl, wurde
  die halbfertige Verbindung nie geschlossen – drei abgelehnte Anmeldungen,
  drei tote Verbindungen zum Server, die erst mit dem Programm verschwanden.

- **Wer einen Teil seiner Postfächer ausließ, kam nicht weiter.** Weitergehen
  war nur erlaubt, wenn *alle* gefundenen Postfächer eingerichtet waren – bei
  acht Postfächern und zweien, die man bewusst überspringt, also nie.

- **MailBurg fragte nach Passwörtern, die im Schlüsselbund lagen.** Ein
  eingerichtetes Postfach zeigt sein Passwort nicht im Eingabefeld; die Seite
  schaute nur aufs leere Feld und hielt es für vergessen.

- **Der Rat, die Sperrdatei zu löschen, kam auch während eines Abrufs.**
  Meistens hält sie kein Absturz, sondern der geplante Abruf im Hintergrund.
  Wer dem Rat folgte, hatte zwei Läufe gleichzeitig am selben Journal – genau
  das, wovor die Sperre schützt. Die PID stand längst in der Datei, sie wurde
  nur nicht ausgewertet.

- **MailBurg stand zweimal im Anwendungsmenü**, unter Büroprogrammen und unter
  Dienstprogrammen: zwei Hauptkategorien im Desktop-Eintrag.

- **Zustandsfarben waren im dunklen Thema kaum lesbar.** „Anmeldung
  gescheitert" erreichte ein Kontrastverhältnis von 2,7 statt der geforderten
  4,5 – ausgerechnet die Meldung, deren Übersehen bedeutet, dass ein Postfach
  stillschweigend nicht archiviert wird.

- **Das Merken des Archivs löschte die gemerkte Fenstergröße.** Die
  Einstellungsdatei wurde jedes Mal komplett neu geschrieben.

- **Unter Windows lief MailBurg überhaupt nicht.** Das Journal zwingt seine
  Einträge mit `fsync` auf die Platte und öffnete die Datei dafür nur lesend.
  POSIX erlaubt das, Windows nicht – dort scheiterte jeder Aufruf mit
  „Bad file descriptor". Weil schon das Anlegen eines Archivs dort vorbeikommt,
  war kein einziger Vorgang möglich. Aufgefallen ist es lange nicht, weil die
  CI zwar unter Windows lief, ihre roten Ergebnisse aber in einer Matrix aus
  dreizehn Jobs untergingen.

- **Die Sperrdatei konnte unlesbar werden.** Sie wird ausdrücklich als UTF-8
  gelesen, entstand aber in der Kodierung des Systems – cp1252 unter Windows,
  ASCII bei `LC_ALL=C`. Auf einem Rechner mit Umlaut im Namen ging damit der
  Hinweis verloren, wo das Archiv gerade geöffnet ist.

- **Der Verursacher einer Löschung fehlte unter Windows.** Der Grabstein las den
  Benutzernamen aus `$USER`; diese Variable gibt es nur unter Unix, unter
  Windows heißt sie `USERNAME`. Im Protokoll eines Geschäftsarchivs stand
  deshalb „unbekannt" – wer gelöscht hat, gehört dort aber hin. Jetzt über
  `getpass.getuser()`.

## [0.1.0] – 2026-08-25

Erste Fassung. Der Unterbau steht; Oberfläche und IMAP fehlen noch.

### Neu

- **Archivformat.** Ein Archiv ist ein Verzeichnis mit `archive.json`, `mail/`
  und `meta/`. Jede Mail liegt als einzelne, gepackte Datei, benannt nach dem
  SHA-256 ihres Inhalts, sortiert nach Monat.
- **Bytegenaue Ablage.** Mails werden unverändert gespeichert – keine
  geglätteten Zeilenenden, keine reparierten Kopfzeilen. Damit bleibt eine
  DKIM-Signatur prüfbar.
- **Journal mit Hash-Kette.** Jeder Eintrag trägt den Hash seines Vorgängers.
  Nachträgliche Änderungen, entfernte Einträge und untergeschobene Mails fallen
  bei der Prüfung auf.
- **Grabsteine statt Löschen.** Der Inhalt verschwindet, der Vorgang bleibt
  protokolliert – mit Zeitpunkt, Verursacher und Grund.
- **Siegel** über den Stand des Journals, mit vorgesehenem Feld für einen
  Zeitstempel nach RFC 3161.
- **Zwei Betriebsarten.** Privatarchiv ohne Fristen, Geschäftsarchiv mit
  Hash-Kette, Fristenschutz und Protokoll.
- **Aufbewahrungsfristen** für Deutschland (6/8 Jahre), Österreich (7) und die
  Schweiz (10), gerechnet ab Ende des Kalenderjahres. Sonderfall BaFin
  berücksichtigt.
- **Suchindex** mit SQLite und FTS5, außerhalb des Archivs abgelegt und
  jederzeit vollständig daraus neu erzeugbar.
- **Zweiter Index über Dreizeichengruppen**, damit `betreff:rechnung` auch
  „Schlussrechnung" findet, und mit Umlautnormalisierung, damit `von:muller`
  auch „Müller" findet.
- **Deutsche Suchsprache**: `von:`, `an:`, `betreff:`, `text:`, `inhalt:`,
  `hat:anhang`, `typ:`, `jahr:`, `konto:`, `ordner:` sowie Ausschluss per `-`.
- **Mailquellen**: Thunderbird-Profile mit allen Konten und Ordnern, Maildir und
  MBOX-Dateien. Thunderbird-Profile werden auf allen drei Systemen selbst
  gefunden, auch bei Flatpak- und Snap-Installationen.
- **Sperrdatei**, damit nicht zwei Rechner gleichzeitig in ein Archiv in der
  Cloud schreiben.
- **Kommandozeile** mit `anlegen`, `importieren`, `suchen`, `pruefen`,
  `neuaufbau`, `siegel`, `info` und `suchhilfe`.
- **121 Tests**, darunter der Nachweis, dass eine Fälschung auch dann auffällt,
  wenn der Fälscher den Eigenhash mitrechnet.
- [RECHTLICHES.md](RECHTLICHES.md) zur Rechtslage in Deutschland, Österreich und
  der Schweiz.

[1.9.3]: https://github.com/Stephan-Lefty/MailBurg/compare/v1.9.2...v1.9.3
[1.9.2]: https://github.com/Stephan-Lefty/MailBurg/compare/v1.9.1...v1.9.2
[1.9.1]: https://github.com/Stephan-Lefty/MailBurg/compare/v1.9.0...v1.9.1
[1.9.0]: https://github.com/Stephan-Lefty/MailBurg/compare/v1.8.5...v1.9.0
[1.8.5]: https://github.com/Stephan-Lefty/MailBurg/compare/v1.8.4...v1.8.5
[1.8.4]: https://github.com/Stephan-Lefty/MailBurg/compare/v1.8.3...v1.8.4
[1.8.3]: https://github.com/Stephan-Lefty/MailBurg/compare/v1.8.2...v1.8.3
[1.8.2]: https://github.com/Stephan-Lefty/MailBurg/compare/v1.8.1...v1.8.2
[1.8.1]: https://github.com/Stephan-Lefty/MailBurg/compare/v1.8.0...v1.8.1
[1.8.0]: https://github.com/Stephan-Lefty/MailBurg/compare/v1.7.9...v1.8.0
[1.7.9]: https://github.com/Stephan-Lefty/MailBurg/compare/v1.7.8...v1.7.9
[1.7.8]: https://github.com/Stephan-Lefty/MailBurg/compare/v1.7.7...v1.7.8
[1.7.7]: https://github.com/Stephan-Lefty/MailBurg/compare/v1.7.6...v1.7.7
[1.7.6]: https://github.com/Stephan-Lefty/MailBurg/compare/v1.7.5...v1.7.6
[1.7.5]: https://github.com/Stephan-Lefty/MailBurg/compare/v1.7.4...v1.7.5
[1.7.4]: https://github.com/Stephan-Lefty/MailBurg/compare/v1.7.3...v1.7.4
[1.7.3]: https://github.com/Stephan-Lefty/MailBurg/compare/v1.7.2...v1.7.3
[1.7.2]: https://github.com/Stephan-Lefty/MailBurg/compare/v1.7.1...v1.7.2
[1.7.1]: https://github.com/Stephan-Lefty/MailBurg/compare/v1.7.0...v1.7.1
[1.7.0]: https://github.com/Stephan-Lefty/MailBurg/compare/v1.6.0...v1.7.0
[1.6.0]: https://github.com/Stephan-Lefty/MailBurg/compare/v1.5.2...v1.6.0
[1.5.2]: https://github.com/Stephan-Lefty/MailBurg/compare/v1.5.1...v1.5.2
[1.5.1]: https://github.com/Stephan-Lefty/MailBurg/compare/v1.5.0...v1.5.1
[1.5.0]: https://github.com/Stephan-Lefty/MailBurg/compare/v1.4.8...v1.5.0
[1.4.8]: https://github.com/Stephan-Lefty/MailBurg/compare/v1.4.7...v1.4.8
[1.4.7]: https://github.com/Stephan-Lefty/MailBurg/compare/v1.4.6...v1.4.7
[1.4.6]: https://github.com/Stephan-Lefty/MailBurg/compare/v1.4.5...v1.4.6
[1.4.5]: https://github.com/Stephan-Lefty/MailBurg/compare/v1.4.4...v1.4.5
[1.4.4]: https://github.com/Stephan-Lefty/MailBurg/compare/v1.4.3...v1.4.4
[1.4.3]: https://github.com/Stephan-Lefty/MailBurg/compare/v1.4.2...v1.4.3
[1.4.2]: https://github.com/Stephan-Lefty/MailBurg/compare/v1.4.0...v1.4.2
[1.4.0]: https://github.com/Stephan-Lefty/MailBurg/compare/v1.3.3...v1.4.0
[1.3.3]: https://github.com/Stephan-Lefty/MailBurg/compare/v1.3.2...v1.3.3
[1.3.2]: https://github.com/Stephan-Lefty/MailBurg/compare/v1.3.1...v1.3.2
[1.3.1]: https://github.com/Stephan-Lefty/MailBurg/compare/v1.3.0...v1.3.1
[1.3.0]: https://github.com/Stephan-Lefty/MailBurg/compare/v1.2.1...v1.3.0
[1.2.1]: https://github.com/Stephan-Lefty/MailBurg/compare/v1.2.0...v1.2.1
[1.2.0]: https://github.com/Stephan-Lefty/MailBurg/compare/v1.1.0...v1.2.0
[1.1.0]: https://github.com/Stephan-Lefty/MailBurg/compare/v1.0.1...v1.1.0
[1.0.1]: https://github.com/Stephan-Lefty/MailBurg/compare/v1.0.0...v1.0.1
[1.0.0]: https://github.com/Stephan-Lefty/MailBurg/compare/v0.12.0...v1.0.0
[0.12.0]: https://github.com/Stephan-Lefty/MailBurg/compare/v0.11.0...v0.12.0
[0.11.0]: https://github.com/Stephan-Lefty/MailBurg/compare/v0.10.0...v0.11.0
[0.10.0]: https://github.com/Stephan-Lefty/MailBurg/compare/v0.9.0...v0.10.0
[0.9.0]: https://github.com/Stephan-Lefty/MailBurg/compare/v0.1.0...v0.9.0
[0.1.0]: https://github.com/Stephan-Lefty/MailBurg/releases/tag/v0.1.0
