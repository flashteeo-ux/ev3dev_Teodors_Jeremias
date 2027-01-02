# Prüfbericht zur Farbpartitur 5.2

## Was geprüft wurde

Referenz ist Version 5.0 aus Commit 0afccb6. Die folgenden Werte stammen aus gezielten PC-Simulationen. Das Blatt «EV3 Projektablauf und Bewertung» nennt für die vierte Doppellektion die endgültige Python-Datei und für die Verteidigung dieselbe Version. Das ältere Dokument «Mathematik 1.4» führt in B.4 Rot, Grün und Blau als Beispiele auf. Der Code setzt alle drei um. Anhang C und D sind durch Kopfkommentar, Zusatzdokumentation, Messblätter und den 4 Minuten 20 Sekunden langen Vortragsplan berücksichtigt. Eigene Hardwaremessungen und persönliche Beiträge bleiben Sache des Teams.

## Änderungen seit Version 5.1

| Prüfung | Erwartetes Verhalten in 5.2 |
|---|---|
| Blau, dann im Stand Rot, Blau, Blau | «Rot unklar». Keine Drehung, keine Weiterfahrt, kein Finale. |
| Erster Treffer und drei Standmessungen | Alle 500 Kombinationen aus vier Startfarben und je fünf Messklassen geprüft. Die erste gültige Bestätigung beendet die Messreihe. |
| Kurze Fahrversuche in falscher Richtung | Über 8 mm Rücklauf vom weitesten Punkt führen auch nach mehreren Zwischenstopps zum Abbruch. |
| S3-Abfragen mit 14, 15 und 16 ms in Fahrt | 14 ms erlauben die Fahrt. Ab 15 ms hält der Roboter an. Rechts zeigt im Stand den längsten Zugriff aus zehn Messungen. |
| Mitte und Oben gemeinsam | Kein Start. Mitte allein startet den Countdown. |

Der Test mit zwei einzelnen Rotwerten verlangte in 5.1 eine Weiterfahrt bis zum Weglimit. In 5.2 verlangt er bei erneutem, unbestätigtem Rot im Stand den Sicherheitsstopp. Der Test für einen einzelnen Ausreisser in Fahrt bleibt bestehen. Die Schwellen 8 mm und 15 ms sind interne Projektwerte und am Fahrzeug zu prüfen.

## Rückblick auf die vorherige Überarbeitung

| Testbedingung | Version 5.0 | Version 5.1 |
|---|---|---|
| Mitte beim Einschalten gedrückt, danach keine neue Starttaste | 160 mm bis zum simulierten Abbruch | 0 mm. Kein Countdown |
| Wegmeldung bleibt bei null, Rot fehlt | 3200 mm bis zum Zeitlimit | Stopp nach 12,8 mm bei 12 mm erlaubter Abweichung |
| Wegmeldung ab Start ungültig (NaN) | 3200 mm | Kein Fahrbefehl |
| Blau kurz vor dem Weglimit und 15 ms verzögerte Abfrage | Rechtsdrehung bei 1052 mm | Keine Drehung. Stopp wegen langsamer Messung. Bei 7 ms greift die Wegkontrolle vor der Drehung |
| Blau, dann beim Bremsen dreimal Rot, dann neutral | Fahrt bis zum Weglimit | Rot bestätigt. Keine Weiterfahrt |
| Beide Räder blockiert, alle 300 ms ein unbestätigter Farbtreffer | Abbruch nach 20 s | Abbruch nach 680 ms inklusive Messpausen |
| Unten für 15 ms während eines 35-ms-Sensorzugriffs | Weiterfahrt | Bremsbefehl bei Rückkehr des Zugriffs. Der Schutz reagiert auf die Verzögerung, der Tastendruck selbst wird nicht rekonstruiert |
| 4 mm Mischbereich (40, 41, 8) von Grün auf Rot | Zusätzlich Gelb | Grün und Rot |
| Gelb zweimal mit 10 mm Druckrand je Blatt | Zwei Gelbsignale | Ein Signal. Wiederfreigabe nach 25 mm neutraler Messstrecke |
| Probe Grün, Gelb, Blau, Rot mit zusätzlichem Grün nach Gelb | Probe stimmt | Andere Folge. Das Finale verwendet weiter die ersten Treffer |

