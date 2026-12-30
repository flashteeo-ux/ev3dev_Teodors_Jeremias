# Musikalischer Verkehrszeichen-Assistent

Teodors Babins und Jeremias Bienz

**Montage**   Linker Motor an B, rechter an C, Farbsensor an S3 nach unten. Reifendurchmesser 56 mm, Spurbreite 114 mm. Der Sensor fährt bei der Rückwärtsfahrt voraus.

**Strecke**   Vier matte A4-Blätter quer ohne Überlappung aneinanderlegen. Von unten fixieren. Für die Fahrt 2 m ebenen Boden freihalten, auch seitlich Platz zum Drehen lassen. Keine Tischkante. S3 startet mittig 2 cm vor Grün.

**Start**   main.py mit Pybricks EV3 MicroPython ausführen. Bei «BEREIT 5.1 A4» rechts jedes Blatt und den Boden testen. Mitte führt zum Menü zurück. Sensor wieder am Start ausrichten. Tasten loslassen und mit Mitte starten.

| Zeichen | Fahrregel nach dem Farbsignal | Motiv in Hz |
|---|---|---|
| Grün | Weiter mit 160 mm/s | 523, 659, 784, 1047 |
| Gelb | Tempo auf 100 mm/s setzen | 523, 587, 659 |
| Blau | 360° rechts, dann 160 mm/s | 392, 330, 262 |
| Rot | Stehen bleiben und Finale spielen | 523, 659, 784 |

## Musikprobe und Fahrt

Optional vor dem Start die vier Blätter einzeln unter S3 halten und jeweils links drücken. Rot kommt zuletzt. Der EV3 spielt die Probe im Stand. Auf der Strecke bremst er bei jedem neuen Schild und bestätigt die Farbe. Die letzte Note jeder erstmals erkannten Farbe bildet das Finale. Bei Rot bleibt der EV3 auch nach der Musik stehen.

## Sicher abbrechen

Zum Abbrechen die untere Taste gedrückt halten. Bei fehlendem Rot beendet der EV3 die Fahrt spätestens am Weglimit von 1,05 m oder am Zeitlimit von 20 s. Die Zeit zählt ab Kursstart und umfasst Farbsignale und Drehungen. Jede Drehung hat zusätzlich 12 s Zeit. Gerätezugriffe und Ausrollen können den realen Stopp verzögern.

Copilot unterstützte den ersten Entwurf. ChatGPT und Codex unterstützten die Überarbeitung, Simulation und Dokumentation. Die Messwerte am Fahrzeug trägt das Team selbst ein.
