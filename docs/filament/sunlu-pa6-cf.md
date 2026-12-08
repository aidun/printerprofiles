# SUNLU PA6-CF

[← Materialübersicht](README.md) · Status: 🔵 Startwert · Basis: `Generic PA-CF`
· ⚠️ **gehärtete Düse zwingend**

Nylon 6 mit 20 % Kohlenstofffaser, von SUNLU als „Nylon-6 Carbon Fiber (PA6-CF20)“
verkauft. Das wärmefesteste Material im Sortiment: **203 °C Wärmeformbeständigkeit**
bei 0.45 MPa, dazu zäher als die übrigen faserverstärkten Materialien. Der Preis ist
die Feuchtigkeit. Nylon zieht Wasser binnen Stunden, und nasses PA6-CF druckt
schäumend, rau und schwach. Trocknen ist hier Pflicht, keine Empfehlung.

---

## Kennwerte

| Größe | Wert | Abweichung zum Basisprofil |
|---|---|---|
| Düse | **280 °C** (erste Schicht 285 °C) | −10 °C |
| Temperaturfenster | 270 – 290 °C | unten +10 °C, oben −10 °C |
| Bett | **70 °C** (erste Schicht 70 °C), Textured PEI mit Kleber | **−30 °C** |
| Glasübergang | 65 °C (Datenblatt), Wärmeformbeständigkeit 203 °C | |
| Flussrate | **0.96** | −0.04 |
| Lüfter | 10 – 30 % | gleich |
| Überhangkühlung | 40 % | gleich |
| Einzug | 0.8 mm | Basisprofil: Wert des Druckers |
| Z-Hop | 0.4 mm | Basisprofil: Wert des Druckers |
| Abrasiv | **ja — gehärtete Düse zwingend** | |
| Trocknung | **80 °C / 24 h** oder 110 °C / 4 h | |
| Lagerung | luftdicht mit Silikagel | |

Weitere Angaben aus dem aktuellen SUNLU-Datenblatt (SL-TE-WI-072 A/1, März 2026):
Dichte 1.12 g/cm³, Schmelzpunkt 225 °C, Zugfestigkeit 112 MPa, Biegefestigkeit
192 MPa, Biegemodul 8600 MPa, Kerbschlagzähigkeit (Izod) 6.5 kJ/m²,
Druckgeschwindigkeit 50 – 100 mm/s, Einzug 0.8 – 1.2 mm. Ein älteres Datenblatt von
2024 nennt höhere Festigkeiten und 209 °C; gilt das neuere.

**Zur Düsentemperatur.** SUNLU gibt 270 – 290 °C an und hat seine Prüfkörper bei
280 °C gedruckt. Das Basisprofil fährt 290 °C, also die Obergrenze. Gesetzt ist
SUNLUs Prüftemperatur; die erste Schicht bekommt 5 °C mehr für die Haftung.

**Zum kühleren Bett.** SUNLU nennt 50 – 70 °C auf Textured PEI mit Klebestift oder
Haftspray, Bambus generisches Profil 100 °C. Gesetzt ist die Obergrenze des
Herstellerfensters. Die Faser hält den Schrumpf klein, und ohne Kleber haftet Nylon
auf keiner Platte zuverlässig.

**Zur Flussrate.** SUNLU nennt keinen Wert. Bambus eigenes PA6-CF, gleiche Matrix und
gleicher Fasertyp, ist mit 0.96 eingemessen; das generische Profil steht auf 1.0.
Übernommen ist der gemessene Wert.

**Zur Kammer.** SUNLU fordert keine geschlossene Kammer. Die Faser hält Nylon
formstabil genug, dass es auch offen druckt. Eine geschlossene Kammer schadet aber
nicht, und auf dem H2C setzt das Basisprofil 60 °C Kammertemperatur.

## Volumenstrom je Drucker und Düse

