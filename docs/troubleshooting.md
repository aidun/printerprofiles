# Fehlerbilder

[← Zurück zur Übersicht](../README.md)

Vom Symptom zum Parameter. Jeder Eintrag nennt die wahrscheinlichste Ursache zuerst
und sagt, welcher Wert in `src/` anzupassen ist.

---

## Schnellzuordnung

| Symptom | Wahrscheinlichste Ursache | Abschnitt |
|---|---|---|
| Erste Schicht haftet nicht | Bett zu kalt, Düse zu hoch | [Haftung](#haftung) |
| Ecken heben ab | Kühlung zu stark, Bett zu kalt | [Warping](#warping) |
| Feine Fäden zwischen den Teilen | zu heiß, Einzug zu kurz | [Fädenbildung](#fädenbildung) |
| Wände zu dünn, Löcher in der Oberfläche | Unterextrusion | [Unterextrusion](#unterextrusion) |
| Teil lässt sich in Schichten trennen | zu kalt, Kühlung zu stark | [Schichthaftung](#schichthaftung) |
| Schichtlinien deutlich sichtbar, Glanzbänder | Schichten ungleich gekühlt oder gebremst | [Sichtbare Schichtlinien](#sichtbare-schichtlinien) |
| Raue Streifen seitlich neben Löchern und Ausschnitten | Scarf-Naht im Projekt aktiv | [Streifen neben Ausschnitten](#streifen-neben-ausschnitten) |
| Maße stimmen nicht | Flussrate falsch | [Maßhaltigkeit](#maßhaltigkeit) |
| Knacken beim Druck, Blasen im Material | Filament feucht | [Feuchtigkeit](#feuchtigkeit) |
| Überhänge hängen durch | zu heiß, zu wenig Kühlung | [Überhänge](#überhänge) |
| Druck bricht ab, Extruder klickt | Verstopfung | [Verstopfung](#verstopfung) |

---

## Haftung

Die erste Schicht löst sich während des Drucks oder haftet gar nicht erst.

**Prüfen, in dieser Reihenfolge**

1. **Platte sauber?** Fett von Fingerabdrücken ist die häufigste Ursache. Mit
   Isopropanol abreiben, nicht mit Spülmittel.
2. **Richtige Platte im Slicer gewählt?** Die Profile setzen Temperaturen für alle
   vier Plattentypen getrennt. Eine Textured PEI mit den Werten der Cool Plate
   haftet schlecht.
3. **Bett-Temperatur.** In `src/filaments/<material>.toml` unter
   `[temperature] bed_initial`. PLA 60 °C, PETG 75 °C sind die Startwerte —
   je 5 °C nach oben ist unkritisch.
4. **Z-Versatz.** Automatische Bett-Nivellierung neu starten.

> PETG haftet auf glatten PEI-Platten mitunter **zu gut** und reißt beim Ablösen
> Material aus der Beschichtung. Hier hilft die texturierte Platte oder ein
> Trennmittel — nicht mehr Temperatur.

---

## Warping

Ecken heben sich während des Drucks vom Bett ab, das Teil verzieht sich.

| Maßnahme | Parameter | Wirkung |
|---|---|---|
| Kühlung der ersten Schichten aus | `[kuehlung] close_fan_the_first_x_layers` erhöhen | stark |
| Bett wärmer | `[temperature] bed` +5 °C | stark |
| Brim im Slicer aktivieren | — | stark |
| Kammer geschlossen halten | — | beim H2C, X1C und P1S entscheidend |
| Lüfter insgesamt drosseln | `[kuehlung] fan_max_speed` senken | mittel |

PETG neigt deutlich stärker zum Verzug als PLA. Die Profile tragen dem bereits
Rechnung: PETG startet mit 15 – 40 % Lüfterleistung, PLA mit 60 – 100 %.

**Bei ABS ist Warping kein Fehlerbild, sondern die Grundeigenschaft des Materials.**
ABS schrumpft beim Abkühlen um rund 0.8 %; ohne geschlossene, warme Kammer ist ein
größeres Teil nicht zu retten. Die Maßnahmen oben helfen dort nur noch am Rand — die
Reihenfolge ist umgekehrt: erst die Kammer, dann alles andere. Details im Datenblatt
[eSUN ABS+](filament/esun-abs.md#die-geschlossene-kammer-ist-keine-empfehlung).

---

## Fädenbildung

Feine Fäden zwischen getrennten Bereichen des Teils.

1. **Temperatur senken.** `[temperature] nozzle` in 5-°C-Schritten. Wirkt am
   stärksten und ist der erste Griff.
2. **Z-Hop erhöhen.** `[retraction] z_hop`. PETG steht bei 0.6 mm, PLA bei 0.4 mm.
3. **Filament trocknen.** Feuchtes Material fädelt unabhängig von allen
   Einstellungen — siehe [Feuchtigkeit](#feuchtigkeit).

PETG fädelt grundsätzlich mehr als PLA. Ein vollständig fädenfreier PETG-Druck ist
die Ausnahme; nachträgliches Abflammen oder Abziehen ist üblich.

---

## Unterextrusion

Wände werden dünner als geplant, in Deckflächen bleiben Lücken, die Oberfläche wirkt
gerippt.

**Häufigste Ursache: der Volumenstrom ist zu hoch eingetragen.** Das klingt
widersinnig, ist aber der Normalfall — das Hotend kann nicht so viel Material
aufschmelzen, wie der Slicer annimmt, und fördert entsprechend weniger.

| Prüfen | Wo |
|---|---|
| Volumenstrom messen | [Kalibrierung, Schritt 3](calibration.md#schritt-3--volumenstrom) |
| Temperatur zu niedrig | `[temperature] nozzle` +5 °C |
| Flussrate zu niedrig | [Kalibrierung, Schritt 2](calibration.md#schritt-2--flussrate) |
| Düse teilweise verstopft | [Verstopfung](#verstopfung) |
| Düse verschlissen | bei Glow-Material nach ein bis zwei Spulen normal |

---

## Schichthaftung

Das Teil lässt sich entlang der Schichten trennen, bricht bei geringer Belastung.

1. **Temperatur erhöhen.** `[temperature] nozzle` in 5-°C-Schritten bis an die
   Obergrenze des Fensters. Wirkt am stärksten.
2. **Kühlung drosseln.** `[kuehlung] fan_max_speed` senken. Bei PETG ist die
   Kühlung der häufigere Schuldige als die Temperatur.
3. **Schichthöhe verringern.** Die Stufe *Qualität* statt *Schnell* wählen —
   dünnere Schichten verschweißen besser.
4. **Wandzahl erhöhen.** In `src/quality.toml` unter `[<level>.parameters]`
   `wall_loops`.

---

## Sichtbare Schichtlinien

Jede Schicht ist einzeln zu erkennen, oft als Wechsel aus glänzenden und matten
Bändern — besonders bei PETG, das empfindlich auf Kühlung reagiert.

Sichtbar wird eine Schichtlinie, wenn sich Nachbarschichten **unterscheiden**. Die
beiden häufigsten Gründe liegen in der Kühllogik von Bambu Studio: Ist eine Schicht
schneller fertig als `fan_cooling_layer_time`, dreht der Lüfter zwischen
`fan_min_speed` und `fan_max_speed` hoch — der Glanz ändert sich. Ist sie schneller
als `slow_down_layer_time`, bremst der Slicer, ab Werk auch die Außenwand — die
Bahnbreite ändert sich.

Die PETG-Profile setzen deshalb zwei Regeln um, ein Test wacht darüber:

| Regel | Parameter | Gilt für |
|---|---|---|
| Außenwand wird nie gebremst, nur das Innere | `[cooling] no_slow_down_for_cooling_on_outwalls = true` | jedes PETG und PETG-CF |
| Lüfterfenster höchstens 10 Prozentpunkte breit | `fan_min_speed`, `fan_max_speed` | PETG ohne Faser |

PETG-CF behält die Lüfterwerte des Herstellers: Die matte Faseroberfläche zeigt keine
Glanzbänder. Die engeren Fenster sind hergeleitet, nicht gemessen — auch beim
SUNLU PETG Glow, dessen Untergrenze von den am Gerät bestätigten 10 % auf 20 %
gestiegen ist.

Bleiben die Linien sichtbar:

1. **Stufe *Qualität* wählen.** Dünnere Schichten bedeuten flachere Übergänge.
2. **Temperatur anheben.** `[temperature] nozzle` um 5 °C — die Bahn fließt besser
   in die Schicht darunter. Kostet etwas Fädenbildung.
3. **Feuchtigkeit ausschließen.** Feuchtes PETG zeigt raue, unregelmäßige Wände,
   die wie Schichtlinien aussehen — [trocknen](#feuchtigkeit).
4. **Mechanik prüfen.** Wiederholen sich die Linien in festem Abstand, liegt es an
   Z-Achse oder Riemen, nicht am Profil.

---

## Streifen neben Ausschnitten

Neben Löchern und Ausschnitten (etwa Sternen in einer Laterne) laufen raue,
waagerechte Riefen 1–2 cm zur Seite, immer auf Höhe des Ausschnitts.

Ursache ist die schräg auslaufende Naht (Scarf-Naht). Mit der ausgerichteten Naht
setzt Bambu Studio den Nahtanfang in einspringende Ecken, also in die Zacken des
Ausschnitts. Von dort läuft die Rampe stufenweise zur Seite, und PETG zieht auf ihr
nach. Am SUNLU PETG auf dem H2C lagen alle Riefen genau auf diesen Rampen.

Die Profile lassen die Scarf-Naht deshalb aus, wie Bambu ab Werk. Ein Projekt, das
mit älteren Profilen angelegt wurde, hält sie aber als eigene Einstellung fest: In
Bambu Studio unter *Qualität → Naht* den Scarf-Naht-Typ auf *Keine* zurücksetzen
(oranges Rückgängig-Symbol) und neu slicen. Das gilt genauso für die Wandreihenfolge
*innen-außen-innen* in *Normal*-Projekten mit zwei Wänden.

Eine zweite, schwächere Spur derselben Art legt die Glättung des
Geschwindigkeitsübergangs (`smooth_speed_discontinuity_area`): Bambu verteilt das
Abbremsen an Überhängen über 1–1.5 cm der glatten Wand daneben. *Qualität* und
*Normal* schalten sie aus. Bei PETG hilft zusätzlich eine langsamere Außenwand
(100 statt 200 mm/s auf dem H2C) im Projekt; ein Filamentprofil kann das Tempo der
Außenwand nicht setzen.

---

## Maßhaltigkeit

Bohrungen zu eng, Außenmaße zu groß, Passungen klemmen.

Das ist fast immer die **Flussrate**, nicht die Temperatur. Der Ablauf steht in
[Kalibrierung, Schritt 2](calibration.md#schritt-2--flussrate) und dauert rund
zehn Minuten.

Bleibt der Fehler nach der Kalibrierung bestehen:

| Beobachtung | Ursache |
|---|---|
| Bohrungen zu eng, Außenmaße stimmen | normaler Effekt der Bahnbreite — im CAD kompensieren |
| alle Maße gleichmäßig zu groß | Flussrate weiterhin zu hoch |
| Maße stimmen unten, nicht oben | Warping oder Wärmeverzug, siehe [Warping](#warping) |
| Maße schwanken zwischen Drucken | Filament feucht oder Düse verschlissen |

---

## Feuchtigkeit

**Erkennungszeichen:** hörbares Knacken oder Zischen während der Extrusion, Blasen
im extrudierten Strang, matte statt glänzender Oberfläche, plötzlich starke
Fädenbildung bei unveränderten Einstellungen.

| Materialklasse | Trocknung | Empfindlichkeit |
|---|---|---|
| Alle PLA-Varianten (auch PLA+, Glow, transparent) | 45 °C / 6 h | gering |
| Alle PETG-Varianten (auch Glow, transparent) | 65 °C / 8 h | **hoch** |
| PETG-CF | 65 – 70 °C / 8 h | **hoch** |
| TPU | 50 °C / 8 h | **sehr hoch** |
| ABS | 70 – 80 °C / 4 – 8 h | gering |
| ASA und ASA-CF | 80 °C / 8 h | gering |

Die Werte gelten herstellerübergreifend für alle 30 Materialien; die
[Datenblätter](filament/README.md) führen sie je Material einzeln. Bei ABS hängt die
Dauer vom Hersteller ab: [eSUN ABS+](filament/esun-abs.md) 70 °C / 4 h,
[SUNLU ABS](filament/sunlu-abs.md) 80 °C / 6 h, [Bambu ABS](filament/bambu-abs.md)
80 °C / 8 h. Bei PETG-CF ebenso: [Bambu PETG-CF](filament/bambu-petg-cf.md) 70 °C,
[eSUN PETG-CF](filament/esun-petg-cf.md) 65 °C — beide 8 Stunden.

TPU ist der Extremfall: Es nimmt Feuchtigkeit schneller auf als jedes andere Material
hier und blubbert dann hörbar an der Düse. Eine offen liegende Spule ist nach wenigen
Tagen unbrauchbar, bis sie getrocknet wurde. Die Kammermaterialien ABS, ASA und
ASA-CF sind umgekehrt die robustesten — sie nehmen kaum Wasser auf und trocknen
dafür heißer.

PETG zieht innerhalb weniger Tage offener Lagerung so viel Wasser, dass der Druck
sichtbar leidet. Silikagel im Trockenbehälter ist bei diesem Material keine
Empfehlung, sondern Voraussetzung.

Keine Einstellung gleicht feuchtes Filament aus. Erst trocknen, dann weitersuchen.

---

## Überhänge

Überhängende Kanten hängen durch, die Unterseite wird rauh.

| Maßnahme | Parameter |
|---|---|
| Überhangkühlung erhöhen | `[kuehlung] overhang_fan_speed` |
| Temperatur senken | `[temperature] nozzle` −5 °C |
| Mindestschichtzeit erhöhen | `[kuehlung] slow_down_layer_time` |
| Schichthöhe verringern | Stufe *Qualität* wählen |
| Teil anders ausrichten | im Slicer |

Bei PETG sind die Kühlwerte bewusst niedrig gehalten, weil das Material sonst die
Schichthaftung verliert. Überhänge über etwa 50° brauchen dort Stützmaterial.

### Stützen

Jede Stufe gibt es als Variante **„+ Stützen“**, etwa `Normal + Stützen X1C 0.4`.
Sie setzt Baumstützen, die beim Druck fest stehen und sich danach sauber lösen:

| Parameter | Bambu | hier | Wirkung |
|---|---|---|---|
| `support_interface_top_layers` | 2 | 3 | festere Auflage für das Teil |
| `support_interface_spacing` | 0.5 | 0.3 | glattere Unterseite |
| `support_object_xy_distance` | 0.35 | 0.8 | Äste streifen nicht an Wänden entlang |
| `tree_support_wall_count` | auto | 2 | steifere Äste, hohe Bäume knicken nicht |
| `support_on_build_plate_only` | aus | an | Äste stehen nur auf dem Bett, nie auf dem Teil |
| `support_interface_speed` | 80 mm/s | 50 mm/s | Kontaktbahnen liegen gleichmäßiger |

Das Teil bildet die oberste Kontaktschicht auf seiner Unterseite ab — deshalb
setzt die letzte Zeile dort an. Das Bügeln der Kontaktschicht
(`enable_support_ironing`) bleibt aus: Bambu Studio erlaubt es nur bei
geschlossener Kontaktschicht (`support_interface_spacing` 0) und stürzt sonst beim
Start ab.
Material mit niedrigem Volumenstrom, allen voran TPU, bremst das Filamentpreset
ohnehin weiter herunter.

Der Luftspalt unter dem Teil wird nicht überschrieben: Bambu koppelt ihn an die
Schichthöhe und deckelt ihn bei 0.2 mm — genau das, was die Ablösbarkeit braucht.

Die Werte sind auf PLA abgestimmt. Ein Prozessprofil kennt das Material nicht, und
Bambu Studio verwirft Stützenwerte in einem Filamentprofil. **PETG** haftet stärker
an sich selbst und löst sich mit mehr Kraft. Abhilfe schafft eine Kontaktschicht
aus dem jeweils anderen Material, siehe unten. Das hängt vom AMS-Slot ab und gehört
deshalb nicht ins Preset.

#### Kontaktschicht aus Stützfilament

PLA und PETG verbinden sich kaum. PETG als Kontaktschicht unter PLA und PLA unter
PETG ergibt deshalb eine Unterseite, die sich sauber löst. Nur die Kontaktschichten
kommen aus dem zweiten Material, der Stützenkörper bleibt aus dem Hauptmaterial. Das
spart Filamentwechsel und Spülmaterial.

1. **Bauplatte** auf Textured PEI stellen. Auf der Cool Plate lehnt Bambu Studio die
   Kombination aus PLA und PETG ab.
2. **Beide Filamente** in das Projekt laden, jeweils das Preset für Drucker und Düse,
   und das Teil dem Hauptmaterial zuweisen.
3. **Prozess** wählen: die Stufe mit „+ Stützen“, etwa `Normal + Stützen X1C 0.4`.
4. **In den Stützeneinstellungen** diese Werte setzen:

| Parameter | Wert |
|---|---|
| `support_interface_filament` | Slot des zweiten Materials |
| `support_top_z_distance` | 0 |
| `support_interface_spacing` | 0 |
| `support_interface_pattern` | Rectilinear Interlaced |
| `independent_support_layer_height` | aus |

> ⚠️ **Luftspalt 0 nur mit zweitem Material.** Bleibt das Filament der Kontaktfläche
> auf dem Hauptmaterial oder fehlt der Slot, sliced Bambu Studio ohne Warnung, und die
> Kontaktschicht verschweißt mit dem Teil. Vor dem Druck in der Vorschau prüfen, ob die
> Kontaktschichten die Farbe des zweiten Materials haben.

Löst sich die Kontaktschicht schon während des Drucks vom Teil, hilft als Erfahrungswert
ein Luftspalt von 0.1 mm statt 0. Die Einstellungen folgen Bambus Empfehlung für
Stützfilament; am Gerät gedruckt ist diese Kombination hier noch nicht.

Die Einschränkung auf das Bett lässt bewusst Überhänge ungestützt, unter denen kein
Ast das Bett erreicht, etwa die Decke eines Ausschnitts in der Wand. Bambu Studio
warnt dabei nicht. Vor dem Druck in der Vorschau prüfen, ob alle wichtigen Überhänge
gestützt sind; sonst im Slicer `support_on_build_plate_only` ausschalten.

---

## Verstopfung

Der Extruder klickt, es kommt kein oder zu wenig Material.

**Bei Glow-Material zuerst prüfen:** Ist eine gehärtete Düse verbaut? Wird eine
0.2-mm-Düse verwendet? Letzteres ist die häufigste Ursache überhaupt und der Grund,
warum dieses Repository keine Glow-Profile für 0.2 mm ausliefert — Einzelheiten in
der [Düsenkunde](nozzles.md#warum-02-mm-bei-glow-gesperrt-ist).

**Weiteres Vorgehen**

1. Düse auf Drucktemperatur bringen und von Hand Filament durchdrücken.
2. Hilft das nicht: Cold Pull mit PLA bei 90 °C.
3. Hilft das nicht: Düse wechseln.
4. Nach dem Wechsel Bett-Nivellierung und Flussrate neu prüfen.

Wiederholte Verstopfungen bei unverändertem Material deuten auf eine verschlissene
oder verformte Düse hin.

---

## Wenn nichts davon passt

```bash
python3 tools/validate.py
```

Der Validator prüft alle Presets gegen die Profilbibliothek von Bambu Studio und
meldet, was Studio sonst stillschweigend verwirft: fehlende Elternprofile,
unbekannte Schlüssel, falsche Arraylängen, Schichthöhen außerhalb der
Maschinengrenzen, Temperaturen über dem Hotend-Limit.

Bleibt der Fehler, hilft der Vergleich mit dem unveränderten Bambu-Profil: dasselbe
Teil einmal mit `Generic PLA` oder `Generic PETG` slicen. Tritt das Problem dort
ebenfalls auf, liegt es nicht an diesen Profilen.

---

[← Kalibrierung](calibration.md) · [Zurück zur Übersicht](../README.md)
