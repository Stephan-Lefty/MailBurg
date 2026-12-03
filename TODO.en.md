[Deutsch](TODO.md) | [English](TODO.en.md) | [Overview](README.en.md) | [Changelog](CHANGELOG.md) | [Guides](docs/README.md) | [MailBurg Server](docs/mailburg-server.md)

# TODO

A running list. Open items at the top. Finished items are not deleted but moved
down, with the date they were completed.

## Open

### From running the company archive

These came out of daily use since 2026-10-02 – a Windows Server 2025,
592,000 messages, six accounts, a fetch every thirty minutes. The full
story is in [CLAUDE.md](CLAUDE.md) (in German) under »Hier war
Schluss«.

**What most of them have in common:** they break nothing, they omit
something quietly. Not one would have surfaced on its own.

- [ ] **A message fetched by the service is missing its attachment
  text in the index.** The message is fully archived, the PDF opens –
  but not a word from it can be found. Measured: the same fetch by
  hand (`mailburg abrufen`) reports »Mit Anhangstext: 1 Mails«, and
  all four tools are on the machine PATH. That leaves the service
  environment itself (LocalSystem, process pool).

  **The most important open item**: an archive where scans stay
  unfindable fails at its job – and nothing about it looks wrong.

- [ ] **Backing up during a fetch produces a self-contradictory
  backup – and reports »chain intact«.** `sicherung.packen()` builds
  its file list first and packs `meta/` last, alphabetically. If a
  fetch runs meanwhile, its journal entry travels along, the message
  file does not. Proven on the object: the backup from 2026-10-02 is
  missing the files for entries 70763/70764, while the segment open at
  the time contains both.

  Until fixed: stop the service before backing up.

- [ ] **OCR keeps running in the wrong language instead of warning.**
  `winget install` installs tesseract without German language data;
  MailBurg then reports »OCR: yes« and, in small print, »using: eng«.
  The module header of `extract/ocr.py` says plainly »better not to
  recognise at all than to recognise wrongly« – the code does the
  opposite. Unchecked, 77,721 German invoices would have been read
  with the English model.

- [ ] **Rebuilding the index silently drops damaged messages.**
  Whatever cannot be parsed falls out of the index and appears in no
  report.

- [ ] **A repeatedly failing status report only shows up in the event
  log.** After setup it never arrived for three days (wrong sender
  address, rejected by the mail server), and nobody would have
  noticed – a failed fetch would have reached no one in that time.
  This belongs on the status page.

- [ ] **What ends up in the archive depends on the timing of the
  fetch.** A message received and deleted before the next run was
  never archived. That gap cannot be closed – but it has to be
  stated, or »complete« reads as more than it is.

- [ ] **The first page view of the day takes about 50 seconds in the
  browser**, every later one answers in fractions of a second.
  **Four explanations have been measured and ruled out:** the hit
  count (runs over a covering index), the virus scanner (the exclusion
  is in place), a large write-ahead log (there is none) and the
  duplicated sort key (0.1 ms either way).

  Next step: in the morning, before any other access, start the window
  first and the browser second. Both use the same index – the
  comparison says whether it is the data or the service.

- [x] **Messages dated in the future stick to the top of the hit
  list.** Fixed in 1.9.0 with a dedicated `sortdatum` column: the
  message date, but no later than the moment it was taken into the
  archive. A message cannot carry a date that lies after its own
  archiving.

  **Measured instead of built**, and that ruled out the obvious
  route: `ORDER BY MIN(date, now)` needs no column but renders every
  index useless – 78 ms instead of 0.15 across 600,000 rows. With a
  column and an index of its own it stays at 0.15 ms, and the two
  spam messages drop from ranks 1 and 2 to rank 12,001.

  The date on display stays the real one, and the messages stay
  findable.

- [x] **The status page sums message sizes with a full table scan.**
  Fixed in 1.9.0 with an index on `size`: SQLite then reads only the
  narrow index instead of every row with all its columns. Measured
  across 600,000 rows: 19 ms instead of 46 – and that is warm; on the
  first call of the day what counts is how many bytes come off the
  disk.

- [ ] **`info` computes disk usage with 590,000 stat calls.** That is
  why the command takes minutes while `pruefen` is done in seconds.
  And **`info` caps the account list at 40 lines** without saying that
  it truncated.

- [ ] **Waiting for the index lock looks like a hang.** A fetch stood
  still after its summary, at 0.8 minutes of CPU in thirty – it was
  not computing, it was waiting for the service, without a single line
  of output. Ctrl+C has no effect there, because the call sits deep
  inside SQLite.

- [ ] **`--ordner` does not override the exclusion list when
  fetching.** Naming a folder explicitly is a decision – that is how
  it works for reading from disk since 2026-09-07, but not for
  fetching. Two places, one updated, the other not.

- [ ] **Timestamps are shown in UTC instead of local time.** In
  several places of the output; in an archive that produces records, a
  time that is two hours off is more than cosmetic.

- [ ] **Log files on Windows are not searchable because of the code
  page.** The console writes in the OEM code page and `Tee-Object`
  passes it through – »Übergangen« becomes »▄bergangen«. On
  2026-10-07 that led to the false diagnosis »295,072 messages are
  lost«; the line had been there in every one of the eighteen runs.

- [ ] **A hard cap on documents makes `--budget` meaningless for
  OCR.** `BUDGET_DOKUMENTE = 30` limits every run; the reasoning in
  the comment comes from a measurement of seventeen seconds per
  document. Measured now: 3.9.

- [ ] **No OCR runs at night, although the machine is idle.** The
  service rests from 17:10 to 4:00 and nothing happens in that
  window – which is exactly when there would be room for the waiting
  scans.

- [ ] **How many scans are waiting can only be learned through a
  writing command.** There is no read-only way to ask; whoever wants
  to know starts a run.

- [ ] **Documentation changes bypass CI, although tests read the
  documentation.** `paths-ignore` excludes `**.md` – that is **every**
  Markdown file, not just `docs/**`: README, CHANGELOG, TODO and
  CLAUDE.md as well. The stated reason was »text does not change from
  a test run«. Eleven test files read the docs, and some check exactly
  these files.

  Measured on 2026-11-04: for the commit that brought this list up to
  date, not a single test ran.

- [ ] **The import summary does not count new locations.** A message
  that turns up in a second folder appears in no number – even though
  the location is journalled.

- [ ] **The loading hint in the browser says »searching« even while
  signing in.**

- [ ] **The exclusion list can only be changed from the command
  line.** Anyone using MailBurg through the window – almost
  everyone – cannot reach it.

- [ ] **The AppImage tests error out in the Windows run instead of
  being skipped.** Five tests execute the AppRun shell script; on
  Windows that ends in `WinError 193`. A missing `skipUnless`, not a
  program fault – but it adds to a run that is red anyway and
  therefore answers no questions.

- [ ] **The test suite is not green on Windows.** Measured in the
  broad run: 62 `WinError 32` messages, every one of them while
  cleaning up a `TemporaryDirectory` with an open SQLite file. A test
  problem, not a program fault – but it is why the `os.kill` bug went
  unnoticed for five weeks.

  The broad run has to be triggered by hand:

  ```bash
  gh workflow run Tests --ref main -f breit=true
  ```

### Only the right-hand column changes now (2026-12-03, evening)

- [x] **Every click reloaded the whole page – that was the root of
  all of it.** Stephan described it as the screen being switched off
  and on again for a fraction of a second: not easy on the eyes, and
  not professional-looking.

  The yardstick is MailStore, which the staff use in parallel: the
  list on the left stays put, the pane on the right is fixed, and
  only its content changes. The web interface now behaves the same
  way — a click swaps out just the `.vorschau`; nothing on the left
  is touched.

  **The links stay real links.** Ctrl-click, middle click, shift, no
  JavaScript, a failed fetch or an expired session — each one gets
  the full page as before. Only the plain left click is intercepted.

- [x] **Two follow-on bugs, both previously invisible.** The preview
  was missing `position: sticky` (since the day it existed), and the
  browser carried its scroll position over from the previous mail.
  Both only surfaced once the list stopped jumping. *A fix that
  exposes a flaw did not cause it — but to the user it looks the
  same.*

- [x] **The test driver checks the script by running it**, 17 cases
  with `node`. Rewritten rather than patched — and that turned up a
  bug in the driver itself: a stub element was missing a method, and
  one case promptly reported 0 instead of 1.

### The hit list jumped to the top when opening an attachment (2026-12-03)

- [x] **The attachment link was missing `download`.** Stephan: opening
  a PDF from the preview sent the list on the left back to the very
  top – with 595,000 messages and fifty hits per page, you then hunt
  for your place by hand.

  The browser treated the link as a navigation: it left the page,
  requested the attachment, received `Content-Disposition:
  attachment` and merely downloaded after all. **The trip was
  pointless, but the page had been through it.**

  *That this was the intent was written in our own script:* it shows
  »MailBurg sucht …« on every click on an internal link, **except one
  with `download`**. The exception was planned; the attachments
  simply never got the attribute – which is also why the hint
  flashed there for no reason.

  **Nothing about the behaviour changes:** an attachment always comes
  as a download anyway, the service sets `attachment` and
  `application/octet-stream`.

- [x] **And clicking a hit now keeps your place too – exactly.**
  Stephan's reason why an anchor alone is not enough: going through
  40 hits for one customer, he needs to see *which* mail he is on in
  order to take the next one. That needs neighbours in **both**
  directions; an anchor would pull the hit to the top.

  **Two layers:** without JavaScript the anchor, with JavaScript the
  exact position from `sessionStorage`. A browser without scripts
  loses the precision, not the function.

  **The reason uncovered a second flaw:** clicking the bottom-most
  visible hit returns it to the same spot – but clipped at the edge,
  with the highlight out of sight. The script therefore nudges it
  into view afterwards, with `block: "nearest"`. *Asking what would
  have yielded »yes, exactly«; asking why found more.*

  The script is checked by **running** it (`node`), not by searching
  the HTML – `tests/skript_ausfuehren.js`.

- [x] **»Save as file (.eml)« had the same flaw**, in both places
  the button appears. **Not** »Open in mail program«: that one
  deliberately serves `inline` so the operating system hands the
  message to Outlook or Thunderbird – a `download` there would have
  destroyed its very purpose. *A blanket fix would have broken one
  function to repair another.*

- [x] **Only the web interface is affected.** In the desktop version
  the hit list is a Qt widget that keeps its place. That is also the
  yardstick: anyone using both expects the browser to behave like
  the window.

- [x] **Asking back saved the fix.** Stephan's first description was
  ambiguous; instead of building, I stated how I had understood it.
  The answer described a different sequence – had I guessed, I would
  have touched only the hit rows and missed the attachment link, the
  very place he meant.

### The hit list was no longer sorted (2026-12-03)

- [x] **A regression from 1.9.0, unnoticed in production for two
  days.** Stephan: *»Warum sind bei der Suche die Mails nicht mehr
  chronologisch aufgeführt?«* – why are search results no longer in
  chronological order? Measured: of 595,701 messages, **221** had a
  sort date – exactly the ones fetched after the upgrade.

  **The cause is a quirk of Python's `sqlite3`:** it opens a
  transaction only before `INSERT`, `UPDATE` and `DELETE`, never
  before DDL. Reproduced – after `ALTER TABLE`, `in_transaction` is
  false; after the `UPDATE`, true. So the column was already
  committed while the backfill was still running; the service restart
  on 2026-12-01 fell into that window and rolled back the backfill
  only.

  **And the check looked at the column, not at its contents.** The
  column was there, so the backfill never ran again. A single abort
  was final – no error message, no second chance.

  **Fixed with a marker written inside the same transaction:** if it
  aborts, the column is gone too and everything runs again. *The
  marker, not the column, is the record.*

  **Backfilled the same evening**, with the service stopped:
  `(595702, 591645) 194 seconds`. That is the honest figure for the
  same work that looked like a hang on 2026-12-01 – it replaces the
  0.7 seconds from the toy dataset. *The lesson was never »quote no
  numbers«, but »quote no numbers from data that does not look like
  reality«.*

  **4,057 messages stayed without a sort date**, and rightly so: they
  carry no `Date:` header. Incidentally they prove, on the real
  thing, why the marker is needed – a check for »is the column
  empty?« would find 4,057 open rows on every start and fire off the
  194-second `UPDATE` again.

  **The lesson:** a migration that takes minutes has to treat being
  aborted as the normal case, not the exception. Nobody waits minutes
  in front of an apparently hung server without eventually pressing
  Ctrl-C – that is foreseeable and belongs in the design.

  **And that this time the check was a measurement**, not a reading
  of the source. Two numbers from the live database – `COUNT(*)` and
  `COUNT(sortdatum)` – settled in one go what the source could not
  show. Same lesson as 2026-12-02, applied a day later instead of
  four weeks later.

- [x] **Side finding: a failed index check left the database open.**
  If setup throws, no object remains for anyone to call `close()` on.
  On Windows an open SQLite file is locked – that is where the
  `WinError 32` on test-directory cleanup came from.

### From the second day of running the 1.9 series (2026-12-02)

Two releases, both from feedback – **neither from a test.**

