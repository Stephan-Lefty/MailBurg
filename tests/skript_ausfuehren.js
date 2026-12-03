/* Führt das eingebettete Skript der Weboberfläche wirklich aus.

   **Warum eine eigene Datei und kein Test, der im HTML nach Text
   sucht.** Ob `fetch` im Quelltext steht, sagt nichts darüber, ob es
   beim richtigen Klick aufgerufen wird – und schon gar nicht, ob ein
   Strg-Klick davon verschont bleibt. Am 2026-12-03 ging es um lauter
   Verhalten, und das lässt sich nur durch Ausführen prüfen.

   Gelesen wird das Skript aus der **gebauten** Seite, nicht aus
   einer Kopie: Eine Kopie wäre beim nächsten Eingriff still
   veraltet.

   Das DOM hier ist von Hand gebaut und absichtlich winzig. Eine
   echte Browser-Umgebung (jsdom) wäre eine Fremdabhängigkeit für ein
   Skript von hundert Zeilen. Was fehlt, fällt sofort auf: Das Skript
   bricht dann, statt still etwas anderes zu tun.

   Aufruf:  node tests/skript_ausfuehren.js <seite.html>
   Ausgabe: eine Zeile JSON, für test_stelle_bleibt.py.
*/
"use strict";

const fs = require("fs");

const seite = fs.readFileSync(process.argv[2], "utf8");
const gefunden = seite.match(/<script>([\s\S]*?)<\/script>/);
if (!gefunden) {
  console.error("Kein <script> in der Seite gefunden");
  process.exit(2);
}
const SKRIPT = gefunden[1];

/* ------------------------------------------------ Das kleine DOM */

function welt(lage = {}) {
  const {
    hash = "",
    markiert = false,
    scrollY = 0,
    vorschauOffset = 0,
    antwortOk = true,
    antwortHatVorschau = true,
    kannFetch = true,
  } = lage;

  const p = {                        // was beobachtet wurde
    gespeichert: null, scrollTo: [], sichtbar: 0, wie: null,
    geholt: null, getauscht: null, gemerkt: null, navigiert: null,
    markiert: null, entmarkiert: null, verhindert: 0,
  };
  const speicher = {};

  const treffer = {
    hash: "",
    href: "https://archiv.example/?q=x&zeigen=abc123#t-abc123",
    host: "archiv.example",
    hasAttribute: () => false,
    classList: {
      add: () => { p.markiert = "neu"; },
      remove: () => { p.entmarkiert = "neu"; },
    },
    scrollIntoView: (wie) => { p.sichtbar += 1; p.wie = wie; },
  };
  /* Der bereits markierte Treffer. **Er braucht auch
     ``scrollIntoView``** – beim Laden einer Seite ist er derjenige,
     den das Skript ins Bild rückt, und beim Austausch derjenige, dem
     die Markierung abgenommen wird. Dass hier zuerst nur
     ``classList`` stand, fiel sofort auf: Fall 6 meldete 0 statt 1. */
  const alterTreffer = {
    classList: {remove: () => { p.entmarkiert = "alt"; }},
    scrollIntoView: (wie) => { p.sichtbar += 1; p.wie = wie; },
  };
  const vorschau = {
    scrollTop: vorschauOffset,
    replaceWith: (neues) => { p.getauscht = neues.kennzeichen; },
  };

  const horcher = {};
  const dokument = {
    documentElement: {classList: {add() {}, remove() {}}},
    addEventListener: (art, fn) => {
      (horcher[art] = horcher[art] || []).push(fn);
    },
    querySelector: (wahl) => {
      if (wahl === "ol.treffer a.offen") return markiert ? alterTreffer : null;
      if (wahl === ".vorschau") return vorschau;
      if (wahl.indexOf("zeigen=") !== -1) return treffer;
      return null;
    },
  };

  /* ``location.href = …`` ist eine Navigation, keine Zuweisung –
     deshalb mit Setter, sonst sieht der Test sie nicht. */
  const ort = {hash};
  Object.defineProperty(ort, "href", {
    get: () => "https://archiv.example/?q=x",
    set: (v) => { p.navigiert = v; },
  });

  const fenster = {
    scrollY,
    addEventListener: (art, fn) => {
      (horcher[art] = horcher[art] || []).push(fn);
    },
    scrollTo: (x, y) => p.scrollTo.push(y),
    fetch: kannFetch ? () => {} : undefined,
    DOMParser: kannFetch ? function () {} : undefined,
    history: kannFetch ? {pushState: () => {}} : undefined,
  };

  const ablage = {
    getItem: (k) => (k in speicher ? speicher[k] : null),
    setItem: (k, v) => { speicher[k] = v; p.gespeichert = v; },
    removeItem: (k) => { delete speicher[k]; },
  };

  const holen = (url) => {
    p.geholt = url;
    return Promise.resolve({
      ok: antwortOk,
      status: antwortOk ? 200 : 403,
      text: () => Promise.resolve("<html></html>"),
    });
  };

  const parser = function () {};
  parser.prototype.parseFromString = () => ({
    querySelector: (w) =>
      (w === ".vorschau" && antwortHatVorschau)
        ? {kennzeichen: "frisch"} : null,
  });

  const verlauf = {pushState: (a, b, url) => { p.gemerkt = url; }};
  const element = {prototype: {replaceWith: () => {}}};

  return {p, horcher, dokument, fenster, ablage, ort, treffer, vorschau,
          holen, parser, verlauf, element, kannFetch};
}

