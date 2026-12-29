##############################################################################
#
#  PROJEKT:   Kullerbunt 1.2.3 fuer FreeGEOS
#  DATEI:     kullerb.gp  -  Geode-Parameter fuer den GLUE-Linker
#
##############################################################################

# Interner Name (acht Zeichen, dann die Art) und der Name, den man im
# GeoManager sieht
name     kullerb.app
longname "Kullerbunt"

# Kennung KUBU mit eigener Hersteller-ID 16506 (Programm und Icon)
tokenchars "KUBU"
tokenid    16506

# Ein Programm mit eigenem Prozess, das nur einmal zugleich laufen darf.
# class = Klasse des Prozesses, appobj = Programm-Objekt (beide kullerb.goc)
type   appl, process, single
class  KProcessClass
appobj KApp

# heapspace: geschaetzter Speicherbedarf; danach entscheidet GEOS, ob das
# Programm noch dazupasst. stack: Stapel des Prozess-Threads in Bytes.
heapspace 6000
stack     4000

# Benutzte Bibliotheken: Kern, Oberflaeche, C-Funktionen, Klang
library geos
library ui
library ansic
library sound

# Speicherbloecke (@start ... @end im Quelltext). ui-object: Objekte, die im
# UI-Thread laufen. lmem read-only shared: nur Daten, die sich nie aendern.
resource AppResource  ui-object
resource Interface    ui-object
# Das Spielfeld laeuft im UI-Thread; der Prozess-Thread spielt die Klaenge.
resource Content      ui-object
resource ICONRESOURCE ui-object
resource StringsUI    lmem read-only shared
# Bilder, erzeugt von tools/make_sprites.py (Namen siehe ksprite.goh).
# Viele kleine Bloecke: GEOS laedt nur, was gerade zu sehen ist, und kann
# jeden Block einzeln wieder aus dem Speicher werfen.
# Die Zeilen zwischen den Marken schreibt das Werkzeug selbst.
# >>> Bilder
resource SprA20       lmem read-only shared
resource SprA21       lmem read-only shared
resource SprA22       lmem read-only shared
resource SprA23       lmem read-only shared
resource SprA30       lmem read-only shared
resource SprA31       lmem read-only shared
resource SprA32       lmem read-only shared
resource SprA33       lmem read-only shared
resource SprA34       lmem read-only shared
resource SprA35       lmem read-only shared
resource SprA40       lmem read-only shared
resource SprA41       lmem read-only shared
resource SprA42       lmem read-only shared
resource SprA43       lmem read-only shared
resource SprA44       lmem read-only shared
resource SprA45       lmem read-only shared
resource SprA46       lmem read-only shared
resource SprA47       lmem read-only shared
resource SprA48       lmem read-only shared
resource SprB20       lmem read-only shared
resource SprB21       lmem read-only shared
resource SprB22       lmem read-only shared
resource SprB30       lmem read-only shared
resource SprB31       lmem read-only shared
resource SprB32       lmem read-only shared
resource SprB33       lmem read-only shared
resource SprB34       lmem read-only shared
resource SprB40       lmem read-only shared
resource SprB41       lmem read-only shared
resource SprB42       lmem read-only shared
resource SprB43       lmem read-only shared
resource SprB44       lmem read-only shared
resource SprB45       lmem read-only shared
# <<< Bilder
# Programmcode, aufgeteilt mit #pragma code_seg: so muss nie alles zugleich
# im Speicher sein
resource LandCode     code read-only shared
resource DrawCode     code read-only shared
resource HudCode      code read-only shared
resource LogicCode    code read-only shared

# Klassen, deren Objekte in den Bloecken oben stehen: GEOS muss sie beim
# Laden finden koennen
export KContentClass
export KFieldClass
export KApplicationClass
