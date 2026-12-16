# Fingersatz-Kern (v0.13.0: dein eigener Griff-Stil; v0.12.0: bequem vor gestreckt; v0.11.0: L1 über eine ganze Handlage; v0.10.0: Sinn-Regeln mit Reparatur; v0.9.0: Regel R1 gleicher Ton = gleicher Finger; v0.8.0: beide Hände, Akkorde, Hand-Zuordnung, Stil „einfach“, gleich vor bequem)

## Dein Griff-Stil (neu in 0.13.0, App v6.22)
Felix 16.12. (Sprachgespräch, Griff für Griff am Klavier): „Die App sagt mir, welcher Finger wohin – oft fühlt sich das nicht richtig an. Ein einheitliches Konzept für mich.“
Gilt mit `PROFILES.meine.innen = true` und nur im App-Stil `einfach` (Schalter „Lehrbuch“ rechnet wie bisher; `{ innen: false }` = Vergleichswert). Werte in `FELIX`.

| Stelle | dein Griff | vorher |
|---|---|---|
| Akkord C-E-G, dann A (rechts) | 1-2-3, dann 4 | 1-3-5, 4 |
| C-E-G → C-F-A | 1-2-3 → 1-2-3 | 1-3-5 → 1-3-5 |
| G – E oben – C | 1-3-2 (innen spreizen) | 1-5-3 |
| Lauf E F G A H C D hoch | 1 2 3 1 2 3 4 (Daumen drunter) | 2 3 4 1 2 3 4 |
| Lauf D C H A G F E runter | 4 3 2 1 3 2 1 (3 über den Daumen) | 4 3 2 1 4 3 2 |
| Terzen C-E, D-F, E-G | 1-3, 2-4, 1-3 (oder 1-2, 1-3, 2-4) – ohne kleinen Finger | 1-3, 2-4, 3-5 |
| Akkord Fis-A-Cis | 2-3-4 (Daumen weg von Schwarz) | 1-3-5 |
| links A-C-E | 3-2-1 | 5-3-1 |
| links C-E-G → H-D-G | 3-2-1 → 3-2-1 (Daumen bleibt auf G) | 5-3-1 → 5-3-1 |
| links C – G – E oben | 5-2-1 (er: 5-4-1 „passt fast“) | 5-1-3 |
| gleich geblieben | E F G A H = 1-2-3-4-5; Oktave C–C = 1-5; links C-G-C = 5-2-1 | |

Umsetzung:
- **Akkorde:** innere Finger. Kleiner Finger +3, Ringfinger +1, ausgelassener Finger +0,75 (ab 3 Tönen). Eigene Griff-Tabelle je Akkordform `STD_GRIPS_FELIX`
  (Dreiklang 1-2-3, links 3-2-1; Septakkord 1-2-3-4; mit Oktave 1-2-3-5) statt 1-3-5 – gilt nicht, wenn sie den Daumen auf Schwarz legen würde (+3 Daumen auf Schwarz im Akkord).
- **Melodie rechts:** kleiner Finger +1,5 (außer bei Sprüngen ab einer kleinen Septime – da gehört er hin), Ringfinger +0,75. Daumen–Zeige-/Mittelfinger dürfen spreizen
  (keine „Reichweite“-Kosten, Bequem-Grenze wie vor 0.12); Paare ohne Daumen nutzen deine Messung vom 27.11. als bequem. „Bequem = entspannt“ (0.12) gilt nur noch für Daumen–4/5.
- **Links** darf der kleine Finger ran (Bass), Hand soll liegen bleiben: Lagenwechsel mitten in der Phrase +2,5.
- **Läufe:** Muster vom Laufanfang her (`FELIX_RUN`, geht vor dem Tonart-Muster): Gruppen 3, 4, 3, 4 …, Rest ≤ 5 läuft aus; runter von hinten gerechnet (letzter Ton Daumen);
  Daumen nie auf Schwarz (Untersatz eine Taste früher/später, schwarzer Anfangston mit 2).
- **Terzen-Ketten:** rutscht ein Finger ohne gemeinsamen Ton auf die Nachbartaste (1-2 → 1-2), +2,5 je Finger.

