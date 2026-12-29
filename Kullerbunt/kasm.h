/***********************************************************************
 *
 *  PROJEKT:   Kullerbunt 1.2.3 fuer FreeGEOS
 *  DATEI:     kasm.h  -  zwei kleine Assembler-Funktionen fuer Watcom
 *
 *  Sie fuellen und kopieren Speicher wortweise. Beim Zusammensetzen der
 *  Bilder steckt viel Rechenzeit in diesen beiden.
 *
 *  "#pragma aux" sagt dem Watcom-Compiler, welche Befehle er anstelle des
 *  Aufrufs einsetzen soll. "parm" nennt die Register fuer die Parameter,
 *  "modify" die, deren Inhalt danach verloren ist.
 *
 *  Beide arbeiten gleich: "shr cx,1" macht aus n Bytes n / 2 Worte, das
 *  uebrige Bit landet im Carry. "rep stosw" / "rep movsw" erledigt die
 *  Worte (und laesst das Carry in Ruhe). "adc cx,cx" holt es zurueck: cx
 *  ist nun 1, wenn n ungerade war, und "rep ...b" schreibt das letzte Byte.
 *
 ***********************************************************************/

/* n Bytes ab d fuellen: abwechselnd unteres und oberes Byte von pair. d in
 * es:di, pair in ax, n in cx. */
extern void FillPair(byte *d, word pair, word n);
#pragma aux FillPair =          \
    "shr cx,1"                  \
    "rep stosw"                 \
    "adc cx,cx"                 \
    "rep stosb"                 \
    parm [es di] [ax] [cx]      \
    modify exact [cx di];

/* n Bytes von s nach d kopieren, immer vorwaerts: PaintLand nutzt das, um
 * ein Muster zu wiederholen (d liegt dort kurz hinter s). s kommt in dx:si,
 * weil ds dem Compiler gehoert und nur kurz geliehen wird. */
extern void CopyFwd(byte *d, const byte *s, word n);
#pragma aux CopyFwd =           \
    "push ds"                   \
    "mov ds,dx"                 \
    "shr cx,1"                  \
    "rep movsw"                 \
    "adc cx,cx"                 \
    "rep movsb"                 \
    "pop ds"                    \
    parm [es di] [dx si] [cx]   \
    modify exact [cx si di];
