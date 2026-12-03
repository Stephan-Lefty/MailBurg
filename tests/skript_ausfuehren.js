/* Führt das eingebettete Skript der Weboberfläche wirklich aus.

   **Warum eine eigene Datei und kein Test, der im HTML nach Text
   sucht.** Ob `sessionStorage.setItem` im Quelltext steht, sagt
   nichts darüber, ob es beim richtigen Klick aufgerufen wird. Am
   2026-12-03 ging es genau um ein Verhalten – die Stelle in der
   Trefferliste soll den Klick überleben –, und das lässt sich nur
   durch Ausführen prüfen.

   Gelesen wird das Skript aus der gebauten Seite, nicht aus einer
   Kopie: Eine Kopie wäre beim nächsten Eingriff still veraltet.

   Das DOM hier ist von Hand gebaut und absichtlich winzig. Eine
   echte Browser-Umgebung (jsdom) wäre eine Fremdabhängigkeit für
   ein Skript von vierzig Zeilen.

   Aufruf:  node tests/skript_ausfuehren.js <seite.html>
   Ausgabe: eine Zeile JSON je Fall, für test_stelle_bleibt.py.
*/
"use strict";

const fs = require("fs");

const seite = fs.readFileSync(process.argv[2], "utf8");
const treffer = seite.match(/<script>([\s\S]*?)<\/script>/);
if (!treffer) {
  console.error("Kein <script> in der Seite gefunden");
  process.exit(2);
}
const skript = treffer[1];

/* ------------------------------------------------ Das kleine DOM */

function umgebung({hash, markiert, scrollY, vorschauOffset = 0}) {
  const horcher = {};
  const protokoll = {gespeichert: null, gelesen: 0, scrollTo: [], sichtbar: 0};
  const speicher = {};

  /* Die rechte Spalte. Sie rollt fuer sich, und der Browser traegt
     ihre Rollposition von der vorigen Mail auf die neue - deshalb
     steht hier ein Anfangswert ungleich null. */
  const vorschau = {scrollTop: vorschauOffset};

  const knopf = {
    hash: "",
    host: "archiv.example",
    hasAttribute: () => false,
    scrollIntoView: (wie) => {
      protokoll.sichtbar += 1;
      protokoll.wie = wie;
    },
  };

  const dokument = {
    documentElement: {classList: {add() {}, remove() {}}},
    addEventListener: (art, fn) => {
      (horcher[art] = horcher[art] || []).push(fn);
    },
    querySelector: (wahl) => {
      if (wahl === "ol.treffer a.offen") return markiert ? knopf : null;
      if (wahl === ".vorschau") return vorschau;
      return null;
    },
  };

  const fenster = {
    scrollY,
    addEventListener: () => {},
    scrollTo: (x, y) => protokoll.scrollTo.push(y),
  };

  const ablage = {
    getItem: (k) => {
      protokoll.gelesen += 1;
      return k in speicher ? speicher[k] : null;
    },
    setItem: (k, v) => {
      speicher[k] = v;
      protokoll.gespeichert = v;
    },
    removeItem: (k) => { delete speicher[k]; },
  };

  return {horcher, protokoll, knopf, dokument, fenster, ablage,
          vorschau, ort: {hash}, speicher};
}

function laufen(welt) {
  const fn = new Function(
    "document", "window", "sessionStorage", "location", "setTimeout",
    welt.skript);
  fn(welt.dokument, welt.fenster, welt.ablage, welt.ort, () => 0);
}

function feuern(welt, art, ziel) {
  for (const fn of welt.horcher[art] || []) {
    fn({target: {closest: () => ziel}});
  }
}

/* --------------------------------------------------------- Fälle */

const faelle = {};

/* 1. Klick auf einen Treffer merkt sich die Stelle. */
{
  const w = umgebung({hash: "", markiert: false, scrollY: 1840});
  w.skript = skript;
  laufen(w);
  w.knopf.hash = "#t-abc123";
  feuern(w, "click", w.knopf);
  faelle.klick_merkt_stelle = w.protokoll.gespeichert;
}