Test: `node test/t-felix-griffe.js` (14 Stellen, alle OK). Lehrbuch-Tests (t-akkorde, t-links, t1) laufen ohne Stil und sind unverändert grün.
Messung (41 Songs ohne Handy-Scans, `node tools/bench/fingerregeln.js`): Verstöße ohne Marke 107 → 99; hinter Marke 1 466 → 1 726 (S1 960 → 1 131, S2 456 → 549).
`fingerpruef.js`: Marke „hier anders“ 3,43 → 3,79 % der Töne, Akkord-Arten mit mehreren Griffen 200 → 213 von 2 112. `t-stil`: gleiche Form + Tastenfarben im häufigsten Griff 81,4 %.
Folge: „falling in love“ Zeile 7 (Fis – Dis – Cis – Dis) wird wieder 1-3-2-3 statt 1-5-4-5 (0.12) – bei Felix nachgefragt.

## Bequem vor gestreckt (neu in 0.12.0, App v6.15)
Felix 16.12.: „Mach alle Noten so, dass sie möglichst bequem sind. Wenn es nicht anders geht, auch mal gestreckt, aber möglichst bequem immer.“
Befund („falling in love“, Zeile 7): F#4 – D#5 – C#5 – D#5 bekam 1 – 3 – 2 – 3. Der Daumen bleibt auf F#4, der Mittelfinger muss eine Sexte weit greifen.
Grund: Im Profil `meine` galten weite Spannen als „bequem“ (Daumen–Mittelfinger bis 9 Halbtöne, Zeige–Mittelfinger bis 5).
Änderung: `PROFILES.meine.bequem = true` – bequem ist jetzt die entspannte Hand (Daumen-Paare: Parncutt MaxRel 5/7/9/10, andere Paare: Parncutt MaxComf).
Die gemessene Grenze (`max`) bleibt: gestreckt geht weiter, kostet aber. App: gespeicherter Fingersatz aus Modul < 0.12 wird einmal ganz neu gerechnet.
Messung (154 Songs): Zeile 7 jetzt 1 – 4 – 3 – 4. „falling in love“: Streckungen schneller Folgen 24 → 11, Fly Me 0 → 0, Für Elise 6 → 6.
Preis (`node tools/bench/fingerregeln.js`): Verstöße ohne Marke 222 → 271 (L1 194 → 221, Z2 28 → 47, K1 0 → 3 in zwei fremden Songs). Felix' Songs ohne neue Verstöße prüfen.

## L1 über eine ganze Handlage (neu in 0.11.0, App v6.10)
Felix 14.12. („this is what falling in love feels like“): „die Fingersätze werden oft noch falsch gemacht“ – er legt sie beim Üben im Kopf selbst um.
Befund: D#5 – F#4 – D#5 bekam 5 und 3, obwohl der Daumen auf F#4 liegen blieb. L1 griff nicht, weil F#4 weiter als 4 Halbtöne weg ist.
Änderung: `L1_RANGE` 4 → 9 (eine Sexte: die Hand liegt noch in derselben Lage) im Modul und im Prüfer; `W_K1` 8 → 24 (sonst tauscht die Reparatur zwei L1 gegen ein Kreuzen ohne Daumen).
Messung 14.12. (154 Songs, `node tools/bench/fingerregeln.js`): L1 nach neuer Lesart **2 019 → 194** (117 → 57 Songs), K1 0, Z2 28 (unverändert), R1/G1/G2/Z1/S1/S2 0.
Preis (`node tools/bench/fingerpruef.js`): gleiche 4-Griff-Folgen 4,88 → 5,52 % verschieden, gleiche 8-Griff-Stellen 3,20 → 3,79 % (alle hinter Marke „anders“), Marke „anders“ 2,54 → 2,87 % der Töne.
Felix' Songs: „falling in love“ 20 von 391 Tönen ändern den Finger (rechte Hand: kein Fingerwechsel auf derselben Taste binnen 1,5 s mehr, vorher 6); Fly Me und Für Elise unverändert.
Verworfen: `L1_RANGE` 12 (eine Oktave) – 2 393 → 234, aber 24 statt 1 Stelle mit Marke „springen“.