- [x] **Preloading the search index warmed the wrong query.** It
  counted without the permission check; that check lives *inside*
  the query in MailBurg and attaches an `EXISTS` over the locations
  table to every row. Without a view, that table is never read.

  Measured across 595,480 messages: 7.7 ms without, 318 ms with the
  permission check, 0.1 ms for the hit list. **The list is cheap,
  the hit count is expensive** – it checks every row, while the list
  stops after fifty hits. On the company server that became 90
  seconds, while preloading reported 0.4.

  **That explains the finding from 2026-11-04.** The four
  explanations measured and refuted back then were all measured on
  the command line – where there are no users and therefore no
  permission check. Four weeks spent measuring the wrong query.
  *Measuring only beats guessing if you measure the right thing.*

- [x] **An existing archive had »Mailarchiv« appended** – turning
  `~/Archiv/E-Mails` into `~/Archiv/E-Mails/Mailarchiv`. Reported by
  joka63 from a fresh NixOS installation.

  **The heavier part was not in the report:** it made the reuse
  prompt unreachable, even though the wizard promises it on its first
  page. Anyone who missed this created a second, empty archive inside
  the full one and faced an interface without their mail.

  Stephan's judgement – »a bug that could trip up anyone« – was
  better than mine: I had pointed at the workarounds and overlooked
  what the result looks like to the user.

### From setting up on the company server (2026-12-01)

1.9.0 went out in the morning, was deployed on the company server at
noon – and the afternoon consisted of what went wrong doing so.
**All fixed in 1.9.1 the same day.**

- [x] **The migration locked the service without saying so.** Adding
  the sort column runs on the first start after the update and holds
  the database while it does. At 7.26 GB that takes minutes; the web
  interface reported »timed out«, the accounts »database is locked«,
  and from outside it looked like a broken server.

  **The number in the changelog was to blame.** It said »barely a
  second« – measured against a table with eight columns and 140 MB on
  a local NVMe. *A test corpus that does not look like reality does
  not measure it*, and passing on a number derived from one is worse
  than giving none: it invites updating during business hours.
  Removed, replaced by a warning.

- [x] **A configured setting could no longer be changed in the
  window.** The checklist was built as a list of defects: no defect,
  no button. Anyone who had set up the fetch once could no longer
  reach the dialog – and that is where 1.9.0's new setting lived. A
  PowerShell registry block was what helped. Stephan's directive:
  »And it has to show up in the GUI, not via the terminal!«

- [x] **Preloading the search index has a line of its own.**
  Previously the third question in the fetch dialog. It does not
  belong there anyway: what gets read is the search index, and that
  exists even on a server receiving its mail from elsewhere.

- [x] **»Yes« and »No« in a German program.** Qt's standard buttons
  only turn German with the translation loaded – which since
  2026-08-30 only `ui/app.py` did, while the setup window built its
  own `QApplication`. Same class as the crest, the attachment that
  opened twice and the AppStream file: two paths, one updated, the
  other not.

  The tools were affected too, and there it was more than cosmetic:
  `lesbarkeit.py` measured »Cancel« instead of »Abbrechen«.

**Still open is the measurement:** whether the half minute on the
first page view comes down to the filesystem cache will show in the
preload line in the event log from 2026-12-02. The first measurement
(0.4 s) was warm and therefore worthless.

### From the GuideOS run-through (2026-11-25)

MailBurg will become part of GuideOS. As a trial, Stephan installed it
in a fresh VM from the `.deb`, set it up and removed it again at the
end – **the whole path of someone who does not know the program.**

**Every finding is fixed in 1.9.0.** Two of them only showed up while
cleaning out – on a path nobody in this project had ever walked. The
lesson for future run-throughs: *uninstalling is part of the test.*

- [x] A greyed-out menu entry did not state its reason. Three grey
  lines in a row in the *Mail* menu, two entirely different causes
  (empty queue / private archive), and the reason lived only in the
  status tip. It now sits in the entry's own text.
- [x] »No account named X« did not say which ones exist.
- [x] The command line could not name the known archives – that is
  what `mailburg archive` is for now.
- [x] The package dialog asked for `pypdf` although poppler serves the
  same purpose. Found through the GuideOS admin's question about what
  the *Recommends* were for; `poppler-utils` has been under `Depends`
  ever since.

**Still open is the second run-through:** early December, after the
release, in a fresh VM – what gets tested is the `.deb`, not the
source. The VM is empty by now.

### Older

- [ ] **The import does not use the available cores – measured 1.5 out
  of 12.** On 2026-10-06, on a Windows server with twelve logical
  cores, while reading in 80,000 messages:

  ```
  core 1: 75 %   core 2: 44 %   core 4: 19 %
  the other nine: 0–6 %         total: 13 %
  ```

  **Neither disk nor CPU is saturated** (disk `PercentIdleTime`: 64).
  It still takes its time – the run hangs on a single core.

  Suspected, **not established**: `SCHWELLE_PARALLEL` only sends
  messages of 24 KB and above into the process pool; short business
  mail is handled by the main process alone. On top of that, store,
  journal and index are written serially – the pool can deliver as fast
  as it likes if the main process cannot keep up.

  **Measure what actually causes it before changing anything.**
  Lowering the threshold is the obvious move and could make everything
  slower: shipping a small message to another process costs more than
  parsing it there. That is in the module docstring of
  `core/importer.py`, and it was measured once already.

  It matters for large holdings: 827,000 messages on a server that sits
  idle ninety percent of the time.

- [ ] **Two account names with the same umlaut can differ.** Measured
  on 2026-10-06: "Stephan Rösner" once with 26 and once with 27
  characters, indistinguishable on screen. The "ö" can be stored as a
  single character (U+00F6, NFC) or as "o" plus a combining diaeresis
  (NFD) – Windows and Qt produce NFC, macOS paths and some clipboards
  NFD.

  Type a name once and paste it another time, and you end up with
  **two mailboxes that look identical**. The import dialog warns about
  "firma" versus "Firma" but not about this case – `casefold()` does
  not normalise the encoding.

  To do: apply `unicodedata.normalize("NFC", …)` before the comparison
  in `_kontowarnung()` (`ui/einlesen.py`), plus a test. Do **not**
  rewrite stored names – the account name lives in the journal.

  No consequence for the MailStore import of October 2026: the names
  there are all ASCII ("mueller (Mailstore)", "schmidt"). It affects
  anyone assigning real names containing umlauts.

- [ ] **The test suite is not green on Windows, and that hides real
  findings.** Measured on 2026-10-05 in the broad run
  (`workflow_dispatch` with `breit=true`): 2162 tests, **38 failures
  and 39 errors**. Of those, **62 messages read `WinError 32`** – "The
  process cannot access the file because it is being used by another
  process", every one of them while cleaning up a `TemporaryDirectory`
  that still holds an open SQLite file.

  **This is a test problem, not a program bug**: Windows will not let
  go of an open file, Linux will. A test that creates an archive and
  then lets the directory be removed without calling `close()` first
  passes here and fails there.

  **Why it is at the top anyway:** A run that is red regardless answers
  no question. The genuine Windows finding of 2026-10-05 (`os.kill` on
  the lock file) sat undetected in exactly this noise for five weeks.
  As long as that holds, the weekly Monday run is worthless for
  Windows.

  To do: walk the affected tests and close the archive before the
  directory goes – `addCleanup` in the right order. Affected are among
  others `test_index_fassung`, `test_quellen`, `test_zurueckspielen`,
  `test_regeln`, `test_sicherungsort`, `test_zeitplan_zustand`.

  It can only be checked there:

  ```
  gh workflow run Tests --ref main -f breit=true
  ```

- [ ] **The MailStore migration is imported — now comes the proof.** On
  2026-10-07 the archive stood at **589,058 emails** (170.4 GB raw,
  106.9 GB on disk, journal 589,696 entries). The seventeen runs
  overnight took 5 h 19 min: 451,985 files read, 444,086 taken in,
  7,899 recognised as duplicates, not a single failure. The hash chain
  is intact.

  **What is open is completeness, and that is not measured.** MailStore
  reported 827,198 emails; the archive holds 589,058. The difference
  must be named before the old archive is deleted:

  - How many EML files actually sat in the export folders?
    `Get-ChildItem … -Recurse -Filter *.eml | Measure-Object` — only
    that number tells whether MailBurg read everything, or MailStore
    handed out less than it counted.
  - **Are there exports outside `Downloads\admin`?** The Defender
    quarantine named `Downloads\mueller\…`, while the import ran from
    `Downloads\admin\mueller (MailStore)\…`. Two places, and only the
    second one was imported.
  - "Übergangen" appears in none of the seventeen runs. So trash, spam
    and drafts were not in the export at all — plausible, because
    MailStore does not archive them by default, but unverified.

  **Two emails are missing, and the cause is not established.** Entries
  70763 and 70764, mailbox `mueller@…`, INBOX, taken in on 2026-10-02 at
  13:59:05 UTC — both in the same second, both from the same sender,
  both with attachments. Defender was not it (no event on 10-02), nor
  was the server move on 10-05, because the files would have been in
  place three days earlier. They are no longer in the mailbox's INBOX.

  **Only then delete the exports on C:.** An archive with something
  missing looks exactly like a complete one.

- [ ] **`info` computes disk usage with half a million separate
  calls.** `store.disk_usage()` sums `st_size` over `rglob("*.eml.*")`
  — with 589,058 emails that is as many `stat()` calls for a single
  line of output. Measured on 2026-10-07 on Windows Server 2025:
  `mailburg info` ran for several minutes, while `mailburg pruefen`
  walks the entire journal of 589,696 entries in seconds.

  Every email's size is in the journal (`size`). Either take it from
  there or make the line optional. **Measure first which share really
  falls on `disk_usage()`** — `index.statistics()` feeds the same
  output and has not been measured.

- [ ] **`info` caps the account list at 40 lines.** At most 40
  account/folder pairs are shown, with "… und N weitere" below. The
  company archive has 1,086 pairs: the output stopped in the middle of
  the second of eighteen accounts and said nothing about sixteen of
  them.

  What is needed is a per-account summary — `index.account_totals()`
  already exists — with folder detail only on request, say
  `info --ordner`. For the migration record, the account list was
  exactly the figure that was missing.

- [ ] **Prefill the search mask from a saved search.** Reported by
  joka63 (2026-09-22): opening "Ausführlich suchen" from the *Suchordner
  bearbeiten* dialog should show the fields filled in from the stored
  query. Today they come up empty.

  **He built it himself and was unhappy with the result:** it stored the
  field values in a dictionary of their own, redundantly alongside the
  query. His proposal instead: the **inverse of
  `search.maske.ausdruck()`** — query in, fields out. That is right, and
  so is his objection to storing it twice: two sources for the same
  thing drift apart.

  **The trap lies elsewhere, and it is the actual work:** the inverse is
  not total. The mask knows each field exactly once, whereas a query may
  repeat a keyword (`von:a von:b`), and hand-written queries can contain
  things the mask has no field for.

  **What happens then must be decided before building.** Closing the
  mask with OK rewrites the query — and anything it could not represent
  would silently be gone. On a saved search someone has tuned to their
  liking, that stops being a cosmetic issue.

  **The solution comes from joka63 (2026-09-23) and beats both of my
  proposals:** only offer the *Ausführlich …* button when the query can
  be converted into fields — otherwise grey it out.

  My proposals (leave the remainder in the free-text field; or warn and
  overwrite nothing) both require the user to understand a special case.
  **His removes the special case:** where the conversion does not work,
  the route does not exist.

  His observation carries it: *"A GUI user will normally build queries
  with the mask. A power user writing his own queries in a text editor
  can do without the mask anyway."* The round trip is complete for the
  mask route — it only fails for hand-written queries, and there nobody
  needs it.

  **A greyed-out button must say why**, or it reads as broken. It needs
  a tooltip along the lines of: "This query cannot be represented in the
  mask — edit it directly in the field above."

  To be secured by a round trip in both directions:
  `felder(ausdruck(x)) == x` for every combination the mask can produce,
  and `ausdruck(felder(y)) == y` for every query `felder()` reports as
  convertible. The second matters more: it is the promise the button
  relies on.

- [ ] **Fedora 45 replaces the GNOME keyring with "oo7".** Flagged by
  joka63 (2026-09-22), who runs MailBurg in a Fedora toolbox.

  MailBurg talks to the Secret Service interface on D-Bus through the
  `keyring` package. As long as oo7 serves that same interface, nothing
  changes about access — **but that is unverified.**

  One spot is certainly affected: `accounts._secretservice_anbieter()`
  identifies the service by process name and only knows `ksecret`,
  `kwallet` and `gnome`. oo7 would fall back to the generic
  "Schlüsselbund". Not a fault as such, but it makes the message less
  useful when two services are running — and that message saved hours on
  2026-09-07 and 2026-09-16.

  To settle once someone has Fedora 45: do passwords stored under the old
  service still come through? Does a locked keyring behave the same?
  joka63 is the obvious tester.

- [ ] **Full-text search in the manual — and expanding the manual for it.**
  Stephan's wish from 2026-09-22: the help window should be searchable.

  **Manual only, not the repository.** A checkbox for "search the guides
  too" was considered first and dropped the same evening: `docs/` is not
  installed at all — `pyproject.toml` only picks up `mailburg*`. On the
  development machine the files sit in the repository folder and would
  be searchable; for every other user there would be nothing. Exactly
  the kind of trap that sprang twice on that same day: something works
  because there happens to be more here than elsewhere.

  Stephan's decision instead: **expand the manual** and link out to the
  repository for anything deeper.

  **What needs building is search across all chapters.** They live as
  text inside the program (`hilfe.py`), and a `Suchleiste` already
  exists for the opened message — but it only searches the visible
  chapter. Wanted: a field above the chapter list, hits below with
  chapter name and snippet, one click jumps there. Highlight the hit,
  otherwise you go on hunting inside the chapter.

  **Where the manual is thin**, counted on 2026-09-22: **OAuth2 appears
  exactly once** — at the very topic where Microsoft users are otherwise
  stuck, since there is no other route into the mailbox. The schedule
  appears twice. Both have a full guide in `docs/` but no chapter of
  their own.

  **And there is not a single link into the repository so far.** The
  address lives as `QUELLTEXT_URL` in `mailburg/__init__.py` and should
  not be written out in scattered places.