Werte in mm³/s. Basis ist der X1C; die übrigen Drucker werden über den
[Durchsatzfaktor](../drucker/README.md#durchsatzfaktoren) skaliert.

| Drucker | 0.2 mm | 0.4 mm | 0.6 mm |
|---|--:|--:|--:|
| H2C | — | 9.2 | 9.2 |
| H3C | — | 9.2 | 9.2 |
| X2D | — | 8 | 8 |
| X1 Carbon | — | 8 | 8 |
| P1S | — | 7.6 | 7.6 |
| P1P | — | 7.6 | 7.6 |
| A1 | — | 7.2 | 7.2 |
| A1 mini | — | — | — |

> **Quelle der Werte.** Aus `Generic PA-CF @BBL X1C`: 8 mm³/s bei beiden Düsen.
> SUNLUs Geschwindigkeitsangabe passt dazu: 100 mm/s bei 0.2 mm Schicht und
> 0.42 mm Bahn sind rund 8.4 mm³/s.

> **Warum 0.2 mm fehlt.** Für kein faserverstärktes Material der Bibliothek gibt es
> ein 0.2-mm-Profil; die Faserlänge liegt in der Größenordnung der Bohrung.

> **Warum die A1 mini leer bleibt.** Bambu liefert für dieses Gerät kein
> PA-CF-Basisprofil.

## Wofür PA6-CF das richtige Material ist

| Anforderung | Wahl |
|---|---|
| Dauerhaft über 110 °C, etwa im Motorraum | **PA6-CF** — 203 °C Wärmeformbeständigkeit |
| Steif und trotzdem schlagfest | **PA6-CF** — Nylon bricht weniger spröde als ASA-CF oder PETG-CF |
| Zahnräder, Gleitteile | **PA6-CF** — Nylon gleitet gut und verschleißt langsam |
| Außenteil in der Sonne | [Bambu ASA-CF](bambu-asa-cf.md) — PA6 ist nicht UV-stabil |
| Teil in feuchter Umgebung, maßhaltig | [Bambu ASA-CF](bambu-asa-cf.md) — Nylon quillt mit Wasser |
| Faserverstärkt ohne Trocknungsaufwand | [Bambu PETG-CF](bambu-petg-cf.md) · [eSUN PETG-CF](esun-petg-cf.md) |

**Feuchtigkeit macht das Teil, nicht der Drucker.** PA6 nimmt in normaler Raumluft
in wenigen Stunden so viel Wasser auf, dass es beim Druck knistert und Blasen wirft.
Die Spule gehört direkt aus dem Trockner in eine luftdichte Box, im AMS nur für die
Dauer des Drucks. Fertige Teile nehmen ebenfalls Wasser auf; das macht sie zäher und
etwas weicher, das ist bei Nylon gewollt.

**Tempern** laut SUNLU bei 80 – 130 °C für 5 – 12 h. Das erhöht Steifigkeit und
Wärmefestigkeit weiter, kann aber leicht verziehen.

## Wenn etwas nicht stimmt

| Symptom | Zuerst prüfen |
|---|---|
| Knistern, Blasen, raue, pelzige Oberfläche | Feuchtigkeit — 80 °C / 24 h trocknen |
| Erste Schicht haftet nicht | Kleber auf der Textured-PEI-Platte? Ohne Kleber hält Nylon nicht |
| Ecken heben ab | Bett auf 70 °C, Kammer schließen |
| Teil bricht zwischen den Schichten | zu nass oder zu kühl — trocknen, Düse auf 285 °C |
| Außenwände zu breit, Maße wachsen | Düse vermessen — abgenutzte Messingdüse |
| Düse setzt sich zu | Material trocknen, 0.4 mm als Minimum einhalten |
| Unterextrusion | [Volumenstrom](../calibration.md#schritt-3--volumenstrom) |

---

[← SUNLU ABS](sunlu-abs.md) · [Materialübersicht](README.md) · [eSUN PLA+ →](esun-pla-plus.md)