Die sicherheitsrelevanten Prüfungen stehen in [main.py](../1_Moodle/main.py) in wait_for_start, CourseGuard, SignFilter, confirm_color und run_course. Die Grenzwerte sind Projektentscheidungen. Der Weg ist eine Schätzung aus den Rädern. Im idealen Modell liegt der erste Stoppbefehl ohne jedes Schild bei 1051,2 mm, weil die Messungen in einzelnen Schritten erfolgen.

## Weitere Korrekturen

- Auch bei Abbruch prüft der EV3 nach dem Bremsversuch den Stillstand. Wenn der Nachweis ausbleibt, erscheint «Raeder pruefen». Das ersetzt keine mechanische Sicherung.
- Beim ersten Hinweis auf Rot bremst der EV3. Zwei aufeinanderfolgende Messungen im Stand bestätigen das Schild. Ein einzelner Ausreisser löst kein Finale aus. Während der Drehung wird der Schwenkweg des Sensors bewusst nicht als neue Fahrstrecke gewertet.
- Die Musikprobe zeigt ihren eigenen Modus. Rechts löscht keine Probe. In der S3-Prüfung ignoriert der EV3 Links. Die LED bleibt beim Bonusmotiv rot. Die Messhilfe prüft Typ, Anzahl und Bereich der RGB-Werte.
- Die interaktive Übung verwendet die neuen 256 Modellläufe. Sie zeigt zum Beispiel +10,001° als ausserhalb des vorgeschlagenen Toleranzbereichs an.

## Testnachweise

[100 PC-Testgruppen](PC-Ergebnisse.txt) umfassen unter anderem alle 256 randlosen Viererfolgen, 324 Modellfahrten mit Mischkanten und acht zusätzliche Testgruppen seit 5.1. Bei den Mischkanten gelten intern −6 bis +20 mm für die Position der Sensormitte relativ zur roten Kante und weniger als 20 Sekunden für die Kurszeit. Beobachtet wurden −1,53 bis +16,04 mm und höchstens 15,892 Sekunden. Der Sensor kann durch seinen Messfleck Rot bereits vor der Kante erfassen.

Der Haupttest kontrolliert nun die Anschlüsse, die Radmasse, die Feldmotive, die erste tatsächliche Note und das Finale. Das [zweite Modell](MicroPython/README.md) berücksichtigt die seitliche Position von S3, misst simuliertes Ausrollen über mehrere Zeitschritte und prüft Fahrbefehle während Tönen. Die 18 Fälle liefen mit CPython und MicroPython unter Linux. Der Test verweigert die Ausführung bei deaktivierten Assertions.

## Vier Bewertungskriterien

| Punkte im Raster | Nachweis im Code |
|---|---|
| 15 Kreativität | rehearse, score und play_finale verbinden Fahrregeln und Musik. |
| 15 Kernfunktion und sicherer Stopp | follow_signs, run_course, Phase und CourseGuard sichern die Fahrt. |
| 10 zwei Testfälle | Im Standardlauf 160, 100 und wieder 160 mm/s mit Drehung bei Blau. Bei Rot zuerst sofortiger Bremsbefehl ohne Drehung. |
| 10 Verständlichkeit | Englische Bezeichner, zentrale Parameter und getrennte Funktionen für Erkennung, Entscheidung, Ton und Bremsen. |

## Noch am Fahrzeug prüfen

Auf freiem Boden unter Aufsicht den Tastenabbruch und die tatsächliche Lage von S3 prüfen. Die untere Taste halten, bis die Räder stehen. Kurze Tastendrücke zwischen Abfragen, dauerhafte Treiberblockaden, Schlupf, reale Bremswege und falsche Farben durch Beleuchtung bleiben physische Risiken. Bei «S3 zu langsam» Sensor und Laufzeit auf dem verwendeten Brick prüfen. Die 15-ms-Grenze ist am Gerät noch nicht kalibriert. Drei Läufe, zwei Lichtbedingungen und den Richtungsvergleich nach Blau auf den Seiten 4–6 der [Prozessdokumentation](../4_Druck/Prozessdokumentation.pdf) festhalten.
