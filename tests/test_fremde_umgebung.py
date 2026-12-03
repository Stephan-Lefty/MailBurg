"""Ein fremdes Programm bekommt die Umgebung des Systems, nicht unsere.

**Gemeldet von joka63 am 2026-12-02**, der das AppImage unter NixOS
mit ``appimage-run`` laufen ließ:

    Außerdem kann die AppImage-Version keinen PDF-Viewer für
    PDF-Anhänge öffnen.

**Die Ursache steht in PyInstallers eigener Dokumentation.** Eine
gepackte Fassung setzt beim Start ``LD_LIBRARY_PATH`` auf die
mitgelieferten Bibliotheken, damit der eigene Code sie findet – und
sichert den Wert von vorher in ``LD_LIBRARY_PATH_ORIG``. Ein
Kindprozess erbt den umgebogenen Pfad: Der PDF-Betrachter des
Anwenders lädt dann MailBurgs Qt und libstdc++ statt seiner eigenen
und startet gar nicht erst. Die Dokumentation empfiehlt deshalb
ausdrücklich, den Originalwert vor jedem ``Popen()``
wiederherzustellen.

**Unter NixOS fällt es zuerst auf**, weil dort nichts im Systempfad
liegt, was zufällig passen könnte. Der Fehler steckt aber in jeder
gepackten Fassung – auch im AppImage auf Debian.
"""

from __future__ import annotations

import os
import subprocess
import unittest
from pathlib import Path
from unittest import mock

from mailburg.core import werkzeuge


class FremdeUmgebungTest(unittest.TestCase):
    """Was in der Umgebung landet, die wir weitergeben."""

    def test_der_originalpfad_wird_wiederhergestellt(self):
        """So, wie PyInstaller es vorsieht."""
        with mock.patch.dict(os.environ, {
            "LD_LIBRARY_PATH": "/tmp/_MEI12345/lib",
            "LD_LIBRARY_PATH_ORIG": "/usr/lib/x86_64-linux-gnu",
        }, clear=False):
            umgebung = werkzeuge.fremde_umgebung()

        self.assertEqual(
            umgebung["LD_LIBRARY_PATH"], "/usr/lib/x86_64-linux-gnu")

    def test_ohne_original_faellt_der_eintrag_ganz_weg(self):
        """**Nicht auf leer setzen.** Ein leerer ``LD_LIBRARY_PATH``
        heißt für den Lader »suche im aktuellen Verzeichnis« – das
        ist schlimmer als keiner und obendrein eine Einladung, eine
        untergeschobene Bibliothek zu laden.

        Der Fall tritt ein, wenn der Anwender die Variable vorher
        gar nicht gesetzt hatte; dann gibt es kein ``…_ORIG``.
        """
        umwelt = {k: v for k, v in os.environ.items()
                  if k != "LD_LIBRARY_PATH_ORIG"}
        umwelt["LD_LIBRARY_PATH"] = "/tmp/_MEI12345/lib"

        with mock.patch.dict(os.environ, umwelt, clear=True):
            umgebung = werkzeuge.fremde_umgebung()

        self.assertNotIn("LD_LIBRARY_PATH", umgebung)

    def test_ohne_gepackte_fassung_bleibt_alles_wie_es_ist(self):
        """Aus dem Quelltext gestartet ändert sich nichts – und das
        ist der Normalfall, in dem die meisten Tests laufen."""
        umwelt = {k: v for k, v in os.environ.items()
                  if not k.startswith(("LD_LIBRARY_PATH", "DYLD_", "LIBPATH"))}
        umwelt["PATH"] = "/usr/bin"

        with mock.patch.dict(os.environ, umwelt, clear=True):
            umgebung = werkzeuge.fremde_umgebung()

        self.assertEqual(umgebung, umwelt)

    def test_auch_macos_und_aix(self):
        """Dieselbe Falle, andere Namen – sie stehen in derselben
        Tabelle der PyInstaller-Dokumentation."""
        namen = {name for name, _ in werkzeuge.UMGEBOGEN}

        self.assertIn("DYLD_LIBRARY_PATH", namen)
        self.assertIn("LIBPATH", namen)

    def test_die_uebrige_umgebung_bleibt_unangetastet(self):
        """**Nur die Bibliothekspfade.** ``DISPLAY``, ``HOME`` und
        ``XDG_RUNTIME_DIR`` braucht der PDF-Betrachter, um überhaupt
        ein Fenster aufzubekommen."""
        with mock.patch.dict(os.environ, {
            "LD_LIBRARY_PATH": "/tmp/_MEI1/lib",
            "DISPLAY": ":0",
            "HOME": "/home/jemand",
        }, clear=False):
            umgebung = werkzeuge.fremde_umgebung()

        self.assertEqual(umgebung["DISPLAY"], ":0")
        self.assertEqual(umgebung["HOME"], "/home/jemand")


class AufrufstellenTest(unittest.TestCase):
    """Und dass die Stellen sie auch benutzen.

    **Geprüft wird der Aufruf, nicht nur die Funktion.** Eine
    Hilfsfunktion, die niemand ruft, ist genau die Sorte Änderung,
    die in diesem Projekt schon mehrfach wirkungslos im Repository
    lag.
    """

    def test_ein_anhang_wird_mit_systemumgebung_geoeffnet(self):
        import sys

        from mailburg.core import rueckgabe

        if sys.platform == "win32":
            self.skipTest("os.startfile kennt keine Umgebung")

        with mock.patch.object(subprocess, "Popen") as popen:
            rueckgabe._dem_system_uebergeben(Path("/tmp/anhang.pdf"))

        self.assertIn(
            "env", popen.call_args.kwargs,
            "Der Anhang wird mit unserer Umgebung geöffnet – im "
            "AppImage startet der PDF-Betrachter dann nicht",
        )

    def test_das_terminal_bekommt_sie_auch(self):
        """**Hier wiegt es doppelt:** Was im Terminal läuft, ist
        ``apt-get`` – das soll Pakete in der Umgebung des Systems
        installieren, nicht in unserer."""
        from mailburg.core import nachruesten

        baustein = nachruesten.Baustein(
            name="Texterkennung", wofuer="x" * 40, pruefen="tesseract",
            pakete={"apt": ("tesseract-ocr",)})

        with mock.patch.object(nachruesten, "paketverwaltung",
                               return_value="apt"), \
                mock.patch.object(nachruesten, "terminal",
                                  return_value=("/usr/bin/xterm", "-e")), \
                mock.patch.object(nachruesten.subprocess, "Popen") as popen:
            nachruesten.im_terminal([baustein], "/tmp/marke")

        self.assertIn("env", popen.call_args.kwargs)


if __name__ == "__main__":
    unittest.main()