## Sinn-Regeln (neu in 0.10.0, App v6.03)
Felix 05.12.: „dass der Fingersatz immer richtig ist und keine Fehler mehr kommen“. Feste Regeln, die jeder Fingersatz erfüllen muss (Ziel: 0 Verstöße in allen Songs):
- **R1** gleicher Ton hintereinander = gleicher Finger · **G1/G2** Griff: jeder Finger einmal, richtige Reihenfolge, nicht weiter als Felix' Hand
- **K1** Kreuzen nur Daumen mit 2/3/4 (ohne Pause, Schritt ≤ 7) · **Z1** derselbe Finger auf neue Taste nur mit genug Zeit
- **Z2** derselbe Finger rutscht nicht ohne Pause auf eine Taste ≤ 4 Halbtöne daneben (zügiges Tempo; Gleiten Schwarz → Weiß erlaubt)
- **L1** ruhige Lage: kommt eine Taste nach ≤ 3 nahen Tönen (±4, ≤ 1,5 s) wieder, behält sie ihren Finger (außer nach ≥ 1 s Abstand)
- **S1/S2** gleiche Stelle / gleicher Akkord im Song = gleiche Finger („gleich im Song“ geht vor „gleich in allen Songs“, Felix 05.12.)

Umsetzung: `ruleEngine(groups, P)` zählt Verstöße gewichtet (unspielbar 100 ≫ R1 30 ≫ K1 8 > Z2 5 > L1 4). `regelPass` in `computeHand` sucht je Verstoß
in einem Fenster (±1…3 Griffe, höchstens 7 freie Einheiten; eine Folge desselben Tons = eine Einheit) die Finger mit den wenigsten Verstößen, dann die bequemsten
(Rückwärts-Regeln → Abbruch aussichtsloser Zweige, Zwischenspeicher für Übergänge). Ablauf: Kern → R1 → Regeln → Angleichen (darf keine Regel brechen) → R1 → Regeln
→ noch einmal Angleichen → Regeln → Marken. `GL.MEHR` 4 → 8 (gleiche Stellen dürfen etwas unbequemer werden; verdrehte Finger verhindern jetzt K1/L1).
`{ regeln: false }` schaltet ab. `r.regeln` = { vorher, repariert, rest } (gewichtet).
`Fingering.checkRules(noten, finger, { hand })` prüft einen fertigen Fingersatz → beteiligte Notenindizes (App: gespeicherter Fingersatz wird nur dort neu gerechnet).

Prüfer (unabhängig vom Rechenweg): `node tools/bench/fingerregeln.js [--detail] [--song TEIL] [--nur handy|midi|echt] [--ziel]`.
Messung 05.12. (153 Songs: 112 Handy-Scans, Fly Me, Für Elise, 39 Kanal-MIDIs): Verstöße ohne Marke **1 903 → 125**, Songs ganz ohne Verstoß **11 → 120**.
K1 269 → 0, L1 1 504 → 92, Z2 130 → 33, R1/G1/G2/Z1/S1/S2 → 0. Felix' Songs (Sing, Fly Me, Für Elise, We Wish You, Snowman): 0.
Preis: gleiche 4-Griff-Folgen 4,72 → 5,02 % verschieden, gleiche 8-Griff-Stellen 3,16 → 3,30 % (hinter Marke „anders“); Rechenzeit ~2× (alle Handy-Scans 12 → 27 s).

## R1 – gleicher Ton hintereinander = gleicher Finger (neu in 0.9.0, App v5.87)
Felix 28.11.: „Zweimal derselbe Ton nacheinander, aber auf einmal ein anderer Finger – das darf nicht passieren.“ In `computeHand` (`r1Pass`, vor und nach dem Angleichen):
jede Folge desselben Tons (Einzeltöne derselben Taste direkt hintereinander) bekommt EINEN Finger – der, mit dem die Übergänge hinein/heraus am günstigsten sind; notfalls bekommen
bis zu 3 Einzeltöne davor/danach andere Finger; geht auch das nicht, gilt die Regel trotzdem (Marke „springen“). Ausnahme nur unter `T.REPEAT_MIN` (0,07 s).
Das Angleichen (Griff-/Figuren-Verzeichnis) darf keinen Fingerwechsel auf derselben Taste schaffen. `{ r1: false }` schaltet ab. `r.r1` = Zählung.
Messung (78 Songs, `node tools/bench/fingerstil.js`): Tonwiederholung mit Fingerwechsel 150 von 5 929 → 0 (12 schneller als 0,07 s ausgenommen).
Lieder wie im Buch 94/111 → 103/111. Preis: T5 (gleiche 4-Griff-Folgen, t-haende-songs) 95,8 → 94,6 %. Test: `test/t-r1-wiederholung.js`.