function laufen(w) {
  new Function(
    "document", "window", "sessionStorage", "location", "setTimeout",
    "fetch", "DOMParser", "history", "Element", SKRIPT
  )(w.dokument, w.fenster, w.ablage, w.ort, () => 0,
    w.kannFetch ? w.holen : undefined,
    w.kannFetch ? w.parser : undefined,
    w.kannFetch ? w.verlauf : undefined,
    w.kannFetch ? w.element : undefined);
}

function feuern(w, art, ziel, zusatz = {}) {
  const e = Object.assign(
    {target: {closest: () => ziel}, button: 0, defaultPrevented: false,
     ctrlKey: false, metaKey: false, shiftKey: false, altKey: false,
     preventDefault: () => { w.p.verhindert += 1; }},
    zusatz);
  for (const fn of w.horcher[art] || []) fn(e);
}

/* Der Austausch läuft über Promises – zwei Umdrehungen der Schlange
   abwarten, sonst misst man vor dem Ergebnis. */
const ruhe = async () => {
  for (let i = 0; i < 4; i++) await new Promise((f) => setImmediate(f));
};

/* --------------------------------------------------------- Fälle */

async function main() {
  const f = {};

  /* 1. Klick auf einen Treffer merkt sich die Stelle. */
  {
    const w = welt({scrollY: 1840});
    laufen(w);
    w.treffer.hash = "#t-abc123";
    feuern(w, "click", w.treffer);
    f.klick_merkt_stelle = w.p.gespeichert;
  }

  /* 2. Ein anderer Link merkt sich nichts – eine neue Suche und das
        Blättern sollen oben anfangen. */
  {
    const w = welt({scrollY: 1840});
    laufen(w);
    w.treffer.hash = "";
    feuern(w, "click", w.treffer);
    f.anderer_link_merkt_nichts = w.p.gespeichert;
  }

  /* 3. Beim Laden mit Treffer-Marke wird die Stelle wiederhergestellt. */
  {
    const w = welt({hash: "#t-abc123"});
    laufen(w);
    w.ablage.setItem("mailburg.stelle", "1840");
    feuern(w, "DOMContentLoaded", null);
    f.laden_stellt_wieder_her = w.p.scrollTo;
  }

  /* 4. Ohne Treffer-Marke in der Adresse nicht. */
  {
    const w = welt();
    laufen(w);
    w.ablage.setItem("mailburg.stelle", "1840");
    feuern(w, "DOMContentLoaded", null);
    f.ohne_marke_kein_sprung = w.p.scrollTo;
  }

  /* 5. Die Stelle gilt genau einmal. */
  {
    const w = welt({hash: "#t-abc123"});
    laufen(w);
    w.ablage.setItem("mailburg.stelle", "1840");
    feuern(w, "DOMContentLoaded", null);
    feuern(w, "DOMContentLoaded", null);
    f.gilt_genau_einmal = w.p.scrollTo;
  }

  /* 6. Der gewählte Treffer wird ins Bild gerückt – knapp. */
  {
    const w = welt({hash: "#t-abc123", markiert: true});
    laufen(w);
    w.ablage.setItem("mailburg.stelle", "1840");
    feuern(w, "DOMContentLoaded", null);
    f.gewaehlter_kommt_ins_bild = w.p.sichtbar;
    f.und_zwar_knapp = w.p.wie ? w.p.wie.block : null;
  }

  /* 7. Ein gesperrter Speicher darf die Seite nicht zerbrechen. */
  {
    const w = welt({hash: "#t-abc123", markiert: true, scrollY: 900});
    w.ablage.getItem = () => { throw new Error("verweigert"); };
    w.ablage.setItem = () => { throw new Error("verweigert"); };
    let geplatzt = false;
    try {
      laufen(w);
      w.treffer.hash = "#t-abc123";
      feuern(w, "click", w.treffer);
      feuern(w, "DOMContentLoaded", null);
    } catch (x) { geplatzt = true; }
    f.gesperrter_speicher_ueberlebt = !geplatzt;
  }

  /* 8. Eine neu geöffnete Mail fängt oben an. */
  {
    const w = welt({hash: "#t-abc123", markiert: true, vorschauOffset: 620});
    laufen(w);
    w.ablage.setItem("mailburg.stelle", "1840");
    feuern(w, "DOMContentLoaded", null);
    f.vorschau_faengt_oben_an = w.vorschau.scrollTop;
  }

  /* 9. Auch ohne gemerkte Stelle – etwa nach einer neuen Suche. */
  {
    const w = welt({vorschauOffset: 620});
    laufen(w);
    feuern(w, "DOMContentLoaded", null);
    f.auch_ohne_gemerkte_stelle = w.vorschau.scrollTop;
  }

  /* 10. Ein schlichter Klick tauscht nur die rechte Spalte. */
  {
    const w = welt();
    laufen(w);
    w.treffer.hash = "#t-abc123";
    feuern(w, "click", w.treffer);
    await ruhe();
    f.klick_holt_nur_die_vorschau = w.p.geholt;
    f.und_tauscht_sie_aus = w.p.getauscht;
    f.ohne_die_seite_zu_verlassen = w.p.navigiert;
    f.der_link_wird_abgefangen = w.p.verhindert;
  }

  /* 11. Die Markierung wandert mit. */
  {
    const w = welt({markiert: true});
    laufen(w);
    w.treffer.hash = "#t-abc123";
    feuern(w, "click", w.treffer);
    await ruhe();
    f.alte_markierung_weg = w.p.entmarkiert;
    f.neue_markierung_da = w.p.markiert;
  }

  /* 12. Die Adresse kommt in den Verlauf – sonst zeigt ein Neuladen
         etwas anderes als der Bildschirm. */
  {
    const w = welt();
    laufen(w);
    w.treffer.hash = "#t-abc123";
    feuern(w, "click", w.treffer);
    await ruhe();
    f.adresse_gemerkt = w.p.gemerkt;
  }

  /* 13. **Strg-Klick bleibt ein Strg-Klick.** Wer einen neuen Tab
         will, bekommt die ganze Seite, nicht eine halbe. */
  {
    const w = welt();
    laufen(w);
    w.treffer.hash = "#t-abc123";
    feuern(w, "click", w.treffer, {ctrlKey: true});
    await ruhe();
    f.strg_klick_wird_nicht_abgefangen = w.p.geholt;
    f.und_nicht_verhindert = w.p.verhindert;
  }

  /* 14. Mittlere Maustaste ebenso. */
  {
    const w = welt();
    laufen(w);
    w.treffer.hash = "#t-abc123";
    feuern(w, "click", w.treffer, {button: 1});
    await ruhe();
    f.mittelklick_wird_nicht_abgefangen = w.p.geholt;
  }

  /* 15. **Scheitert der Austausch, wird navigiert.** Lieber die
         ganze Seite als ein Klick, der nichts tut. Das ist auch der
         Fall »Anmeldung abgelaufen«: Dann kommt die Anmeldeseite
         zurück, in der es keine Vorschau gibt. */
  {
    const w = welt({antwortHatVorschau: false});
    laufen(w);
    w.treffer.hash = "#t-abc123";
    feuern(w, "click", w.treffer);
    await ruhe();
    f.ohne_vorschau_wird_navigiert = w.p.navigiert;
  }

  /* 16. Und bei einer Fehlerantwort genauso. */
  {
    const w = welt({antwortOk: false});
    laufen(w);
    w.treffer.hash = "#t-abc123";
    feuern(w, "click", w.treffer);
    await ruhe();
    f.bei_fehler_wird_navigiert = w.p.navigiert;
  }

  /* 17. **Ohne fetch im Browser bleibt der Link ein Link.** Das ist
         die Grundlage, auf der alles andere nur eine Verbesserung
         ist. */
  {
    const w = welt({kannFetch: false});
    laufen(w);
    w.treffer.hash = "#t-abc123";
    feuern(w, "click", w.treffer);
    await ruhe();
    f.ohne_fetch_kein_eingriff = w.p.verhindert;
  }

  console.log(JSON.stringify(f));
}

main();
