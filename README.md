# Kullerbunt für FreeGEOS

**Version 1.2.3 (29. Dezember 2026):** Das Info-Logo (`Kullerbunt/klogo.goh`) hat jetzt die Endemarke `GSEndString()`. Ohne sie zeigte das Info-Fenster unter ISUI 1280×1024 ein Schraffurband (Johannes' Screenshot von 1.2.2; Minimal-App: ohne Endemarke 8/8 Varianten mit Artefakten, mit zweimal 5× pixelgleich sauber). Sonst unverändert. Von Johannes bestätigt und hochgeladen.

**Version 1.2.2 (28. Dezember 2026):** Im Info-Fenster steht jetzt zusätzlich „Programmiert mit Hilfe von KI (Muse, ChatGPT und Claude)“. Sonst unverändert gegenüber 1.2.1.

Kuller, eine kleine gelbe Kugel, hüpft vom Pad und räumt bunte Steine ab, die
ihr hinterherschauen. FreeGEOS-Fassung von
[Kullerbunt für GeoWorks 1](https://github.com/JMGeithain/geoworks-1-kullerbunt)
mit neu gezeichneten Figuren in vielen Farben, neuer Landschaft und
GEOS-Oberfläche.

![Spiel in FreeGEOS](bilder/kullerbunt.gif)

| 1024 x 768, 256 Farben | VGA 640 x 480, 16 Farben |
|---|---|
| ![1024 x 768](bilder/titel-1024.png) | ![VGA](bilder/vga-16-farben.png) |

## Installation

`fertig/kullerb.geo` in den Ordner `WORLD` kopieren und **Kullerbunt** öffnen.
`kullerbec.geo` ist die Fehlerprüf-Version.

## Bedienung

| Eingabe | Wirkung |
|---|---|
| Maus bewegen | das Pad kommt zum Zeiger |
| Pfeil links / rechts | das Pad läuft, solange die Taste gedrückt ist |
| Klick, Leertaste, Eingabe | Kugel los / weiter |
| P, Esc | Pause / weiter |
| N, F2 | neues Spiel |
| V | volle Fenstergröße ein / aus |
| T | Töne ein / aus |

Trifft Kuller das Pad weit außen, fliegt sie schräger. Jeder Stein, den sie
trifft, ohne zwischendurch auf dem Pad zu landen, zählt fünf Punkte mehr als der
davor. Silbersteine schlafen und brauchen zwei Treffer.

| Geschenk | Wirkung |
|---|---|
| grün | 20 Sekunden breites Pad |
| blau | zwei Kugeln mehr |
| türkis (Schnecke) | 12 Sekunden Schneckentempo |
| weiß mit Herz | ein Herz mehr, höchstens fünf |
| violett mit Stern | 250 Punkte |

Es gibt zwölf Level. Danach beginnt es von vorn, und Kuller wird schneller.
Wechselst du in ein anderes Programm, macht das Spiel von selbst Pause.

*Optionen*: Töne, Tempo, 16 oder viele Farben, Rekord löschen. Alles steht in
`GEOS.INI` unter `[Kullerbunt]`.

## Fenstergröße

Das Fenster öffnet sich in voller Größe und lässt sich beliebig ändern. Die
Steine warten, bis die Größe feststeht, und bauen sich dann auf. Figuren, Schrift
und Pad gibt es 1fach, 1,5fach (Spielfeld ab 900 x 560) und 2fach (ab
1200 x 720).

![Kleines Fenster](bilder/fenster.png)

## Quelltext

| Datei | Inhalt |
|---|---|
| `kullerb.goc` | Klassen, Menüs, Dialoge, Zustand, Nachrichten – **hier anfangen** |
| `klevel.goh` | die Level als Textbilder – hier lassen sich neue zeichnen |
| `klogik.goh` | Spielregeln: Aufteilung, Kugel, Pad, Geschenke |
| `kbild.goh` | was sich geändert hat; Leiste und Tafel |
| `kmal.goh`, `kasm.h` | Bilder im Speicher zusammensetzen |
| `kstein.goh` | Steine und Pad |
| `kland.goh` | die Landschaft |
| `kton.goh` | Klänge |
| `ksprite.goh` | alle Bilder, erzeugt von `tools/make_sprites.py` |
| `kicon.goh` | Programmsymbol, erzeugt von `tools/make_icon.py` |

30 Schritte je Sekunde; langsame Rechner lassen Bilder aus, das Spiel bleibt
gleich schnell. Die geänderten Rechtecke setzt das Programm im Speicher
zusammen und zeigt jedes mit einem `GrDrawBitmap`. Alle Texte
liegen in Ressourcen und lassen sich im ResEdit übersetzen. Kennung `KUBU`,
Hersteller-ID 16506.

Figuren neu zeichnen (Python mit numpy und pillow):

```
python3 tools/make_sprites.py
python3 tools/make_icon.py
```

![Figuren](bilder/figuren.png)

## Bauen

```
copy Kullerbunt %LOCAL_ROOT%\Appl\Kullerbunt
cd %LOCAL_ROOT%\Appl\Kullerbunt
mkmf
pmake depend
pmake kullerbec.geo
pmake kullerb.geo
```

## Geprüft

In FreeGEOS (CI-latest, Dezember 2026) unter DOSBox und DOSBox-X: 1280 x 1024
mit 64K und 256 Farben, 1024 x 768 mit 256 Farben, 800 x 600 mit 64K Farben,
VGA 640 x 480 mit 16 Farben. Bei 50 000 Zyklen und 1280 x 1024 kommen 27 bis 29
von höchstens 30 Bildern je Sekunde an. Die Fehlerprüf-Version lief auf dem
Fehlerprüf-Kernel; in einer Testkopie ging ein Bot dort durch die Level. Noch
nicht angehört: die Klänge (Testrechner ohne Ton).

## Änderungen

- 1.2.1: F1-Hilfe-Fix (siehe „Echte GeoWrite-Hilfe“ unten): keine Selbstauslösung per `HelpSendHelpNotification()` mehr, F1 geht an die Oberfläche (`ATTR_GEN_HELP_FILE` + Kontext „TOC“).
- 1.2: Absturz (KR-09) auf Bildschirmen ab etwa 850 Zeilen behoben. Er konnte
  auftreten, wenn unterhalb von Zeile 767 ein genau einen Punkt breiter Streifen
  neu zu zeichnen war, etwa am Fensterrand oder neben der Tafel.
- 1.1: Zeichnen neu geschrieben, etwa vierzigmal so schnell (1280 x 1024 bei
  50 000 Zyklen: vorher nicht einmal ein Bild je Sekunde). Steine und Pad
  verwenden feste Palettenfarben statt der Farbsuche des Treibers.

2026 © Johannes Möller, Syhra – Apache-Lizenz 2.0

## Echte GeoWrite-Hilfe (25. Dezember 2026)

Aus `hilfe/kullerbunt.txt` wurde die compilierte Hilfedatei `fertig/KULLH.000` („Kullerbunt Hilfe“) erzeugt (mit `tools/hilfe.py`; Inhaltsverzeichnis mit blauen Pfeilen). Sie gehört nach `USERDATA\HELP`; F1 bzw. das Fragezeichen öffnet sie. Nur eine Sprachfassung mit demselben Langnamen darf dort liegen. Version 1.2.1 (25. Dezember 2026): F1 löst die Hilfe nicht mehr selbst per `HelpSendHelpNotification()` aus – diese Routine alloziert zuerst ihren Block (bewegliche Ressourcen können dabei wandern) und kopiert die Text-Literale erst danach über die alten Zeiger, was bei GeoWeihnacht 1.3 mit KR-09 abstürzte, sobald die Hilfedatei installiert war. F1 geht jetzt wie eine unbekannte Taste per `MSG_META_FUP_KBD_CHAR` an die Oberfläche, die die Hilfe über `ATTR_GEN_HELP_FILE` (Programmobjekt) und `ATTR_GEN_HELP_CONTEXT "TOC"` (Hauptfenster) öffnet – derselbe Weg wie der Fragezeichen-Knopf, kein Doppel-Öffnen. Nur lokal gebaut und in Basebox geprüft, noch nicht hochgeladen; Johannes' Retest steht aus.
