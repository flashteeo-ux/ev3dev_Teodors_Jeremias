# Was zählt für die 50 Punkte?

Teodors Babins und Jeremias Bienz  ·  Farbpartitur 5.1

Das aktuelle Blatt «EV3 Projektablauf und Bewertung» nennt die endgültige Python-Datei für Moodle in Doppellektion 4. Die Note ergibt sich vollständig aus dem Code. Die ältere Kursunterlage enthält zusätzliche Dokumentationsvorgaben. Die Unterlagen liegen deshalb separat bereit.

| Kriterium | Im Code zeigen | Im Versuch zeigen |
|---|---|---|
| Kreativität (15) | rehearse, score und play_finale | Grün und Blau tauschen. Der erste Ton ändert sich. |
| Kernfunktion und Stopp (15) | follow_signs, run_course und Phase.check | Grün, Gelb, Blau, Rot fahren. Unten in einem zweiten Lauf drücken. |
| Zwei Testfälle (10) | Rot gibt das Ergebnis zurück. Blau ruft turn_once auf. | Rot vor Blau legen und mit dem Standardlauf vergleichen. |
| Verständlichkeit (10) | main, englische Namen und Konstanten | Mit SLOW_SPEED die Wirkung eines Zahlenwerts erklären. |

## Vor der Abgabe

**Montage**   Linker Motor an B, rechter an C, Farbsensor an S3 nach unten. Reifendurchmesser 56 mm, Spurbreite 114 mm. Der Sensor fährt bei der Rückwärtsfahrt voraus.

**Strecke**   Vier matte A4-Blätter quer ohne Überlappung aneinanderlegen. Von unten fixieren. Für die Fahrt 2 m ebenen Boden freihalten, auch seitlich Platz zum Drehen lassen. Keine Tischkante. S3 startet mittig 2 cm vor Grün.

**Start**   main.py mit Pybricks EV3 MicroPython ausführen. Bei «BEREIT 5.1 A4» rechts jedes Blatt und den Boden testen. Mitte führt zum Menü zurück. Sensor wieder am Start ausrichten. Tasten loslassen und mit Mitte starten.

Drei Läufe und zwei Beleuchtungen testen. Prüfen, ob nach Blau noch die rote Fläche getroffen wird. Den Stecker der Motoren und den Ladezustand prüfen. Das Protokoll auf den Seiten 4–6 ergänzen. Änderungen vor der Abgabe erneut testen.

## Nach der Abgabe

Für die Verteidigung in Doppellektion 5 oder 6 dieselbe main.py verwenden. Beide erklären die Regeln, eine Schwierigkeit und den eigenen Beitrag. PowerPoint und Simulationen dienen als Hilfe für die Vorführung.

# Vorführung in 4 Minuten und 20 Sekunden

Die Aufteilung ist ein Vorschlag. Beide sollten jede Regel erklären können.

## 0:00–0:25   Teodors · Folie 1

Wie klingt eine Strasse? Unser EV3 liest Verkehrszeichen vom Boden. Die Zeichen legen fest, wie er fährt und welche Melodie am Ende erklingt.

## 0:25–1:05   Jeremias · Folie 2

Zeigt S3 und die Motoren. Grün gibt das normale Tempo frei. Gelb macht den Roboter langsamer. Bei Blau dreht er sich einmal nach rechts und fährt gerade weiter. Bei Rot bleibt er stehen.

## 1:05–1:40   Teodors · Folie 3

Lasst das Publikum raten, welche Folge höher beginnt. Klickt auf den Hörvergleich. Grün liefert 1047 Hz, Blau 262 Hz. Jede Farbe gibt den letzten Ton ihres Motivs ab.

## 1:40–2:20   Jeremias · Folie 4

Die alte Version fuhr während der Musik weiter. Der neue Code bremst beim ersten Treffer. Er prüft Drehzahl und Winkel und bestätigt die Farbe im Stand. Nennt euren gemessenen Bremsweg.

## 2:20–2:45   Teodors · Folie 5

Zeigt die Entscheidung in follow_signs. Rot verlässt die Funktion. Blau startet die Drehung. Der Code wartet nach der Drehung, bis beide Räder stehen.

## 2:45–3:20   Teodors · Folie 6

Spielt den Vergleich ab. Beide Fahrzeuge drehen bei Blau. Ohne Rot endet die Fahrt am Weglimit ohne Finale. Das Zeitlimit bleibt als zweite Sicherung aktiv.

## 3:20–4:20   Beide · Folie 7

Vorher die Probe mit Links speichern. Jetzt auf freiem Boden mit Mitte starten. Vergleicht das Display mit dem Kurs und nennt eure eigenen Beobachtungen. Zeigt als zweiten Fall Rot zuerst. Bei Problemen Unten drücken. Den Ersatzfilm als Simulation ankündigen.