In der App eingebettet (`web/index.html`, Block `fingering-js`). Nach jeder Änderung hier: `python3 tools/fingering/einbauen.py`, dann `python3 tools/bench/fingertest.py`.

`fingering.js` – ein Modul, keine Abhängigkeiten. Im Browser als `window.Fingering`, in Node per `require`.

## Benutzen

```js
const r = Fingering.computeFingering(noten, {
  profile: Fingering.PROFILES.meine,   // oder .standard, .klein, oder eigene Werte
  fixed: { 12: 3 },                    // deine Vorgaben: Note 12 mit Finger 3
});
r.fingers[i]     // 1–5
r.open[i]        // true = zwei Lösungen fast gleich gut → du wählst
r.alt[i]         // die andere gute Lösung bei "offen"
r.status[i]      // 'frei' | 'fest' | 'muster' | 'wiederholung' | 'ausnahme'
r.explain(i)     // "3 – Lehrbuch-Muster C-Dur; danach Daumenuntersatz auf F. Finger 4 wäre +2,8 Punkte teurer: …"
r.violations     // unmögliche Griffe (Ziel: leer)
r.patterns       // erkannte Tonleitern/Arpeggien
r.repeats        // angeglichene Wiederholungen (+ Ausnahmen "nur hier")

const r2 = Fingering.withFixed(r, 12, 3);   // Korrektur setzen, Rest wird neu berechnet
```

`noten` = `[{ midi, start, dur }, …]` in Sekunden.

## Gleich vor bequem, ehrliche Marken, gespeicherter Fingersatz (neu in 0.8.0, App v5.68)

Rangfolge fürs Auswendiglernen: **spielbar → gleich → fest → bequem**.

```js
const r = Fingering.computeHand(noten, { hand: 'R', style: 'einfach', keep: { 12: 3 } });
r.mark[i]     // '' | 'anders' | 'brechen' | 'springen' | 'zuviel'
r.gleich      // { akkorde, figuren, anders, grund } – was angeglichen wurde und warum der Rest nicht ging
```
- **Griff-Verzeichnis:** jede Akkord-Art (gleiche Tasten) bekommt einen Griff. **Figuren-Verzeichnis:** jede wiederkehrende Folge von 4 Griffen
  (nur Tasten, Rhythmus egal) bekommt einen Fingersatz. Angeglichen wird nur, wo es spielbar bleibt und kein einzelner Übergang um mehr als
  `GL.MEHR` (4 Punkte = ein Lagenwechsel) schlechter wird. `{ gleich: false }` schaltet das ab (Vergleichswert), `{ gleichMehr: n }` ändert die Grenze.
- **`anders`:** eine Stelle von mindestens 8 gleichen Griffen (`GL.MARKE`) oder ein Akkord weicht trotzdem ab – sichtbar statt still.
- **`zuviel`:** mehr als 5 Töne in einer Hand → kein Finger (0). Früher brach hier die ganze Rechnung ab.
  **`brechen`:** Griff zu weit. **`springen`:** Wechsel in der Zeit nicht machbar. Bei beiden bleibt die Zahl stehen (womit man landet).
- **`keep`:** gespeicherte Finger (App: `it.fing`). Zählen beim Rechnen wie eine Vorgabe, aber ohne Status `fest`.
  Die App liest den gespeicherten Fingersatz und ruft das Modul nur noch auf, wenn sich Noten geändert haben.

Prüfstand über alle Songs (98 Handy-Scans, 40 Kanal-MIDIs, Fly Me, Für Elise):
```
node tools/bench/fingerpruef.js [--stabil] [--ziel] [--detail] [--ohnegleich] [--mehr N] [--json DATEI]
```
Stände liegen in `pruefstand/` (vorher 0.7.0, 0.8.0 ohne/mit Gleichheit). Zahlen und Grenzen: Projekt-Dokument `claude/fix-v5.68-fingersatz-fest.md`.

## Stil (neu in 0.4.0)

`{ style: 'einfach' }` (App-Standard ab v5.04): Lehrbuch-Tonleiter-Fingersatz nur in schnellen Läufen (≤ 0,3 s je Ton);
Unter-/Übersetzen bei ruhigem Tempo kostet +3; nach langen Tönen (≥ 1,2 s Abstand) wird die Hand in Ruhe versetzt;
Versetzen auf einen langen Ton ist etwas günstiger. Ohne `style` (= 'lehrbuch') rechnet das Modul wie bisher.
Kurze Wiederholungen (< 6 Töne) zählen nur, wenn auch der letzte Ton gleich lang ist (beide Stile).