/* 2. Ein anderer Link merkt sich nichts – eine neue Suche und das
      Blättern sollen oben anfangen. */
{
  const w = umgebung({hash: "", markiert: false, scrollY: 1840});
  w.skript = skript;
  laufen(w);
  w.knopf.hash = "";
  feuern(w, "click", w.knopf);
  faelle.anderer_link_merkt_nichts = w.protokoll.gespeichert;
}

/* 3. Beim Laden mit Treffer-Marke wird die Stelle wiederhergestellt. */
{
  const w = umgebung({hash: "#t-abc123", markiert: false, scrollY: 0});
  w.skript = skript;
  laufen(w);
  w.ablage.setItem("mailburg.stelle", "1840");
  w.protokoll.gespeichert = null;
  feuern(w, "DOMContentLoaded", null);
  faelle.laden_stellt_wieder_her = w.protokoll.scrollTo;
}

/* 4. Ohne Treffer-Marke in der Adresse nicht – sonst versetzte eine
      alte Stelle eine Seite, zu der sie nicht gehört. */
{
  const w = umgebung({hash: "", markiert: false, scrollY: 0});
  w.skript = skript;
  laufen(w);
  w.ablage.setItem("mailburg.stelle", "1840");
  feuern(w, "DOMContentLoaded", null);
  faelle.ohne_marke_kein_sprung = w.protokoll.scrollTo;
}

/* 5. Die Stelle gilt genau einmal. */
{
  const w = umgebung({hash: "#t-abc123", markiert: false, scrollY: 0});
  w.skript = skript;
  laufen(w);
  w.ablage.setItem("mailburg.stelle", "1840");
  feuern(w, "DOMContentLoaded", null);
  feuern(w, "DOMContentLoaded", null);
  faelle.gilt_genau_einmal = w.protokoll.scrollTo;
}

/* 6. Der gewählte Treffer wird ins Bild gerückt – aber nur so weit
      wie nötig. */
{
  const w = umgebung({hash: "#t-abc123", markiert: true, scrollY: 0});
  w.skript = skript;
  laufen(w);
  w.ablage.setItem("mailburg.stelle", "1840");
  feuern(w, "DOMContentLoaded", null);
  faelle.gewaehlter_kommt_ins_bild = w.protokoll.sichtbar;
  faelle.und_zwar_knapp = w.protokoll.wie ? w.protokoll.wie.block : null;
}

/* 7. Ein gesperrter Speicher darf die Seite nicht zerbrechen. */
{
  const w = umgebung({hash: "#t-abc123", markiert: true, scrollY: 900});
  w.skript = skript;
  w.ablage.getItem = () => { throw new Error("Zugriff verweigert"); };
  w.ablage.setItem = () => { throw new Error("Zugriff verweigert"); };
  let geplatzt = false;
  try {
    laufen(w);
    w.knopf.hash = "#t-abc123";
    feuern(w, "click", w.knopf);
    feuern(w, "DOMContentLoaded", null);
  } catch (x) {
    geplatzt = true;
  }
  faelle.gesperrter_speicher_ueberlebt = !geplatzt;
}

/* 8. Eine neu geoeffnete Mail faengt oben an - auch wenn der Browser
      die Rollposition der vorigen uebertragen hat. */
{
  const w = umgebung({hash: "#t-abc123", markiert: true, scrollY: 0,
                      vorschauOffset: 620});
  w.skript = skript;
  laufen(w);
  w.ablage.setItem("mailburg.stelle", "1840");
  feuern(w, "DOMContentLoaded", null);
  faelle.vorschau_faengt_oben_an = w.vorschau.scrollTop;
}

/* 9. Und zwar auch ohne gemerkte Stelle - etwa nach einer neuen
      Suche. Das Zuruecksetzen darf nicht an den returns haengen. */
{
  const w = umgebung({hash: "", markiert: false, scrollY: 0,
                      vorschauOffset: 620});
  w.skript = skript;
  laufen(w);
  feuern(w, "DOMContentLoaded", null);
  faelle.auch_ohne_gemerkte_stelle = w.vorschau.scrollTop;
}

console.log(JSON.stringify(faelle));