- [ ] **Jump straight to the menu entry from the manual.** Stephan's
  wish from 2026-09-22: where the manual describes a window, it should
  be possible to **open** it from there — instead of reading, closing
  and then hunting for it.

  Today the text gives directions: "*Post → Ist alles im Archiv? …*".
  Anyone sitting in front of it has to close the help and walk the path.

  **The pattern already exists:** the manual uses internal links for
  chapter jumps (`<a href="#abrufen">`), and `QTextBrowser` reports
  every click via `anchorClicked`. What needs building is a scheme of
  its own — say `aktion:abgleich` — that triggers the matching action of
  the main window.

  Two things to settle before anyone starts: the help window must
  **not** reach into the main window itself — better a signal that
  arrives where the actions live. And a link whose target does not exist
  must stand out: a guard test should hold every `aktion:` address in
  the manual against the actions that really exist. Otherwise it points
  nowhere one day and nobody notices — like the menu entry that could go
  unmentioned in the manual until a test started checking.

- [ ] **"Suchsprache …" tells nobody anything.** The entry under *Hilfe*
  jumps to the *Suchen* chapter and means the search syntax —
  `von:müller`, `betreff:"offene posten"`, `jahr:2025`, `-werbung`.

  **Stephan asked on 2026-09-22 what it was supposed to mean** — the
  author of the program. And when pressed: *"Suchsprache — I take that
  to mean German or English."*

  **So the name does not merely puzzle, it misleads.** You expect a
  language setting and find search syntax. That is worse than an opaque
  name: with an opaque one you might click out of curiosity, with a
  misleading one you go on looking for the language setting elsewhere —
  and never find it, because there is none.

  Its neighbour in the same menu reads "Was das Journal ist …" and
  explains itself. **Stephan's proposals, both better than mine:
  "Suche in Mails …" or "Suche im Archiv …"** — under *Hilfe* either
  reads by itself as "help on searching".

  **"im Archiv" has the stronger case:** MailBurg searches not just
  message text but attachments too, right into scanned PDFs — "in
  Mails" would be too narrow and would leave out one of its strengths.
  And "Archiv" is the term the program uses throughout: title bar, the
  *Archiv* menu, *Archiv prüfen*.

  To be carried along: the no-hits message ("F1 erklärt die
  Suchsprache"), `mailburg suchhilfe` on the command line,
  `docs/oberflaeche.md` — and the manual itself, where the chapter is
  simply called "Suchen", which is fine.

- [ ] **Make the language selectable – setup, program, browser.**
  Stephan on 2026-10-02: whether it can be chosen, "during setup, for
  administration, in the program as a user, and in the browser". Today
  it cannot, anywhere. Noted as a wish, not as the next step – he
  filed it under "later" himself.

  **As things stand: not a line of translation scaffolding.** No `.ts`,
  no `.po`, no `gettext`, no `tr()`. Every string sits in the code, and
  `ui/app.py` even forces Qt's own buttons to German, with a reason
  given: *"The program is German through and through, its messages are,
  and so is the search language. English buttons alongside would not be
  a courtesy but a break."* That still holds – it is the argument *for*
  a complete translation, not against one.

  **The size, counted rather than guessed** (only strings containing an
  umlaut, so the real figure is higher): `ui/` ~1170, `core/` ~870,
  command line ~470, `server/` ~260.

  **The hard part is not the buttons but the search language.** `von:`,
  `betreff:`, `anhang:`, `jahr:` appear in saved search folders and in
  every guide. An English `from:` would have to apply **in addition**,
  never instead – otherwise every saved search folder breaks, and
  silently: the expression stays valid but stops matching. See also the
  entry on "Suchsprache …" above, where Stephan noticed exactly this
  ambiguity.

  **Where to start: the web interface.** It is by far the smallest,
  self-contained, and it is where the people sit who installed nothing
  and decide nothing – staff who search and read. Whoever looks after
  the archive uses the window and the command line anyway.

  **Do not start without a reason.** A half-translated interface is
  worse than a consistently German one, and the guides would still be
  German. What is needed is an actual person who does not read German –
  that also settles which language comes first.

- [ ] **A mailbox where nothing arrives any more should stand out.**
  Surfaced through the reconciliation on 2026-09-22: two of six
  mailboxes returned exactly the same count for "older than 3 months"
  as for "older than 6 months" — 754 and 185. Not a single message had
  been left there since March at the latest.

  The cause was harmless (a forward that deletes), but the same
  observation fits an expired credential, a discontinued account, or a
  fetch that has been failing for weeks. **And the archive looks
  perfectly healthy meanwhile:** the corpus is complete, the check
  reports "all in order", the mailbox is well filled. Only nothing new
  arrives.

  MailBurg knows the date of the newest message per mailbox; "nothing
  new for six months" follows from that. What needs deciding is where
  it belongs — the fetch summary, the reconciliation, or the mailbox
  list — and from when it counts as notable. A mailbox that is
  deliberately dormant must not nag every time.

- [ ] **The wizard never asks what the archive should be called.** There
  is no name field. The name is derived from the folder name — since
  2026-09-22 at least from the one the user picked, no longer from the
  default subfolder appended to it.

  That is half an answer. Stephan's words on 2026-09-22: *"When I create
  a new archive, say GmailArchiv, I want the mail to end up there too."*
  A field of its own would be the whole one.

  Related: **renaming is not possible at all today.** No command, no
  field. Anyone who mistypes at creation time lives with it — or creates
  the archive again and restores into it.

- [ ] **The appended subfolder happens silently.** Pick a non-empty
  folder and you get `…/Mailarchiv` underneath it. The reason is sound —
  without it, one stray click turns half your home directory into an
  archive — but the path in the field changes without a sound. Anyone
  mid-typing does not see it.

  On 2026-09-22 this was exactly why two archives ended up nested inside
  one another. The second half is caught since then (an archive inside an
  archive is refused), the first is not: there should be a visible notice
  *before* anything is created.

- [ ] **Suggest the IMAP server from the mail address.** Anyone entering
  "…@gmail.com" has to know today that the server is called
  `imap.gmail.com`. Hit during a real attempt on 2026-09-21: what was
  typed was `imap.google.com`, and the message read "name or service
  not known".

  **MailBurg knows the providers already** — `ui/assistent.py._rat()`
  holds a list with gmail, google, gmx, web.de, outlook and office365.
  It just applies at the wrong moment: only *after* the server has
  rejected the login. When no connection happens at all, it is useless.

  What to build: on leaving the address field, fill in the matching
  server and port, provided those fields are still empty. And for Gmail
  and Outlook say right there that an ordinary password no longer works
  — that is not a detail but the most common reason a setup fails.

  For Proton such detection has existed all along (`--proton`).

  **And the same dialog fails to pick up advice that already exists.**
  In the same attempt on 2026-09-21: with the right server, Google
  answered "[ALERT] Application-specific password required" — and the
  window showed nothing but that raw line and an English link.

  The matching sentence exists: *"Google does not allow the web
  interface password for outside access. You need a purpose-made app
  password …"* It lives in `assistent._rat()` and is used **only** in the
  "cannot sign in" dialog, i.e. during *retrieval*. When adding a
  mailbox — where you fail for the first time and know least — it never
  appears.

  Fourth repetition of the same pattern in one day: *a piece of
  information only counts once it lands where someone is looking.*

  The advice itself has since been reworked (2026-09-21): Microsoft sat
  in the same list as Gmail and was sent off to fetch an app password
  that no longer exists there. Fixed — which does not change the fact
  that the advice sits in the wrong place.

- [ ] **Getting rid of an archive only half works.** `mailburg loeschen`
  removes the mail of *one account* from an archive — disposing of a
  whole archive is not what it means, and there is no route for that.

  Delete the folder by hand and the search index stays behind: it sits
  outside on purpose, under `~/.local/share/mailburg/index/<uuid>.db`.
  Nobody can place it afterwards — the id lived in the deleted
  `archive.json`.

  For a test archive that is kilobytes. For a grown corpus it was
  **968 MB for 68,000 messages** in the measurement of 2026-09-21.

  What is needed: a command that takes both away together and says
  beforehand what it touches. Noticed on 2026-09-21, when a test
  archive was created for the OAuth2 attempt — with the express
  intention of deleting it again afterwards.

  **And on 2026-09-22 Stephan's question narrowed it down:** *"Is one
  even allowed to delete an archive normally? A private one yes, but a
  business one no!"*

  For a **business archive** this command must therefore not exist as
  long as a single retention period is still running — and it must not
  gain a switch that overrides that. Individual messages have been
  protected all along (`_check_retention`); a command for the *whole*
  archive would defeat that protection if it simply removed the folder.

  So it would have to be built like this: for a private archive it
  clears up. For a business archive it first works out whether anything
  is still under retention, and refuses — naming the number of affected
  messages and the year from which it would be allowed.

  On 2026-09-22 we removed the test archive with `rm -rf`. Harmless for
  a private archive, and exactly the route that must not exist for a
  business one. **A command that does not exist gets replaced by one
  that checks nothing.**

### The hash chain can break without anything being lost (2026-09-21)

**Found on Stephan's real business archive**, during a health check
after a retrieval run. `mailburg pruefen` reports a broken chain at
entry 488 — while **no message is missing and none is altered**: 346
expected, 346 present.

Sequence numbers 488 to 493 appear twice: once on 2026-09-12 at
07:57:39–44 as `add`, then at 07:58:02 again as `classify`, both
starting from the same `prev`.

- [ ] **The cause: `append()` counts from the state *this* process read
  when it opened.** `journal.append()` takes `self._last_seq + 1`.
  Anyone holding the archive open for a long time — the main window —
  and writing afterwards writes a number that has since been taken.

  That was exactly the situation on 12 September: the window was open
  (state 487), the scheduler retrieved and wrote 488–493 in its own
  process, then someone classified in the window — and the window
  carried on from 488.

  **The lock file does not help here.** It prevents two archives being
  opened *for writing*; the window opens read-only and still writes to
  the journal as soon as someone classifies, deletes or applies rules.

  To settle before anything is built: whether every write re-reads the
  journal state (a file access per entry — the bottleneck `flush()`
  explicitly warns about at a hundred thousand messages), or only the
  *rare* writers from the window do. Capture runs exclusively anyway.

- [ ] **And: what to do about the existing break?** Rewriting the chain
  would be precisely what it exists to prevent — out of the question for
  a business archive. A **note** in the journal naming and explaining the
  spot is conceivable, plus a check that reports such a spot as known
  rather than as a finding. **Stephan's call.**

  Until then: the archive is complete, the check reports it anyway. A
  warning that stays gets ignored — that is the real damage.

### From the feedback of 2026-09-21

A user running Evolution from Flatpak, moving over from local folders.
Two of his three points are done in 1.5.0, one is not.

- [x] **Evolution from Flatpak is found.** (2026-09-21, in 1.5.0) The
  import dialog kept a list of its own alongside the core's; three paths
  were missing from it. It now asks the core, and a test holds the two
  together.

- [x] **Saved searches and "recently searched".** (2026-09-21, in 1.5.0)
  The replacement for the local folders that are lost on the way over.

- [ ] **Renaming mailboxes.** His third point, and he is right: the name
  is assigned once during import and then stays forever. A typo stays, a
  name that no longer fits after two years stays too.

  **Why this did not go in at the same time:** the account name hangs in
  four places — `locations.account` in the search index, the retrieval
  state in `core/sync.py`, the keyring entry, and the mapping to the
  archive. A rename has to move all four together, otherwise it does
  what `konten entfernen` plus a fresh setup does: the retrieval state
  is gone, and the next run walks the entire mailbox again.

  For **imported** collections — his case — keyring and retrieval state
  do not apply. That would be the smaller first step, but it must not
  look as though it applied to IMAP accounts as well.

  There is a model for it: `index.ordner_umbenennen()` does the same for
  folders *within* an account, including the retrieval state.

- [x] **Outside contributions: `CONTRIBUTING.md`.** (2026-09-21) The same
  user asked whether pull requests are welcome. They are — and what
  MailBurg expects now sits in one place instead of being composed
  afresh in every reply.

  **The first fork also changes something quietly:** rewriting history
  stops being free — a `git filter-repo` breaks every outside clone.
  Until 2026-08-29 that was still a tool in active use. So check
  `gh api repos/Stephan-Lefty/MailBurg/forks` before the next time.

### In everyday use from now on (2026-09-09)

Stephan has told all users to install the current version; from here on
only ideas and feedback get added. **That changes the standard:** what
goes wrong now no longer hits the developer alone.

- [x] **A Debian package on every release.** (2026-09-09, in 1.4.1)
  `sudo apt install ./mailburg_*.deb` — installing is one command. It is
  verified on a real Debian 13 before it is attached.

- [x] **The subject filter is back off on Stephan's machine.**
  (2026-09-10) On all fifteen accounts. It would have held back the
  invoices from the 9 September sample; the folder exclusion is
  enough.

- [x] **The AppImage is built.** (2026-09-16) The route for everything
  that is not Debian — Ubuntu, Mint, Fedora, Arch, openSUSE. One file,
  make it executable, run it.

  The trigger was the report from the Linux Mint machine: "when I start
  the tool, nothing happens at all". The `.deb` pulls the interface from
  the distribution, and Ubuntu does not carry it. What remained was a
  `git clone` and a quarter of an hour of compiling — for someone who
  only wanted to try a program out.

  Built inside a **Debian 12 container**, not on the Ubuntu runner: a
  binary linked against a newer glibc will not even start on older
  systems. Debian 12 has glibc 2.36 and Python 3.11 — exactly the floor
  MailBurg requires anyway.

  **The filename carries no version number**, for the same reason as the
  `.exe`: its path goes into the schedule. And `sys.executable` is no
  use there — an AppImage mounts itself under `/tmp/.mount_XXXXXX` and
  is gone once the program exits. `_mailburg_befehl()` therefore takes
  `APPIMAGE` from the environment, provided the file is really there.

- [ ] **And the `.dmg` is still missing.** It hangs on the same thing as
  everything macOS: a machine to verify it on.

- [ ] **Flatpak: open, but not straightforward.** The sandbox sits
  crosswise to what MailBurg does. It reads Thunderbird profiles and
  Evolution maildirs in the home directory, puts the archive on a disk
  of your choosing, talks to the keyring, and installs a systemd unit
  for scheduled retrieval.

  Permitting all that would mean opening the sandbox almost completely
  (`--filesystem=home` plus removable media plus Secret Service). **Then
  it is theatre** — the same argument that settled the startup password
  without archive encryption (2026-08-25).

  The hard part is the schedule: installing a systemd user unit on the
  host presumably does not work from inside a Flatpak sandbox without a
  different mechanism. **Presumably — this is not established.** Whoever
  picks this up checks that first rather than believing it.

### Two keyrings on one machine (2026-09-07)

After a Manjaro update with over 300 packages, MailBurg reported "no
password in the keyring" for all seven mailboxes. Cause: `gnome-keyring`
held `org.freedesktop.secrets` while `ksecretd` and `kwalletd6` ran
alongside — the passwords live in the KDE vault, the GNOME vault was
being asked.

- [x] **MailBurg now says so itself.** (2026-09-07)
  `accounts.schluesselbund_konkurrenz()` detects it from the running
  D-Bus names and appends the hint to the message — including the
  sentence that matters: re-entering them will not help.

- [x] **And a locked keyring no longer passes as an empty one.**
  (2026-09-07) `passwort_holen(…, streng=True)` raises instead of
  staying silent.

- [x] **Fixed — and the source was not the one it appeared to be.**
  (2026-09-07) The autostart entry in `~/.config/autostart` was not it:
  after deleting it and logging back in, `gnome-keyring` was still
  running with **the same PIDs**, while `ksecretd` had fresh ones.

  The source was `gnome-keyring-daemon.socket`, a systemd unit the
  package ships enabled by default. It starts the daemon on the first
  password request, before KDE's own keyring is ready.
  `systemctl --user mask --now` on it, log out and in once, all seven
  passwords back.

  **The lesson for debugging:** a process whose PID survives a logout is
  not started by the session. That was visible before the first guess
  was made. Now documented in
  [docs/postfaecher-einrichten.md](docs/postfaecher-einrichten.md).

- [x] **And nine days later it was back — by the second route.**
  (2026-09-16) The same seven mailboxes, the same message. The masking
  above still held; it closes only *one* of two routes.

  The second has nothing to do with systemd: **D-Bus starts a service
  itself** the moment anyone asks for its name. In
  `/usr/share/dbus-1/services/org.freedesktop.secrets.service` that was
  `gnome-keyring-daemon`. All it took was any program asking for a
  password at login — for Stephan, the Proton Mail Bridge, which starts
  automatically and uses `secret-service`.

  The remedy is an entry of one's own under
  `~/.local/share/dbus-1/services/` pointing at `ksecretd`. D-Bus looks
  there first, and **system updates do not touch the user's directory** —
  unlike the masking, which a package could in theory undo.

  Two obstacles along the way, both established:

  - D-Bus does not know the new file while it is running. `ReloadConfig`
    is required — otherwise it keeps starting the old service, right
    after every kill.
  - `Linger=yes` lets the old service **survive the logout**. The name
    therefore never becomes free, and an activation entry only applies to
    a free name. The first repair attempt failed on exactly this: after
    logging back in, the process carried the same number as before.

  **The lesson, and it stings:** on 2026-09-07 we found a cause, verified
  the remedy, and it held. The matter was still not settled — there was a
  second route to the same place. *A confirmed cause is not the same as
  the only one.*

  MailBurg's message now names the command for checking which service is
  registered. Three hours of searching would have been spared.

- [x] **A copied default goes stale in silence.** (2026-09-22, in 1.5.2)
  Decided against topping up automatically: a removed entry is a
  decision, and taking it back in silence would mean mail goes missing
  from the archive without anyone noticing. MailBurg now reports the
  gap — as a button in the accounts dialog, and via
  `mailburg konten ausschluss` on the command line.

- [x] **On Arch and Manjaro a venv does not survive a Python jump.**
  (2026-09-22, in 1.5.2) The launcher is no longer a symlink but a
  small outpost that checks the situation before Python even starts —
  and says one sentence instead of a traceback, leading with "your
  archive is not affected".

  **The silent half of this was covered since 2026-09-12:** the schedule
  points into that same venv, and when it breaks, retrieval simply stops.
  MailBurg notices on opening and offers to put it right.

### The large corpus (2026-09-07)

**The company archive holds around 68,000 messages and runs cleanly.**
The MailStore export is done — four times the previous everyday corpus
and the first figure in this order of magnitude.

- [x] **Skip trash and spam when reading from disk.** (2026-09-07, in 1.3.3)
  Stephan's question: "Are messages from the spam folder or with [SPAM]
  in the subject filtered out?" On retrieval yes, on reading from disk
  no — the list was attached to the account. It now applies to both,
  switchable off with `--alles`.

- [ ] **His corpus is not cleaned up by this.** The 68,000 were read in
  before the change. Check with
  `mailburg suchen ARCHIVE "ordner:Spam"` plus the folder names from the
  mailbox tree; removal would be `mailburg loeschen`.

- [x] **How fast is search over 68,000 messages?** (2026-09-10)
  **2 to 61 milliseconds** for a search from the window — counting hits
  and fetching the first page — even where 39,000 messages match. All
  hits at once: 0.4 seconds at most. The corpus: 19.5 GB of raw mail,
  954 MB of index.

  **The window fetches one block and counts separately.** That is what
  matters: a `search()` without a limit takes 284 ms instead of 26.

  Half a million remains open. The index grows roughly linearly
  (14 KB per message); search does not have to.

- [x] **The filter on `[SPAM]` in the subject is built** — off by
  default. (2026-09-11, version 1.4.0) This said "deliberately not
  built", for good reasons: the marker also sits on false positives, and
  what was never archived only surfaces years later. A folder is a
  decision by the user, a subject marker is a filter's guess.

  Those reasons still hold — which is why the filter only bites **when
  the subject begins with the marker**, not when it appears somewhere
  inside it, and why it has to be switched on rather than off. The
  switch has been in "What should run by itself" since 1.4.2 and applies
  to all mailboxes at once.

### Check every window before every release (2026-09-07)

Stephan's rule, born from two screenshots: "Before releasing a version,
every window should be checked for readability, text and fields. **With
every one of these windows we undo our work for the user.**"

- [x] **The check now runs in CI**, at 9, 12, 16, 20 and 24 pt.
  (2026-09-07) Three seconds. Until now `werkzeuge/lesbarkeit.py` ran by
  hand and only at the default font size — an intention holds until the
  first time someone is in a hurry.

- [x] **And it finally measures text fields.** (2026-09-07) It only knew
  combo boxes and wrapped labels. Four windows sat in that gap, two of
  them never reported. The search mask only breaks from 16 pt upwards.

- [x] **The main window is covered now.** (2026-09-12) The dialogs and
  the wizard were; the window the user spends most of their time in was
  checked by nobody — supposedly hard to measure offscreen. The first
  run found something immediately: at 24 pt the mailbox tree read
  "Postfäch…" instead of "Postfächer", because a guessed pixel number
  sat there as the minimum width. That width now comes from the font —
  and is recalculated when the user enlarges it, which it was not before
  even if someone had guessed the number correctly.

  The tool grew two measurements that benefit every window: single-line
  labels without wrapping — the status bar fell through every check
  until then, because wrapped labels were measured for height and text
  fields for width — and column headers.

  **Hard to measure is a reason to try, not a reason to skip it.** The
  one finding sat precisely in the window that had been exempted.

- [x] **And now every window is covered, not just the known ones.**
  (2026-09-12) Stephan's prompt: "We should always keep the tool up to
  date!" Counted: the tool knew **ten** windows, the interface had
  **thirty-one**. It reported "nothing cut off" and meant those ten.

  The list is now a table inside the tool, and a test counts the window
  classes itself: a new window without an entry turns it red. Exemptions
  are allowed, but only with a reason next to them.

  **A hand-maintained list does not hold.** Whoever builds a window
  thinks about the window, not about the list — and nobody notices,
  because the tool keeps reporting green.

- [x] **And it now measures both directions, not just one.**
  (2026-09-12) It checked whether a window is too *small* for its
  contents — that loses text, and it shows. Too large went unnoticed,
  because nothing is missing.

  Stephan reported it, and as a question: "Wasn't there a graphic here
  before?" There never was. The About window was 718 px tall for 225 px
  of text, and 2228 px at 24 pt — taller than any screen. The help window
  had the same on a smaller scale.

  **A half-empty window reads like a broken one.** Nothing is missing,
  nothing is lost — you just look for the fault somewhere there isn't
  one. "Looks wrong" is not something a measuring tool reports by itself;
  it has to be told.

- [x] **The hit list now scrolls horizontally when space runs short.**
  (2026-09-14) Five column headers plus the mailbox tree no longer fit
  side by side at 24 pt in a narrow window; the subject column was the
  stretched one and truncated its own header to "Betre…".

  Stephan's call: "I'd set it up horizontally too, then it works out with
  the font size in a pinch." **A dialog never scrolls — a five-column
  table may.** Readable headers are worth more than a window without a
  scrollbar.

  Not solved via `setMinimumSectionSize`: that applies to every column at
  once. Measured, the attachment glyph would have taken 83 px at 9 pt
  instead of 24, and at 24 pt all five columns would have been equally
  wide — subject included, i.e. the very column it was meant to help.
  Instead `_betreff_dehnen()` stretches the column by hand, with its
  header width as the floor.

- [ ] **And the tool's limit stands:** offscreen, Qt reports "does not
  support propagateSizeHints". What it finds is real; what it does not
  find is not thereby settled. Looking at a real screen is still needed
  — see the item further down.

### From the fourth user feedback (2026-09-06) — the server variant

The same user who prompted JMAP and asked for the restore. This time he
looked at the server variant — **the first person other than Stephan to
do so** — and found a contradiction that had been sitting in the guide
since 31 August.

In his words: "You write *no interface, that's a hundred and fifty
megabytes of Qt for a window nobody opens on a server*. But then you're
supposed to open the web UI on localhost:8383. Except I can't call
localhost at all, because I'm sitting at a headless server."

- [x] **The guide sent you to a browser on a machine that has none.**
  (2026-09-06) He is right, and the answer was in his own question: an
  SSH tunnel. Section 4 of
  [docs/server-einrichten.md](docs/server-einrichten.md) (German) is now
  called "And how do you see it, then?" and shows both routes — the
  tunnel to look at it, `curl …/zustand.json` to ask whether anything is
  running at all. The tunnel is now the fifth row in the table of ways
  in: for one person on their own it is the whole answer.

  **And the startup message says so itself now.** It announced
  `http://127.0.0.1:8383/` as "reachable" — on a server that is true and
  helps nobody. The ready-made `ssh -L` sits underneath it.

- [x] **`mailburg tresor uebernehmen` had never taken anything over.**
  (2026-09-06) Found only while writing the first test for it: `APP_ID`
  was never imported in `__main__.py`, and a bare `except Exception`
  swallowed the resulting NameError for *every* account. The command
  reported "0 passwords taken over", as if the keyring were empty.

  **That hit exactly the path the server guide recommends** — and it did
  not look like a fault, it looked like an empty keyring. A safety net
  that also catches programming errors turns a crash into a wrong
  answer.

  Right next to it, `paths` was missing too, so the closing message ran
  into a traceback. **That proves nobody has ever run the command** — a
  traceback would have been reported.

- [x] **And the OAuth2 tokens were left behind.** (2026-09-06) Only
  passwords were carried over. That hit precisely the accounts that
  cannot be re-established on a server: an OAuth2 sign-in needs a
  browser on the same machine. Now covered in
  [docs/oauth2.md](docs/oauth2.md) (German) under "On a server without a
  screen".

- [x] **The warning about listening on the network was out of date.**
  (2026-09-06) "As long as there is no sign-in" — there has been one
  since 31 August. Today's reason is a different one and weighs more:
  the service speaks HTTP, and without TLS in front the password crosses
  the network in the clear. A test now holds both texts (startup message
  and `/zustand`) together.

- [x] **`werkzeuge/lesbarkeit.py` read the machine's real accounts.**
  (2026-09-07) The run on 6 September therefore printed a real company
  address and mail server — it never reaches the repository, but that
  output is exactly what one pastes into a bug report.

  **The cause was half a patch:** the tool redirected
  `paths.data_dir()` but not `config_dir()`, and the account list lives
  in the latter. Now both, with three invented mailboxes on `.example`
  — one of them deliberately long-winded, or the combo-box measurement
  would prove nothing.

  **And a risk that only surfaced while building it:** a `Kontenliste()`
  without a path takes `config_dir()`. Were the patch ever to fall away,
  a measuring tool would overwrite the user's real mailboxes. The target
  is therefore passed in, and a test holds that nothing appears beside
  it. **A measuring tool may measure, not modify.**

- [x] **And it reported something that never happens in use.**
  (2026-09-06) A combo box hidden at opening time carries the width the
  layout gave it while its place was taken by something else. Measured
  on the restore dialog: 324 px window width before, 834 px after it
  appears — the field fits. **A tool that sends you looking for nothing
  devalues its other findings.** Hidden fields are now skipped and named
  at the end of the report, so the omission is not silent.

- [x] **`pyflakes` belongs in CI.** (2026-09-07) It is now a step called
  "Undefinierte Namen finden", right next to "Syntax prüfen" — and the
  name of that older step was the real annoyance: `compileall` checks
  syntax, not names. **A call to something that does not exist is
  syntactically perfect** and only blows up at run time, in the branch
  nobody exercises.

  **Filtered to undefined names.** pyflakes also reports unused imports;
  those are cosmetics and must not stop a build — a CI that is red
  without anything being broken is a CI people learn to ignore. Both
  directions were rehearsed: over today's repository the block passes,
  over a file with an invented name it fails.

- [x] **Go through the remaining guides for the same blind spot.**
  (2026-09-07) All fifteen files under `docs/` reviewed; twelve were
  fine. **Whoever writes a guide has in mind the environment they wrote
  it in.** Three findings:

  **"Microsoft accounts do not work at present"** had been sitting in
  `postfaecher-einrichten.md` since 0.10 — and stopped being true with
  1.0. They do work, over OAuth2. Three paragraphs further down the
  guide said so itself, as "prepared since 2026-08-29". A reader stops
  at the heading.

  **A guard test held that very wrong sentence in place**
  (`assertIn("gehen derzeit nicht", doku)`). It now checks the statement
  rather than the wording — a test that points at a sentence preserves
  the sentence, not its meaning.

  **The service handles encrypted archives; the guide never said so.**
  `dienst.py` has passed an archive passphrase through since 31 August
  and `/zustand` even warns when it is missing — none of it appeared in
  `server-einrichten.md`. The same finding again: something is fully
  built and nothing picks it up. There is now a section "Wenn das
  Archiv verschlüsselt ist".

  Also: two places dated the vault fix to 6 September. A user knows
  their version number, not our commit date — both now say "version
  1.3.1 or newer".

### From the third user feedback (2026-09-03)

The same user who had asked for JMAP — he tried it against a **Stalwart**
server he set up himself, with 5,000 test messages. His verdict: "JMAP
works flawlessly and the thing is really fast. 200 messages take me less
than 5 seconds."

- [x] **After installing, MailBurg would not start from the console.**
  (2026-09-03) His guess — "probably fish" — was right, and the fault was
  ours, twice over.

  `install.sh` checked **its own** search path, i.e. the one bash sees.
  Many distributions add `~/.local/bin` in `/etc/profile`, which fish does
  not read: bash finds the directory, the script stays quiet, and the
  user's shell still lacks it.

  And the hint named `~/.bashrc` — a file neither fish nor zsh touches.
  **A hint pointing at the wrong file is worse than none**, because
  whoever adds the line there will look for the fault everywhere except
  in the search path. The login shell is now asked and the matching line
  given (`fish_add_path`, `~/.zshrc`, `~/.bashrc`); four tests in
  `tests/test_install.py` actually execute the block.

- [x] **Restore to disk.** (2026-09-03) The first half of his request: "I
  would wish for a restore like in MailStore Home. […] So, independent
  backups and restores."

  *Post → Ins Dateisystem zurückspielen …* and `mailburg zurueckspielen`;
  core in `core/zurueckspielen.py`, dialog in `ui/zurueckspielen.py`,
  guide in [docs/zurueckspielen.md](docs/zurueckspielen.md). Three
  formats — Maildir (byte-exact, read state included), MBOX
  (Thunderbird's local folders, **not** byte-exact because of "From "
  quoting) and individual `.eml` files.

  **The one property this was about: running it twice writes nothing
  twice.** The filename carries the message hash, so a second run
  recognises its own work. MBOX cannot do that through the name — there a
  side file sits next to it, because the format has no room for an
  identifier and writing one in would mean altering the messages.

- [x] **Restore over IMAP.** (2026-09-04) The second half, and the harder
  one. His
  His second example: "I back up mail from a TB profile but then push it
  onto a server over IMAP." Until then IMAP handled **one** selected
  message into the **inbox** of a chosen account (`ui/zurueck.py`,
  `core/rueckgabe.py`); that path remains, being the shorter one for a
  single message.

  **That it should exist is not in question.** The header of
  `core/rueckgabe.py` has said so since 2026-08-26: "An archive nothing
  comes back out of is a grave." What follows is the list of what belongs
  with it — not an objection.

  **The hard part: `APPEND` creates a fresh copy every time.** Restore
  twice into the same mailbox and everything is there twice, with new
  UIDs that identify nothing. The only dependable anchor is the
  `Message-ID` — which MailBurg now reads out of the target folder before
  writing. MailStore Home has the same problem; it just shows up less
  often there.

  **All five points are in place:**

  1. **The reconciliation pass.** All existing `Message-ID`s per target
     folder in *one* request, not one per message; then write only what
     is missing. Messages without a `Message-ID` are written and counted
     in the report: a duplicate beats a missing message.
  2. **Creating folders.** `CREATE`, with the delimiter taken from the
     server's own folder list — `/` on most, `.` on Courier and Dovecot
     in Maildir++ layout. Non-ASCII names go through modified UTF-7;
     `utf7_kodieren()` is the new counterpart to reading.
  3. **Preserving the date.** Via `rueckgabe._zeitstempel()`, the same
     place single-message restore uses. Read state comes along, only
     `\Deleted` stays behind.
  4. **The exception stays narrow.** The dialog confirms before writing,
     naming the count and the target mailbox; none of it runs in the
     background or on a schedule.
  5. **Cancel and resume.** The reconciliation pass provides that by
     itself, being redone on every run.

  **The counter-check on the tests was necessary and held:** disable the
  reconciliation and exactly the two tests meant to prevent duplication
  fail. `tests/fake_imap.py` has learned `CREATE` and `APPEND` for this —
  and behaves like a real server, creating a fresh copy on every
  `APPEND`.

- [ ] **His offer: a test mailbox with up to 500,000 messages.** "If you
  need a mailbox for your own tests, say the word." He set up Stalwart and
  uploaded 5,000 test messages found online — "can raise it to 500,000 if
  needed". Explicitly no real mail.

  **That answers two questions open here for weeks** — without waiting for
  MailStore and the Windows VM (see "Postponed"): how fast search really is
  at half a million messages, and whether retrieval holds up across a corpus
  that size.

  **Stephan decides.** To weigh: a foreign server is an account someone
  else administers — credentials belong in the keyring, not the repo — and
  the corpus means roughly 9 GB of search index plus storage.

### From the second user feedback (2026-09-03)

Fedora Silverblue, MailBurg in a toolbox, a user who moved from
Thunderbird to Evolution. Five points, four of them done in 1.2.0.

- [ ] **The PDF viewer could be configurable.** A PDF attachment opened
  his browser at `localhost:8000` — an address already taken by his
  Paperless-ngx.

  **The cause turned out to be a different one.** He runs in a toolbox:
  the file sat in the container's `/tmp`, Firefox runs outside and could
  not see it, so it showed the last session. Since 1.2.0 attachments live
  in the protected cache directory, and a failed open is reported with
  the path and a pointer to "save as file".

  **Ask before building.** A separate setting for the viewer is one that
  nobody on an ordinary system needs. Whether it is still required after
  1.2.0, only he can say.

- [ ] **He skipped Gmail over OAuth2** — "because of the known OAuth
  problems". That makes him the second reporter for whom Gmail stays
  open.

### From the first user feedback (2026-09-01)

The first report from outside. Four points, three fixed straight away.

- [x] **The interface lacked structure.** (2026-09-01) Four areas now
  stand apart: the search area at the top, the mailbox tree, the header
  of a message and the status bar. Splitter handles are visible too.

  Every colour comes from the system palette; a guard test checks the
  stylesheet value by value. Measured: edge against content 1.98 in the
  light theme, 2.59 in the dark one.

- [x] **The DBus message on first start.** (2026-09-01)
  `setDesktopFileName` is static and stood after the `QApplication` was
  created; the second registration attempt failed. It now comes first.

- [x] **The folder-picker button was easy to miss.** (2026-09-01) Now
  reads "Ordner auswählen …", carries a folder icon and is the page's
  default button.

- [x] **The password fields got lost.** (2026-09-01) They sat far right
  of the account name; now they stand next to it, labelled.

- [ ] **Gmail retrieval failed** for the reporter. Worth following up:
  Gmail is the most significant entry under "not yet tested".

### Next session, first

- [ ] **Check the minimum Python version in the everyday run, not just on
  Mondays.** (surfaced 2026-10-01, with 1.7.7) Two bugs lived on Python 3.11 –
  the advertised floor, the same one the AppImage is built on – and went
  unnoticed for weeks: the push run only uses 3.14, the matrix with 3.11 runs
  only in the weekly Monday job. An f-string with a backslash (since 1.0.0)
  broke `server/seiten.py` on 3.11, and hidden behind it the strict parsing in
  `extract/message.py` swallowed mail with a malformed header.

  **Cheap to catch:** `compileall` on the minimum version takes seconds and
  catches the syntax class right at push time. Worth considering whether the
  full test run on 3.11 belongs in the push run – weighed against the Actions
  minutes (one extra Linux job per push). The Monday run stays the broad net
  for macOS and Windows.

  And the Monday run still has open findings unrelated to 3.11: three macOS
  test failures (the `/private/var` symlink, "the tests write into the real
  data directory") and one Windows failure in `test_archive.py` – both on the
  as-yet untested platforms, not a user-facing bug, but to be cleaned up
  eventually.

- [x] **The red crest in the web interface.** (2026-09-04, in 1.3.0)
  `werkzeuge/server_logo.py` produced it, `assets/server/` held it in
  every size including an `.ico` — and not a single place used it.
  Stephan went looking for it on 2026-09-03 and did not find it.

  It now sits in the header of every page and serves as the favicon. The
  image lookup moved to `mailburg/bilder.py` from `ui/bilder.py`: the
  service must not depend on PySide6, which is not installed there.

  **Two things that are not obvious.** The names come from a fixed table
  (`dienst.WAPPEN`), not from the URL — a filename taken from a request
  is the classic place where a `..` escapes the image directory. And each
  image gets its own route: a `/{name}` would have swallowed everything
  single-segment, `/anmelden` included.

  **Found along the way:** the `.ico` weighs 370 KB because it carries
  every size up to 256 pixels. As a favicon that is a hundred times the
  64-pixel PNG for the same postage stamp — so the pages link the PNGs,
  and the `.ico` lives only at `/favicon.ico`.

- [ ] **Check window sizes on a real screen.** On 2026-08-31 Stephan
  reported missing text six times over: first a dropdown, then height,
  then width. Every round turned up a real fault, but the last one could
  not be verified.

  **The reason, and it matters next time:** Qt reports "does not support
  propagateSizeHints" when running offscreen. Window sizes are not
  measurable there — `werkzeuge/lesbarkeit.py` can come back clean and
  it can still be wrong on a real screen. What the tool finds is real;
  what it does *not* find is not thereby settled.

  **And the rule, from Stephan:** at the default size everything must
  always be readable without scrolling. The scroll area is the fallback
  for small screens, not the normal state.

### For one of the next versions

- [ ] **macOS.** The test suite and the setup pass in CI, but nobody has
  used MailBurg there. For an archiving program that is too little to
  recommend it: what goes wrong during capture only surfaces years later.
  Since 1.0 the README says so, and the classifiers in `pyproject.toml`
  name only Linux and Windows.

  **What is missing is a machine.** To check then: the keychain (macOS
  rather than gnome-keyring/ksecretd), Apple Mail as a source (`.emlx`),
  `launchd` for scheduling — there is only an example file in
  [docs/zeitsteuerung.md](docs/zeitsteuerung.md), never run — and whether
  the interface looks presentable there.

  **And the question of the `.dmg`.** Without a signature, Gatekeeper
  reports the program as unverifiable; users would have to start it via
  an obscure right-click detour. An Apple developer account costs $99 a
  year — that is a decision, not a technical question.

- [x] **Exercise encryption.** (2026-09-21) Walked through on a
  throwaway archive, not on a grown corpus. The outcome is under
  »What the trial turned up« below. What had to be checked, in this
  order:

  1. Create a small encrypted archive, fetch a few messages, close it,
     open it, search, restore a message.
  2. **Actually use the recovery key** — not just print it. A second way
     in that nobody has ever walked is not a way in.
  3. Back up, restore the backup into a fresh archive, verify.
  4. Change the passphrase, then try both: the new one and the recovery
     key.
  5. Run the schedule overnight with the passphrase stored. That is where
     a fault would stay unnoticed the longest.

  **And then the question of whether Stephan's two live archives move.**
  Encrypting in place is not possible; the route is a backup into a new
  archive, and the hash chain starts over. For the business archive that
  is a judgement call, not a formality: the break in the chain of
  evidence needs a reason, and the old archive has to stay for as long as
  retention periods run.

#### What the trial turned up (2026-09-21)

**The encryption itself held.** Checked was not only that it runs, but
that nothing lies in the clear: neither the search term nor sender nor
subject can be found in the archive folder or in the packed backup. The
recovery key really does open the archive — that second way in has now
been walked for the first time. After a passphrase change the old one no
longer works, the new one and the recovery key do. Backup, unpacking
into a fresh archive and verifying the chain all went through.

**Three faults surfaced, and all three sit beside it, not in it:**

- [x] **Three passphrase prompts aborted with a traceback when no
  terminal was attached** — creating, changing and storing in the vault.
  Of twelve prompts in `__main__`, exactly one had the `isatty` check.
  There is now one place (`eintippen`), and `main` turns it into a
  message with a way out.

- [x] **Creating did not read the environment.** Anyone setting up an
  encrypted archive from a script — server, container — had no route at
  all. When *opening*, the order environment → vault → ask had applied
  all along.

- [x] **`TresorFehler` arrived as a traceback.** The message was good —
  it even names the missing environment variable — it just looked like a
  program fault. On the very route meant for the scheduler and the
  server.

- [x] **Restoring a backup now works without a window.**
  (2026-09-21) `sicherung.entpacken()` and `uebernehmen()` had exactly
  one caller: `ui/sichern.py`. **A server has no window** — and that is
  where a restore is needed most, namely when something has broken.
  There is now `mailburg wiederherstellen`, with both routes: into an
  empty folder, or with `--hinein` into an existing archive.

- [ ] **Open: it has not run overnight.** The schedule with a stored
  passphrase was walked through by hand, not over days. That remains the
  point where a fault would stay unnoticed the longest.

- [ ] **What the server cannot do:** write. Classifying, deleting and
  restoring to a mailbox stay with the command line and the window. That is
  the scope, not a defect — those operations write to the journal, and who
  may trigger them has to be settled first. It is listed so that it stays a
  decision rather than becoming an oversight.

- [ ] **Subject patterns as a rule field?** Deliberately left out: a subject can
  be forged, it changes over the course of an exchange, and a rule matching
  "invoice" would also catch the marketing mail pretending to be one. Folder and
  sender are more dependable. Should anyone ask for it, it would be two lines in
  `FELDER` — the question is not whether it can be done, but whether it should.

### Afterwards

- [ ] **Serve the archive itself over IMAP — as an optional add-on, not in the
  core.** MailBurg would offer its archive as a read-only IMAP account. Every
  mail client could then bind it: Thunderbird, Outlook, Apple Mail, K-9 Mail,
  FairEmail — on any device, without a line of app code and without Play Console
  or App Store. Anyone who does not need it never switches it on and has no open
  port either.

  It also solves the way back into the mail client by itself: to reply to an
  archived message, you do it in the program you already use.

  **On reachability.** This needs no cloud — but it does need a device that is
  running, and that is the actual point. Nextcloud is where the *files* live;
  the IMAP service has to be offered by a running program. If the archive sits
  in the cloud but the machine is off, there is no IMAP. Three sensible setups:
  from a switched-on PC on the home network, from outside via VPN into the home
  network, or permanently from a NAS or Raspberry Pi.

  Convenient here: read-only access already exists —
  `Archive.open(path, exclusive=False)` bypasses the lock file. So an IMAP
  service on the NAS can serve the archive while the PC keeps archiving into it.

  **Security is the crux.** An IMAP service facing the open internet is an
  attack surface in front of an archive holding decades of mail. The default
  must therefore be: listen on `127.0.0.1` only, opt in explicitly for the home
  network, and for access from outside point to VPN or Tailscale rather than a
  port forward in the router.

- [ ] **Encrypt the search index too.** The open flank of archive
  encryption: it lives outside the archive and holds subject, sender and
  full text in the clear.

  For the case it was built for — a backup in the cloud, a lost external
  disk — the current scope suffices, since the index does not travel
  along. On a server it sits right next to the archive, and there only
  full-disk encryption helps.

  **Why it is not easy:** SQLite with FTS5 needs plaintext to search.
  SQLCipher would be the usual route but is a third-party package that
  has to be compiled. Keeping it all in memory is out: 5,187 messages
  make a 95 MB index, so 700,000 would be around 13 GB. Encrypting
  field by field breaks full-text search.

  While this is open, the caveat in `krypto.hinweis_suchindex()` must
  stay and must appear in every guide. Encryption with a gap nobody
  names is worse than none.

- [ ] **More mail sources.** Outlook PST/OST via `libpff`, Apple Mail `.emlx`.

- [x] **Packages: the `.deb` is done.** (2026-09-09) It is attached to
  every release and really installed and exercised on a Debian system
  before it is uploaded. AppImage and `.dmg` remain open.

- [ ] **Packages for all three systems.** `.deb` and AppImage for Linux,
  PyInstaller with Inno Setup for Windows, `.app` and `.dmg` for macOS. For macOS
  it remains to be settled how to deal with Gatekeeper as long as there is no
  signature.

  **Until they exist, updating on Linux is manual work:** `git pull` and
  `./install.sh` again, with five to fifteen minutes of waiting for the
  interface. Since 2026-09-04 that is at least written down
  ([docs/erste-schritte.md](docs/erste-schritte.md), section 8) instead
  of nowhere. Fine for Stephan — for someone who only reads the guide it
  is the hurdle in front of every new version.

### Open questions

- [ ] **OAuth2 against a real account.** The flow has only been verified against
  a mock provider running locally. Stephan's accounts live on his own servers and
  at Proton — there is no Microsoft account to test with.

  A second open question: whether Google's testing mode really does expire
  refresh tokens after seven days. If so, OAuth2 is unfit for scheduled retrieval
  with Gmail — which is why the guide still recommends an app password there.

- [ ] **How does the Nextcloud client behave during an ongoing archiving run?**
  The lock file prevents two machines from writing at once. What remains unclear
  is what happens if the client touches a file while MailBurg is writing it. To
  check: whether the "write beside it, then rename" from `store.py` is already
  enough.

- [ ] **How fast is search with half a million messages, really?** Measured on
  2026-08-25 against 5,187 real messages (1.2 GB from a Thunderbird profile):
  **9 to 13 ms** per query, across full text, field search and attachment type.
  The index takes 95 MB, or 12% of the archive size — the worry that the trigram
  index would blow it up did not materialise.

  Extrapolated to 500,000 messages that would be roughly 9 GB of index. What
  remains open is whether query time then stays below 200 ms; FTS5 should manage,
  but it has not been measured.

  **Since 2026-09-03 there is a second route there**, and it does not hang
  on MailStore: a user offers a Stalwart mailbox with up to 500,000 test
  messages. See the top, "From the third user feedback".

  **Measured on 2026-09-21 — against three real corpora.** Same
  queries, three runs each, best value (that is how it feels in daily
  use; the first run also measures how much still comes off the disk):

  | Query | 350 msgs | 18,481 msgs | 68,763 msgs |
  |---|---|---|---|
  | `rechnung` | 0 ms | **6 ms** / 2,582 | **45 ms** / 39,450 |
  | `betreff:rechnung` | 0 ms | 4 ms / 928 | 33 ms / 16,680 |
  | `hat:anhang typ:pdf` | 0 ms | 5 ms / 1,701 | 20 ms / 38,291 |
  | `jahr:2024` | 0 ms | **3 ms** / 3,106 | **3 ms** / 2,636 |
  | one quarter | 0 ms | **1 ms** / 572 | **1 ms** / 751 |
  | `groesse:>5MB` | 0 ms | 6 ms / 275 | 15 ms / 657 |
  | `inhalt:vertrag` | 0 ms | 7 ms / 980 | 12 ms / 5,853 |
  | **Index** | 7 MB | 346 MB | 968 MB |
  | **per message** | 19.5 KB | 19.2 KB | 14.4 KB |

  **The answer turned out different from what was expected: it is not
  corpus size that limits, but the number of hits.** Two rows prove it:
  `jahr:2024` and the quarter query return a similar number of hits in
  both large archives and take **exactly as long** — 3 ms and 1 ms —
  although one archive is nearly four times the size. Where time does
  rise, it rises with the hits, and sublinearly: fifteen times the hits
  cost seven times as long.

  **Extrapolated to 500,000 real messages** (factor 7.3 on the largest):

  - index around **7 GB** — the earlier estimate of 9 GB was too high
    because it carried the base load of the small archives. The larger
    the corpus, the less index per message.
  - targeted queries — a date, a sender, an invoice number — stay at
    **1 to 10 ms**. They do not depend on corpus size.
  - a broad full-text query hitting a third of the archive lands at
    **200 to 300 ms**.

  The counter-check against 500,000 invented messages fits the same
  curve: 52,704 hits in 92 ms.

  **For an archive that is the right curve.** Anyone searching it is
  after something specific — and that costs nothing. Only what nobody
  reads anyway gets expensive.

  ---

  **The synthetic counter-check — against 500,000 invented messages.** Built
  in 28.2 minutes, 2.1 GB archive, 2.1 GB index. Search as the window
  issues it (count plus first page):

  | What someone looks for | Hits | Time |
  |---|---|---|
  | one particular invoice (subject phrase) | 0 | **4 ms** |
  | one delivery note | 1,112 | **12 ms** |
  | one sender in one year | 6,588 | **99 ms** |
  | one quarter, by subject | 1,296 | **205 ms** |
  | a whole year | 52,704 | **92 ms** |

  That answers the question: **under 250 ms for anything a human
  actually searches for.**

  **Two caveats, and both belong here.** The corpus is invented, and the
  first measurement was worthless because of it: the bodies were built
  from 28 recurring words, so a "rare" word appeared in 90% of all
  messages. That measured 1,072 ms — for a case that does not exist. *A
  number is not a finding*, and a test corpus that does not look like
  reality does not measure reality.

  And the messages are small (4 KB). A real corpus with attachments needs
  more space; that says little about search time, since attachment text
  ends up in the index anyway.

- [ ] **What the load test turned up along the way: capture slows down.**
  From 636 messages/s over the first ten thousand to 294/s at the end —
  same message size, same disk. For an initial import of half a million
  that means half an hour instead of thirteen minutes.

  What would need settling is where it comes from: the growing FTS5
  index, the hash chain, or the store with its subdirectories. For daily
  use it does not matter — mail arrives one at a time — but for a company
  moving over it does.

- [ ] **Why does the splash image never arrive in the `.exe`?** Removed on
  2026-08-30 because the reason for having it fell away — not because the
  question was answered. Anyone picking it up again will find the trail in
  `werkzeuge/mailburg.spec`: the image was flawless in the end, the build
  reported "Building Splash", and still all that appeared was an empty window.

- [ ] **Flags stay a snapshot.** Whether a message was read or replied to is
  recorded at archiving time and never touched again. For an archive that is
  defensible — the question is whether anyone expects otherwise.

### Postponed — for testing in mid-October 2026

Stephan on 2026-08-31: anything to do with Windows Server or the 700,000
messages moves to mid-October, because he cannot test it before then.

Both are built or prepared — they have simply never run. Until the test
they sit here and not in the running list.

- [x] **The Windows service.** `mailburg/server/windows_dienst.py` via
  pywin32. Run on a Windows Server 2025 for the first time on 2026-10-02 —
  and died immediately: uvicorn's default logging assumes a standard
  output that a service does not have. Fixed, including routing its
  messages into the event log.

  **Two points remain open**, and both only matter in real operation:
  whether the service survives a reboot, and whether it reaches the vault
  as LocalSystem — it has no user profile and therefore no `%APPDATA%`.

  Two findings drove the choice: Task Scheduler will start a program
  without a logged-in user but will not keep it alive — if it crashes, it
  stays down. And NSSM, the most widespread wrapper, has had no stable
  release in over a decade.

  **When setting it up the first time**, run `mailburg server` by hand
  alongside to verify the settings before touching the service.

- [ ] **Pull mail out of MailStore Home** — and with it the load test against
  roughly 700,000 messages. The Windows VM has been up since 2026-08-27;
  MailStore Home runs in it but cannot reach the archive: "Invalid crypt key".
  The cause is unresolved; it has been attempted once so far, under time
  pressure.

  **The archive will not be deleted before that has been seriously attempted.**
  On 2026-08-28 the question came up of simply throwing it away, on the
  assumption that its contents were in MailBurg anyway. That is not the case:
  imports came from Thunderbird and over IMAP; nobody has got at MailStore. What
  is in there, nobody knows.

  And it is not a small amount: **37 GB, 9,380 files, business correspondence
  from 2010 to 2024.** Retention periods therefore apply — six years for
  commercial letters, ten for accounting-relevant records. Everything from 2016
  onward is still mandatory today. A program meant to help meet such deadlines
  must not become the reason for breaching them.

  Open questions from back then: what does MailStore Home offer under "Export"?
  How many messages are there? The MailStore format itself will not be reverse
  engineered — an archive that pulls mail out of a reconstructed format cannot
  guarantee byte fidelity.

  **The order is the right one anyway** (Stephan, 2026-08-26): first it has to
  show how stably MailBurg runs over weeks. A load test on a corpus that cannot
  be replaced proves little while the foundation is unproven.

### Do not touch

- **The schedules are as Stephan wants them** (2026-08-26): retrieval into the
  business archive every 30 minutes, into the private archive once a day, backup
  of both monthly keeping two generations. That is not a misconfiguration but
  intent — in business someone is waiting for an answer, privately nothing is
  urgent.

## Done

### October and November 2026 – the company archive goes live

Five weeks in one block, because this list was not kept up during that
time. The detailed account is in [CLAUDE.md](CLAUDE.md) (in German).

- [x] **The company archive runs on a Windows server.** (2026-10-02 to
  2026-10-07) First 70,133 messages, then the MailStore corpus:
  **589,058 messages, hash chain intact across 589,710 entries.** Every
  one of the 827,199 exported files is accounted for; the arithmetic
  balances without remainder and was checked from both ends.

  That closes the item »700,000 messages from MailStore« which had
  been sitting here since 2026-08-26 – along with the question whether
  search still holds up at half a million. It does: fractions of a
  second at an office workstation.

- [x] **The Windows service works.** (2026-10-02) It had never been
  started since it was built on 2026-08-31; for five weeks the source
  said »not verified«. The first run turned up five faults, two of
  which would have sunk the deployment: uvicorn's logging assumes a
  console, and as LocalSystem the service could not find the search
  index – without saying so.

- [x] **The fetch inside the service had never run.** (2026-10-06,
  versions 1.7.8 and 1.7.9) Two faults in the same function, which had
  never been reached. There were tests for everything *around* it,
  none for the way in. And the closing message said »nothing new in 7
  mailboxes« while all seven had failed.

- [x] **The service now runs OCR.** (2026-10-09, version 1.8.1)
  `core/erkennung.py` has always said »a small time budget after every
  fetch«; `ui/arbeit.py` did that, `server/abruf.py` never called it.
  A server has no window – so **every** incoming scan stayed mute.

- [x] **A semicolon swallowed every report recipient but the first.**
  (2026-10-09, version 1.8.2) And the test in the setup window
  reported success anyway. For a fault report that means: the stand-in
  waits for a warning that never comes.

- [x] **The AppImage could not find any certificates.** (2026-10-19,
  version 1.8.3) The bundled OpenSSL only knows the paths of the build
  system; without `SSL_CERT_FILE` every TLS connection failed.
  Reported by joka63, who had tried it on NixOS. The launcher now
  looks for certificates on the host system.

- [x] **`install.sh` detects NixOS and explains why it cannot work
  there.** (2026-11-01, version 1.8.4) A PySide6 wheel from PyPI
  expects system libraries at fixed places such as `/usr/lib64`; NixOS
  has no such place. It cannot be fixed, only explained – with two
  routes alongside, because a dead end without a way out is worse than
  no message. joka63's explanation was more useful than any error
  message would have been.

- [x] **The test run crashed on shutdown once there were enough
  tests.** (2026-10-09) Signal 11 after the last test, while all 2,395
  reported »OK«. Five guesses built and pushed, the fifth made it
  worse – then ten tests doing nothing but `assertTrue(True)` settled
  it in three minutes: it was never the code, it was the number of
  tests. Fixed with `tests/lauf.py`, at the symptom, and with eight
  tests watching the runner.

- [x] **`pruefen` names missing messages in plain words.**
  (2026-10-07) Faced with a finding, the first question is not »how
  many« but »which« – and mailbox, folder, date, sender and subject
  sit right there in the journal entry.

- [x] **The web interface shows the message next to the hit list.**
  (2026-11-04, version 1.8.5) Requested by a colleague, with MailStore
  as the model. One third list, two thirds message, without
  JavaScript – the selection hangs on the address. The window has a
  toggle for it under *Ansicht*.

  **Run against the company archive the same day**, in the browser as
  well as in the window – so the usual caveat »only checked against
  test data« does not apply here.

- [x] **Virus scanner exclusions are in the guides.** (2026-10-09)

- [x] **Browser screenshots are produced by the screenshot tool.**
  (2026-10-02) `werkzeuge/screenshots_server.py`, using QtWebEngine
  rather than Playwright – no second browser download for a handful of
  pictures.

### 2026-09-04

Two items off the list, plus version **1.3.0**.

- [x] **Restore is complete.** Many messages at once out of the archive —
  as Maildir, MBOX, individual `.eml` files or back into a mailbox over
  IMAP. Details above under "From the third user feedback"; here only the
  sentence it was all about: **running it twice writes nothing twice.**

- [x] **The red crest is in the web interface.** Generated since 08-31,
  fetched by not a single place until today.

- [x] **How to update on Linux is now in the guide.** `git pull` and
  `install.sh` again — plus the sentence that archive, account list,
  search index and keyring stay untouched. That was written nowhere, and
  it is the first question anyone asks before updating.

### 2026-09-01

- [x] **JMAP as a second retrieval path.** (2026-09-01) Requested by a
  user. `sources/jmap.py`, guide in [docs/jmap.md](docs/jmap.md)
  (German).

  The gain is `Email/changes`: it answers in one request what has
  arrived since the last run. Over IMAP, MailBurg approximates that via
  the highest known message number per folder — and messages filed
  retroactively slip through.

  Folders are judged by their role, not their name; the Gmail case
  (`all` contains everything twice) is covered. The message itself comes
  byte for byte via the download URL.

  **Once open: a real provider.** Verified only against
  `tests/fake_jmap.py`. **Settled on 2026-09-03** — the user who had asked
  for JMAP pulled around 5,000 messages from a self-hosted Stalwart, 200 of
  them in under five seconds.

  Fastmail is still open, and it is not the same thing: sign-in there uses
  an access token instead of username and password, and the folder roles
  come from someone else's server. A free trial account exists.

- [x] **An orphaned lock is cleared away by MailBurg itself**
  (2026-09-01), and where that is not safe, it asks. Four situations;
  only the last — a lock from another machine — needs a decision, and
  the user makes it.

- [x] **Rebuilding the index brings back recognised PDF text.**
  (2026-09-01) The comment in `erkennung.py` had always said which key
  was meant for it; nobody ever picked it up.

### 2026-08-31

- [x] **RFC 3161 timestamps.** (2026-08-31)
  `mailburg siegel ARCHIVE --zeitstempel freetsa` fetches third-party
  attestation. The hash chain proves the *order* of entries, not the
  point in time — that timestamp comes from your own machine, and clocks
  can be set.

  What travels is a SHA-256, 32 bytes. Explicitly opt-in and never
  preset: MailBurg promises to connect only to the mail servers you
  entered yourself.

  ASN.1 by hand (`core/der.py`), no third-party library — verified
  against `openssl`, which reads the requests and verifies the tokens.
  MailBurg does not check the service's signature itself; `siegel
  --ausgeben` writes state and token to files along with the
  `openssl ts -verify` that does.

  **Done on 2026-09-21:** both configured services were asked and
  answered — FreeTSA and the DFN authority. The FreeTSA token then
  passed independent verification:

  ```
  openssl ts -verify -data stand.txt -in stempel.tst -token_in -CAfile cacert.pem
  → Verification: OK
  ```

  This shows that MailBurg's hand-built ASN.1 produces requests a real
  service accepts, and that its answers verify with standard tools.

  **One finding came out of it, and it concerned the advice, not the
  code:** the verification command appeared in the module header and in
  the error message shortened to `openssl ts -verify` — without
  `-token_in`. Like that it aborts, with an ASN.1 message that looks
  like a broken token. Nobody had ever run it. It now lives in one
  place (`zeitstempel.openssl_befehl()`), and a guard test searches the
  whole repository for shortened calls.

- [ ] **What remains open about timestamps.** The run was a single
  manual sample. Still unverified: a seal in daily use over weeks, the
  behaviour when a service is temporarily unreachable, and whether
  stored tokens still verify after the archive has moved. The root
  certificate belongs next to the archive for that — the guide says so,
  nobody has done it.

- [x] **Interface legibility.** (2026-08-31) One report about a
  too-narrow dropdown turned into six rounds and four classes of fault:
  dropdowns sized by the layout rather than their contents; popup lists
  stuck at 120 px while the box grew; dialog sizes as guessed numbers;
  and wrapped text squeezed flat because Qt only asks for the required
  height when told to.

  Plus: the font size only reached the main window — menus, dialogs and
  the reading window are separate windows. And **Ctrl++ did nothing**,
  because the same shortcut sat twice on the same action; Qt treats that
  as ambiguous and fires neither.

  `werkzeuge/lesbarkeit.py` makes the check repeatable.

- [x] **Archive encryption.** (2026-08-31) The last open piece of the
  Server Edition. `mailburg anlegen … --verschluesseln`, or the checkbox
  in the wizard; messages and journal are encrypted, that is everything
  inside the archive folder. Guide:
  [docs/verschluesselung.md](docs/verschluesselung.md) (German).

  Two levels (an archive key, wrapped in both the passphrase *and* a
  recovery key) so that changing the passphrase does not mean rewriting
  700,000 files. File names are masked too — the plaintext hash would
  have revealed whether a given message is in the archive.

  scrypt instead of Argon2id, against the original design: it ships in
  `hashlib`, and an archiving program should still reach its keys in
  twenty years without installing anything.

  **The search index stays open** — see "Encrypt the search index too"
  above. That caveat is stated in every guide.

  Three faults surfaced while building it, two of them in old code: the
  derivation parameters that did not match what the key was derived
  with; the truncated journal line that locked the archive out; and the
  lock file left behind, again.

- [x] **Conversation threads.** (2026-08-31) When a matter went back and
  forth, MailBurg now shows the whole exchange: in the preview as a line
  (*Gespräch: 7 Nachrichten – erste vom …, letzte vom …*), in the browser
  as a clickable list below the message.

  **Held together by the headers, not by the subject.** Every reply carries
  the identifiers of its predecessors in `References`; the first of them is
  the root of the thread, and everything sharing that root belongs
  together. Subjects change along the way ("Re:", "AW:", "Fwd:"), and two
  messages with "Rechnung" in the subject usually have nothing to do with
  each other. Demonstrated on the test archive: of four messages titled
  "Angebot", three are chained — the thread finds exactly those three and
  leaves the fourth alone.

  Those identifiers appear sometimes with angle brackets and sometimes
  without. Take them as they come and you build threads that never meet;
  they are therefore stored in one consistent form.

  A thread passes through the same permission check as search — the test in
  `tests/test_sicht.py` insists on it. And it is never guaranteed complete:
  what never reached the archive is missing here too. That caveat is on the
  page, not just in the manual.

  **Existing archives need a `mailburg neuaufbau ARCHIVE`.** The
  information sits in every message but was not carried into the search
  index before 0.12 (`SCHEMA_VERSION` 1 → 2); an older archive will not
  open until then. Backfilling the column empty would have been easier
  and worse — threads would look complete while being half. Nothing is
  lost, and the command the message points to reaches an archive whose
  index is outdated.

- [x] **Dates now follow the rest: German.** (2026-08-31) `ui/datum.py`
  asked `QLocale` and thus the system setting, while `ui/app.py` pins Qt's
  own labels to German **deliberately**. The result was "Weiter" beside
  "8/24/2026", and on a build server with no locale, "24 08 2026".

  Stephan's decision: German everywhere. The conversion now lives in
  `core/sprache.py`, so the window and the web interface use the same one.
  The search form's date fields follow it too — whoever types there types
  in the same notation as the query language (`seit:01.01.2025`).

  The test that used to assert the language decides the format now asserts
  the opposite.

### 2026-08-30

- [x] **The way back: "Open in mail client".** All three routes out of the
  archive now exist. Right-click a message and it opens in Thunderbird, Outlook
  or Apple Mail.

  Confirmed on Stephan's machine the same evening: "works perfectly". So the
  route is not merely built but exercised — on Linux with Thunderbird. Windows
  and macOS remain unverified; there it is `os.startfile` and `open` that decide
  what happens.

  **The question was never the opening, it was the file.** An `.eml` is the
  complete message — body, attachments, addresses. In a shared temp directory
  anyone on a multi-user machine could read it; it therefore lives in the user's
  cache, in a directory with `0700`, and the file itself has `0600`.

  **It has to disappear again, too.** Immediately is not an option — the mail
  client is still reading it. Cleanup happens twice: on the next open, everything
  older than four hours; on MailBurg exit, the whole directory. Anything Windows
  holds open stays until next time and aborts nothing.

- [x] **Exclusion rules for private mail.** Built as classification rules:
  `core/regeln.py`, `mailburg regeln`, *Mail → Classify on arrival …*,
  [docs/regeln.md](docs/regeln.md).

  **Different from what was originally intended here.** The item was called
  "exclusion" — exempting mail from being archived. Decided otherwise with
  Stephan on 2026-08-30: everything is fetched, the rule only determines the
  classification. A rule that prevents fetching throws away what it matches;
  whoever later notices it reached too far has lost that mail, if the mailbox has
  since been cleared. A wrong classification can be taken back.

  The original purpose is met — private mail is no longer subject to a retention
  period — but the data-protection thought behind the old entry only halfway: the
  message still *sits* in the business archive. Anyone who does not want it there
  at all deletes it; classified as private, no retention period stands in the way.

  The note from 2026-08-26 still holds and is now in the guide as well:
  **separating at the source is preferable.** Separate mailboxes are a fact; a
  rule is an assurance the program has to give. But whoever inherits a
  mixed-use company account can no longer restructure — the rule is for them.

- [x] **Windows 11 verified on real hardware.** The first run outside the VM,
  with a freshly built `.exe` from commit `70403ee`. Schedule, backup dialog and
  everything else worked — Stephan: "Everything else worked."

  Two findings no VM could have produced:

  **Startup takes seconds, not twenty.** In the VM it was 20–25 seconds; nearly
  all of that went to virtualisation, not to unpacking the 160 MB. That also
  settles whether a single file is the right delivery form — it is.

  **The splash image is gone.** It failed to appear on real hardware too — only
  an empty window: "it's exactly the same window that opens with nothing in it,
  just like in the VM". Two genuine bugs had been fixed before that (16-bit
  instead of 8, `always_on_top`), and the image was flawless in the end — why the
  resource never arrives is now under open questions.

  It was removed anyway, and for a different reason: with a startup of a few
  seconds the point of it is gone. An image that flashes up and vanishes unsettles
  more than the wait it was meant to cover — an empty one all the more. The
  reasoning is in `werkzeuge/mailburg.spec`; a test holds it in place.

- [x] **Rebuild the `.exe` before testing it.** That morning a screenshot showed
  the old scheduling error ("unexpected node", `RandomDelay`) — which had not been
  in the source since the previous day. The file that had been run was older than
  the fix.

  That is the expensive mistake of this kind: you test an old build and take the
  finding for current. Whoever sets up the next test builds first and writes down
  the commit it was built from.

  The same screenshot did produce a real find, though: the message read
  "enth„lt" instead of "enthält". Fixed, see the changelog.

- [x] **Fixed mangled umlauts in Windows error messages.** Console programs on
  Windows write in the OEM code page (cp850 in Germany), where byte 0x84 is "ä";
  Python decoded in the ANSI code page cp1252, where the same byte is a quotation
  mark. Every message returned by `schtasks.exe` was affected — precisely the
  sentences someone is meant to read when something went wrong.

- [x] **Fixed: the backup dialog silently overwrote its own setting.** It read
  back *whether* backups run and *where to*, but not how often and how many
  generations. "Monthly, two generations" therefore became a daily overwrite of
  the same file on the next confirmation.

- [x] **The Windows guide is complete.** The last missing image — the main window
  with the example archive — has been taken.

- [x] **Number agreement on the command line.** Twelve places, among them "hash
  chain: intact (1 entries)" — that one was on no list. Found by creating an
  archive with a single message and running every command once.

- [x] **WinError 123 is explained.** A path with an unresolved variable is not a
  "disk gone".

- [x] **The English TODO brought up to date.** It dated from before 2026-08-26 and
  listed OCR and OAuth2 as open although both have long existed. Anyone reading
  only English took MailBurg to be further behind than it is — the inverse of what
  `RECHTLICHES.md` demands, but wrong either way. While at it, both lists are back
  in the same order.

### 2026-08-29

- [x] **OAuth2.** Sign-in without an app password per RFC 7636 (PKCE), tokens in
  the keyring, refresh with lead time when the connection is opened, operable
  from both the GUI and the command line. [docs/oauth2.md](docs/oauth2.md). What
  remains unverified about it is under open questions above.

- [x] **Cleaned the images out of the history.** An old revision of
  `docs/bilder/automatisierung.png` showed the real backup path, with Stephan's
  first name in it. The text cleanup from the same day had not caught it:
  `git filter-repo --replace-text` works on text, and a PNG is binary.

  All forty image revisions in the history were checked with OCR; exactly one was
  affected. Verified against a fresh clone from GitHub afterwards: 39 image
  revisions, all clean. 196 commits, both tags in place, release v0.10.0 and its
  `.exe` intact.

- [x] **Ten bugs from the screenshot pass.** Triggered by an example archive
  holding exactly one message: "1 messages in archive" in the status bar, the same
  gap when classifying, in the retention report, when importing a backup and on
  the assistant's final page; plus "The archive is in None", an image that showed
  something other than its caption, seventeen empty alt texts, "? (2)" for
  messages without a readable date, and `C:/Users/…` instead of `C:\Users\…` on
  Windows. All fixed, with tests.

- [x] **The backup dialog proposes a folder.** Previously, confirming produced an
  error message about an empty field the dialog itself had left empty. Cloud
  before external disk before another drive; never the home folder, and no
  proposal at all rather than one on the archive's own disk.

- [x] **The image of the schedule dialog on Windows** is in the guide.

- [x] **What happens if someone renames an IMAP folder?** Reproduced and fixed.
  The suspicion held: the folder was tracked twice, every message gained a second
  location, and the journal doubled. Three messages produced six entries instead
  of three; five thousand, accordingly.

  It is detected via `UIDVALIDITY`, which stays the same across a rename — RFC
  3501 requires that. RFC 8474 (`OBJECTID`) would be the cleaner route, but far
  from every server knows it.

  **Only when exactly one folder vanished and exactly one is new.** Two folders
  can carry the same `UIDVALIDITY`; the standard only demands uniqueness within
  one folder over time. In case of doubt nothing happens — then it reads twice, as
  before. A wrongly merged folder would be considerably worse.

### 2026-08-28

- [x] **The `.exe` for Windows.** A single file, 152 MB, no Python and no
  installation. Built by GitHub itself and attached to
  [v0.10.0](https://github.com/Stephan-Lefty/MailBurg/releases/tag/v0.10.0). Text
  recognition is included — poppler, tesseract and the German language data.

- [x] **Tried out in the VM with a real mailbox.** Setup, IMAP retrieval, search,
  preview, text recognition and scheduled retrieval via the Windows Task
  Scheduler. Six bugs came to light that would never have shown on Linux — among
  them two that would have made the schedule unusable.

- [x] **Umlaut transliteration in search.** The question "is it worth the effort?"
  answered itself on measurement: it was not only `mueller` but also `strasse`
  against `straße` — and Switzerland has no ß at all. The query now fans out by
  itself.

- [x] **Does MailBurg report a missing backup destination?** Reproduced: it did
  not. MailBurg created the folder with `mkdir -p`, wrote the backup into it and
  returned 0. With a mount point whose volume was not mounted, the backup would
  have landed on the system disk — and it would only have been noticed when
  needed.

  MailBurg now places a marker in the destination and checks for it. If it is
  missing from an empty or absent folder, the scheduled run aborts with exit code
  1 instead of writing to the wrong place. Manual creation stays allowed —
  somebody standing in front of it is setting things up. Plus a warning if backup
  and archive would sit on the same volume.

- [x] **`konten zuordnung` shows archive names, not identifiers**, and groups the
  output by archive. The question is "what ends up in my business archive?", and a
  list repeating an identifier for every mailbox answered it only laboriously.
  Names MailBurg cannot resolve stay identifiers: an archive on a disconnected
  disk still has mailboxes.

- [x] **Retention categories: classification exists now.**
  `mailburg einstufen ARCHIVE QUERY CATEGORY`, with journal operation `classify`
  and a dry run unless `--wirklich` is given. The effect is demonstrated too: a
  message from 2019 is locked until the end of 2027 as an accounting record, and
  already free as a commercial letter.

  **In the interface as well:** *Mail → Set retention …*, with a window that says
  in advance how many messages are affected and how long they will be protected
  afterwards. Visible only in a business archive.

  Whether commercial letter and accounting record can be told apart automatically
  remains open and was deliberately left alone: a suggestion the user confirms
  presumes they can judge it — and with a wrong automation nobody notices.

- [x] **Retention due report.** `mailburg faellig` and a prompt in the interface,
  once a year from 1 May onward.

  The date goes back to Stephan: "then this question only comes once a year." Not
  from 1 January, when the periods lapse — a message that appears on every launch
  gets clicked away unread.

  **In private archives too**, also his suggestion, but in a different tone: no
  retention periods, just a note about mail older than ten years, and explicitly
  the sentence that age is no reason to delete.

- [x] **Subject access export under Art. 15 GDPR.** `mailburg auskunft` and
  *Archive → GDPR subject access …*. As a ZIP with the unmodified `.eml` files and
  a cover sheet, not as PDF: printing a message to PDF means altering it.

  The cover sheet names explicitly what MailBurg *cannot* decide — third-party
  data in the same messages (Art. 15(4)) and completeness across multiple
  addresses. The operation is journalled, because of the accountability duty in
  Art. 5(2).

- [x] **Generate procedural documentation.** `mailburg verfahrensdoku` and
  *Archive → Procedural documentation …*. Seven sections as Markdown; whatever
  MailBurg cannot know is left as `[BITTE ERGÄNZEN]` and counted on save.

  Only the mailboxes of *this* archive are listed. The account list applies to the
  whole program — anyone running two archives would otherwise have the same
  mailboxes in both documents, and neither would state the truth.

- [x] **What happens to an archive on a disk that disappears mid-run?**
  Reproduced by pulling the archive directory away during an import of 3,000
  messages — for the program much the same as an unplugged disk.

  **The archive stays intact.** 1,000 messages stored, hash chain unbroken,
  journal and storage in agreement. The order storage → journal → index holds what
  it promises. No torso is left at the original path either.

  **The message was no good.** A bare Python traceback came through — a wall of
  lines that fails to answer the only question that matters: is my archive broken
  now? It now says what happened, that nothing can have come to harm, and what to
  do. Exit code 4.

### 2026-08-27

- [x] **Windows exercised in operation.** The first real run at all. MailBurg
  starts, the interface appears, the assistant runs through, the free-space
  display is right, and passwords land in Credential Manager. Four bugs surfaced —
  the Python placeholder in `install.ps1`, a wrong version number in
  `pyproject.toml`, a greyed-out Next button without explanation, and an assistant
  that assigned mailboxes to no archive. All fixed.

  With that the Windows promise in the README is demonstrated rather than
  asserted. macOS remains untried, with no prospect of a test machine.

- [x] **Dark theme: delineating the panels.** Measuring showed it was not a colour
  problem but an edge problem: between window background and content area lies a
  contrast ratio of 1.15, in *every* theme. Borders are now drawn in the system
  colour `Mid` — for all windows, including the groups in first-time setup, which
  Stephan had named as the worst. Placeholder text gets 70% opacity in the dark
  instead of Qt's 50.

- [x] **Scans with enormous page dimensions.** A scan from the iPhone camera app
  measures 4507 × 6681 points; at 300 dpi that would be 523 megapixels, which
  tesseract choked on silently. Resolution now follows page size.
  Password-protected PDFs report that instead of passing themselves off as "no
  text recognised".

- [x] **Report documents that yielded almost no text.** Processed does not mean
  read — without being told, people later think their archive is incomplete.

- [x] **The newest message is on top when opening**, the same for every archive.

- [x] **Menu item "Help → About".** Author, version and the two routes for bug
  reports.

### 2026-08-26

- [x] **Recognise duplicate attachments only once.** An attachment on several
  messages went through tesseract repeatedly. Measured on the business archive:
  222 documents processed, but only 67 distinct ones — 70% of the compute time was
  copies. The attachment's bytes are now compared, across runs and archives;
  `mailburg vorrat` catches up on already-processed holdings.

- [x] **Graphical interface with PySide6.** Three panes, search as you type,
  preview with attachment list, double-click opens a message in its own window.
  Plus menus for Archive, Mail, Search, View, Settings and Help, a manual in ten
  chapters, and font sizes via Ctrl + / − / 0.

- [x] **Advanced search form modelled on MailStore.** It assembles a query and
  displays it — the form can do nothing the query language cannot.

- [x] **The way back into the mailbox**, two of three routes: "Restore…" via IMAP
  `APPEND` with the original date, into a different mailbox than the origin if
  wanted, and "Save as file…" as `.eml`. Attachments open on double-click.

- [x] **Re-index existing archives**, exercised on both archives. The program now
  points this out by itself when the index is empty but files are on disk.

- [x] **Text recognition from the interface.** In parallel across several cores,
  core count selectable, smallest documents first, keeps running in the background
  when the window is closed.

- [x] **Archive backup as a single compressed file**, with a schedule via systemd
  timers, one unit per archive.

### 2026-08-25

- [x] **Archive format with hash chain.**
- [x] **Byte-exact, content-addressed storage.**
- [x] **Tombstones and retention protection.**
- [x] **Search index with a second index over trigrams.**
- [x] **Mail parsing, robust against broken headers and encodings.**
- [x] **Thunderbird, Maildir and MBOX sources.**
- [x] **Command line and 121 tests.**
- [x] **Legal situation for DE/AT/CH worked through.**
- [x] **Query language extended:** `datei:*.jpg` with wildcards via GLOB,
  `archiviert:` for the time of ingestion into the archive (from the journal, not
  from the clock), `groesse:>5MB`, `wichtigkeit:hoch` from all three common
  headers, plus `cc:`, `bcc:` and `direkt:` via a dedicated recipient table.
- [x] **IMAP retrieval with account management.** Passwords in the keyring,
  incremental via `UIDVALIDITY` and the high-water mark from the archive, failed
  messages are set aside for a retry. `CONDSTORE` was left out: it only helps in
  catching up changed flags, and we archive those as a snapshot anyway.