## Beide Hände, Akkorde (neu in 0.3.0)

```js
const hand = Fingering.assignHands(alleNoten);          // ['L','R',…] – nur nötig, wenn die Daten keine Hand haben
const r = Fingering.computeHand(notenEinerHand, { hand: 'L', profile: Fingering.PROFILES.meine });
r.fingers / r.open / r.status   // status zusätzlich 'akkord', 'akkord-wiederholung'
r.chords        // Griffe: { notes:[Index…], fingers:[…], rolled }
r.rolled        // Griffe, die für die Hand zu weit sind → brechen/Pedal
r.explain(i)    // "5 – Akkord C3–E3–G3 mit 5-3-1. …"
Fingering.checkHand(noten, fingers, profil, hand)   // unabhängige Prüfung (Griffe + Griffwechsel)
Fingering.unavoidableHand(noten, profil, hand)      // Stellen, die mit keinem Griff gehen
```
`computeFingering(noten, { hand: 'L' })` rechnet eine einstimmige Linie links (intern an D gespiegelt:
weiß bleibt weiß, Abstände bleiben gleich; eigene Lehrbuch-Tabellen für Tonleitern und Arpeggien links).

## Eigene Handwerte

```js
{ name: 'ich', span15: { comf: 12, max: 14 }, span12: { comf: 7, max: 11 } }
```
1–3, 1–4 und die Paare ohne Daumen werden daraus geschätzt (`Fingering.pairTable(profil)` zeigt die Tabelle).

## Tests

```
node test/t0-grundfaelle.js                 # Fünftonlage & kurze Figuren
node test/t1-tonleitern.js                  # T1 mit deinen Werten
node test/t1-tonleitern.js --profile klein  # andere Hand
node test/t1-tonleitern.js --pure           # nur Kostenmodell, ohne Lehrbuch-Schicht
node test/t-funktionen.js                   # Vorgaben, Wiederholungen, Ausnahmen, Begründungen
node test/t2-t5-songs.js [--detail]         # T2 + T5 an Testmelodien und Song-Daten aus dem Repo, 3 Handgrößen
node test/vergleich.js                      # App ↔ unabhängiger Prüfer (10 Stellen)
node test/t1-tonleitern.js --hand L         # T1 linke Hand (auch --profile klein/standard)
node test/t-links.js                        # Spiegeltest, Chromatik/Fünftonlage/Alberti links, T2 links
node test/t-akkorde.js                      # Dreiklänge, Umkehrungen, Kadenz, gehaltener Bass, zu weit, schnell, gleiche Akkorde
node test/t-haende-zuordnung.js             # Hand-Zuordnung gegen bekannte Hände (kt-test-301…315)
node test/t-haende-songs.js [--detail]      # T2 + T5 beide Hände mit allen Tönen, 3 Handgrößen
node test/t-lieder.js [--einfach]           # bekannte Lieder mit Lehrbuch-Fingersatz, rechts + links
node test/t-flaggen.js                      # Stellen, die du mit ⚑ markiert hast (Stil einfach)
node test/t-haende-songs.js --einfach       # T2/T5 im Stil der App
```

`r.releaseHints` = Noten, die laut Daten weiterklingen, aber zu weit weg zum Halten sind
(vor dem nächsten Ton loslassen / Pedal). Das ist ein Hinweis, kein Verstoß.

## Aufbau (wo steht was)

1. `T` – Zeitgrenzen (wann ist ein Sprung zu schnell)
2. `K` – alle Kosten als benannte Konstanten
3. `R` – Regeln (Mindestlänge Tonleiter 6 Töne, Wiederholung ab 4 Tönen, "offen" bei < 10 %)
4. Hand: Spannen-Tabelle aus deinen Werten (Parncutt-Grundlage)
5. Kosten: zwei Töne (`trans`), ein Ton (`nodeCost`), drei Töne (`triCost`)
6. Viterbi 2. Ordnung (rechnet Drei-Ton-Regeln exakt mit)
7. Lehrbuch-Muster: Tonleitern (Dur, Moll harm./nat.) und Arpeggien
8. Wiederholungen: gemeinsamer Fingersatz über alle Vorkommen inkl. Ein-/Ausstieg
9. Stufe-A-Prüfung `checkPlayable` – unabhängig vom Optimierer
